import numpy as np
import pandas as pd
import pytest
from events import daily_changes, decision_day_volatility


@pytest.fixture
def daily():
    rates = [2.00, 2.10, 2.05]
    prices = [100.0, 110.0, 99.0]
    dates = pd.to_datetime(["2024-01-02",
                            "2024-01-03",
                            "2024-01-04"])
    return pd.DataFrame({"gov_2y": rates, 
                         "tbill_1m": rates, 
                         "tbill_3m": rates,
                         "stibor_1m": rates,
                         "eursek": prices,
                         "omxs30": prices,},
                         index=dates)


def test_rate_change_in_bp(daily):
    changes = daily_changes(daily)
    assert np.isnan(
        changes["gov_2y_bp"].iloc[0])

    assert changes["gov_2y_bp"].iloc[1:].tolist() == pytest.approx([10.0, -5.0])


def test_price_return_in_percent(daily):
    changes = daily_changes(daily)
    expected = [100 * np.log(110 /100),
                100 * np.log(99 /110 )]
    assert np.isnan(
        changes["eursek_ret"].iloc[0])
    assert changes["eursek_ret"].iloc[1:].tolist() == pytest.approx(expected)


def test_change_skips_missing_day(daily):
    daily.loc["2024-01-03", "gov_2y"] = np.nan
    changes = daily_changes(daily)

    assert np.isnan(changes.loc["2024-01-03",
                                "gov_2y_bp"])

    assert changes.loc["2024-01-04",
                       "gov_2y_bp"] == pytest.approx(5)


def test_decision_day_volatility():
    dates = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03",
                            "2024-01-04", "2024-01-05"])
    changes = pd.DataFrame({"gov_2y_bp": [99.0, 3.0, 1.0, -1.0, -3.0]}, index=dates)
    decisions = pd.DataFrame({"date": pd.to_datetime(["2024-01-02", "2024-01-05"])})
    result = decision_day_volatility(changes, decisions)
    assert result.loc["gov_2y_bp", "decisions"] == pytest.approx(np.sqrt(18))
    assert result.loc["gov_2y_bp", "other"] == pytest.approx(np.sqrt(2))