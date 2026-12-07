"""Compute market moves on Riksbank decision days."""

import numpy as np
import pandas as pd
from clean import ROOT, PROCESSED_DIR


RATE_COLUMNS = ["gov_2y", "tbill_1m"]
PRICE_COLUMNS = ["eursek", "omxs30"]


def load_inputs():
    """Return (daily, decisions) as DataFrames with
    real dates"""

    daily = pd.read_csv(PROCESSED_DIR / "daily.csv",
                        index_col="date",
                        parse_dates=True)
    decisions = pd.read_csv(ROOT / "data" / "decisions.csv",
                            parse_dates=["date"])

    return daily, decisions


def daily_changes(daily):
    """Return day-on-day changes: bp for rates
    100*log return for prices"""

    changes = {}
    for col in RATE_COLUMNS:
        changes[f"{col}_bp"] = daily[col].dropna().diff() * 100
    for col in PRICE_COLUMNS:
        changes[f"{col}_ret"] = 100 * np.log(daily[col].dropna()).diff()

    return pd.DataFrame(changes)


def event_table(changes, decisions):
    """Return one row per deicisio with the market
    moves on that day"""

    events = decisions.set_index(
        "date").join(changes, how="left")

    return events.rename(columns={"tbill_1m_bp": "surprise_bp"})


if __name__ == "__main__":
    daily, decisions = load_inputs()
    events = event_table(daily_changes(daily), decisions)
    print(events[["change_pp", "surprise_bp", "gov_2y_bp", "eursek_ret", "omxs30_ret"]].head(8))
    print(len(events), events.isna().sum().to_dict())
    print(daily.loc["2016-02-05":"2016-02-15"])
    print(daily.loc["2015-02-06":"2015-02-16"])
