from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
gradle=root/'android/app/build.gradle'
activity=root/'android/app/src/main/java/com/trekko/prototype/MainActivity.java'
pkg=root/'package.json'
g=gradle.read_text(); a=activity.read_text(); p=json.loads(pkg.read_text())
assert 'registerPlugin(TrekkoAIPlugin.class);' in a
assert 'dependencies {' in g
for f in ['android/app/src/main/assets/ai/minilm/model.onnx','android/app/src/main/assets/ai/minilm/vocab.txt','public/knowledge/semantic-index.json']:
 assert (root/f).is_file(),f
if 'com.microsoft.onnxruntime:onnxruntime-android:' not in g:g=g.replace('dependencies {',"dependencies {\n    implementation 'com.microsoft.onnxruntime:onnxruntime-android:1.22.0'",1)
if 'registerPlugin(TrekkoEmbeddingPlugin.class);' not in a:a=a.replace('registerPlugin(TrekkoAIPlugin.class);','registerPlugin(TrekkoAIPlugin.class);registerPlugin(TrekkoEmbeddingPlugin.class);')
gradle.write_text(g);activity.write_text(a);p['version']='3.5.0';pkg.write_text(json.dumps(p,indent=2)+'\n');print('Semantic RAG configured')
