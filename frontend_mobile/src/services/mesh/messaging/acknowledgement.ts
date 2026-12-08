import { Receiver } from '../security/codec';
import { initializeQueue } from '../queue/messageQueue';

const hex = (bytes: Uint8Array) =>
  Array.from(bytes, b =>
    b.toString(16).padStart(2, '0')
  ).join('');

export function createAckHandler(
  key: Uint8Array,
  expedition: Uint8Array,
  localId: number
) {
  const receiver = new Receiver(
    key.slice(),
    expedition.slice(),
    localId
  );

  const expeditionId = hex(expedition);

  return async function handleAck(packet: Uint8Array) {
    const message = await receiver.open(packet);

    if (message.kind !== 3)
      return false;

    if (
      message.payload.length !== 16 ||
      message.recipient !== localId
    ) return false;

    const originalId = hex(message.payload);
    const db = await initializeQueue();
    const now = Math.floor(Date.now() / 1000);

    const result = await db.run(`
      UPDATE mesh_outbox
      SET status='acknowledged'
      WHERE id=?
      AND expedition=?
      AND sender=?
      AND recipient=?
      AND kind IN (1,2)
      AND expires_at>?
      AND status IN ('queued','transferred')
    `, [
      originalId,
      expeditionId,
      localId,
      message.sender,
      now
    ]);

    return (result.changes?.changes ?? 0) > 0;
  };
}
