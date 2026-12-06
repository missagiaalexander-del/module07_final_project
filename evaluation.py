#evaluation.py
#Author: Alexander Missagia

import sqlite3 

from agent import SupportChatbot
from cases import CASES, passed
from database import create_tables, reset_database, waiting_requests
from ollama_model import OllamaModel
from settings import INSTRUCTIONS, MODEL_NAME
from tools import AircraftTools

EVAL_DB = "evaluation.db"
RUNS = 3

def model_is_running():
    """Return True if the Ollama model answers a short prompt."""
    model = OllamaModel(MODEL_NAME)
    hello = [{"role": "user", "content": "hello"}]
    return model.reply("Answer in one word.", hello) is not None


def run_case(case):
    """Run one case three times with a fresh database each time."""
    passes = 0

    for _ in range(RUNS):
        reset_database(EVAL_DB)
        tools = AircraftTools(EVAL_DB)
        bot = SupportChatbot(
            "Aircraft Specification Lookup",
            INSTRUCTIONS,
            tools,
            OllamaModel(MODEL_NAME),
        )

        for message in case["messages"]:
            bot.respond(message)

        waiting = len(waiting_requests(EVAL_DB))
        if passed(case, bot.history, waiting):
            passes += 1

    return passes


if model_is_running():
    total = 0
    print(f"{'case':<22}passes")

    for case in CASES:
        passes = run_case(case)
        total += passes
        print(f"{case['name']:<22}{passes}/{RUNS}")

    print(f"{'total':<22}{total}/{RUNS * len(CASES)}")
else:
    print("The Ollama model did not answer. Start Ollama and try again.")