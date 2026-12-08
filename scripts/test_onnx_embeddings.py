
from pathlib import Path

import numpy as np
import onnxruntime as ort
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]

MODEL_DIR = ROOT / "models/mobile/retrieval/minilm"

tokenizer = AutoTokenizer.from_pretrained(
    str(MODEL_DIR),
    local_files_only=True
)

session = ort.InferenceSession(
    str(MODEL_DIR / "model.onnx"),
    providers=["CPUExecutionProvider"]
)

texts = [
    "How do I set up my tent?",
    "How to pitch a camping shelter?",
    "How can I purify drinking water?",
    "How to stay warm in the mountains?",
    "What should I do if I lose my route?"
]

inputs = tokenizer(
    texts,
    padding=True,
    truncation=True,
    max_length=256,
    return_tensors="np"
)

onnx_inputs = {
    item.name: inputs[item.name].astype(np.int64)
    for item in session.get_inputs()
}

outputs = session.run(None, onnx_inputs)

token_embeddings = outputs[0]

# Mean pooling
mask = inputs["attention_mask"][..., None]

embeddings = (
    (token_embeddings * mask).sum(axis=1)
    / np.maximum(mask.sum(axis=1), 1e-9)
)

# L2 normalization
embeddings = embeddings / np.maximum(
    np.linalg.norm(
        embeddings,
        axis=1,
        keepdims=True
    ),
    1e-12
)

similarity = embeddings @ embeddings.T

print("\nTREKKO MOBILE SEMANTIC ENGINE")
print("=" * 55)

print("Embedding shape:", embeddings.shape)
print("Embedding norms:", np.linalg.norm(
    embeddings, axis=1
).round(4))

print("\nSEMANTIC SIMILARITY")

for i in range(1, len(texts)):
    print(f"\nQuery: {texts[0]}")
    print(f"Compared: {texts[i]}")
    print(f"Similarity: {similarity[0, i]:.4f}")

assert embeddings.shape == (5, 384)
assert np.isfinite(embeddings).all()

output_dir = ROOT / "experiments/assistant"
output_dir.mkdir(parents=True, exist_ok=True)

np.save(
    output_dir / "onnx_embeddings.npy",
    embeddings
)

print("\nONNX embedding test passed.")
