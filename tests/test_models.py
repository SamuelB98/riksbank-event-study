import pandas as pd
import pytest
from models import run_regression


def test_run_regression_known_line():
    events = pd.DataFrame({"surprise_bp":
                           [-10.0, 0.0, 5.0, 20.0, None],
                           "gov_2y_bp": [-4.0, 1.0, 3.5, 11.0, 2.0]})

    result = run_regression(events,
                             "gov_2y_bp")
    assert result.params["surprise_bp"] == pytest.approx(0.5)
    assert result.nobs == 4


    