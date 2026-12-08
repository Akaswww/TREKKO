
import re

from functools import cached_property

from app.api.routes.live import get_service

from app.ai.rag.pipeline import TrekkoRAG

from app.core.serialization import make_serializable


class LiveTrekkingAgent:

    @cached_property
    def rag(self):

        return TrekkoRAG()

    def identify_intent(self, question):

        text = question.lower()

        if text.startswith((
            "what is",
            "how does",
            "explain",
            "why does"
        )):
            return "knowledge"

        intents = {
            "location": [
                "where am i",
                "my location",
                "current location",
                "my altitude"
            ],
            "eta": [
                "eta",
                "how long",
                "arrival time",
                "time remaining"
            ],
            "deviation": [
                "off trail",
                "on trail",
                "route deviation",
                "wrong route"
            ],
            "fatigue": [
                "fatigue",
                "tired",
                "pace reduction"
            ],
            "movement": [
                "movement anomaly",
                "unusual movement"
            ],
            "separation": [
                "falling behind",
                "group separation",
                "distance from group"
            ],
            "groups": [
                "group status",
                "how many groups",
                "isolated trekkers",
                "everyone"
            ],
            "safety": [
                "safety status",
                "am i safe",
                "safety assessment"
            ]
        }

        matches = []

        for intent, keywords in intents.items():

            if any(
                re.search(
                    r"\b" + re.escape(word) + r"\b",
                    text
                )
                for word in keywords
            ):

                matches.append(intent)

        if len(matches) > 1:
            return "clarify"

        if matches:
            return matches[0]

        return "knowledge"

    def ask(self, question, trekker_id):

        question = question.strip()

        if not question or len(question) > 2000:
            raise ValueError("Invalid question")

        if re.search(
            r"\b(sos|emergency|injured|rescue)\b",
            question.lower()
        ):

            return {
                "answer": (
                    "If this is an actual emergency, "
                    "use the dedicated SOS control and "
                    "seek appropriate emergency assistance. "
                    "This chatbot cannot transmit an SOS."
                ),
                "tool": None
            }

        intent = self.identify_intent(question)

        if intent == "clarify":

            return {
                "answer": (
                    "Please ask about one feature at a time."
                ),
                "tool": None
            }

        if intent == "knowledge":

            return {
                **self.rag.ask(question),
                "tool": "rag"
            }

        service = get_service()

        tools = {
            "location": service.get_location,
            "eta": service.get_eta,
            "deviation": service.get_route_deviation,
            "fatigue": service.get_fatigue,
            "movement": service.get_movement,
            "separation": service.get_separation,
            "safety": service.get_safety
        }

        if intent == "groups":

            result = service.get_groups()

        else:

            result = tools[intent](trekker_id)

        result = make_serializable(result)

        return {
            "answer": self.format_result(
                intent,
                result
            ),
            "tool": intent,
            "tool_result": result,
            "session_id": service.provider.session_id,
            "mode": "database_backed_tool_execution",
            "advisory_only": True
        }

    def format_result(self, intent, result):

        prefix = "Based on the prototype's GPS data: "

        unavailable = {
            "INSUFFICIENT_HISTORY",
            "STALE_OR_INVALID_LOCATION",
            "INVALID_GPS_HISTORY",
            "INCOMPLETE_GPS_HISTORY",
            "INVALID_MODEL_FEATURES",
            "ROUTE_REVIEW_REQUIRED",
            "STALE_LOCATION"
        }

        if result.get("status") in unavailable:

            return prefix + (
                "A reliable estimate is currently unavailable. "
                f"Reason: {result['status']}."
            )

        if intent == "location":

            age = result["update_age_s"]

            freshness = (
                "This location is outdated."
                if age >= 90
                else "This is a recent observation."
            )

            return prefix + (
                f"Your last recorded location is "
                f"{result['latitude']:.6f}, "
                f"{result['longitude']:.6f}. "
                f"Altitude: {result['altitude_m']} metres. "
                f"Observation age: {age:.0f} seconds. "
                f"{freshness}"
            )

        if intent == "eta":

            return prefix + (
                f"Estimated remaining time: "
                f"{result['formatted_eta']}. "
                f"Remaining distance: "
                f"{result['remaining_distance_km']} km. "
                "This is an estimate, not a guarantee."
            )

        if intent == "deviation":

            return prefix + (
                f"Route status: {result['status']}. "
                f"Distance from planned trail: "
                f"{result['deviation_m']} metres. "
                f"{result['recommended_action']}."
            )

        if intent == "fatigue":

            return prefix + (
                f"Movement-based fatigue indicator: "
                f"{result['fatigue_score']}/100. "
                f"Level: {result['indicator_level']}. "
                "This is not a medical assessment."
            )

        if intent == "movement":

            return prefix + (
                f"Movement status: {result['status']}. "
                f"{result['recommended_action']}."
            )

        if intent == "separation":

            if "predicted_distance_m" not in result:

                return prefix + (
                    "Insufficient group movement history."
                )

            trend = result["movement_trend"].replace(
                "_", " "
            ).lower()

            return prefix + (
                f"Current group separation: "
                f"{result['current_distance_m']} metres. "
                f"Predicted separation in five minutes: "
                f"{result['predicted_distance_m']} metres. "
                f"Movement trend: {trend}. "
                f"{result['recommended_action']}."
            )

        if intent == "groups":

            return prefix + (
                f"Recent locations: "
                f"{result['active_trekkers']} trekkers. "
                f"Detected groups: {result['total_groups']}. "
                f"Isolated trekkers: "
                f"{len(result['isolated_trekkers'])}. "
                f"Unavailable locations: "
                f"{len(result['unavailable_trekkers'])}. "
                f"Never-seen devices: "
                f"{len(result.get('never_seen_devices', []))}."
            )

        if intent == "safety":

            decision = result["safety_decision"]

            missing = result.get(
                "checks_not_evaluated", []
            )

            return prefix + (
                f"Safety decision: {decision['status']}. "
                f"Priority: {decision['priority']}. "
                f"Recommended action: {decision['action']}. "
                f"Unevaluated checks: "
                f"{', '.join(missing) or 'None'}. "
                "This assessment cannot confirm personal safety."
            )

        return "Requested information is unavailable."
