#include <jni.h>
#include <llama.h>
#include <string>
#include <vector>
#include <memory>
#include <algorithm>
#include <mutex>
#include <stdexcept>
static std::mutex lock;
static llama_model *model=nullptr;
static std::string loaded;
static std::string bytes(JNIEnv* e,jbyteArray a){std::string s(e->GetArrayLength(a),'\0');e->GetByteArrayRegion(a,0,s.size(),reinterpret_cast<jbyte*>(s.data()));return s;}
extern "C" JNIEXPORT jbyteArray JNICALL Java_com_trekko_prototype_TrekkoAIPlugin_generateNative(JNIEnv* e,jclass,jbyteArray path,jbyteArray prompt){
 std::lock_guard<std::mutex> guard(lock);
 try {
 static bool initialized=false; if(!initialized){llama_backend_init();initialized=true;}
 auto p=bytes(e,path); auto text=bytes(e,prompt);
 if(!model||loaded!=p){if(model)llama_model_free(model);model=nullptr;auto mp=llama_model_default_params();mp.n_gpu_layers=0;model=llama_model_load_from_file(p.c_str(),mp);if(!model)throw std::runtime_error("Model load failed");loaded=p;}
 auto cp=llama_context_default_params();cp.n_ctx=2048;cp.n_batch=256;cp.n_ubatch=128;cp.n_threads=4;cp.n_threads_batch=4;
 std::unique_ptr<llama_context,decltype(&llama_free)> ctx(llama_init_from_model(model,cp),llama_free);if(!ctx)throw std::runtime_error("Context allocation failed");
 auto vocab=llama_model_get_vocab(model);std::vector<llama_token> tokens(2048);int n=llama_tokenize(vocab,text.data(),text.size(),tokens.data(),tokens.size(),false,true);if(n<=0||n>1536)throw std::runtime_error("Prompt too long or invalid");
 for(int i=0;i<n;i+=256){if(llama_decode(ctx.get(),llama_batch_get_one(tokens.data()+i,std::min(256,n-i)))!=0)throw std::runtime_error("Prompt evaluation failed");}
 std::unique_ptr<llama_sampler,decltype(&llama_sampler_free)> sampler(llama_sampler_init_greedy(),llama_sampler_free);if(!sampler)throw std::runtime_error("Sampler failed");std::string out;
 for(int i=0;i<384;i++){auto t=llama_sampler_sample(sampler.get(),ctx.get(),-1);if(llama_vocab_is_eog(vocab,t))break;char buf[512];int len=llama_token_to_piece(vocab,t,buf,sizeof(buf),0,false);if(len<0)throw std::runtime_error("Token conversion failed");out.append(buf,len);if(llama_decode(ctx.get(),llama_batch_get_one(&t,1))!=0)throw std::runtime_error("Generation failed");}
 auto result=e->NewByteArray(out.size());e->SetByteArrayRegion(result,0,out.size(),reinterpret_cast<const jbyte*>(out.data()));return result;
 }catch(const std::exception& ex){e->ThrowNew(e->FindClass("java/lang/IllegalStateException"),ex.what());return nullptr;}
}
