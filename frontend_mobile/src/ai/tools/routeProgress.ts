type Point=number[];
export function routeProgress(route:any,loc:any){
 const g=route?.type==='FeatureCollection'&&route.features?.length===1?route.features[0].geometry:route?.type==='Feature'?route.geometry:route;
 if(g?.type!=='LineString'||!Array.isArray(g.coordinates)||g.coordinates.length<2)return null;
 const p:Point[]=g.coordinates;
 if(!p.every(x=>Array.isArray(x)&&Number.isFinite(x[0])&&Number.isFinite(x[1])&&Math.abs(x[0])<=180&&Math.abs(x[1])<=90))return null;
 const rad=Math.PI/180, scale=6371000*rad;
 const xy=(a:Point)=>[(a[0]-loc.longitude)*scale*Math.cos(loc.latitude*rad),(a[1]-loc.latitude)*scale];
 let total=0,best=Infinity,progress=0,second=Infinity;
 for(let i=1;i<p.length;i++){
 const a=xy(p[i-1]),b=xy(p[i]),dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy);if(!len)continue;
 const t=Math.max(0,Math.min(1,-(a[0]*dx+a[1]*dy)/(len*len)));
 const d=Math.hypot(a[0]+t*dx,a[1]+t*dy);
 if(d<best){best=d;progress=total+t*len;} total+=len;
 }
 if(!total||best>100)return null;
 // Reject ambiguous projections onto distant portions of looping routes.
 let offset=0;for(let i=1;i<p.length;i++){const a=xy(p[i-1]),b=xy(p[i]),dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy);if(!len)continue;const t=Math.max(0,Math.min(1,-(a[0]*dx+a[1]*dy)/(len*len)));if(Math.abs(offset+t*len-progress)>150)second=Math.min(second,Math.hypot(a[0]+t*dx,a[1]+t*dy));offset+=len;}
 if(second<best+20)return null;
 const remaining=Math.max(0,total-progress),speed=loc.speed_mps;
 return {remaining, deviation:best, minutes:Number.isFinite(speed)&&speed>=0.3&&speed<=3?remaining/speed/60:null};
}
