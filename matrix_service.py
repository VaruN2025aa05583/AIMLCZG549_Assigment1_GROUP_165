"""Mock entitlement service: loads the CSV matrix and answers lookups.

Pure functions (no Streamlit) so they can be unit-tested.
"""
import pandas as pd

REQUIRED_COLUMNS = {"role", "application", "eligible"}


def load_matrix(path):
    """Return (DataFrame, None) on success or (None, error_message) on failure."""
    try:
        df = pd.read_csv(path)
        if not REQUIRED_COLUMNS.issubset(df.columns):
            raise ValueError("Entitlement matrix is missing required columns")
        df = df.dropna(subset=sorted(REQUIRED_COLUMNS))
        return df, None
    except Exception as exc:  # missing file, bad CSV, wrong columns ...
        return None, str(exc)


def available_options(df, column):
    """Sorted unique values of a column ('role' or 'application')."""
    if df is None:
        return []
    return sorted({str(item).strip() for item in df[column].dropna()})


def resolve_reference(df, value, column):
    """Resolve free text to one matrix value.

    Returns (match_or_None, status) where status is one of
    resolved | ambiguous | no_match | service_error.
    """
    if df is None:
        return None, "service_error"
    text = str(value).strip().lower()
    if not text:
        return None, "no_match"
    options = available_options(df, column)
    exact = [o for o in options if o.lower() == text]
    if len(exact) == 1:
        return exact[0], "resolved"
    partial = [o for o in options if text in o.lower()]
    if len(partial) == 1:
        return partial[0], "resolved"
    if len(partial) > 1:
        return None, "ambiguous"
    return None, "no_match"


def lookup_eligibility(df, role, application):
    """Return eligible | ineligible | not_found | service_error for a (role, application) pair."""
    if df is None:
        return "service_error"
    row = df[(df["role"].str.lower() == role.lower()) & (df["application"].str.lower() == application.lower())]
    if row.empty:
        return "not_found"
    return "eligible" if str(row.iloc[0]["eligible"]).strip().lower() == "yes" else "ineligible"
