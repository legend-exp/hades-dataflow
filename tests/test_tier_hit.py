from __future__ import annotations

import subprocess
import sys

import lgdo
import numpy as np
from dbetto import Props
from lh5 import read, write


def test_build_hit_uses_calibration_pars(tmp_path):
    dsp = tmp_path / "dsp.lh5"
    hit = tmp_path / "hit.lh5"
    write(lgdo.Table(col_dict={"cuspEmax": lgdo.Array(np.array([1.0, 2.0, 3.0]))}), "dsp", dsp)

    # the static config has no calibration constant, only the pars file does
    config = {
        "outputs": ["cuspEmax", "energy"],
        "operations": {"energy": {"expression": "a * cuspEmax"}},
    }
    pars = {"pars": {"operations": {"energy": {"parameters": {"a": 10.0}}}}}
    Props.write_to(tmp_path / "config.yaml", config)
    Props.write_to(tmp_path / "pars.yaml", pars)
    Props.write_to(tmp_path / "log.yaml", {"version": 1})

    code = "from hadesflow.scripts.tier.hit import build_hit_hades; build_hit_hades()"
    subprocess.run(
        [
            sys.executable, "-c", code,
            "--config", str(tmp_path / "config.yaml"),
            "--pars", str(tmp_path / "pars.yaml"),
            "--log-config", str(tmp_path / "log.yaml"),
            "--log", str(tmp_path / "hit.log"),
            "--input", str(dsp),
            "--output", str(hit),
        ],
        check=True,
    )  # fmt: skip

    np.testing.assert_allclose(read("hit/energy", hit).view_as("np"), [10.0, 20.0, 30.0])
