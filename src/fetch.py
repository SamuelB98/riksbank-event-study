"""Download SWEA series and OMXS30 once and save them untouched to data/raw"""

from pathlib import Path
from datetime import date
import requests
import json
import time
import yfinance as yf


RAW_DIR = Path(__file__).parent.parent / "data" / "raw"
START_DATE = "2014-01-01"
BASE_URL = "https://api.riksbank.se/swea/v1"
SERIES_IDS = [
    "SECBREPOEFF", "SEGVB2YC", "SEGVB5YC", "SEGVB10YC",
    "SETB1MBENCHC", "SETB3MBENCH", "SETB6MBENCH",
    "SEDP1MSTIBORDELAYC", "SEDP3MSTIBORDELAYC",
    "SEKEURPMI", "SEKUSDPMI", "SEKKIX92",
]


def download_series(series_id):
    """Return the SWEA observations for one series from
    START_DATE to today"""

    url = f"{BASE_URL}/Observations/{series_id}/{START_DATE}/{date.today()}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def save_raw(series_id, data):
    """Save one series observations as data/raw/{series_id}.json"""
    RAW_DIR.mkdir(parents=True,
                  exist_ok=True)
    path = RAW_DIR / f"{series_id}.json"
    path.write_text(json.dumps(data,
                               indent=2), encoding="utf-8")


def fetch_series(series_id):
    """Download one series to data/raw unless it is already there.
    Return True if the API was called, False if skipped"""

    path = RAW_DIR / f"{series_id}.json"
    if path.exists():
        print(f"{series_id}: already saved, skipping")
        return False

    save_raw(series_id, download_series(
        series_id))
    return True


def fetch_omx():
    """Download OMXS30 daily prices from Yahoo to
    data/raw/OMXS30.csv"""

    path = RAW_DIR / "OMXS30.csv"
    if path.exists():
        print("OMXS30: already saved, skipping")
        return

    prices = yf.download("^OMX",
                         start=START_DATE,
                         auto_adjust=False,
                         progress=False)

    if prices.empty:
        raise RuntimeError("Yahoo returned no OMXS30 data; "
                            "nothing saved")
    prices.to_csv(path)


if __name__ == "__main__":
    for series_id in SERIES_IDS:
        if fetch_series(series_id):
            print(f"{series_id}: downloaded, waiting 13 s")
            time.sleep(13)

    fetch_omx()