"""Check that the SWEA series IDs in PLAN.md exist and cover the sample"""
import requests

BASE_URL = "https://api.riksbank.se/swea/v1"

WANTED_IDS = [
    "SECBREPOEFF", "SEGVB2YC", "SEGVB5YC",
    "SEGVB10YC", "SETB1MBENCHC", "SETB3MBENCH",
    "SETB6MBENCH", "SEDP1MSTIBORDELAYC",
    "SEDP3MSTIBORDELAYC", "SEKEURPMI", "SEKUSDPMI",
    "SEKKIX92",
]

SAMPLE_START = "2015-01-01"


def main():
    """Print each wanted series' date range, closed status
    and an OK/CHECK flag"""
    response = requests.get(f"{BASE_URL}/Series", timeout=30)
    response.raise_for_status()
    data = response.json()

    series_by_id = {series["seriesId"]: series for series in data}

    for series_id in WANTED_IDS:
        if series_id not in series_by_id:
            print(f"{series_id:<20} MISSING")
            continue
        info = series_by_id[series_id]
        start = info["observationMinDate"]
        end = info["observationMaxDate"]
        closed = info["seriesClosed"]
        ok = start < SAMPLE_START and not closed
        flag = "OK" if ok else "CHECK"
        print(
            f"{series_id:<20} {flag:<6} {start}  {end}  closed={closed}")


if __name__ == "__main__":
    main()
