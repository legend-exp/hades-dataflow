from __future__ import annotations

from pathlib import Path

import pytest
from dbetto.utils import load_dict
from legenddataflowscripts.workflow import subst_vars

from hadesflow.methods import FileKey, ProcessingFileKey
from hadesflow.methods.paths import tier_dsp_path, tier_path
from hadesflow.methods.patterns import get_pattern_tier
from hadesflow.methods.utils import (
    convert_to_daq_run,
    convert_to_daq_timestamp,
    convert_to_legend_run,
    convert_to_legend_timestamp,
    run_splitter,
)

PROD = Path("/prod/cycle")
KEY = "char_data-V11947B-th_HS2_top_psa-r001-20230101T123456Z"


@pytest.fixture(scope="module")
def setup():
    config = load_dict(Path(__file__).parents[1] / "dataflow-config.yaml")
    subst_vars(config, var_values={"_": str(PROD)})
    return config


def test_paths(setup):
    assert tier_path(setup) == str(PROD / "generated/tier")
    assert tier_dsp_path(setup) == str(PROD / "generated/tier/dsp")


def test_timestamp_and_run_conversion():
    assert convert_to_daq_timestamp("20230101T123456Z") == "230101T123456"
    assert convert_to_legend_timestamp("230101T123456") == "20230101T123456Z"
    assert convert_to_daq_run("r001") == "run0001"
    assert convert_to_legend_run("run0001") == "r001"


def test_run_splitter():
    files = [
        f"/data/char_data-V11947B-th_HS2_top_psa-{run}-{ts}.lh5"
        for run, ts in [
            ("r001", "20230101T123456Z"),
            ("r002", "20230102T123456Z"),
            ("r001", "20230103T123456Z"),
        ]
    ]
    assert run_splitter(files) == [[files[0], files[2]], [files[1]]]


def test_filekey():
    key = FileKey("char_data", "V11947B", "c1", "th_HS2_top_psa", "r001", "20230101T123456Z")
    assert key.name == "char_data-V11947B-c1-th_HS2_top_psa-r001-20230101T123456Z"
    assert str(key) == key.name
    assert key._list() == list(key)
    assert key.get_unix_timestamp() == 1672576496.0

    key = FileKey.parse_keypart("-char_data-V11947B-c1")
    assert key.name == "char_data-V11947B-c1-*-*-*"
    assert FileKey.parse_keypart("").name == "*-*-*-*-*-*"
    with pytest.raises(ValueError, match="does not match"):
        FileKey.parse_keypart("-a-b-c-d-e-f-g")

    # file names do not contain the campaign
    key = FileKey.from_string(KEY)
    assert key.campaign == "*"
    assert key.measurement == "th_HS2_top_psa"

    # DAQ-style run and timestamp are converted to the LEGEND convention
    key = FileKey.from_string("char_data-V11947B-th_HS2_top_psa-run0001-230101T123456")
    assert (key.run, key.timestamp) == ("r001", "20230101T123456Z")

    # fields missing in the pattern are left as wildcards
    key = FileKey.get_filekey_from_pattern(
        "char_data-V11947B-bkg.txt", "{experiment}-{detector}-{measurement}.txt"
    )
    assert key.name == "char_data-V11947B-*-bkg-*-*"


def test_filekey_paths(setup):
    pattern = get_pattern_tier(setup, "dsp")
    key = FileKey("char_data", "V11947B", "c1", "th_HS2_top_psa", "r001", "20230101T123456Z")

    path = key.get_path_from_filekey(pattern)[0]
    assert path == f"{tier_dsp_path(setup)}/V11947B/c1/th_HS2_top_psa/{KEY}-tier_dsp.lh5"
    assert FileKey.get_filekey_from_pattern(path, pattern) == key


def test_pattern_outside_cycle(setup):
    setup = {**setup, "paths": {**setup["paths"], "tier_dsp": "/elsewhere/dsp"}}
    assert str(get_pattern_tier(setup, "dsp")).startswith("/tmp/")
    assert str(get_pattern_tier(setup, "dsp", check_in_cycle=False)).startswith("/elsewhere/dsp")


def test_processing_filekey():
    key = ProcessingFileKey.get_filekey_from_pattern(f"{KEY}-par_dsp_eopt")
    assert (key.processing_type, key.tier, key.identifier) == ("par", "dsp", "eopt")
    assert key.processing_step == "par_dsp_eopt"
    assert key.name == "char_data-V11947B-*-th_HS2_top_psa-r001-20230101T123456Z-par_dsp_eopt"


def test_filekey_no_match(setup):
    pattern = get_pattern_tier(setup, "dsp")
    with pytest.raises(ValueError, match="does not match"):
        FileKey.get_filekey_from_pattern("/some/other/file.lh5", pattern)
    with pytest.raises(ValueError, match="does not match"):
        FileKey.from_string("nonsense")
