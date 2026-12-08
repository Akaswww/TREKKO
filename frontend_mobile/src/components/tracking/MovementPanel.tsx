import React from 'react';
import {estimateMovement} from '../../services/telemetry/movement';

export default function MovementPanel({rows}:any){

 const m=estimateMovement(rows);

 return <section className="panel">

   <h2>Movement intelligence</h2>

   <div className="stats">

     <div className="stat">
       <small>Estimated speed</small>
       <strong>
         {m?m.speed_kmph.toFixed(2)+' km/h':'Unavailable'}
       </strong>
     </div>

     <div className="stat">
       <small>Heading</small>
       <strong>
         {m?.heading_deg!=null
           ?Math.round(m.heading_deg)+' degrees'
           :'Unavailable'}
       </strong>
     </div>

     <div className="stat">
       <small>Movement</small>
       <strong>
         {!m?'Awaiting GPS':
           m.speed_mps===0?'Little movement detected':'Moving'}
       </strong>
     </div>

   </div>

   <p className="muted">
     Estimated from recent hardware GPS positions.
     GPS drift may affect accuracy.
     This is not a trained anomaly prediction.
   </p>

 </section>;
}
