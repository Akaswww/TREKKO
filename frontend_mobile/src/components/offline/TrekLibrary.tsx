import React,{useState} from 'react';
import {read,save} from '../../offline';
import {parseGPX} from '../../services/navigation/gpxImport';
import L from 'leaflet';

export default function TrekLibrary({onSelect}:any){

 const [treks,S]=useState<any[]>(
   ()=>read('trek_library',[])
 );

 const [search,Q]=useState('');
 const [name,N]=useState('');
 const [error,E]=useState('');

 function persist(items:any[]){
   save('trek_library',items);
   S(items);
 }

 async function importRoute(file:File){

   try{

     const raw=await file.text();

     const route=file.name.toLowerCase().endsWith('.gpx')
       ?parseGPX(raw)
       :JSON.parse(raw);

     L.geoJSON(route);

     const item={
       id:crypto.randomUUID(),
       name:name.trim()||file.name.replace(/\.[^.]+$/,''),
       route,
       created:Date.now(),
       source:'User imported'
     };

     persist([...treks,item]);

     N('');
     E('');

   }catch(e){
     E('Unable to import route: '+String(e));
   }
 }

 return <section className="panel">

   <h2>Offline trek library</h2>

   <p className="muted">
     Save trekking routes before leaving network coverage.
   </p>

   <input
     value={search}
     onChange={e=>Q(e.target.value)}
     placeholder="Search saved treks"
   />

   {treks.filter(t=>
     t.name.toLowerCase().includes(search.toLowerCase())
   ).map(t=>
     <div className="contact" key={t.id}>
       <span>
         <strong>{t.name}</strong>
         <small>Route saved locally</small>
       </span>

       <button className="primary"
         onClick={()=>onSelect(t.route)}>
         Navigate
       </button>

       <button onClick={()=>{
         if(confirm('Remove saved route?')){
           try{
             persist(treks.filter(x=>x.id!==t.id));
           }catch(e){
             E(String(e));
           }
         }
       }}>Remove</button>

     </div>
   )}

   {!treks.length&&<p>No saved trekking routes.</p>}

   <h3>Add a trekking route</h3>

   <input
     value={name}
     onChange={e=>N(e.target.value)}
     placeholder="Trek name"
   />

   <input
     type="file"
     accept=".gpx,.geojson,.json"
     onChange={e=>{
       const f=e.target.files?.[0];
       if(f)void importRoute(f);
       e.target.value='';
     }}
   />

   {error&&<p>{error}</p>}

   <small>
     Saved routes work offline.
     Terrain maps require a separate PMTiles archive.
     Verify routes before trekking.
   </small>

 </section>;
}
