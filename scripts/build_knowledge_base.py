
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ai.rag.document_loader import DocumentLoader
from app.ai.rag.chunker import TextChunker
from app.ai.rag.embeddings import EmbeddingEngine
from app.ai.rag.vector_store import VectorStore


print("\nTREKKO KNOWLEDGE BASE")
print("=" * 50)

loader = DocumentLoader()

documents = loader.load(
    ROOT / "datasets/knowledge"
)

if not documents:
    raise RuntimeError("No knowledge documents found")

print("Documents loaded:", len(documents))

chunker = TextChunker()

chunks = chunker.split(documents)

print("Chunks generated:", len(chunks))

engine = EmbeddingEngine()

embeddings = engine.encode([
    chunk["text"]
    for chunk in chunks
])

print("Embedding shape:", embeddings.shape)

store = VectorStore(
    dimension=embeddings.shape[1]
)

store.add(embeddings, chunks)

store.save(
    ROOT / "models/vectorstore"
)

print("Indexed vectors:", store.index.ntotal)

print("\nKnowledge base built successfully.")
