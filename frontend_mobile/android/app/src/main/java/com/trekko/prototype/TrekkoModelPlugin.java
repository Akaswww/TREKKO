
package com.trekko.prototype;

import android.app.ActivityManager;
import android.content.Context;
import android.os.Build;
import android.os.StatFs;

import com.getcapacitor.*;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.File;
import java.util.Arrays;

@CapacitorPlugin(name = "TrekkoModel")
public class TrekkoModelPlugin extends Plugin {

    @PluginMethod
    public void deviceInfo(PluginCall call) {

        ActivityManager manager =
            (ActivityManager) getContext()
                .getSystemService(Context.ACTIVITY_SERVICE);

        ActivityManager.MemoryInfo memory =
            new ActivityManager.MemoryInfo();

        manager.getMemoryInfo(memory);

        StatFs storage = new StatFs(
            getContext().getFilesDir().getAbsolutePath()
        );

        boolean arm64 = Arrays.asList(
            Build.SUPPORTED_ABIS
        ).contains("arm64-v8a");

        double ramGB = memory.totalMem / 1e9;
        double availableGB = memory.availMem / 1e9;
        double storageGB = storage.getAvailableBytes() / 1e9;

        boolean supported =
            arm64 && Build.VERSION.SDK_INT >= 30;

        boolean recommended =
            supported && ramGB >= 7.0;

        File model = new File(
            getContext().getFilesDir(),
            "qwen.gguf"
        );

        JSObject result = new JSObject();

        result.put("supported", supported);
        result.put("recommended", recommended);
        result.put("ramGB", ramGB);
        result.put("availableMemoryGB", availableGB);
        result.put("availableStorageGB", storageGB);
        result.put("lowMemory", memory.lowMemory);

        result.put(
            "cpuThreads",
            Math.max(1, Math.min(
                4,
                Runtime.getRuntime().availableProcessors() - 1
            ))
        );

        result.put(
            "modelPresent",
            model.isFile() &&
            model.length() == 986048512L
        );

        result.put(
            "recommendedMode",
            recommended ? "STANDARD_AI" : "REFERENCE_GUIDES"
        );

        call.resolve(result);
    }
 private final java.util.concurrent.ExecutorService downloadWorker=java.util.concurrent.Executors.newSingleThreadExecutor();
 private final java.util.concurrent.atomic.AtomicBoolean downloading=new java.util.concurrent.atomic.AtomicBoolean(false);
 private volatile boolean pauseRequested=false;
 private volatile String downloadState="IDLE";
 private volatile String downloadError="";
 private static final long MODEL_BYTES=986048512L;
 private static final String MODEL_HASH="183715c435899236895da3869489cc30ac241476b4971a20285b1a462818a5b4";
 private File partial(){return new File(getContext().getFilesDir(),"qwen.gguf.part");}
 private File installed(){return new File(getContext().getFilesDir(),"qwen.gguf");}
 @PluginMethod public void downloadStatus(PluginCall call){JSObject o=new JSObject();o.put("state",downloadState);o.put("bytes",partial().length());o.put("total",MODEL_BYTES);o.put("error",downloadError);o.put("installed",installed().isFile()&&installed().length()==MODEL_BYTES);call.resolve(o);}
 @PluginMethod public void pauseDownload(PluginCall call){pauseRequested=true;call.resolve();}
 private boolean verified(File f)throws Exception{if(f.length()!=MODEL_BYTES)return false;java.security.MessageDigest md=java.security.MessageDigest.getInstance("SHA-256");try(java.io.InputStream in=new java.io.FileInputStream(f)){byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)md.update(b,0,n);}StringBuilder s=new StringBuilder();for(byte b:md.digest())s.append(String.format(java.util.Locale.ROOT,"%02x",b&255));return MODEL_HASH.equals(s.toString());}
 @PluginMethod public void startDownload(PluginCall call){String url=call.getString("url","");if(!url.startsWith("https://")){call.reject("Model download is not configured");return;}if(!downloading.compareAndSet(false,true)){call.reject("Download already running");return;}pauseRequested=false;downloadError="";downloadState="DOWNLOADING";downloadWorker.execute(()->{try{
 if(installed().isFile()){if(verified(installed())){downloadState="READY";return;}throw new java.io.IOException("Existing model failed verification; remove it manually before retrying");}
 File p=partial();long offset=p.length();if(offset>MODEL_BYTES){if(!p.delete())throw new java.io.IOException("Cannot reset partial file");offset=0;}
 if(new android.os.StatFs(getContext().getFilesDir().getAbsolutePath()).getAvailableBytes()<MODEL_BYTES-offset+100000000L)throw new java.io.IOException("Not enough storage");
 if(offset<MODEL_BYTES){javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(url).openConnection();try{c.setInstanceFollowRedirects(false);c.setConnectTimeout(15000);c.setReadTimeout(15000);c.setRequestProperty("Accept-Encoding","identity");if(offset>0)c.setRequestProperty("Range","bytes="+offset+"-");int code=c.getResponseCode();if(code==200){offset=0;}else if(code==206){String range=c.getHeaderField("Content-Range");if(range==null||!range.equals("bytes "+offset+"-"+(MODEL_BYTES-1)+"/"+MODEL_BYTES))throw new java.io.IOException("Unexpected range response");}else throw new java.io.IOException("HTTP "+code+" (direct HTTPS URL required)");
 try(java.io.InputStream in=c.getInputStream();java.io.FileOutputStream out=new java.io.FileOutputStream(p,offset>0)){byte[] b=new byte[65536];long count=offset;int n;while(!pauseRequested&&(n=in.read(b))!=-1){count+=n;if(count>MODEL_BYTES)throw new java.io.IOException("Unexpected model size");out.write(b,0,n);}out.getFD().sync();}
 }finally{c.disconnect();}}
 if(pauseRequested){downloadState="PAUSED";return;}downloadState="VERIFYING";if(!verified(p)){if(p.length()==MODEL_BYTES)p.delete();throw new java.io.IOException("Incomplete download or checksum mismatch");}if(!p.renameTo(installed()))throw new java.io.IOException("Installation failed");downloadState="READY";
 }catch(Exception e){downloadError=String.valueOf(e.getMessage());downloadState=pauseRequested?"PAUSED":"ERROR";}finally{downloading.set(false);}});call.resolve();}

}
