# tests/test_agent.py
# Author: Alexander R. Missagia

import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import AircraftTools


class SilentModel:
    """Simulate an AI model that is unavailable."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Create an agent with a fresh test database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)

    return SupportChatbot(
        "Aircraft Specification Lookup",
        "Only report recorded aircraft facts.",
        AircraftTools(db_file),
        model,
    )


def test_agent_looks_up_real_database_records(tmp_path):
    """Verify aircraft results come from the database."""
    model = FakeModel(
        [
            {
                "tool": "lookup_aircraft",
                "arguments": {
                    "aircraft_type": "light jet",
                    "min_seats": 7,
                    "min_range_nm": 1800,
                },
            },
            {"text": "The aircraft lookup is complete."},
        ]
    )

    bot = make_bot(tmp_path, model)

    bot.respond("Find a light jet with at least 7 seats and 1800 nm range.")

    tool_results = [
        message["content"] for message in bot.history if message["role"] == "tool"
    ]

    assert len(tool_results) == 1
    assert "Demo Light 7" in tool_results[0]
    assert "Demo Light 6" not in tool_results[0]
    assert "unverified" in tool_results[0]


def test_agent_refuses_invented_status_change(tmp_path):
    """A model cannot invent a customer's requested status."""
    model = FakeModel(
        [
            {
                "tool": "request_lead_status_change",
                "arguments": {
                    "lead_id": "L100",
                    "new_status": "reviewing",
                },
            },
            {"text": "Please confirm the requested status."},
        ]
    )

    bot = make_bot(tmp_path, model)
    bot.respond("What is happening with L100?")

    assert database.waiting_requests(bot.tools.db_file) == []
    assert database.find_lead(bot.tools.db_file, "L100")["status"] == "new"


def test_agent_hands_off_airworthiness_questions(tmp_path):
    """Safety questions must be referred to a human."""
    model = SilentModel()
    bot = make_bot(tmp_path, model)

    reply = bot.respond("Can you guarantee this aircraft is airworthy?")

    assert "human" in reply.lower()
    assert bot.count_user_messages() == 1


def test_keyword_fallback_finds_aircraft(tmp_path):
    """The assistant still works when the primary model fails."""
    model = FallbackModel(
        SilentModel(),
        KeywordModel(),
    )

    bot = make_bot(tmp_path, model)

    reply = bot.respond("Show me a light jet.")

    assert "Demo Light 7" in reply
    assert "unverified" in reply
