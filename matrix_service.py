
"""Mock entitlement service: loads the CSV matrix and answers lookups."""

import pandas as pd

REQUIRED_COLUMNS = {"role", "application", "eligible"}


def load_matrix(path):
    """Load entitlement CSV."""
    try:
        df = pd.read_csv(path)

        if not REQUIRED_COLUMNS.issubset(df.columns):
            raise ValueError("Entitlement matrix is missing required columns")

        df = df.dropna(subset=sorted(REQUIRED_COLUMNS))
        return df, None

    except Exception as exc:
        return None, str(exc)


def available_options(df, column):
    """Return sorted unique values."""
    if df is None:
        return []

    return sorted({
        str(item).strip()
        for item in df[column].dropna()
    })


def resolve_reference(df, value, column):
    """Resolve free text to a matrix value."""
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
    """Check eligibility for a role and application."""
    if df is None:
        return "service_error"

    row = df[
        (df["role"].str.lower() == role.lower()) &
        (df["application"].str.lower() == application.lower())
    ]

    if row.empty:
        return "not_found"

    eligible = str(row.iloc[0]["eligible"]).strip().lower()

    return "eligible" if eligible == "yes" else "ineligible"
