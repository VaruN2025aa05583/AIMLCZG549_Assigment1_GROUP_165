# Software Access Request Assistant (Group 165)

Conversational AI (S1-26_AIMLCZG521) - Assignment 1, Phase I.
A task-oriented assistant that collects an application, role and business justification
(in one message or several), checks a mock entitlement matrix, confirms with the user and
issues a mock ticket with status "Pending Manager Approval". Rule-based; no LLM, no credentials.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
Tested with Python 3.12.3, streamlit 1.68.0, pandas 3.0.6, pytest 9.2.0. No `.env` file is required.

## Run
```bash
streamlit run app.py
```
Try: `I need Power BI as a Data Analyst for dashboards` -> `yes`, then `change role to Intern`.

## Test
```bash
pytest -v
```
23 end-to-end scenarios (Streamlit AppTest) and 9 unit tests.

## Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit UI and sidebar |
| `dialogue.py` | State, slot filling, corrections, confirmation, approval routing |
| `nlu.py` | Slot extraction, correction parsing, scope and confirmation rules |
| `matrix_service.py` | CSV loading, value validation, eligibility lookup |
| `ticket_service.py` | Mock ticket creation (simulated write) |
| `entitlement_matrix.csv` | Synthetic matrix (role, application, eligible) |
| `tests/` | `scenarios.py`, `test_app.py`, `test_units.py` |

## Phase I snapshot
```bash
git tag assignment-1 && git push origin assignment-1
```
