import { initializeQueue, pendingPackets } from './messageQueue';
import { sendPacket, snapshot } from '../../bluetooth/connection';

let timer: ReturnType<typeof setInterval> | undefined;
let running = false;
let generation = 0;

function fromHex(hex: string): Uint8Array {
  if (!/^(?:[0-9a-f]{2})+$/i.test(hex))
    throw Error('Invalid packet encoding');

  return Uint8Array.from(
    hex.match(/.{2}/g)!,
    value => parseInt(value, 16)
  );
}

export async function processQueue(
  expedition: string,
  session = generation
) {
  if (running || !snapshot().id || snapshot().busy)
    return;

  running = true;

  try {
    const db = await initializeQueue();
    const packets = await pendingPackets(expedition);

    for (const row of packets) {
      if (
        session !== generation ||
        !snapshot().id ||
        snapshot().busy
      ) break;

      const now = Math.floor(Date.now() / 1000);

      if (row.expires_at <= now) continue;

      const attempts = Number(row.attempts) + 1;
      const delay = Math.min(
        120,
        5 * Math.pow(2, Math.min(attempts - 1, 5))
      );

      await db.run(`
        UPDATE mesh_outbox
        SET attempts=?, next_retry=?
        WHERE id=?
        AND expedition=?
        AND status IN ('queued','transferred')
      `, [
        attempts,
        now + delay,
        row.id,
        expedition
      ]);

      try {
        await sendPacket(fromHex(row.packet));

        await db.run(`
          UPDATE mesh_outbox
          SET status='transferred'
          WHERE id=?
          AND expedition=?
          AND status='queued'
        `, [row.id, expedition]);

      } catch (error) {
        console.warn('TREKKO transmission failed', error);
        break;
      }
    }

  } finally {
    running = false;
  }
}

export function startRetryWorker(expedition: string) {
  if (!/^[0-9a-f]{32}$/i.test(expedition))
    throw Error('Invalid expedition ID');

  stopRetryWorker();
  const session = generation;

  const run = () => {
    void processQueue(expedition, session)
      .catch(error =>
        console.error('TREKKO queue error', error)
      );
  };

  timer = setInterval(run, 5000);
  run();
}

export function stopRetryWorker() {
  generation++;
  if (timer) clearInterval(timer);
  timer = undefined;
}
