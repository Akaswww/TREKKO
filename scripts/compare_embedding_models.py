
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]

model = SentenceTransformer(
    str(ROOT / "models/embeddings/minilm"),
    local_files_only=True,
    device="cpu"
)

texts = [
    "How do I set up my tent?",
    "How to pitch a camping shelter?",
    "How can I purify drinking water?",
    "How to stay warm in the mountains?",
    "What should I do if I lose my route?"
]

original = model.encode(
    texts,
    normalize_embeddings=True,
    convert_to_numpy=True
)

onnx = np.load(
    ROOT / "experiments/assistant/onnx_embeddings.npy"
)

similarities = np.sum(original * onnx, axis=1)

print("\nTREKKO EMBEDDING COMPARISON")
print("=" * 55)

for text, score in zip(texts, similarities):
    print(f"{text}: {score:.6f}")

print("\nMean similarity:", similarities.mean())
print("Minimum similarity:", similarities.min())

if similarities.min() >= 0.99:
    print("VALIDATION PASSED")
else:
    print("REVIEW EMBEDDING DIFFERENCES")
