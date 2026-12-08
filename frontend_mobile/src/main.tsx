import MovementPanel from './components/tracking/MovementPanel';
import TrekLibrary from './components/offline/TrekLibrary';
import TrailRecorder from './components/tracking/TrailRecorder';
import Expedition from './components/expedition/Expedition';
import NavigationPanel from './components/navigation/NavigationPanel';
import {parseGPX} from './services/navigation/gpxImport';
import DeviceTracker from './components/tracking/DeviceTracker';
import {subscribeGPS,GPSObservation} from './services/telemetry/gps';
import {MeshPanel} from './components/mesh/MeshPanel';
import JourneyIntelligence from './ai/predictive/JourneyIntelligence';
import OfflineMap from './components/maps/OfflineMap';
import {initializeStorage} from './services/storage/storageService';
window.addEventListener('trekko-storage-error',()=>alert('Database write failed. Local copy retained.'));
import ModelDownload from './components/offline/ModelDownload';
import {GuideTopics,GuideVisual} from './components/assistant/VisualGuides';
import {askOffline} from './ai/assistant';
import {demoRows,demoRoute} from './demo';
import {Hardware} from './Hardware';
import React,{useState,useEffect,useRef} from 'react';import{createRoot}from'react-dom/client';import L from'leaflet';import'leaflet/dist/leaflet.css';import{Mountain,LayoutDashboard,Map,Navigation,Network,ShieldCheck,MessageSquare,Siren,Bot,Settings,Radio,Menu,Send,RefreshCw,Compass,Clock,Users,Activity,Sparkles,User,ChevronRight,Bluetooth,ArrowUp,MapPin}from'lucide-react';import './style.css';
import {read,save,guides,answer} from './offline';
const age=(t:number)=>Math.max(0,Date.now()/1000-t);
function MapView({rows,selected,route,onSelect}:{rows:any[],selected:string,route:any,onSelect:(s:string)=>void}){const el=useRef<HTMLDivElement>(null),map=useRef<any>(null),layer=useRef<any>(null),fitted=useRef(false);useEffect(()=>{map.current=L.map(el.current!).setView([30.45,78.1],13);layer.current=L.layerGroup().addTo(map.current);return()=>{map.current.remove();fitted.current=false}},[]);useEffect(()=>{const m=map.current;if(!m)return;layer.current.clearLayers();const points:any[]=[];if(route){try{const r=L.geoJSON(route,{style:{color:'#65f58a',weight:3,dashArray:'7 5'}}).addTo(layer.current);if(r.getBounds().isValid())points.push(r.getBounds().getSouthWest(),r.getBounds().getNorthEast())}catch{}}rows.forEach(r=>{if(!Number.isFinite(r.latitude)||!Number.isFinite(r.longitude))return;const p=L.latLng(r.latitude,r.longitude);points.push(p);const c=L.circleMarker(p,{radius:r.trekker_id===selected?9:5,color:'#d5f7e1',weight:1,fillColor:age(r.timestamp)>=90?'#e8b54d':'#70d99a',fillOpacity:1}).addTo(layer.current);const label=document.createElement('span');label.textContent=r.trekker_id;c.bindTooltip(label);c.on('click',()=>onSelect(r.trekker_id))});if(points.length&&!fitted.current){m.fitBounds(L.latLngBounds(points).pad(.2),{maxZoom:15});fitted.current=true}},[rows,selected,route]);return <div className="mapwrap"><div ref={el} className="map"/><div className="mapnote">ROUTE OVERLAY · NO TERRAIN TILES</div></div>}
function Terrain(){return <div className="terrain"><svg viewBox="0 0 720 330" role="img" aria-label="Illustrative mountain contours, not real terrain"><ellipse cx="360" cy="235" rx="300" ry="85" fill="none" stroke="#8fb6bd" strokeWidth="2"/>{Array.from({length:24},(_,i)=>{const r=280-i*10.5;const cy=235-i*7.5;const pts=Array.from({length:121},(_,j)=>{const a=j/120*Math.PI*2;const k=1+.07*Math.sin(a*5+i*.3)+.04*Math.cos(a*9);return `${360+Math.cos(a)*r*k},${cy+Math.sin(a)*r*.29*k}`}).join(' ');return <polygon key={i} points={pts} fill="none" stroke="#64696a" strokeWidth="1.3"/>})}<path d="M100 245 Q180 210 220 218 T310 150 T360 60" stroke="#d9efa0" strokeWidth="3" strokeDasharray="6 5" fill="none"/>{[[100,245],[220,218],[310,150],[360,60]].map(([x,y],i)=><g key={i}><path d={`M${x} ${y}v-34`} stroke="#a8cbd1"/><circle cx={x} cy={y-34} r="12" fill={i===3?'#d9efa0':'#a8cbd1'}/><text x={x} y={y-30} textAnchor="middle" fill="#151515" fontSize="10">{i+1}</text></g>)}</svg><small>Illustrative terrain only · not a navigational elevation model</small></div>}
function App(){
const [page,P]=useState('Dashboard'),[more,M]=useState(false),[name,N]=useState(()=>read('name','')), [rows,R]=useState<any[]>(()=>read('gps',[])),[route,U]=useState<any>(()=>read('route',null)),[messages,S]=useState<any[]>(()=>read('messages',[])),[chat,C]=useState<any[]>(()=>read('chat',[])),[text,T]=useState(''),[q,Q]=useState(''),[notice,E]=useState(''),[peer,B]=useState(''),[sos,O]=useState<any[]>(()=>read('sos',[]));
const [search,Search]=useState(''); const [demo,D]=useState(()=>read('demo',false)),[tick,K]=useState(0),[demoMessages,DM]=useState<any[]>(()=>read('demo_messages',[])),[demoSOS,DS]=useState(0),[demoChat,DC]=useState<any[]>([]); useEffect(()=>{if(!demo)return;const timer=setInterval(()=>K(t=>t+30),30000);return()=>clearInterval(timer)},[demo]); 

    const [hardwareHistory, setHardwareHistory] =
      useState<GPSObservation[]>(() =>
        read('hardware_history', [])
      );

    const [clock, setClock] = useState(0);

    useEffect(() => {
      const timer = setInterval(
        () => setClock(x => x + 1), 5000
      );
      return () => clearInterval(timer);
    }, []);

    useEffect(() => {
      return subscribeGPS(row => {
        setHardwareHistory(old =>
          [...old, row].slice(-1000)
        );
      });
    }, []);

    useEffect(() => {
      try {
        save('hardware_history', hardwareHistory);
      } catch(e) {
        console.warn('GPS history save failed', e);
      }
    }, [hardwareHistory]);

    const hardwareGPS = Array.from(
      new globalThis.Map(
        hardwareHistory.map(r => [r.trekker_id, r])
      ).values()
    );

    const latestHardware = hardwareHistory.at(-1);

    const visibleRows = demo
      ? demoRows(tick)
      : hardwareGPS.length ? hardwareGPS : rows;

    const current = demo
      ? visibleRows[0]
      : latestHardware || rows.at(-1);

    const fresh = current && age(current.timestamp) < 90;

function persist(key:string,value:any,set:(v:any)=>void){try{save(key,value);set(value);E('')}catch{E('Unable to save on this device. Free storage and retry.')}}
function locate(){if(demo){K(t=>t+30);return;}if(!navigator.geolocation){E('Location unavailable on this device');return}navigator.geolocation.getCurrentPosition(p=>{persist('gps',[...rows,{trekker_id:'You',latitude:p.coords.latitude,longitude:p.coords.longitude,altitude_m:p.coords.altitude,speed_mps:p.coords.speed,timestamp:p.timestamp/1000}].slice(-500),R)},()=>E('Location unavailable. Check location permission and try outdoors.'),{enableHighAccuracy:true,timeout:20000,maximumAge:0})}
const [thinking,Thinking]=useState(false); const aiBusy=useRef(false);
async function ask(v:string){if(!v.trim()||aiBusy.current)return;aiBusy.current=true;Thinking(true);Q('');const isDemo=demo;const old=isDemo?demoChat:chat;const next=[...old,{role:'You',text:v}];if(isDemo)DC(next);else persist('chat',next,C);try{const response = await askOffline(v, {
  demo: isDemo,
  location: current && age(current.timestamp)<90 ? current : undefined,
  members: isDemo ? visibleRows : [],
  route: isDemo ? demoRoute : route,
  history: old.slice(-6)
});const result=[...next,{role:'TREKKO',text:(isDemo?'Demo expedition: ':'')+response}].slice(-100);if(isDemo)DC(result);else persist('chat',result,C);}finally{aiBusy.current=false;Thinking(false)}}
const nav=[['Dashboard',LayoutDashboard],['Live Map',Map],['AI Guide',Sparkles],['Mesh Network',Network],['Profile',User],['Messages',MessageSquare],['Emergency',Siren],['Offline Library',Compass],['Hardware',Bluetooth],['Explore',Mountain],['Expedition',Users]] as const;
const panel=(title:string,body:any)=><section className="panel"><h2>{title}</h2>{body}</section>;
const stat=(label:string,value:any,I:any)=><div className="stat"><I size={20}/><small>{label}</small><strong>{value??'—'}</strong></div>;
const go=(p:string)=>{P(p);M(false)};
return <div className="shell"><aside className={'sidebar '+(more?'show':'')}><div className="brand"><Mountain/>TREKKO</div>{nav.map(([n,I])=><button key={n} className={'nav '+(page===n?'active':'')} onClick={()=>go(n)}><I size={19}/>{n}</button>)}</aside><main><header><div><small>TREKKO / FIELD COMPANION</small><h1>{page}</h1></div><span className="pill good">{demo?"DEMO · Simulated":"Local mode"}</span><button onClick={()=>{B('');T('');D(!demo);save("demo",!demo);K(0);E("")}}>{demo?"Exit demo":"Try demo expedition"}</button></header>{demo&&<p className="notice">Demo expedition · all positions, links and deliveries are simulated. <button onClick={()=>go('Emergency')}>Test safety</button></p>}{notice&&<p className="notice">{notice}<button onClick={()=>E('')}>Dismiss</button></p>}
{page==='Dashboard'&&<><section className="hero"><div className="hero-copy"><small>YOUR EXPEDITION</small><h2>Beyond the trail.</h2><p>{name?'Welcome, '+name:'Every step, connected.'}</p><button className="primary" onClick={()=>go('Live Map')}>Open live map <ChevronRight/></button></div><Terrain/></section><div className="stats">{stat('Altitude',current?.altitude_m==null?'—':Math.round(current.altitude_m)+' m',Mountain)}{stat('Location',fresh?'Recent':current?'Outdated':'Not recorded',MapPin)}{stat('Saved messages',(demo?demoMessages:messages).length,MessageSquare)}{stat('Radio status','Not verified',Radio)}</div>{panel('Your journey',<><p>{visibleRows.length} {demo?'simulated members':'local GPS observations'}</p><History rows={demo?Array.from({length:20},(_,i)=>({altitude_m:2200+i*12+Math.sin(i)*8})):rows}/><button onClick={locate}>Update location</button></>)}<JourneyIntelligence rows={demo?rows:hardwareHistory.filter(r=>r.trekker_id===current?.trekker_id)} current={current} route={demo?demoRoute:route} demo={demo}/><div className="quickgrid">{nav.slice(2).map(([n,I])=><button key={n} onClick={()=>go(n)}><I/>{n}<ChevronRight size={16}/></button>)}</div></>}
{page==='Live Map'&&panel('Your position',<><OfflineMap rows={demo?visibleRows:hardwareGPS.length?hardwareGPS:current?[current]:[]} selected={demo?"TRK-001":hardwareGPS.at(-1)?.trekker_id||"You"} route={demo?demoRoute:route} onSelect={id=>{if(demo&&id!=="TRK-001"){B(id);go("Messages")}}}/><button className="primary" onClick={locate}>Find my location</button><p>Online basemap or imported offline terrain. {current?'Last observation: '+new Date(current.timestamp*1000).toLocaleString():'No location recorded.'}</p></>)}
{page==='Live Map'&&!demo&&<DeviceTracker rows={hardwareGPS}/>}
{page==='Live Map'&&!demo&&
        <NavigationPanel route={route} current={current}/>}
        {page==='Dashboard'&&!demo&&
        <NavigationPanel route={route} current={current}/>}
        {page==='Live Map'&&!demo&&
        <TrailRecorder rows={hardwareHistory}/>}
        {page==='Dashboard'&&!demo&&
        <MovementPanel rows={hardwareHistory.filter(
          r=>r.trekker_id===current?.trekker_id
        )}/>}
        {page==='Mesh Network'&&panel('Connectivity',<><MeshPanel demo={demo} rows={visibleRows} onSelect={id=>{B(id);go('Messages')}}/><button onClick={()=>go('Hardware')}>My device</button></>)}
{page==='AI Guide'&&<section className="assistant"><div className="aihead"><div className="aiorb"><Sparkles/></div><div><h2>TREKKO AI</h2><small>{thinking?'Preparing response…':'Offline mountain guide'}</small></div><button onClick={()=>{if(confirm('Clear conversation?'))demo?DC([]):persist('chat',[],C)}}>Clear</button></div>{!(demo?demoChat:chat).length&&<div className="aiwelcome"><div className="aiorb large"><Mountain size={44}/></div><h2>Beyond the trail.</h2><p>Practical guidance, even without internet.</p></div>}<GuideTopics ask={ask} busy={thinking}/><div className="chatlog" aria-live="polite">{(demo?demoChat:chat).map((c,i)=><div key={i} className={'bubble '+(c.role==='You'?'mine':'')}><small>{c.role}</small><p style={{whiteSpace:'pre-wrap'}}>{c.text}</p>{c.role==='TREKKO'&&<GuideVisual question={(demo?demoChat:chat)[i-1]?.text||''}/>} </div>)}</div><form onSubmit={e=>{e.preventDefault();ask(q)}}><input value={q} onChange={e=>Q(e.target.value)} placeholder="Ask your mountain companion"/><button className="primary" aria-label="Send"><ArrowUp/></button></form><small>Browser preview uses reference guides. Native AI requires an installed model. Guidance is preliminary and not field validated.</small></section>}
{page==='Messages'&&panel(peer?peer==='GROUP'?'Expedition group':peer:'Messages',<>{!peer?<><p className="muted">{demo?'Demo expedition · select a member':'Pair compatible hardware to discover real members. No contacts verified yet.'}</p>{demo&&<><input value={search} onChange={e=>Search(e.target.value)} placeholder="Search ID, serial or name"/><button className="contact" onClick={()=>B('GROUP')}><Users/><span><strong>Expedition group</strong><small>49 other members</small></span><ChevronRight/></button><div className="contactlist">{visibleRows.slice(1).filter(r=>[r.trekker_id,r.serial,r.name].join(' ').toLowerCase().includes(search.toLowerCase())).map(r=><button className="contact" key={r.trekker_id} onClick={()=>B(r.trekker_id)}><User/><span><strong>{r.trekker_id} · {r.name}</strong><small>{r.serial} · {Math.round(L.latLng(current.latitude,current.longitude).distanceTo(L.latLng(r.latitude,r.longitude)))} m away</small><small>Simulated location · {Math.round(age(r.timestamp))}s ago</small></span><ChevronRight/></button>)}</div></>}{!demo&&<>
      <p>Local drafts only. Radio delivery unavailable.</p>
      {hardwareGPS.map(r=>
        <button className="contact"
          key={r.trekker_id}
          onClick={()=>B(r.trekker_id)}>
          <User/>
          <span>
            <strong>{r.trekker_id}</strong>
            <small>Previously observed hardware</small>
          </span>
        </button>
      )}
      <button onClick={()=>B('GROUP')}>Group draft</button>
      <button onClick={()=>go('Hardware')}>Pair device</button>
    </>}</>:<><button onClick={()=>{B('');T('')}}>← All conversations</button><p className="muted">{demo?'Demo only · no radio transmission':'Saved locally · radio delivery unavailable'}</p><div className="chatlog">{(demo?demoMessages:messages).filter(m=>m.peer===peer).map(m=><div className="bubble mine" key={m.id}><p>{m.text}</p><small>{m.created?new Date(m.created).toLocaleTimeString():''} · {demo?'✓✓ Simulated delivery':'Local draft · not transmitted'}</small></div>)}</div><form onSubmit={e=>{e.preventDefault();if(!text.trim()||new TextEncoder().encode(text).length>160)return;if(demo){
      persist('demo_messages',[...demoMessages,{
        id:crypto.randomUUID(),peer,
        text:text.trim(),created:Date.now()
      }],DM);
    }else{
      persist('messages',[...messages,{
        id:crypto.randomUUID(),peer,
        text:text.trim(),created:Date.now(),
        status:'draft'
      }],S);
    }T('')}}><input value={text} onChange={e=>T(e.target.value)} placeholder="Write a message"/><button disabled={!text.trim()||new TextEncoder().encode(text).length>160} aria-label="Send demo message"><Send/></button></form><small>{new TextEncoder().encode(text).length}/160 bytes</small></>}</>)}
{page==='Emergency'&&panel('Emergency assistance',<><p>Prototype only. This control records a local test; it does not send an SOS or contact rescue.</p><div className="soszone"><button className="sosbutton danger" onClick={()=>{if(demo){DS(n=>n+1);return;}if(confirm('Record a local SOS test? No emergency transmission.'))persist('sos',[...sos,{id:Date.now(),location:current}],O)}}>SOS<small>LOCAL TEST</small></button></div><p>{demo?demoSOS:sos.length} {demo?"simulated SOS events":"local test records"}</p><p>Last location: {current?current.latitude.toFixed(5)+', '+current.longitude.toFixed(5):'Unavailable'}</p></>)}
{page==='Offline Library'&&panel('Available on this phone',<><ModelDownload/>{guides.map(g=><details key={g.title}><summary>{g.title}</summary><ol>{g.steps.map(s=><li key={s}>{s}</li>)}</ol></details>)}<p>Local AI model installation is required for generated answers. Terrain map downloads are not yet supported.</p></>)}
{page==='Explore'&&!demo&&
        <TrekLibrary onSelect={r=>{
          try{
            save('route',r);
            U(r);
            go('Live Map');
          }catch{
            E('Unable to save selected route');
          }
        }}/>}
        {page==='Explore'&&panel('Import your route',<><input type="file" accept=".geojson,.json,.gpx" onChange={async e=>{try{const f=e.target.files?.[0];if(f){const raw=await f.text();const r=f.name.toLowerCase().endsWith(".gpx")?parseGPX(raw):JSON.parse(raw);L.geoJSON(r);persist('route',r,U)}}catch{E('Could not import this route. Choose valid GPX or GeoJSON.')}}}/><p>{route?'Route saved locally':'No route imported'}</p><button onClick={()=>go('Live Map')}>View route</button></>)}
<div hidden={page!=='Hardware'}><Hardware/></div>
{page==='Expedition'&&<Expedition devices={hardwareGPS}/>}
{page==='Profile'&&panel('My profile',<><label>Display name<input value={name} onChange={e=>persist('name',e.target.value,N)}/></label><button onClick={()=>go('Hardware')}>My device</button><button onClick={()=>go('Offline Library')}>Offline library</button><p>Profile is stored on this phone. No account or server required.</p></>)}
<nav className="bottomnav">{nav.slice(0,5).map(([n,I])=><button key={n} className={page===n?'chosen':''} onClick={()=>go(n)}><I size={20}/><span>{n==='Dashboard'?'Home':n==='Live Map'?'Map':n==='Mesh Network'?'Mesh':n}</span></button>)}<button onClick={()=>M(!more)}><Menu/><span>More</span></button></nav></main></div>}
function History({rows}:any){const v=rows.map((r:any)=>r.altitude_m).filter((x:any)=>typeof x==='number');if(v.length<2)return <p>No elevation history yet.</p>;const lo=Math.min(...v),hi=Math.max(...v);return <svg className="chart" viewBox="0 0 300 100"><polyline fill="none" stroke="#a8cbd1" strokeWidth="2" points={v.map((x:number,i:number)=>`${i*300/(v.length-1)},${90-(x-lo)/Math.max(1,hi-lo)*80}`).join(' ')}/></svg>}
initializeStorage().catch(e=>{console.error('TREKKO storage initialization failed',e);alert('Local database unavailable. Using existing local storage.');}).then(()=>{ createRoot(document.getElementById('root')!).render(<App/>); });;
