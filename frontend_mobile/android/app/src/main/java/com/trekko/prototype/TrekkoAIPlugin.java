package com.trekko.prototype;
import com.getcapacitor.*;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.Executors;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.atomic.AtomicBoolean;
@CapacitorPlugin(name="TrekkoAI")
public class TrekkoAIPlugin extends Plugin {
 private final ExecutorService worker=Executors.newSingleThreadExecutor();
 private final AtomicBoolean busy=new AtomicBoolean(false);
 private static native byte[] generateNative(byte[] path,byte[] prompt);
 private File model(){return new File(getContext().getFilesDir(),"qwen.gguf");}
 @PluginMethod public void status(PluginCall call){JSObject o=new JSObject();o.put("ready",model().isFile() && model().length()==986048512L);call.resolve(o);}
 @PluginMethod public void generate(PluginCall call){String prompt=call.getString("prompt","");if(prompt.isEmpty()||prompt.length()>10000){call.reject("Invalid prompt");return;}if(!busy.compareAndSet(false,true)){call.reject("Assistant busy");return;}worker.execute(()->{try{if(!model().isFile()||model().length()!=986048512L)throw new IllegalStateException("Offline model not installed");System.loadLibrary("trekko_ai");byte[] result=generateNative(model().getAbsolutePath().getBytes(StandardCharsets.UTF_8),prompt.getBytes(StandardCharsets.UTF_8));JSObject o=new JSObject();o.put("text",new String(result,StandardCharsets.UTF_8));call.resolve(o);}catch(Exception|LinkageError ex){call.reject("Offline engine unavailable: "+ex.getMessage());}finally{busy.set(false);}});}
}
