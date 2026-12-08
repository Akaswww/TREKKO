import React,{useState} from 'react';
import {read,save} from '../../offline';

export default function Expedition({devices}:any){

 const [exp,S]=useState<any>(()=>read('expedition',null));
 const [name,N]=useState('');
 const [leader,L]=useState('');
 const [member,M]=useState('');
 const [error,E]=useState('');

 function update(value:any){
   try{
     save('expedition',value);
     S(value);
     E('');
   }catch{
     E('Unable to save expedition');
   }
 }

 function add(id:string){
   id=id.trim().toUpperCase();

   if(!/^TRK-\d{3,5}$/.test(id)){
     E('Invalid trekker ID');
     return;
   }

   if(exp.members.includes(id))return;

   update({
     ...exp,
     members:[...exp.members,id]
   });

   M('');
 }

 return <section className="panel">

   <h2>Expedition management</h2>

   {!exp?<>

     <label>Expedition name
       <input value={name}
         onChange={e=>N(e.target.value)}
         placeholder="Kedarkantha Expedition"/>
     </label>

     <label>Leader name
       <input value={leader}
         onChange={e=>L(e.target.value)}
         placeholder="Expedition leader"/>
     </label>

     <button className="primary"
       disabled={!name.trim()||!leader.trim()}
       onClick={()=>update({
         id:crypto.randomUUID(),
         name:name.trim(),
         leader:leader.trim(),
         created:Date.now(),
         members:[]
       })}>
       Create expedition
     </button>

   </>:<>

     <h3>{exp.name}</h3>
     <p>Leader: {exp.leader}</p>
     <p>Registered members: {exp.members.length}</p>

     {exp.members.map((id:string)=>
       <div className="contact" key={id}>
         <span>
           <strong>{id}</strong>
           <small>Registered locally</small>
         </span>

         <button onClick={()=>update({
           ...exp,
           members:exp.members.filter(
             (x:string)=>x!==id
           )
         })}>Remove</button>
       </div>
     )}

     <h3>Previously observed devices</h3>

     {devices.map((d:any)=>
       <button key={d.trekker_id}
         disabled={exp.members.includes(d.trekker_id)}
         onClick={()=>add(d.trekker_id)}>
         Add {d.trekker_id}
       </button>
     )}

     <input value={member}
       onChange={e=>M(e.target.value)}
       placeholder="TRK-001"/>

     <button onClick={()=>add(member)}>
       Register device
     </button>

     <button onClick={()=>{
       if(confirm('End local expedition?'))
         update(null);
     }}>End expedition</button>

   </>}

   {error&&<p>{error}</p>}

   <small>
     Local expedition roster.
     Registration does not establish radio connectivity.
   </small>

 </section>;
}
