
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ai.llm import LocalLLM


llm = LocalLLM()

print("\nTREKKO LOCAL AI ASSISTANT")
print("=" * 50)

response = llm.generate(
    prompt="Explain how GPS and LoRa can work together in a trekking device.",
    system_prompt=(
        "You are TREKKO, a trekking technology "
        "assistant. Explain concepts clearly "
        "and avoid inventing technical facts."
    )
)

print(response)

print("\nLocal LLM test completed.")
