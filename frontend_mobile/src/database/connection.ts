import { Capacitor } from '@capacitor/core';
import { CapacitorSQLite, SQLiteConnection, SQLiteDBConnection } from '@capacitor-community/sqlite';
const sqlite = new SQLiteConnection(CapacitorSQLite);
let opening: Promise<SQLiteDBConnection> | undefined;
export function database() {
 if (!Capacitor.isNativePlatform()) throw new Error('Native database only');
 return opening ??= (async () => {
 const consistent = await sqlite.checkConnectionsConsistency();
 const existing = await sqlite.isConnection('trekko', false);
 const db = consistent.result && existing.result ? await sqlite.retrieveConnection('trekko', false) : await sqlite.createConnection('trekko', false, 'no-encryption', 1, false);
 await db.open();
 await db.execute('CREATE TABLE IF NOT EXISTS app_state (key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL, updated_at INTEGER NOT NULL);');
 return db;
 })().catch(e => { opening = undefined; throw e; });
}
