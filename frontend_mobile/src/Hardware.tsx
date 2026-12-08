import React, {
    useState,
    useSyncExternalStore
} from 'react';

import {
    subscribe,
    snapshot,
    connect,
    disconnect,
    sendDiagnosticMessage
} from './services/bluetooth/connection';

export function Hardware() {

    const s = useSyncExternalStore(
        subscribe,
        snapshot
    );

    const [message, M] = useState('HELLO TREKKO');
    const [sending, S] = useState(false);
    const [result, R] = useState('');

    async function send() {
        S(true);
        R('');

        try {
            await sendDiagnosticMessage(message);
            R('BLE write completed. Check device response.');
        } catch (e) {
            R(String(e));
        } finally {
            S(false);
        }
    }

    return (
        <section className="panel">

            <h2>Hardware pairing</h2>

            <p>{s.status}</p>

            <p className="muted">
                Connection stays active while switching pages.
                Diagnostic mode.
            </p>

            <button
                disabled={s.busy || !!s.id}
                onClick={() => void connect()}
            >
                Scan and pair
            </button>

            <button
                disabled={s.busy || !!s.id}
                onClick={() => void connect(true)}
            >
                Reconnect
            </button>

            <button
                disabled={s.busy || !s.id}
                onClick={() => void disconnect()}
            >
                Disconnect
            </button>

            <h3>Bluetooth message test</h3>

            <input
                value={message}
                maxLength={20}
                onChange={e => M(e.target.value)}
                placeholder="Enter test message"
            />

            <button
                disabled={
                    !s.id ||
                    s.busy ||
                    sending ||
                    !message.trim()
                }
                onClick={() => void send()}
            >
                {sending ? 'Sending...' : 'Send to ESP32'}
            </button>

            <p>{message.length}/20 characters</p>

            <p>{result}</p>

            <h3>Received notifications</h3>

            <pre>
                {s.logs.join('\n') || 'No data received'}
            </pre>

        </section>
    );
}
