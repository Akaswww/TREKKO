import {
    point,
    lineString,
    nearestPointOnLine,
    length
} from '@turf/turf';

export function calculateProgress(route:any, gps:any){

    if(!route || !gps) return null;

    if(!Number.isFinite(gps.latitude) ||
       !Number.isFinite(gps.longitude)) return null;

    const age = Date.now()/1000-gps.timestamp;

    if(!Number.isFinite(age) || age<0 || age>90)
        return null;

    const features = route.type==='FeatureCollection'
        ? route.features
        : [route];

    const lines:any[] = [];

    for(const f of features){

        const g=f.geometry || f;

        if(g.type==='LineString')
            lines.push(g.coordinates);

        if(g.type==='MultiLineString')
            lines.push(...g.coordinates);
    }

    if(!lines.length)return null;

    const position=point([
        gps.longitude,
        gps.latitude
    ]);

    let total=0;
    let best:any=null;

    for(const coordinates of lines){

        if(coordinates.length<2)continue;

        const line=lineString(coordinates);
        const km=length(line,{units:'kilometers'});

        const snapped=nearestPointOnLine(
            line,
            position,
            {units:'kilometers'}
        );

        const deviation=snapped.properties.dist*1000;

        if(!best || deviation<best.deviation){

            best={
                deviation,
                travelled:total+
                    snapped.properties.location*1000
            };
        }

        total+=km*1000;
    }

    if(!best || total<=0)return null;

    const travelled=Math.max(
        0,Math.min(total,best.travelled)
    );

    return {
        total,
        travelled,
        remaining:total-travelled,
        deviation:best.deviation,
        percentage:travelled/total*100
    };
}
