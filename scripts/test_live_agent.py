
import httpx

from pprint import pprint


URL = "http://127.0.0.1:8000/api/v1/live/chat"


print("\nTREKKO LIVE AGENTIC AI")
print("=" * 55)

print("Active trekker: TRK-001")
print("Type exit to quit.")


with httpx.Client(timeout=180) as client:

    while True:

        try:

            question = input("\nYou: ").strip()

            if question.lower() in {
                "exit", "quit", "/bye"
            }:
                break

            if not question:
                continue

            response = client.post(
                URL,
                json={
                    "question": question,
                    "trekker_id": "TRK-001"
                }
            )

            if response.status_code != 200:

                print("Error:", response.text)
                continue

            result = response.json()

            print("\nTREKKO:")
            print(result["answer"])

            print("\nSelected tool:")
            print(result.get("tool"))

            if "tool_result" in result:

                print("\nTool result:")

                pprint(result["tool_result"])

            if "sources" in result:

                print("\nSources:")

                pprint(result["sources"])

        except KeyboardInterrupt:

            print("\nAssistant closed.")
            break

        except httpx.HTTPError as error:

            print("Connection error:", error)
