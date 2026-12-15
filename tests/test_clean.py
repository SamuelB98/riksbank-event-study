import pandas as pd
import pytest
from clean import build_daily, RAW_DIR, SAMPLE_END


@pytest.fixture
def daily():
    if not (RAW_DIR / "SEGVB2YC.json").exists():
        pytest.skip("raw data missing: run python src/fetch.py first")
    return build_daily()


def test_expected_columns(daily):
    assert list(daily.columns) == ["gov_2y", "eursek",
                                    "tbill_1m",
                                     "tbill_3m",
                                      "stibor_1m", "omxs30",]


def test_dates_sorted_and_unique(daily):
    assert daily.index.is_monotonic_increasing
    assert daily.index.is_unique


def test_sample_ends_at_sample_end(daily):
    assert daily.index.max() == pd.Timestamp(SAMPLE_END)