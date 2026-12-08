import React,{useState} from 'react';
import L from 'leaflet';

export default function TrailRecorder({rows}:any){

 const ids=Array.from(
   new Set<string>(rows.map((r:any)=>r.trekker_id))
 );

 const [selected,S]=useState('');

 const id=ids.includes(selected)
   ? selected : ids[0];

 const points=rows.filter(
   (r:any)=>r.trekker_id===id &&
   Number.isFinite(r.latitude) &&
   Number.isFinite(r.longitude) &&
   Number.isFinite(r.timestamp) &&
   Math.abs(r.latitude)<=90 &&
   Math.abs(r.longitude)<=180
 ).sort((a:any,b:any)=>a.timestamp-b.timestamp);

 let distance=0;
 const segments:any[][]=[];
 let segment:any[]=[];

 for(let i=0;i<points.length;i++){

   const b=points[i];

   if(i>0){
     const a=points[i-1];
     const dt=b.timestamp-a.timestamp;

     const d=L.latLng(
       a.latitude,a.longitude
     ).distanceTo(
       L.latLng(b.latitude,b.longitude)
     );

     if(dt<=0||dt>60||d/dt>8){
       if(segment.length>=2)segments.push(segment);
       segment=[];
     }else if(d>=5){
       distance+=d;
     }
   }

   segment.push([b.longitude,b.latitude]);
 }

 if(segment.length>=2)segments.push(segment);

 function download(){

   const data={
     type:'FeatureCollection',
     features:segments.map(coordinates=>({
       type:'Feature',
       properties:{
         device:id,
         source:'Recorded hardware GPS'
       },
       geometry:{
         type:'LineString',
         coordinates
       }
     }))
   };

   const url=URL.createObjectURL(
     new Blob([JSON.stringify(data,null,2)],{
       type:'application/geo+json'
     })
   );

   const a=document.createElement('a');
   a.href=url;
   a.download=`${id}-trail.geojson`;
   a.click();

   setTimeout(()=>URL.revokeObjectURL(url),1000);
 }

 return <section className="panel">

   <h2>Recorded GPS trail</h2>

   <select value={id||''}
     onChange={e=>S(e.target.value)}>
     {!ids.length&&<option>No GPS history</option>}
     {ids.map(x=><option key={x}>{x}</option>)}
   </select>

   <div className="stats">

     <div className="stat">
       <small>Estimated distance</small>
       <strong>{(distance/1000).toFixed(2)} km</strong>
     </div>

     <div className="stat">
       <small>Recorded positions</small>
       <strong>{points.length}</strong>
     </div>

   </div>

   <button className="primary"
     disabled={!segments.length}
     onClick={download}>
     Export recorded trail
   </button>

   <p className="muted">
     Export retained GPS observations as GeoJSON.
     Import the exported file from Explore to view it.
     GPS drift may affect distance accuracy.
   </p>

 </section>;
}
