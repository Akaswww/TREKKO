import React from 'react';
import L from 'leaflet';

export default function DeviceTracker({rows}:any) {

    return (
        <section className="panel">
            <h2>Hardware locations</h2>

            {!rows.length && (
                <p>No hardware GPS observations yet.</p>
            )}

            {rows.map((r:any) => {

                const seconds = Math.max(
                    0,
                    Math.round(Date.now()/1000-r.timestamp)
                );

                const fresh = seconds < 90;

                return (
                    <div className="contact" key={r.trekker_id}>
                        <span>
                            <strong>{r.trekker_id}</strong>

                            <small>
                                {fresh ? 'Recent observation' : 'Last known location'}
                                {' · '}{seconds}s ago
                            </small>

                            <small>
                                LAT: {r.latitude.toFixed(6)}
                            </small>

                            <small>
                                LON: {r.longitude.toFixed(6)}
                            </small>
                        </span>
                    </div>
                );
            })}

            {rows.length >= 2 && (
                <p>
                    Recorded position separation:
                    {' '}
                    {Math.round(
                        L.latLng(
                            rows[0].latitude,
                            rows[0].longitude
                        ).distanceTo(
                            L.latLng(
                                rows[1].latitude,
                                rows[1].longitude
                            )
                        )
                    )} metres.
                    Observations may be from different times.
                </p>
            )}

        </section>
    );
}
