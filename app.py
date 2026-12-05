"""Streamlit interface for the aircraft specification lookup assistant."""

import streamlit as st

from agent import SupportChatbot
from database import (
    all_aircraft,
    all_leads,
    approve_request,
    create_tables,
    leads_by_status,
    reject_request,
    set_lead_max_price,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import AircraftTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Build the model selected in the sidebar."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Render chat text while keeping dollar amounts out of math markup."""
    st.markdown(text.replace("$", r"\$"))


create_tables(DB_FILE)
st.set_page_config(page_title="Aircraft Data Assistant", layout="wide")
st.title("Aircraft Specification Lookup")

choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "The course model falls back to keyword rules if Ollama is unavailable. "
    "Keyword rules can look up aircraft but cannot file a status-change request."
)

if "bot" not in st.session_state:
    tools = AircraftTools(DB_FILE)
    st.session_state.bot = SupportChatbot(
        "Aircraft Specification Lookup",
        INSTRUCTIONS,
        tools,
        KeywordModel(),
    )

bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    user_message = st.chat_input(
        "Ask about an aircraft, its specifications, or a lead-status change"
    )
    if user_message:
        with st.spinner("The assistant is thinking..."):
            bot.respond(user_message)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)
    if waiting == []:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([5, 1, 1])
        text_col.text(
            f"Request {number}: lead {request['lead_id']} "
            f"to status {request['new_status']}"
        )
        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()
        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Aircraft records")
    st.dataframe(all_aircraft(DB_FILE))

    st.subheader("Leads")

    st.subheader("Leads")
    st.dataframe(all_leads(DB_FILE))

    st.subheader("Leads by status")
    st.dataframe(leads_by_status(DB_FILE))

    st.subheader("Update a lead's maximum budget")
    lead_ids = [lead["lead_id"] for lead in all_leads(DB_FILE)]
    with st.form("lead_budget"):
        lead_id = st.selectbox("Lead", lead_ids)
        max_price = st.number_input(
            "New maximum budget (USD)",
            min_value=0,
            step=100_000,
        )
        if st.form_submit_button("Save budget"):
            set_lead_max_price(DB_FILE, lead_id, int(max_price))
            st.session_state.notice = (
                f"Lead {lead_id}'s maximum budget is now ${int(max_price):,}."
            )
            st.rerun()

st.caption("Course demo: the Staff tab is not protected by staff sign-in.")
