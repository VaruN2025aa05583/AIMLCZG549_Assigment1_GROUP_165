"""End-to-end tests: drive the real Streamlit app headlessly (streamlit.testing.v1.AppTest).

Run:  pytest -v
"""
import pytest
from scenarios import SCENARIOS, run_scenario, check


@pytest.mark.parametrize("sc", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_scenario(sc, tmp_path):
    msgs, side, exc = run_scenario(sc, tmp_path)
    assert check(sc, msgs, side, exc), f"{sc['id']} failed\nMessages: {msgs}\nSidebar: {side}"
