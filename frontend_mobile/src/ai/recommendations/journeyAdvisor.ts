import {buildContext,ExpeditionContext} from '../context/expedition';
import {daylight} from '../tools/daylight';
import {routeProgress} from '../tools/routeProgress';
export function journeyAdvisor(ctx:ExpeditionContext){
 const d=buildContext(ctx);if(!d.locationFresh||d.latitude===null||d.longitude===null)return 'A recent GPS observation is required for journey estimates.';
 const sun=daylight(d.latitude,d.longitude),route=routeProgress(ctx.route,ctx.location);
 const lines=[ctx.demo?'Simulated expedition estimates:':'Journey estimates:'];
 if(sun)lines.push('Estimated sunset: '+sun.sunset.toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',timeZoneName:'short'}),'Daylight remaining: '+sun.remaining+' min. Mountain ridges and weather may reduce usable daylight.');
 else lines.push('Daylight estimate unavailable.');
 if(route){lines.push('Remaining route distance: '+(route.remaining/1000).toFixed(2)+' km.');if(route.minutes!==null){lines.push('Constant-current-pace ETA: '+Math.ceil(route.minutes)+' min (excludes rests and terrain changes).');if(sun&&route.minutes>=sun.remaining)lines.push('Estimated journey reaches or exceeds available daylight. Coordinate with your leader and assess safe alternatives.');}else lines.push('ETA unavailable: no suitable current walking speed.');}else lines.push('Route progress unavailable: import a single continuous route and verify your position.');
 lines.push('Do not use these estimates alone to decide whether to continue.');return lines.join('\n\n');
}
