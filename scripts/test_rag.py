
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ai.rag.pipeline import TrekkoRAG


print("\nTREKKO OFFLINE RAG ASSISTANT")
print("=" * 55)

rag = TrekkoRAG()

while True:

    question = input("\nYou: ").strip()

    if question.lower() in {
        "exit", "quit", "/bye"
    }:
        break

    if not question:
        continue

    result = rag.ask(question)

    print("\nTREKKO:")
    print(result["answer"])

    print("\nRetrieved sources:")
    pprint(result["sources"])
