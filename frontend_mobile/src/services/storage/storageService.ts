import { Capacitor } from '@capacitor/core';
import { database } from '../../database/connection';
const prefix = 'trekko_v3_';
let queue = Promise.resolve();
export async function initializeStorage() {
 if (!Capacitor.isNativePlatform()) return;
 const db = await database();
 const keys = Object.keys(localStorage).filter(k => k.startsWith(prefix));
 for (const key of keys) {
 const value = localStorage.getItem(key);
 if (value !== null) await db.run('INSERT OR IGNORE INTO app_state(key,value,updated_at) VALUES(?,?,?)',[key,value,Date.now()]);
 }
 const result = await db.query('SELECT key,value FROM app_state');
 for (const row of result.values ?? []) if (typeof row.key === 'string' && row.key.startsWith(prefix) && typeof row.value === 'string') localStorage.setItem(row.key,row.value);
}
export function persistNative(key: string, value: string) {
 if (!Capacitor.isNativePlatform()) return;
 queue = queue.then(async () => {
 const db = await database();
 await db.run('INSERT INTO app_state(key,value,updated_at) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value,updated_at=excluded.updated_at',[prefix+key,value,Date.now()]);
 }).catch(e => { console.error('TREKKO SQLite write failed',e); window.dispatchEvent(new Event('trekko-storage-error')); });
}
