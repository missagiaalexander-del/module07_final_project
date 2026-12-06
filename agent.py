# agent.py
# Author: Alexander Missagia

HANDOFF_WORDS = [
    "negotiate",
    "negotiation",
    "make an offer",
    "submit an offer",
    "place an offer",
    "contact the seller",
    "contact seller",
    "reach the seller",
    "speak to the seller",
    "guarantee",
    "airworthy",
    "airworthiness",
    "certify",
    "certified",
    "certification",
    "safe to fly",
]
MAX_TOOL_ROUNDS = 3


class SupportChatbot:
    """A support chatbot. The model decides. The toolbox checks every tool request."""

    def __init__(self, name, instructions, tools, model):
        """Set up one chatbot with its own name, instructions, tools, model, and history."""
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def respond(self, user_message):
        """Record the user's message, choose a reply, record it, and return it."""
        self.history.append({"role": "user", "content": user_message})
        reply = self.choose_reply(user_message)
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def choose_reply(self, user_message):
        """Refer Broker-omly requests to a human."""
        if self.needs_human(user_message):
            return (
                "This requests requires a human agent from our Brokerage team."
                "Please contact our Brokerage team directly"
            )
        return self.model_reply()

    def needs_human(self, text):
        """Return True when a request requires a human aviation broker."""
        text = " ".join(text.lower().replace("-", " ").split())
        for phrase in HANDOFF_WORDS:
            if phrase in text:
                return True
        return False

    def model_reply(self):
        """Ask the model. Run each tool it asks for, then ask again, up to a limit."""
        rounds = 0
        while rounds < MAX_TOOL_ROUNDS:
            tool_list = self.tools.tool_list()
            decision = self.model.decide(self.instructions, self.history, tool_list)
            if decision is None:
                return
                "Sorry, I can't answer that right now. Please try again in a moment."
                "Please contact a human aviatiion broker for assistance."
            if "text" in decision:
                return decision["text"]
            name = decision["tool"]
            arguments = decision["arguments"]
            result = self.tools.run(name, arguments, self.history)
            self.history.append(
                {
                    "role": "tool",
                    "tool_name": name,
                    "arguments": arguments,
                    "content": result,
                }
            )
            rounds += 1
        return "Sorry, I couldn't finish that. I'm passing you to a human agent."

    def count_user_messages(self):
        """Return how many messages the user has sent so far."""
        count = 0
        for message in self.history:
            if message["role"] == "user":
                count += 1
        return count
