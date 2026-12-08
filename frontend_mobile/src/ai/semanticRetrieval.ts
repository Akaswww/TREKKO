import {Capacitor,registerPlugin} from '@capacitor/core';
type Guide={id:string;title:string;text:string;review_status?:string};
type Index={dimensions:number;documents:Guide[];vectors:number[][]};
const plugin=registerPlugin<{encode(x:{text:string}):Promise<{vector:number[];tokenIds:number[]}>}>('TrekkoEmbedding');
let index:Index|undefined;
export async function retrieveKnowledge(question:string){if(!Capacitor.isNativePlatform()||!question.trim())return [];if(!index){const r=await fetch('./knowledge/semantic-index.json');if(!r.ok)throw Error('Knowledge unavailable');index=await r.json();}const k=index!;const {vector}=await plugin.encode({text:question});if(k.dimensions!==384||vector.length!==384||!vector.every(Number.isFinite)||k.documents.length!==k.vectors.length||k.vectors.some(v=>v.length!==384||!v.every(Number.isFinite)))throw Error('Invalid index');return k.documents.map((d,i)=>({...d,score:k.vectors[i].reduce((s,x,j)=>s+x*vector[j],0)})).filter(d=>d.score>=.35).sort((a,b)=>b.score-a.score).slice(0,3);}
