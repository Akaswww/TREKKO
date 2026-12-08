
from pathlib import Path

import numpy as np

from sentence_transformers import SentenceTransformer


ROOT = Path(__file__).resolve().parents[4]

MODEL_PATH = ROOT / "models/embeddings/minilm"


class EmbeddingEngine:

    def __init__(self):

        self.model = SentenceTransformer(
            str(MODEL_PATH),
            device="cpu",
            local_files_only=True
        )

    def encode(self, texts):

        embeddings = self.model.encode(
            texts,
            batch_size=32,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        return np.ascontiguousarray(
            embeddings,
            dtype=np.float32
        )
