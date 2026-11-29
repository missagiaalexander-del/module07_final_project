# main.py
# Author: Alexander R. Missagia

from agent import SupportChatbot
from database import (
    all_leads,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import AircraftTools


def main():
    """Run the aircraft lookup assistant and staff review."""

    # Initialize the database
    create_tables(DB_FILE)

    # Configure the AI model and offline fallback
    model = FallbackModel(
        OllamaModel(MODEL_NAME),
        KeywordModel(),
    )

    # Create the aircraft assistant
    bot = SupportChatbot(
        "Aircraft Specification Lookup",
        INSTRUCTIONS,
        AircraftTools(DB_FILE),
        model,
    )

    # Start the customer conversation
    print("Welcome to Aircraft Specification Lookup!")
    print("Type a message, or type 'quit' to stop.\n")

    while True:
        user_message = input("You: ").strip()

        if user_message.lower() == "quit":
            break

        if not user_message:
            continue

        reply = bot.respond(user_message)
        print(f"\n{bot.name}: {reply}\n")

    print(f"\nMessages in this conversation: {len(bot.history)}")

    # Staff approval workflow
    print("\n--- Staff Review ---")

    requests = waiting_requests(DB_FILE)

    if not requests:
        print("No requests waiting for approval.")

    for request in requests:
        number = request["number"]

        print(
            f"\nRequest {number}: "
            f"Lead {request['lead_id']} "
            f"to status '{request['new_status']}'"
        )

        answer = input("Approve? yes / no / skip: ").strip().lower()

        if answer == "yes":
            print(approve_request(DB_FILE, number))
        elif answer == "no":
            print(reject_request(DB_FILE, number))
        else:
            print(f"Request {number} remains waiting.")

    # Display current lead statuses
    print("\n--- Current Lead Statuses ---")

    for lead in all_leads(DB_FILE):
        print(f"{lead['lead_id']}: {lead['status']}")

    print("\nApplication closed.")


if __name__ == "__main__":
    main()
