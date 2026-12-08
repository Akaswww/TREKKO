export function parseGPX(text:string) {

    const doc = new DOMParser()
        .parseFromString(text,'application/xml');

    if(doc.querySelector('parsererror'))
        throw Error('Invalid GPX file');

    const groups = [
        ...Array.from(doc.getElementsByTagNameNS('*','trkseg'))
            .map(s=>Array.from(s.getElementsByTagNameNS('*','trkpt'))),
        ...Array.from(doc.getElementsByTagNameNS('*','rte'))
            .map(s=>Array.from(s.getElementsByTagNameNS('*','rtept')))
    ];

    const lines = groups.map(points=>points.map(p=>{

        if(!p.hasAttribute('lat') || !p.hasAttribute('lon'))
            throw Error('Missing coordinates');

        const lat = Number(p.getAttribute('lat'));
        const lon = Number(p.getAttribute('lon'));

        if(!Number.isFinite(lat) ||
           !Number.isFinite(lon) ||
           Math.abs(lat)>90 ||
           Math.abs(lon)>180)
            throw Error('Invalid coordinates');

        return [lon,lat];

    })).filter(line=>line.length>=2);

    if(!lines.length)
        throw Error('No valid route found');

    return {
        type:'FeatureCollection',
        features:lines.map(coordinates=>({
            type:'Feature',
            properties:{source:'GPX'},
            geometry:{
                type:'LineString',
                coordinates
            }
        }))
    };
}
