export function deviationStatus(meters:number){

    if(!Number.isFinite(meters))
        return 'Location unavailable';

    if(meters<=30)
        return 'Near planned route';

    if(meters<=75)
        return 'Check route position';

    return 'Possible route deviation';
}
