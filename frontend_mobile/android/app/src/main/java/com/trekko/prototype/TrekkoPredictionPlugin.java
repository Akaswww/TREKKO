package com.trekko.prototype;
import com.getcapacitor.*;
import com.getcapacitor.annotation.CapacitorPlugin;
import ai.onnxruntime.*;
import org.json.*;
import java.util.*;
import java.io.*;
import java.util.concurrent.*;
@CapacitorPlugin(name="TrekkoPrediction")
public class TrekkoPredictionPlugin extends Plugin {
 private final ExecutorService worker=Executors.newSingleThreadExecutor();
 private byte[] asset(String name) throws IOException {try(InputStream in=getContext().getAssets().open("ai/predictive/"+name); ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1)out.write(b,0,n);return out.toByteArray();}}
 private double number(JSONObject x,String k)throws JSONException {Object v=x.get(k);if(!(v instanceof Number)||!Double.isFinite(((Number)v).doubleValue()))throw new JSONException("Invalid feature: "+k);return ((Number)v).doubleValue();}
 @PluginMethod public void predict(PluginCall call){worker.execute(()->{Map<String,OnnxTensor> inputs=new HashMap<>();try{
 String name=call.getString("model","");if(!Arrays.asList("link","failure","eta","difficulty","anomaly").contains(name))throw new IllegalArgumentException("Unknown model");
 JSONObject meta=new JSONObject(new String(asset("registry.json"),java.nio.charset.StandardCharsets.UTF_8)).getJSONObject(name);if(!meta.optBoolean("validated"))throw new IllegalStateException("Model not validated");
 JSONObject x=call.getObject("features");if(x==null)throw new IllegalArgumentException("Missing features");
 JSONArray keys=meta.getJSONArray("features");OrtEnvironment env=OrtEnvironment.getEnvironment();
 if(name.equals("link")){JSONObject p=new JSONObject(new String(asset("link_preprocessing.json"),java.nio.charset.StandardCharsets.UTF_8));JSONArray nums=p.getJSONArray("numeric_features"),cats=p.getJSONArray("categories");float[][] a=new float[1][nums.length()+cats.length()];for(int i=0;i<nums.length();i++)a[0][i]=(float)((number(x,nums.getString(i))-p.getJSONArray("mean").getDouble(i))/p.getJSONArray("scale").getDouble(i));String terrain=x.getString("terrain");if(!Arrays.asList("forest","open","ridge").contains(terrain))throw new IllegalArgumentException("Unknown terrain");for(int i=0;i<cats.length();i++)a[0][nums.length()+i]=terrain.equals(cats.getString(i))?1:0;inputs.put("features",OnnxTensor.createTensor(env,a));}
 else if(name.equals("failure")){for(int i=0;i<keys.length();i++){String k=keys.getString(i);if(k.equals("terrain")){String t=x.getString(k);if(!Arrays.asList("forest","open","ridge").contains(t))throw new IllegalArgumentException("Unknown terrain");inputs.put(k,OnnxTensor.createTensor(env,new String[]{t},new long[]{1,1}));}else inputs.put(k,OnnxTensor.createTensor(env,new float[][]{{(float)number(x,k)}}));}}
 else {float[][] a=new float[1][keys.length()];for(int i=0;i<keys.length();i++)a[0][i]=(float)number(x,keys.getString(i));inputs.put("features",OnnxTensor.createTensor(env,a));}
 try(OrtSession.SessionOptions opts=new OrtSession.SessionOptions()){opts.setIntraOpNumThreads(2);try(OrtSession session=env.createSession(asset(meta.getString("filename")),opts);OrtSession.Result result=session.run(inputs)){JSObject o=new JSObject();double value;if(name.equals("link")||name.equals("failure"))value=((float[][])result.get("probabilities").get().getValue())[0][1];else if(name.equals("anomaly")){value=((long[][])result.get("label").get().getValue())[0][0];o.put("score",((float[][])result.get("scores").get().getValue())[0][0]);}else value=((float[][])result.get("variable").get().getValue())[0][0];if(!Double.isFinite(value))throw new IllegalStateException("Invalid output");o.put("value",value);o.put("advisoryOnly",true);call.resolve(o);}}
 }catch(Exception e){call.reject("Prediction unavailable: "+e.getMessage());}finally{for(OnnxTensor t:inputs.values())try{t.close();}catch(Exception ignored){}}});}
}
