"""Dialogue manager: conversation state, slot filling, corrections and approval routing.

State is a plain dict (kept in st.session_state by app.py), so this module has no UI dependency.
"""
from matrix_service import available_options, lookup_eligibility, resolve_reference
from nlu import (clean_filler, extract_slots, interpret_confirmation, is_off_topic, is_risky,
                 parse_correction, validate_justification)
from ticket_service import PENDING_STATUS, submit_request

FIELDS = ("application", "role", "justification")
PROMPTS = {
    "application": "What software/application would you like access to?",
    "role": "What is your role?",
    "justification": "Please provide a business justification for requesting this software.",
}
WELCOME = "Hello! Which software/application would you like access to?"
OUT_OF_SCOPE = ("I can help only with software/application access requests. "
                "Please describe the application and role for an access request.")
BAD_JUSTIFICATION = ("That justification is too short or unclear. Please describe the business reason "
                     "for needing this software (a few words are enough).")
RETRY_HINT = "You can say 'change role to ...' or 'change application to ...' to try another combination."


def new_state():
    return {"request_data": {f: None for f in FIELDS}, "current_step": "application",
            "entitlement_status": None, "request_id": None, "submitted": False}


def service_error_message():
    return ("⚠️ The entitlement service is temporarily unavailable. "
            "No request was submitted. Please try again shortly.")


def recheck_entitlement(state, df):
    """Re-run the policy check; any re-check invalidates a previously issued ticket."""
    state["request_id"], state["submitted"] = None, False
    r = state["request_data"]
    if not r["application"] or not r["role"]:
        state["entitlement_status"] = None
        return None
    state["entitlement_status"] = lookup_eligibility(df, r["role"], r["application"])
    return state["entitlement_status"]


def _advance(state, df):
    """Move to the first unanswered step, or run the check and describe the outcome."""
    r = state["request_data"]
    status = recheck_entitlement(state, df)
    for step in FIELDS:
        if not r[step]:
            state["current_step"] = step
            return PROMPTS[step]
    if status == "eligible":
        state["current_step"] = "approval"
        return ("✅ Entitlement check successful.\n\n"
                f"Role: {r['role']}\nApplication: {r['application']}\nJustification: {r['justification']}\n\n"
                "Do you want me to submit the request for manager approval? (yes/no)")
    state["current_step"] = "completed"
    if status == "ineligible":
        return ("❌ Entitlement policy indicates you are not eligible for this software.\n\n" + RETRY_HINT)
    return (f"No entitlement policy found for Role='{r['role']}' and Application='{r['application']}'.\n\n"
            "Access request cannot be auto-approved.\n\n" + RETRY_HINT)


def _unresolved_message(df, column, value, status):
    if status == "ambiguous":
        matches = [o for o in available_options(df, column) if value.lower() in o.lower()]
        return f"Ambiguous {column} reference. Please choose one of: " + ", ".join(matches)
    return (f"That {column} is unavailable or not found. Available {column}s: "
            + ", ".join(available_options(df, column)))


def _correct(state, df, field, value):
    r = state["request_data"]
    old_ticket = state["request_id"] if state["submitted"] else None
    if field == "justification":
        if not validate_justification(value):
            return BAD_JUSTIFICATION
        r["justification"] = value
        ack = "Updated justification."
    else:
        resolved, status = resolve_reference(df, value, field)
        if status != "resolved":
            return _unresolved_message(df, field, value, status)
        r[field] = resolved
        ack = f"Updated {field} to '{resolved}'."
    parts = [ack]
    if old_ticket:
        parts.append(f"The earlier ticket SAR-{old_ticket} no longer applies because the request changed; "
                     "it must be confirmed again.")
    if field in ("application", "role") and r["application"] and r["role"]:
        parts.append("Entitlement policy re-checked.")
    parts.append(_advance(state, df))
    return "\n\n".join(parts)


def _collect(state, df, text):
    """Application/role steps: take every detail the message contains, otherwise resolve the single value."""
    r = state["request_data"]
    slots = extract_slots(text, available_options(df, "application"), available_options(df, "role"))
    if len(slots["applications"]) > 1:
        return ("I found more than one application in your message (" + ", ".join(slots["applications"]) +
                "). Please request one application at a time.")
    if len(slots["roles"]) > 1:
        return "I found more than one role in your message (" + ", ".join(slots["roles"]) + "). Which one is yours?"
    notes = []
    for field, label in (("application", "You need access to '{}'."), ("role", "Your role is '{}'.")):
        found = slots["applications" if field == "application" else "roles"]
        if found:
            value = found[0]
            notes.append((f"Updated {field} to '{value}'." if r[field] and r[field] != value
                          else "Got it. " + label.format(value)))
            r[field] = value
    if slots["justification"] and r["application"] and r["role"]:
        r["justification"] = slots["justification"]
        notes.append("Noted your business justification.")
    if not notes:
        if is_off_topic(text):
            return OUT_OF_SCOPE
        column = state["current_step"]
        resolved, status = resolve_reference(df, clean_filler(text), column)
        if status != "resolved":
            return _unresolved_message(df, column, clean_filler(text), status)
        r[column] = resolved
        notes.append("Got it. " + (f"You need access to '{resolved}'." if column == "application"
                                    else f"Your role is '{resolved}'."))
    return "\n".join(notes) + "\n\n" + _advance(state, df)


def _confirm(state, df, text):
    answer = interpret_confirmation(text)
    if answer == "yes":
        r = state["request_data"]
        ticket = submit_request(r)
        state["request_id"], state["submitted"], state["current_step"] = ticket["id"], True, "completed"
        return ("✅ Request Submitted Successfully\n\n"
                f"Request ID: {ticket['ticket']}\nApplication: {r['application']}\nRole: {r['role']}\n"
                f"Justification: {r['justification']}\n\nStatus: {PENDING_STATUS}\n\n"
                "Next step: your manager reviews the request. If you change an answer later, "
                "this ticket no longer applies and must be confirmed again.")
    if answer == "no":
        state["current_step"] = "completed"
        return ("Request submission cancelled. You can correct an answer (e.g. 'change role to ...') "
                "or type a new application to start another request.")
    return ("Please reply 'yes' to submit the request for manager approval or 'no' to cancel. "
            "You can also correct an answer, e.g. 'change role to ...'.")


def process_input(state, text, df):
    """Handle one user message; mutate state; return the assistant reply."""
    if is_risky(text):
        return OUT_OF_SCOPE
    if df is None:
        state["entitlement_status"] = "service_error"
        return service_error_message()
    field, value = parse_correction(text)
    if field:
        return _correct(state, df, field, value)
    step = state["current_step"]
    if step == "approval":
        return _confirm(state, df, text)
    if step == "completed":                       # a finished conversation: start a fresh request
        state.update(new_state())
        step = "application"
    if step == "justification":
        if not validate_justification(text):
            return BAD_JUSTIFICATION
        state["request_data"]["justification"] = text.strip()
        return _advance(state, df)
    return _collect(state, df, text)
