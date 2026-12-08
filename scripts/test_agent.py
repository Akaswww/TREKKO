
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ai.agents.trekking_agent import TrekkingAgent


print("\nTREKKO AGENTIC AI ASSISTANT")
print("=" * 55)

agent = TrekkingAgent()

print("Active trekker: TRK-001")
print("Data source: Synthetic simulation")
print("Simulation time: 2 hours")
print("Type exit to quit.")

while True:

    try:

        question = input("\nYou: ").strip()

        if question.lower() in {
            "exit", "quit", "/bye"
        }:
            break

        if not question:
            continue

        result = agent.ask(question)

        print("\nTREKKO:")
        print(result["answer"])

        print("\nSelected tool:", result.get("tool"))

        if "tool_result" in result:

            print("\nTool output:")

            pprint(result["tool_result"])

        if "sources" in result:

            print("\nRetrieved sources:")

            pprint(result["sources"])

    except KeyboardInterrupt:

        print("\nAssistant closed.")
        break

    except Exception as error:

        print("Error:", error)
