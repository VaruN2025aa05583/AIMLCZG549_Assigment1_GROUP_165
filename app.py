"""Software Access Request Assistant - Streamlit UI (Group 165).

Run with:  streamlit run app.py
"""
from pathlib import Path

import streamlit as st

from dialogue import WELCOME, new_state, process_input
from matrix_service import load_matrix

MATRIX_PATH = Path(__file__).resolve().parent / "entitlement_matrix.csv"
df, matrix_error = load_matrix(MATRIX_PATH)


def status_label(state):
    if state["submitted"]:
        return "Pending Manager Approval"
    if state["current_step"] == "approval":
        return "Awaiting Submission Confirmation"
    return {"eligible": "Entitlement Approved", "ineligible": "Not Eligible", "not_found": "Policy Not Found",
            "service_error": "Service Unavailable"}.get(state["entitlement_status"], "In Progress")


if "messages" not in st.session_state:
    st.session_state.messages = []
if "state" not in st.session_state:
    st.session_state.state = new_state()
state = st.session_state.state

st.set_page_config(page_title="Software Access Request Assistant")
st.title("💻 Software Access Request Assistant")
st.write("Request software/application access. The assistant checks entitlement policies and routes approvals.")

with st.sidebar:
    st.subheader("Current Request")
    request = state["request_data"]
    st.write(f"Application: {request['application'] or 'Not answered'}")
    st.write(f"Role: {request['role'] or 'Not answered'}")
    st.write(f"Justification: {request['justification'] or 'Not answered'}")
    st.write(f"Status: {status_label(state)}")
    ticket_id = state["request_id"]
    st.write(f"Ticket ID: {('SAR-' + ticket_id) if ticket_id else 'Not assigned'}")
    if st.button("Start a new request"):
        st.session_state.state = new_state()
        st.session_state.messages = []
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if not st.session_state.messages:
    st.session_state.messages.append({"role": "assistant", "content": WELCOME})
    st.rerun()

user_input = st.chat_input("Type here... (you can say 'change role to ...' to correct an earlier answer)")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    reply = process_input(state, user_input, df)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()
