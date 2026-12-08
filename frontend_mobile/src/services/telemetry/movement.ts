import {point,distance,bearing} from '@turf/turf';

export function estimateMovement(rows:any[]){

 const history=[...rows].filter(r=>
   Number.isFinite(r.latitude)&&
   Number.isFinite(r.longitude)&&
   Number.isFinite(r.timestamp)
 ).sort((a,b)=>a.timestamp-b.timestamp);

 if(history.length<2)return null;

 const latest=history.at(-1);
 const previous=history.slice(0,-1).reverse().find(r=>
   r.trekker_id===latest.trekker_id &&
   latest.timestamp-r.timestamp>=15 &&
   latest.timestamp-r.timestamp<=60
 );

 if(!previous)return null;

 const age=Date.now()/1000-latest.timestamp;

 if(age<0||age>90)return null;

 const a=point([previous.longitude,previous.latitude]);
 const b=point([latest.longitude,latest.latitude]);

 const meters=distance(a,b,{units:'kilometers'})*1000;
 const seconds=latest.timestamp-previous.timestamp;

 const speed=meters/seconds;

 if(!Number.isFinite(speed)||speed>8)return null;

 return {
   speed_mps:meters<5?0:speed,
   speed_kmph:meters<5?0:speed*3.6,
   heading_deg:meters<5?null:(bearing(a,b)+360)%360,
   movement_m:meters,
   duration_s:seconds,
   source:'Estimated from GPS positions'
 };
}
