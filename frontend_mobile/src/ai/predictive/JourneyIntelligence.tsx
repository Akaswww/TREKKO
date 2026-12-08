import React,{useEffect,useState} from 'react';
import {predict} from './engine';
import {routeProgress} from '../tools/routeProgress';
const finite=(v:any):v is number=>typeof v==='number'&&Number.isFinite(v);
export default function JourneyIntelligence({rows,current,route,demo}:{rows:any[];current:any;route:any;demo:boolean}){
 const [movement,setMovement]=useState('Awaiting movement history');
 const [now,setNow]=useState(Date.now());
 useEffect(()=>{const t=setInterval(()=>setNow(Date.now()),15000);return()=>clearInterval(t)},[]);
 const fresh=!!current&&finite(current.timestamp)&&now/1000-current.timestamp>=-2&&now/1000-current.timestamp<90;
 const progress=fresh&&finite(current.latitude)&&finite(current.longitude)?routeProgress(route,current):null;
 useEffect(()=>{let active=true;setMovement('Awaiting complete movement measurements');if(demo||!fresh)return;
 const history=rows.filter(r=>r.trekker_id===current.trekker_id&&finite(r.timestamp)).sort((a,b)=>a.timestamp-b.timestamp).slice(-10);
 if(history.length<10||history.some(r=>!finite(r.speed_mps)||r.speed_mps<0)||history.some((r,i)=>i>0&&(r.timestamp-history[i-1].timestamp<=0||r.timestamp-history[i-1].timestamp>90)))return;
 const a=history[9],b=history[8];if(![a.heading_deg,b.heading_deg,a.rest_duration_s,a.slope_deg,a.altitude_m].every(finite))return;
 const mean=history.reduce((s,r)=>s+r.speed_mps,0)/10;
 const variability=Math.sqrt(history.reduce((s,r)=>s+(r.speed_mps-mean)**2,0)/9);
 predict('anomaly',{speed_mps:a.speed_mps,recent_speed_mps:mean,speed_change_mps:a.speed_mps-b.speed_mps,speed_variability:variability,heading_change_deg:Math.abs(((a.heading_deg-b.heading_deg+180)%360+360)%360-180),rest_duration_s:a.rest_duration_s,slope_deg:a.slope_deg,altitude_m:a.altitude_m}).then(r=>{if(active)setMovement(r.value===-1?'Unusual movement estimate — check in':r.value===1?'No unusual pattern detected':'Unavailable')}).catch(()=>{if(active)setMovement('Native prediction unavailable')});return()=>{active=false};
 },[rows,current,demo,fresh]);
 return <section className="panel" style={{padding:16,margin:'12px 0',border:'1px solid #39433b',borderRadius:16}}><h3>Journey intelligence</h3><p className="muted">{demo?'Demo expedition — simulated observations':'Local observations · advisory only'}</p><div className="stats"><div>Remaining distance<br/><strong>{progress?`${(progress.remaining/1000).toFixed(2)} km`:'Unavailable'}</strong></div><div>Estimated journey<br/><strong>{progress?.minutes!=null?`${Math.round(progress.minutes)} min`:'Unavailable'}</strong></div></div><p className="muted">Journey time uses current pace, not the trained arrival model.</p><p>Movement: {demo?'Demo — no model assessment':fresh?movement:'Recent GPS required'}</p><p>Trail difficulty: Route and profile details required</p><p>Communication: Verified radio telemetry required</p><p>Connection risk: Radio history required</p><small>Estimates are not safety guarantees.</small></section>
}
