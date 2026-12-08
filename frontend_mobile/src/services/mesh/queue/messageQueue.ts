import { database } from '../../../database/connection';

export type MessageStatus =
  'queued' | 'transferred' | 'acknowledged' | 'expired';

export async function initializeQueue() {
  const db = await database();

  await db.execute(`
    CREATE TABLE IF NOT EXISTS mesh_outbox (
      id TEXT PRIMARY KEY,
      expedition TEXT NOT NULL,
      sender INTEGER NOT NULL,
      recipient INTEGER NOT NULL,
      kind INTEGER NOT NULL,
      packet TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'queued',
      attempts INTEGER NOT NULL DEFAULT 0,
      created_at INTEGER NOT NULL,
      expires_at INTEGER NOT NULL,
      next_retry INTEGER NOT NULL DEFAULT 0
    );

    CREATE INDEX IF NOT EXISTS mesh_pending
    ON mesh_outbox(expedition,status,next_retry);

    CREATE TABLE IF NOT EXISTS mesh_replay (
      expedition TEXT NOT NULL,
      packet_id TEXT NOT NULL,
      expires_at INTEGER NOT NULL,
      PRIMARY KEY(expedition,packet_id)
    );
  `);

  return db;
}

export async function enqueuePacket(
  packet: Uint8Array
) {
  if (packet.length < 74 || packet.length > 234)
    throw Error('Invalid packet size');

  const hex = (b: Uint8Array) =>
    Array.from(b, x =>
      x.toString(16).padStart(2, '0')
    ).join('');

  const view = new DataView(
    packet.buffer,
    packet.byteOffset,
    packet.byteLength
  );

  const id = hex(packet.slice(18, 34));
  const expedition = hex(packet.slice(2, 18));
  const sender = view.getUint16(34);
  const recipient = view.getUint16(36);
  const expiry = Number(view.getBigUint64(38));
  const kind = packet[1];
  const now = Math.floor(Date.now() / 1000);

  if (
    packet[0] !== 1 ||
    ![1,2,3].includes(kind) ||
    sender < 1 || sender > 65534 ||
    recipient < 1 ||
    expiry <= now || expiry > now + 3600
  ) throw Error('Invalid packet metadata');

  const db = await initializeQueue();

  await db.run(`
    INSERT INTO mesh_outbox
    (id,expedition,sender,recipient,kind,
     packet,status,created_at,expires_at)
    VALUES (?,?,?,?,?,?,?,?,?)
  `, [
    id, expedition, sender, recipient,
    kind, hex(packet), 'queued', now, expiry
  ]);

  return id;
}

export async function pendingPackets(
  expedition: string
) {
  const db = await initializeQueue();
  const now = Math.floor(Date.now() / 1000);

  await db.run(`
    UPDATE mesh_outbox SET status='expired'
    WHERE expires_at<=?
    AND status IN ('queued','transferred')
  `, [now]);

  const result = await db.query(`
    SELECT * FROM mesh_outbox
    WHERE expedition=?
    AND status IN ('queued','transferred')
    AND expires_at>?
    AND next_retry<=?
    ORDER BY
      CASE kind
        WHEN 2 THEN 0
        WHEN 3 THEN 1
        ELSE 2
      END,
      created_at ASC
    LIMIT 20
  `, [expedition, now, now]);

  return result.values ?? [];
}
