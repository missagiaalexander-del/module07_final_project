# keyword_model.py
# Author: Alexander R. Missagia

import re


class KeywordModel:
    """An offline model for basic aircraft lookups."""

    def decide(self, instructions, history, tools):
        """Return a reply or tool request based on the conversation."""
        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()

        categories = [
            category
            for category in ("light jet", "midsize jet", "heavy jet")
            if re.search(rf"\b{category}\b", text)
        ]

        if len(categories) > 1:
            return {"text": "Please choose one category: light, midsize, or heavy jet."}

        if re.search(r"\d", text):
            return {
                "text": (
                    "The offline model cannot reliably apply numeric filters. "
                    "Please search by aircraft category or use the full assistant."
                )
            }

        if len(categories) == 1:
            return {
                "tool": "lookup_aircraft",
                "arguments": {"aircraft_type": categories[0]},
            }

        if re.search(r"\b(hello|hi|hey)\b", text):
            return {"text": "Hello! I can help you find light, midsize, or heavy jets."}

        return {
            "text": (
                "I can search recorded aircraft by category. "
                "Please specify light jet, midsize jet, or heavy jet."
            )
        }
