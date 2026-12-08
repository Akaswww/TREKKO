package com.trekko.prototype;
import ai.onnxruntime.*;
import com.getcapacitor.*;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;
@CapacitorPlugin(name="TrekkoEmbedding")
public class TrekkoEmbeddingPlugin extends Plugin {
 private final ExecutorService worker=Executors.newSingleThreadExecutor();
 private OrtSession session; private WordPieceTokenizer tokenizer;
 private void init() throws Exception {if(session!=null)return; tokenizer=new WordPieceTokenizer(getContext().getAssets().open("ai/minilm/vocab.txt")); File model=new File(getContext().getCacheDir(),"trekko-minilm-v1.onnx"); if(!model.exists()){File tmp=new File(model.getPath()+".tmp");try(InputStream in=getContext().getAssets().open("ai/minilm/model.onnx");OutputStream out=new FileOutputStream(tmp)){byte[] buf=new byte[65536];int n;while((n=in.read(buf))!=-1)out.write(buf,0,n);}if(!tmp.renameTo(model))throw new IOException("Model copy failed");}try(OrtSession.SessionOptions opts=new OrtSession.SessionOptions()){opts.setIntraOpNumThreads(2);session=OrtEnvironment.getEnvironment().createSession(model.getPath(),opts);}}
 @PluginMethod public void encode(PluginCall call){String text=call.getString("text","");if(text.trim().isEmpty()||text.length()>4000){call.reject("Invalid question");return;}worker.execute(()->{try{init();long[] ids=tokenizer.encode(text),mask=new long[ids.length],types=new long[ids.length];Arrays.fill(mask,1);OrtEnvironment env=OrtEnvironment.getEnvironment();try(OnnxTensor a=OnnxTensor.createTensor(env,new long[][]{ids});OnnxTensor b=OnnxTensor.createTensor(env,new long[][]{mask});OnnxTensor c=OnnxTensor.createTensor(env,new long[][]{types})){Map<String,OnnxTensor> inputs=new HashMap<>();inputs.put("input_ids",a);inputs.put("attention_mask",b);inputs.put("token_type_ids",c);try(OrtSession.Result result=session.run(inputs)){float[][][] hidden=(float[][][])result.get("last_hidden_state").get().getValue();double[] v=new double[384];for(float[] row:hidden[0])for(int j=0;j<384;j++)v[j]+=row[j]/ids.length;double norm=0;for(double x:v)norm+=x*x;norm=Math.sqrt(norm);if(!Double.isFinite(norm)||norm<=0)throw new IOException("Invalid embedding");JSArray arr=new JSArray();for(double x:v)arr.put(x/norm);JSArray tokens=new JSArray();for(long id:ids)tokens.put(id);JSObject response=new JSObject();response.put("vector",arr);response.put("tokenIds",tokens);call.resolve(response);}}}catch(Exception|LinkageError e){call.reject("Offline retrieval unavailable: "+e.getMessage());}});}
 @Override protected void handleOnDestroy(){worker.execute(()->{try{if(session!=null)session.close();}catch(Exception ignored){}});worker.shutdown();super.handleOnDestroy();}
}
