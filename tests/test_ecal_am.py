from __future__ import annotations

import numpy as np

from hadesflow.scripts.pars.hit.ecal_am import get_err, get_median


def test_get_median_and_err_few_events():
    x = np.arange(9, dtype=float)
    assert np.isnan(get_median(x))
    assert np.isnan(get_err(x))

    # NaN entries do not count as events
    x = np.append(x, np.nan)
    assert np.isnan(get_median(x))
    assert np.isnan(get_err(x))


def test_get_median_and_err_enough_events():
    x = np.arange(10, dtype=float)
    assert get_median(x) == 4.5
    assert get_err(x) == np.var(x) / np.sqrt(10)
