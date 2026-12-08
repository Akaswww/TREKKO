export function fragmentPacket(
  packet: Uint8Array,
  mtu = 23
): Uint8Array[] {

  if (packet.length < 74 || packet.length > 234)
    throw Error('Invalid packet size');

  if (!Number.isInteger(mtu) || mtu < 23 || mtu > 517)
    throw Error('Invalid MTU');

  const chunkSize = mtu - 3 - 6;
  const count = Math.ceil(packet.length / chunkSize);
  const transferId = crypto.getRandomValues(
    new Uint32Array(1)
  )[0];

  return Array.from({ length: count }, (_, index) => {
    const chunk = packet.slice(
      index * chunkSize,
      (index + 1) * chunkSize
    );

    const frame = new Uint8Array(6 + chunk.length);
    const view = new DataView(frame.buffer);

    view.setUint32(0, transferId);
    frame[4] = index;
    frame[5] = count;
    frame.set(chunk, 6);

    return frame;
  });
}

type Transfer = {
  count: number;
  chunks: Map<number, Uint8Array>;
  created: number;
};

export class PacketAssembler {

  private transfers = new Map<number, Transfer>();

  push(frame: Uint8Array): Uint8Array | null {

    const now = Date.now();

    for (const [id, t] of this.transfers)
      if (now - t.created > 30000)
        this.transfers.delete(id);

    if (frame.length < 7 || frame.length > 240)
      throw Error('Invalid frame');

    const view = new DataView(
      frame.buffer,
      frame.byteOffset,
      frame.byteLength
    );

    const id = view.getUint32(0);
    const index = frame[4];
    const count = frame[5];

    if (!count || count > 17 || index >= count)
      throw Error('Invalid fragment metadata');

    let t = this.transfers.get(id);

    if (!t) {
      if (this.transfers.size >= 32)
        throw Error('Reassembly capacity reached');

      t = {
        count,
        chunks: new Map(),
        created: now
      };

      this.transfers.set(id, t);
    }

    if (t.count !== count) {
      this.transfers.delete(id);
      throw Error('Fragment count mismatch');
    }

    const chunk = frame.slice(6);
    const previous = t.chunks.get(index);

    if (previous && (
      previous.length !== chunk.length ||
      previous.some((b, i) => b !== chunk[i])
    )) {
      this.transfers.delete(id);
      throw Error('Conflicting fragment');
    }

    t.chunks.set(index, chunk);

    const size = [...t.chunks.values()]
      .reduce((sum, c) => sum + c.length, 0);

    if (size > 234) {
      this.transfers.delete(id);
      throw Error('Packet too large');
    }

    if (t.chunks.size !== count) return null;

    const packet = new Uint8Array(size);
    let offset = 0;

    for (let i = 0; i < count; i++) {
      const part = t.chunks.get(i)!;
      packet.set(part, offset);
      offset += part.length;
    }

    this.transfers.delete(id);

    if (packet.length < 74)
      throw Error('Incomplete packet');

    return packet;
  }

  clear() {
    this.transfers.clear();
  }
}
