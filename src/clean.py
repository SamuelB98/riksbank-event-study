"""Read the raw downloads and build one daily table
in data/processed"""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
SWEA_COLUMNS = {"SEGVB2YC": "gov_2y",
                "SEKEURPMI": "eursek",
                "SETB1MBENCHC": "tbill_1m",
                "SETB3MBENCH": "tbill_3m",
                "SEDP1MSTIBORDELAYC": "stibor_1m"}
SAMPLE_END = "2026-12-04"

def load_swea(series_id, column):
    """Return one SWEA series from data/raw as a Series
    indexed by date."""

    df = pd.read_json(RAW_DIR / f"{series_id}.json")

    df["date"] = pd.to_datetime(
        df["date"])
    return df.set_index("date")["value"].rename(column)


def load_omx():
    """Return the OMXS30 close from data/raw as a Series
    indexed by date"""

    df = pd.read_csv(RAW_DIR / "OMXS30.csv",
                     skiprows=[1, 2],
                     index_col=0,
                     parse_dates=True)

    df.index.name = "date"
    return df["Close"].rename("omxs30")


def build_daily():
    """Return one table: a column per market, a row
    per date"""

    columns = [load_swea(series_id, name)
               for series_id, name in SWEA_COLUMNS.items()]
    columns.append(load_omx())
    return pd.concat(columns,
                     axis=1).sort_index().loc[:SAMPLE_END]


def save_daily(daily):
    """Save the daily table as data/processed/daily.csv"""

    PROCESSED_DIR.mkdir(parents=True,
                        exist_ok=True)
    daily.to_csv(PROCESSED_DIR / "daily.csv")


if __name__ == "__main__":
    daily = build_daily()
    save_daily(daily)
    print(f"Saved {len(daily)} rows to {PROCESSED_DIR / 'daily.csv'}")

