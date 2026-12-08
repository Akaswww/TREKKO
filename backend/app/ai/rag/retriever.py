
from pathlib import Path

from .embeddings import EmbeddingEngine
from .vector_store import VectorStore


ROOT = Path(__file__).resolve().parents[4]


class Retriever:

    def __init__(self):

        self.engine = EmbeddingEngine()

        self.store = VectorStore()

        self.store.load(
            ROOT / "models/vectorstore"
        )

    def retrieve(self, question, top_k=3):

        embedding = self.engine.encode(
            [question]
        )

        return self.store.search(
            embedding,
            top_k=top_k
        )
