import React from 'react';
import {
    calculateProgress
} from '../../services/navigation/routeProgress';

import {
    deviationStatus
} from '../../services/navigation/deviationDetector';

export default function NavigationPanel(
    {route,current}:any
){

    let progress:any=null;

    try{
        progress=calculateProgress(route,current);
    }catch(e){
        console.warn('Route calculation failed',e);
    }

    return <section className="panel">

        <h2>Smart navigation</h2>

        {!route&&<p>
            Import a GPX or GeoJSON route from Explore.
        </p>}

        {route&&!progress&&<p>
            Waiting for recent GPS and valid route data.
        </p>}

        {progress&&<>

            <div className="stats">

                <div className="stat">
                    <small>Route length</small>
                    <strong>
                        {(progress.total/1000).toFixed(2)} km
                    </strong>
                </div>

                <div className="stat">
                    <small>Route remaining</small>
                    <strong>
                        {(progress.remaining/1000).toFixed(2)} km
                    </strong>
                </div>

                <div className="stat">
                    <small>Estimated route progress</small>
                    <strong>
                        {progress.percentage.toFixed(1)}%
                    </strong>
                </div>

                <div className="stat">
                    <small>Distance from route</small>
                    <strong>
                        {Math.round(progress.deviation)} m
                    </strong>
                </div>

            </div>

            <progress
                value={progress.percentage}
                max={100}
                style={{width:'100%'}}
            />

            <p style={{
                color:progress.deviation>75
                    ?'#ff7777':'#c5ef94'
            }}>
                {deviationStatus(progress.deviation)}
            </p>

            <small>
                Estimated using GPS and the imported route.
                Not a guarantee of trail safety.
            </small>

        </>}

    </section>;
}
