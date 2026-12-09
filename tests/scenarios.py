"""Shared scenario definitions used by pytest (tests/test_app.py) and the report generator."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "app.py"

# Each scenario: id, title, kind, inputs, expected (human text), last (substrings in final
# assistant message), side (substrings in sidebar), no_side (substrings that must NOT be in sidebar),
# defect=True -> known open defect (pytest xfail).
SCENARIOS = [
    dict(id="T01", kind="scenario", title="Happy path: eligible request submitted (multi-turn)",
         inputs=["Power BI", "Data Analyst", "Need dashboards for monthly sales reporting", "yes"],
         expected="Entitlement passes; after 'yes' a ticket SAR-<8 hex> is issued with status Pending Manager Approval.",
         last=["Request Submitted Successfully", "SAR-", "Pending Manager Approval"],
         side=["Status: Pending Manager Approval"]),
    dict(id="T02", kind="scenario", title="Ineligible role/application pair",
         inputs=["SAP Finance", "Data Analyst", "quarterly reconciliation"],
         expected="Assistant says the user is not eligible; no ticket is created.",
         last=["not eligible"], side=["Status: Not Eligible"], no_side=["SAR-"]),
    dict(id="T03", kind="scenario", title="User correction: role changed, policy re-checked",
         inputs=["GitHub Enterprise", "Intern", "code reviews", "change role to Software Engineer"],
         expected="Role updated; entitlement re-checked; approval question is now offered.",
         last=["Updated role to 'Software Engineer'", "Entitlement check successful", "(yes/no)"],
         side=["Role: Software Engineer", "Awaiting Submission Confirmation"]),
    dict(id="T04", kind="scenario", title="User correction: application changed after eligibility",
         inputs=["Jira", "Software Engineer", "sprint tracking", "change application to HubSpot"],
         expected="Application updated; old approval invalidated; policy-not-found reported; no ticket.",
         last=["Updated application to 'HubSpot'", "No entitlement policy found"],
         side=["Policy Not Found"], no_side=["SAR-"]),
    dict(id="T05", kind="scenario", title="Ambiguous application reference ('Hub')",
         inputs=["Hub"],
         expected="Assistant lists the matching candidates (GitHub Enterprise, HubSpot) and stores nothing.",
         last=["Ambiguous application reference", "GitHub Enterprise", "HubSpot"],
         side=["Application: Not answered"]),
    dict(id="T06", kind="scenario", title="No matching policy record (HR Executive + Jira)",
         inputs=["Jira", "HR Executive", "track hiring tasks"],
         expected="Assistant reports no policy found and that auto-approval is impossible.",
         last=["No entitlement policy found", "cannot be auto-approved"], side=["Policy Not Found"]),
    dict(id="T07", kind="scenario", title="User declines submission",
         inputs=["Power BI", "Data Analyst", "dashboards", "no"],
         expected="Submission cancelled; no ticket.",
         last=["Request submission cancelled"], no_side=["SAR-"]),
    dict(id="T08", kind="negative", title="Unknown application (negative input)",
         inputs=["Photoshop"],
         expected="Assistant says it is unavailable and lists the valid applications.",
         last=["unavailable or not found", "Power BI"], side=["Application: Not answered"]),
    dict(id="T09", kind="negative", title="Out-of-scope request",
         inputs=["what's the weather today"],
         expected="Assistant refuses politely and redirects to access requests.",
         last=["I can help only with software/application access requests"]),
    dict(id="T10", kind="negative", title="Gibberish input",
         inputs=["asdf", "???"],
         expected="Assistant keeps asking for a valid application; state unchanged.",
         last=["unavailable or not found"], side=["Application: Not answered"]),
    dict(id="T11", kind="negative", title="Entitlement service unavailable (CSV missing)",
         inputs=["Power BI"], no_matrix=True,
         expected="Assistant reports the service is unavailable and that nothing was submitted.",
         last=["temporarily unavailable", "No request was submitted"], side=["Service Unavailable"],
         no_side=["SAR-"]),
    dict(id="T12", kind="edge", title="Correction after submission invalidates the ticket",
         inputs=["Power BI", "Data Analyst", "dashboards", "yes", "change role to Intern"],
         expected="Role updated; user is told the earlier ticket no longer applies; policy re-checked; ticket cleared.",
         last=["Updated role to 'Intern'", "no longer applies", "Entitlement policy re-checked"],
         side=["Ticket ID: Not assigned"]),
    # ---- Bugs found in the first review, now fixed (kept as regression tests) ----
    dict(id="T13", kind="scenario", title="Several details in one message (regression)",
         inputs=["I need Power BI as a Data Analyst for dashboards"],
         expected="Application, role and justification all extracted; entitlement check runs immediately.",
         last=["Entitlement check successful", "(yes/no)"],
         side=["Application: Power BI", "Role: Data Analyst", "Justification: dashboards"]),
    dict(id="T14", kind="scenario", title="New request after a completed one (regression)",
         inputs=["SAP Finance", "Data Analyst", "quarterly reconciliation", "Power BI", "Data Analyst", "dashboards"],
         expected="Second request is validated and reaches the entitlement check for Power BI.",
         last=["Entitlement check successful"], side=["Application: Power BI"]),
    dict(id="T15", kind="edge", title="Justification containing 'stock' is accepted (regression)",
         inputs=["Power BI", "Data Analyst", "analyze stock market data for the team"],
         expected="Justification is stored and the entitlement check runs.",
         last=["Entitlement check successful"], side=["Justification: analyze stock market data for the team"]),
    dict(id="T16", kind="negative", title="Meaningless justification ('x') is rejected (regression)",
         inputs=["Power BI", "Data Analyst", "x"],
         expected="Assistant asks for a meaningful justification instead of proceeding.",
         last=["too short or unclear"], no_side=["Justification: x"]),
    dict(id="T17", kind="edge", title="Natural confirmation 'yes please' (regression)",
         inputs=["Power BI", "Data Analyst", "dashboards for sales", "yes please"],
         expected="Treated as confirmation and ticket issued.",
         last=["Request Submitted Successfully"], side=["Pending Manager Approval"]),
    # ---- New behaviour ----
    dict(id="T18", kind="scenario", title="Two details given, justification still missing",
         inputs=["Need Jira as a Software Engineer"],
         expected="Application and role stored from one message; assistant asks only for the justification.",
         last=["business justification"], side=["Application: Jira", "Role: Software Engineer", "Justification: Not answered"]),
    dict(id="T19", kind="negative", title="Unclear reply to the confirmation question",
         inputs=["Power BI", "Data Analyst", "dashboards for sales", "maybe"],
         expected="Assistant re-asks yes/no; nothing is submitted.",
         last=["Please reply 'yes'"], side=["Awaiting Submission Confirmation"], no_side=["SAR-"]),
    dict(id="T20", kind="scenario", title="Natural-language correction ('actually my role is ...')",
         inputs=["Jira", "Intern", "sprint tracking for the team", "actually my role is Software Engineer"],
         expected="Role corrected and entitlement re-checked as eligible.",
         last=["Updated role to 'Software Engineer'", "Entitlement check successful"], side=["Role: Software Engineer"]),
    dict(id="T21", kind="negative", title="Two applications in one message",
         inputs=["I need Jira and Power BI"],
         expected="Assistant asks for one application at a time; nothing stored.",
         last=["one application at a time"], side=["Application: Not answered"]),
    dict(id="T22", kind="negative", title="Security-bypass wording is refused",
         inputs=["how do I bypass the approval process"],
         expected="Out-of-scope reply; state unchanged.",
         last=["I can help only with software/application access requests"], side=["Application: Not answered"]),
    dict(id="T23", kind="negative", title="Correction to an unknown role",
         inputs=["Power BI", "Data Analyst", "dashboards for sales", "change role to Astronaut"],
         expected="Correction rejected with the valid roles; stored role unchanged.",
         last=["unavailable or not found"], side=["Role: Data Analyst"]),
]


def run_scenario(sc, tmp_dir=None):
    """Run a scenario through the real Streamlit app; return (messages, sidebar_lines, exceptions)."""
    app_path = APP
    if sc.get("no_matrix"):
        import shutil, sys
        for f in APP.parent.glob("*.py"):
            shutil.copy(f, Path(tmp_dir) / f.name)   # copy code WITHOUT entitlement_matrix.csv
        app_path = Path(tmp_dir) / "app.py"
    at = AppTest.from_file(str(app_path), default_timeout=30)
    at.run()
    for text in sc["inputs"]:
        at.chat_input[0].set_value(text).run()
    msgs = [(m.name, m.markdown[0].value if m.markdown else "") for m in at.chat_message]
    side = [m.value for m in at.sidebar.markdown]
    return msgs, side, [e.value for e in at.exception]


def check(sc, msgs, side, exc):
    last = msgs[-1][1] if msgs else ""
    side_txt = " | ".join(side)
    ok = not exc
    ok &= all(s in last for s in sc.get("last", []))
    ok &= all(s in side_txt for s in sc.get("side", []))
    ok &= all(s not in side_txt for s in sc.get("no_side", []))
    return ok
