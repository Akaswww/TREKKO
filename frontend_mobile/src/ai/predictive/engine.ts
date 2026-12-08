import {Capacitor,registerPlugin} from '@capacitor/core';
export type Model='link'|'failure'|'eta'|'difficulty'|'anomaly';
const native=registerPlugin<{predict(x:{model:Model;features:Record<string,number|string>}):Promise<{value:number;score?:number;advisoryOnly:boolean}>}>('TrekkoPrediction');
export async function predict(model:Model,features:Record<string,number|string>){if(Capacitor.getPlatform()!=='android')throw Error('Native Android inference required');return native.predict({model,features});}
