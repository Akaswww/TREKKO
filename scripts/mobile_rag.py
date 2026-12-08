from pathlib import Path
import json
import numpy as np
import onnxruntime as ort
from transformers import AutoTokenizer
ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'models/mobile/retrieval/minilm'
INDEX=ROOT/'frontend_mobile/public/knowledge/semantic-index.json'
class Encoder:
    def __init__(self):
        self.tokenizer=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True)
        opts=ort.SessionOptions(); opts.intra_op_num_threads=2
        self.session=ort.InferenceSession(str(MODEL/'model.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
    def encode(self,texts):
        x=self.tokenizer(texts,padding=True,truncation=True,max_length=256,return_tensors='np')
        y=self.session.run(None,{i.name:x[i.name].astype(np.int64) for i in self.session.get_inputs()})[0]
        mask=x['attention_mask'][...,None]; v=(y*mask).sum(1)/np.maximum(mask.sum(1),1)
        return (v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)).astype(np.float32)
def build():
    docs=json.loads((ROOT/'datasets/knowledge/mobile_guides.json').read_text())
    assert len({d['id'] for d in docs})==len(docs)
    vectors=Encoder().encode([d['title']+' '+d['text'] for d in docs])
    assert vectors.shape==(len(docs),384) and np.isfinite(vectors).all()
    INDEX.parent.mkdir(parents=True,exist_ok=True)
    INDEX.write_text(json.dumps({'version':1,'dimensions':384,'documents':docs,'vectors':vectors.tolist()},ensure_ascii=False))
    print('Indexed',len(docs),'guides:',INDEX)
class Retriever:
    def __init__(self):
        self.index=json.loads(INDEX.read_text()); self.encoder=Encoder(); self.vectors=np.asarray(self.index['vectors'],dtype=np.float32)
    def search(self,question,k=3,threshold=.35):
        if not question.strip(): return []
        scores=self.vectors@self.encoder.encode([question])[0]
        return [dict(self.index['documents'][i],score=float(scores[i])) for i in np.argsort(-scores)[:k] if scores[i]>=threshold]
if __name__=='__main__': build()
