import * as SunCalc from 'suncalc';
export function daylight(lat:number,lon:number,now=new Date()) {
 const t=SunCalc.getTimes(now,lat,lon);
 if(!Number.isFinite(+t.sunset)||!Number.isFinite(+t.sunrise)) return null;
 return {sunset:t.sunset, sunrise:t.sunrise, remaining: now>=t.sunrise&&now<t.sunset?Math.floor((+t.sunset-+now)/60000):0};
}
