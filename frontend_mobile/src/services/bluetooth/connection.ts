import {receiveGPSChunk,resetGPSBuffer} from '../telemetry/gps';
import {PacketAssembler} from '../mesh/transport/framing';
import {fragmentPacket} from '../mesh/transport/framing';
import {Capacitor} from '@capacitor/core';
import {BleClient} from '@capacitor-community/bluetooth-le';
const SERVICE='6e400001-b5a3-f393-e0a9-e50e24dcca9e', TX='6e400003-b5a3-f393-e0a9-e50e24dcca9e';
type State={id:string;status:string;busy:boolean;logs:string[]};
let state:State={id:'',status:'Not connected',busy:false,logs:[]};
let active='',last='',generation=0;
const listeners=new Set<()=>void>();
function update(p:Partial<State>){state={...state,...p};listeners.forEach(f=>f());}
export const snapshot=()=>state;
export function subscribe(f:()=>void){listeners.add(f);return ()=>{listeners.delete(f)};}
export async function connect(retry=false){if(state.busy||active)return;update({busy:true,status:'Connecting'});const g=++generation;resetGPSBuffer();try{if(!Capacitor.isNativePlatform() && !('bluetooth' in navigator))throw Error('Use Google Chrome with Bluetooth enabled');await BleClient.initialize();const id=retry&&last&&Capacitor.isNativePlatform()?last:(await BleClient.requestDevice({services:[SERVICE]})).deviceId;await BleClient.connect(id,()=>{if(g!==generation)return;generation++;active='';update({id:'',status:'Disconnected',busy:false});});if(g!==generation)throw Error('Connection lost');active=id;last=id;await BleClient.startNotifications(id,SERVICE,TX,v=>{if(g!==generation)return;const bytes=new Uint8Array(v.buffer,v.byteOffset,v.byteLength);
        receiveGPSChunk(
            new TextDecoder().decode(bytes),
            bytes.length < 20
        );
        update({logs:[new Date().toLocaleTimeString()+' '+new TextDecoder().decode(bytes),...state.logs].slice(0,50)});});if(g===generation)update({id,status:'Connected to BLE UART'});}catch(e){if(g===generation){const id=active;active='';generation++;if(id)await BleClient.disconnect(id).catch(()=>{});update({id:'',status:String(e)});}}finally{update({busy:false});}}
export async function disconnect(){if(state.busy||!active)return;const id=active;generation++;active='';update({busy:true,id:'',status:'Disconnecting'});try{await BleClient.disconnect(id);update({status:'Disconnected'});}catch(e){update({status:'Disconnect not confirmed: '+String(e)});}finally{update({busy:false});}}


const RX = '6e400002-b5a3-f393-e0a9-e50e24dcca9e';

let sending = false;

export async function sendPacket(packet: Uint8Array) {
    if (!active || !state.id || state.busy)
        throw Error('Hardware not connected');

    if (sending)
        throw Error('Transmission busy');

    const device = active;
    const session = generation;
    sending = true;

    try {
        const frames = fragmentPacket(packet, 23);

        for (const frame of frames) {
            if (active !== device || generation !== session)
                throw Error('Connection interrupted');

            await BleClient.write(
                device,
                SERVICE,
                RX,
                new DataView(
                    frame.buffer,
                    frame.byteOffset,
                    frame.byteLength
                )
            );
        }

        if (active !== device || generation !== session)
            throw Error('Connection interrupted');

        return {
            transferred: true,
            acknowledged: false,
            fragments: frames.length
        };

    } finally {
        sending = false;
    }
}


const assembler = new PacketAssembler();
const packetListeners = new Set<(p: Uint8Array) => void>();
let receiveGeneration = -1;

export function subscribePackets(
    listener: (p: Uint8Array) => void
) {
    packetListeners.add(listener);
    return () => { packetListeners.delete(listener); };
}

function receiveFragment(bytes: Uint8Array, session: number) {
    if (receiveGeneration !== session) {
        assembler.clear();
        receiveGeneration = session;
    }

    try {
        const packet = assembler.push(bytes);

        if (packet) {
            for (const listener of packetListeners) {
                try {
                    listener(packet.slice());
                } catch (error) {
                    console.warn('Packet listener failed', error);
                }
            }
        }
    } catch (error) {
        console.warn('Invalid incoming fragment', error);
    }
}

export async function sendDiagnosticMessage(text: string) {
    if (!active || !state.id || state.busy)
        throw Error('Hardware not connected');

    if (sending)
        throw Error('Transmission busy');

    const message = text.trim();

    if (!/^[\x20-\x7E]+$/.test(message))
        throw Error('Use printable ASCII text only');

    const bytes = new TextEncoder().encode(message);

    if (bytes.length > 20)
        throw Error('Maximum 20 bytes for diagnostic messages');

    const device = active;
    const session = generation;

    sending = true;

    try {
        await BleClient.write(
            device,
            SERVICE,
            RX,
            new DataView(
                bytes.buffer,
                bytes.byteOffset,
                bytes.byteLength
            )
        );

        if (active !== device || generation !== session)
            throw Error('Connection interrupted');

        update({
            logs: [
                new Date().toLocaleTimeString() +
                ' BLE WRITE: ' + message,
                ...state.logs
            ].slice(0, 50)
        });

    } finally {
        sending = false;
    }
}
