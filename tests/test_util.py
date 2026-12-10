from __future__ import annotations

from pathlib import Path

import pytest
from dbetto.utils import load_dict
from legenddataflowscripts.workflow import subst_vars

from hadesflow.methods import FileKey
from hadesflow.methods.paths import get_pars_path, tier_dsp_path, tier_path
from hadesflow.methods.patterns import get_pattern_pars, get_pattern_tier
from hadesflow.methods.utils import (
    convert_to_daq_run,
    convert_to_daq_timestamp,
    convert_to_legend_run,
    convert_to_legend_timestamp,
)

PROD = Path("/prod/cycle")
KEY = "char_data-V11947B-th_HS2_top_psa-r001-20230101T123456Z"


@pytest.fixture(scope="module")
def setup():
    config = load_dict(Path(__file__).parents[1] / "templates/default.yaml")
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


def test_filekey():
    key = FileKey("char_data", "V11947B", "c1", "th_HS2_top_psa", "r001", "20230101T123456Z")
    assert key.name == "char_data-V11947B-c1-th_HS2_top_psa-r001-20230101T123456Z"
    assert str(key) == key.name

    key = FileKey.parse_keypart("-char_data-V11947B-c1")
    assert key.name == "char_data-V11947B-c1-*-*-*"
    assert FileKey.parse_keypart("").name == "*-*-*-*-*-*"
    with pytest.raises(ValueError, match="does not match"):
        FileKey.parse_keypart("-a-b-c-d-e-f-g")

    # file names do not contain the campaign
    key = FileKey.get_filekey_from_pattern(KEY)
    assert key.campaign == "*"
    assert key.measurement == "th_HS2_top_psa"

    # DAQ-style run and timestamp are converted to the LEGEND convention
    key = FileKey.get_filekey_from_pattern(
        "char_data-V11947B-th_HS2_top_psa-run0001-230101T123456"
    )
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


def test_full_path_from_filename(setup):
    raw = get_pattern_tier(setup, "raw")
    key = FileKey("char_data", "V11947B", "c1", "th_HS2_top_psa", "r001", "20230101T123456Z")
    raw_file = key.get_path_from_filekey(raw)[0]
    par_files = FileKey.get_full_path_from_filename(raw_file, raw, get_pattern_pars(setup, "dsp"))
    assert par_files == [
        f"{get_pars_path(setup, 'dsp')}/V11947B/c1/th_HS2_top_psa/{KEY}-par_dsp.yaml"
    ]


def test_filekey_no_match(setup):
    pattern = get_pattern_tier(setup, "dsp")
    with pytest.raises(ValueError, match="does not match"):
        FileKey.get_filekey_from_pattern("/some/other/file.lh5", pattern)
    with pytest.raises(ValueError, match="does not match"):
        FileKey.get_filekey_from_pattern("nonsense")


def test_templates_have_same_keys():
    def keys(d, prefix=""):
        out = set()
        for k, v in d.items():
            out.add(prefix + k)
            if isinstance(v, dict):
                out |= keys(v, f"{prefix}{k}.")
        return out

    templates = sorted((Path(__file__).parents[1] / "templates").glob("*.yaml"))
    assert len(templates) > 1
    expected = keys(load_dict(templates[0]))
    for path in templates[1:]:
        assert keys(load_dict(path)) == expected, path.name
