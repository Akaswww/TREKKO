function openDB(): Promise<IDBDatabase> {
    return new Promise((resolve,reject)=>{
        const request=indexedDB.open('trekko_maps',1);

        request.onupgradeneeded=()=>{
            const db=request.result;

            if(!db.objectStoreNames.contains('maps')){
                db.createObjectStore('maps');
            }
        };

        request.onsuccess=()=>resolve(request.result);
        request.onerror=()=>reject(request.error);
    });
}

export async function saveOfflineMap(file:File){
    const db=await openDB();

    try{
        await new Promise<void>((resolve,reject)=>{
            const tx=db.transaction('maps','readwrite');

            tx.objectStore('maps').put(file,'active');

            tx.oncomplete=()=>resolve();
            tx.onerror=()=>reject(tx.error);
            tx.onabort=()=>reject(tx.error);
        });
    }finally{
        db.close();
    }
}

export async function getOfflineMap():Promise<File|null>{
    const db=await openDB();

    try{
        return await new Promise((resolve,reject)=>{
            const request=db
                .transaction('maps','readonly')
                .objectStore('maps')
                .get('active');

            request.onsuccess=()=>resolve(
                request.result||null
            );

            request.onerror=()=>reject(request.error);
        });
    }finally{
        db.close();
    }
}

export async function removeOfflineMap(){
    const db=await openDB();

    try{
        await new Promise<void>((resolve,reject)=>{
            const tx=db.transaction('maps','readwrite');

            tx.objectStore('maps').delete('active');

            tx.oncomplete=()=>resolve();
            tx.onerror=()=>reject(tx.error);
            tx.onabort=()=>reject(tx.error);
        });
    }finally{
        db.close();
    }
}
