"""Check that the SWEA series IDs listed in PLAN.md exist in 
the Riksbank API"""
import requests

BASE_URL = "https://api.riksbank.se/swea/v1"

WANTED_IDS = [
    "SECBREPOEFF", "SEGVB2YC", "SEGVB5YC",
    "SEGVB10YC", "SETB1MBENCHC", "SETB3MBENCH",
    "SETB6MBENCH", "SEDP1MSTIBORDELAYC",
    "SEDP3MSTIBORDELAYC", "SEKEURPMI", "SEKUSDPMI",
]


def main():
    """Print whether each ID in WANTED_IDS exists in the
    SWEA API."""

    response = requests.get(f'{BASE_URL}/Series', timeout=30)
    response.raise_for_status()
    data = response.json()

    available_ids = {series["seriesId"] for series in data}

    for series_id in WANTED_IDS:
        status = "found" if series_id in available_ids else "MISSING"
        print(f"{series_id:<20} {status}")


if __name__ == "__main__":
    main()
