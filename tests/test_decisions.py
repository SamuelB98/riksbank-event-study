import pandas as pd
from pathlib import Path
import pytest


CSV_PATH = Path(__file__).parent.parent / "data" / "decisions.csv"

@pytest.fixture
def decisions():
    return pd.read_csv(CSV_PATH,
                       parse_dates=["date"])


def test_csv_loads(decisions):
    assert len(decisions) > 0


def test_dates_in_order(decisions):
    assert decisions["date"].is_monotonic_increasing


def test_no_duplicate_dates(decisions):
    assert not decisions["date"].duplicated().any()


def test_all_weekdays(decisions):
    assert (decisions["date"].dt.day_of_week < 5).all()


def test_rate_chain_unbroken(decisions):
    previous_new = decisions["new_rate"].shift(1)
    assert (decisions["old_rate"] == previous_new).iloc[1:].all()


def test_change_matches_rates(decisions):
    computed = decisions["new_rate"] - decisions["old_rate"]
    assert (computed.round(2) == decisions["change_pp"]).all()


