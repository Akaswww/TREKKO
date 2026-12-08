
import re

from ..tools.data_provider import TrekkoDataProvider
from ..tools.navigation_tools import NavigationTools
from ..tools.safety_tools import SafetyTools

from ..rag.pipeline import TrekkoRAG


class TrekkingAgent:

    def __init__(self):

        self.provider = TrekkoDataProvider()

        self.navigation = NavigationTools(
            self.provider
        )

        self.safety = SafetyTools(
            self.provider
        )

        self.rag = TrekkoRAG()

    def identify_intent(self, question):

        text = question.lower()

        # Explanatory questions go to RAG.
        if text.startswith((
            "what is",
            "how does",
            "explain",
            "why does"
        )):
            return "knowledge"

        intents = {
            "eta": [
                "eta", "arrival time", "how long",
                "time remaining", "reach my destination"
            ],
            "separation": [
                "falling behind", "separation",
                "distance from group"
            ],
            "groups": [
                "group status", "everyone",
                "how many groups", "isolated trekkers"
            ],
            "fatigue": [
                "fatigue", "tired", "pace reduction"
            ],
            "movement": [
                "movement anomaly", "unusual movement"
            ],
            "location": [
                "my location", "where am i",
                "current location", "my altitude"
            ]
        }

        matches = []

        for intent, keywords in intents.items():

            if any(word in text for word in keywords):
                matches.append(intent)

        if len(matches) == 1:
            return matches[0]

        if len(matches) > 1:
            return "clarify"

        return "knowledge"

    def ask(self, question, trekker_id="TRK-001"):

        question = question.strip()

        if not question or len(question) > 2000:
            raise ValueError("Invalid question")

        text = question.lower()

        # This assistant cannot initiate emergencies.
        if re.search(
            r"\b(sos|emergency|rescue|injured|missing)\b",
            text
        ):
            return {
                "answer": (
                    "If this is an actual emergency, use "
                    "TREKKO's dedicated SOS control and seek "
                    "appropriate emergency assistance. "
                    "This assistant cannot transmit SOS messages."
                ),
                "tool": None
            }

        intent = self.identify_intent(question)

        if intent == "clarify":

            return {
                "answer": "Please ask about one feature at a time.",
                "tool": None
            }

        tools = {
            "eta": self.navigation.get_eta,
            "location": self.navigation.get_location,
            "fatigue": self.safety.get_fatigue,
            "movement": self.safety.get_movement,
            "separation": self.safety.get_separation
        }

        if intent == "groups":

            result = self.safety.get_groups()

        elif intent in tools:

            result = tools[intent](trekker_id)

        else:

            return {
                **self.rag.ask(question),
                "tool": "rag"
            }

        answer = self.format_result(intent, result)

        return {
            "answer": answer,
            "tool": intent,
            "tool_result": result,
            "data_source": "synthetic",
            "mode": "controlled_tool_execution"
        }

    def format_result(self, intent, result):

        prefix = "Based on simulated trekking data: "

        if intent == "eta":

            return prefix + (
                f"Your estimated remaining journey time is "
                f"{result['formatted_eta']}. "
                f"Remaining distance is "
                f"{result['remaining_distance_km']} km. "
                "This is an estimate, not a guarantee."
            )

        if intent == "location":

            return prefix + (
                f"Your last recorded location is "
                f"{result['latitude']:.6f}, "
                f"{result['longitude']:.6f}, "
                f"at {result['altitude_m']:.0f} metres altitude. "
                f"Observation age: {result['update_age_s']} seconds."
            )

        if intent == "groups":

            return prefix + (
                f"{result['active_trekkers']} of "
                f"{result['total_trekkers']} trekkers with "
                "recorded observations have recent locations. "
                f"Detected groups: {result['total_groups']}. "
                f"Isolated trekkers: "
                f"{len(result['isolated_trekkers'])}. "
                f"Outdated locations: "
                f"{len(result['unavailable_trekkers'])}."
            )

        if intent == "fatigue":

            if result["status"] != "ESTIMATED":
                return prefix + "Insufficient movement history."

            return prefix + (
                f"Your movement indicator is "
                f"{result['fatigue_score']}/100. "
                f"Level: {result['indicator_level']}. "
                "This is not a medical assessment."
            )

        if intent == "separation":

            if "predicted_distance_m" not in result:
                return prefix + "Insufficient group history."

            return prefix + (
                f"Current group separation is "
                f"{result['current_distance_m']} metres. "
                f"Predicted separation after five minutes is "
                f"{result['predicted_distance_m']} metres. "
                f"Status: {result['status']}."
            )

        if intent == "movement":

            return prefix + (
                f"Movement status: {result['status']}. "
                f"{result['recommended_action']}."
            )

        return "Requested information is unavailable."
