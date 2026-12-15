"""Regress market moves on the monetary policy surprise."""

import pandas as pd
import statsmodels.api as sm
from clean import PROCESSED_DIR

OUTCOMES = ["gov_2y_bp", "eursek_ret", "omxs30_ret"]

# Decisions where the 3M T-bill has a one-day spike that reverses
# the next day (see README, "Surprise measure"). Dropped in the
# robustness check.
SPIKE_DATES = pd.to_datetime(["2024-02-01", "2024-03-27"])


def load_events():
    """Return the event table from data/processed,
    indexed by date"""

    return pd.read_csv(PROCESSED_DIR / "events.csv",
                       index_col="date", parse_dates=True)


def run_regression(events, outcome):
    """Return the OLS fit of one market move on
    surprise_bp, with HC1 SEs"""

    data = events[[outcome,
                   "surprise_bp"]].dropna()
    X = sm.add_constant(
        data["surprise_bp"])
    return sm.OLS(data[outcome],
                  X).fit(cov_type="HC1")


def summarise(result):
    """Return beta, robust SE, 95% CI,
    R-squared and N of one fit"""

    low, high = result.conf_int().loc["surprise_bp"]
    return {"beta": result.params["surprise_bp"],
            "se": result.bse["surprise_bp"],
            "ci_low": low, "ci_high": high,
            "r2": result.rsquared, "n": int(result.nobs)}


def results_table(events):
    """Return one row per market: beta, robust SE, 95% CI,
    R-squared, N"""

    rows = {outcome: summarise(
        run_regression(events, outcome))
        for outcome in OUTCOMES}

    return pd.DataFrame.from_dict(rows, orient="index")


if __name__ == "__main__":
    events = load_events()
    print(results_table(events).round(3))

