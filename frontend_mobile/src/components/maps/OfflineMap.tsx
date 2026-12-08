import {
      saveOfflineMap,
      getOfflineMap,
      removeOfflineMap
    } from '../../services/maps/mapStorage';
import React,{useEffect,useRef,useState} from 'react';
import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import {PMTiles,FileSource} from 'pmtiles';
export default function OfflineMap({rows,selected,route,onSelect}:any){
 const el=useRef<HTMLDivElement>(null), map=useRef<maplibregl.Map|null>(null), archive=useRef<PMTiles|null>(null), callback=useRef(onSelect);
 callback.current=onSelect;
 const [status,S]=useState('Online street map — import PMTiles for offline navigation');
 const [ready,R]=useState(false);
 useEffect(()=>{const m=new maplibregl.Map({container:el.current!,style:{version:8,sources:{
  osm:{
    type:'raster',
    tiles:['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
    tileSize:256,
    maxzoom:19,
    attribution:'© OpenStreetMap contributors'
  }
},layers:[
  {
    id:'background',
    type:'background',
    paint:{'background-color':'#202820'}
  },
  {
    id:'osm-background',
    type:'raster',
    source:'osm'
  }
]},center:[78.1,30.45],zoom:12});map.current=m;m.addControl(new maplibregl.NavigationControl());m.on('load',()=>R(true));m.on('error',e=>S('Map error: '+e.error.message));return()=>{m.remove();map.current=null}},[]);
 useEffect(()=>{const m=map.current;if(!m||!ready)return;const data:any=route||{type:'FeatureCollection',features:[]};const source=m.getSource('trail') as maplibregl.GeoJSONSource;if(source)source.setData(data);else{m.addSource('trail',{type:'geojson',data});m.addLayer({id:'trail',type:'line',source:'trail',paint:{'line-color':'#c5ef94','line-width':4}})}},[route,ready]);
 useEffect(()=>{const m=map.current;if(!m||!ready)return;const markers:maplibregl.Marker[]=[];for(const r of rows||[]){if(!Number.isFinite(r.latitude)||!Number.isFinite(r.longitude)||Math.abs(r.latitude)>90||Math.abs(r.longitude)>180)continue;const b=document.createElement('button');b.textContent=r.trekker_id||'You';b.style.cssText='background:#24362a;color:#c5ef94;border:1px solid #c5ef94;border-radius:12px;padding:4px;font-size:10px';b.onclick=()=>callback.current(r.trekker_id);markers.push(new maplibregl.Marker({element:b}).setLngLat([r.longitude,r.latitude]).addTo(m));}return()=>markers.forEach(x=>x.remove())},[rows,ready]);
 useEffect(()=>{const m=map.current;if(!m)return;const protocol='trekkolocal';maplibregl.addProtocol(protocol,async (request)=>{const match=request.url.match(/\/(\d+)\/(\d+)\/(\d+)$/);if(!match||!archive.current)throw Error('No local tile');const tile=await archive.current.getZxy(+match[1],+match[2],+match[3]);return {data:tile?.data||new ArrayBuffer(0)}});return()=>maplibregl.removeProtocol(protocol)},[]);
 async function load(f:File, persist=true){try{const a=new PMTiles(new FileSource(f));const h=await a.getHeader();if(![2,3,4,5].includes(h.tileType))throw Error('Choose a raster PNG, JPEG, WebP or AVIF PMTiles archive');const m=map.current;if(!m||!ready)throw Error('Map not ready');if(m.getLayer('terrain'))m.removeLayer('terrain');if(m.getSource('terrain'))m.removeSource('terrain');archive.current=a;
    if(m.getLayer('osm-background')){
      m.setLayoutProperty(
        'osm-background','visibility','none'
      );
    }
    m.addSource('terrain',{type:'raster',tiles:['trekkolocal://tiles/{z}/{x}/{y}'],tileSize:256,minzoom:h.minZoom,maxzoom:h.maxZoom,attribution:'Map attribution: see archive provider'});m.addLayer({id:'terrain',type:'raster',source:'terrain'},m.getLayer('trail')?'trail':undefined);m.fitBounds([[h.minLon,h.minLat],[h.maxLon,h.maxLat]],{padding:20});S('Local map loaded: '+f.name);
        if(persist){
          try{
            await saveOfflineMap(f);
            S('Offline map saved: '+f.name);
          }catch(e){
            S('Map loaded but storage failed: '+String(e));
          }
        }}catch(e){S(String(e))}}
 useEffect(()=>{
          if(!ready)return;
          getOfflineMap().then(f=>{
            if(f)void load(f,false);
          }).catch(e=>S('Saved map unavailable: '+String(e)));
        },[ready]);

        return <div>
        <button onClick={async()=>{
          try{
            await removeOfflineMap();
            window.location.reload();
          }catch(e){
            S(String(e));
          }
        }}>Remove saved terrain</button>
        <div ref={el} style={{height:380,borderRadius:12,overflow:'hidden'}}/><p>{status}</p><label>Import offline raster map<input type="file" accept=".pmtiles" onChange={e=>{const f=e.target.files?.[0];if(f)void load(f)}}/></label><button onClick={()=>{const r=rows?.find((x:any)=>x.trekker_id===selected)||rows?.[0];if(r&&Number.isFinite(r.longitude)&&Number.isFinite(r.latitude))map.current?.flyTo({center:[r.longitude,r.latitude],zoom:15})}}>Recenter GPS</button></div>
}
