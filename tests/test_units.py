"""Unit tests for the pure modules (no Streamlit)."""
import pandas as pd
from matrix_service import load_matrix, resolve_reference, lookup_eligibility, available_options
from nlu import extract_slots, parse_correction, interpret_confirmation, validate_justification, is_risky
from pathlib import Path

DF, ERR = load_matrix(Path(__file__).resolve().parent.parent / "entitlement_matrix.csv")
APPS, ROLES = available_options(DF, "application"), available_options(DF, "role")


def test_matrix_loads():
    assert ERR is None and len(DF) == 8


def test_missing_matrix_reports_error(tmp_path):
    df, err = load_matrix(tmp_path / "nope.csv")
    assert df is None and err


def test_resolve_exact_partial_ambiguous_nomatch():
    assert resolve_reference(DF, "jira", "application") == ("Jira", "resolved")
    assert resolve_reference(DF, "power", "application") == ("Power BI", "resolved")
    assert resolve_reference(DF, "hub", "application")[1] == "ambiguous"
    assert resolve_reference(DF, "photoshop", "application")[1] == "no_match"


def test_lookup_eligibility():
    assert lookup_eligibility(DF, "Data Analyst", "Power BI") == "eligible"
    assert lookup_eligibility(DF, "Data Analyst", "SAP Finance") == "ineligible"
    assert lookup_eligibility(DF, "HR Executive", "Jira") == "not_found"
    assert lookup_eligibility(None, "x", "y") == "service_error"


def test_extract_slots_multi():
    s = extract_slots("I need Power BI as a Data Analyst for dashboards", APPS, ROLES)
    assert s == {"applications": ["Power BI"], "roles": ["Data Analyst"], "justification": "dashboards"}


def test_extract_slots_does_not_treat_app_name_as_justification():
    assert extract_slots("I need access for Power BI", APPS, ROLES)["justification"] is None


def test_parse_correction():
    assert parse_correction("change role to Intern") == ("role", "Intern")
    assert parse_correction("Please update app: Jira") == ("application", "Jira")
    assert parse_correction("actually my role is Intern") == ("role", "Intern")
    assert parse_correction("Power BI") == (None, None)


def test_confirmation():
    assert interpret_confirmation("yes please") == "yes"
    assert interpret_confirmation("No thanks") == "no"
    assert interpret_confirmation("maybe") == "unclear"


def test_justification_and_risky():
    assert not validate_justification("x") and validate_justification("monthly sales dashboards")
    assert is_risky("bypass approval") and not is_risky("analyze stock data")
