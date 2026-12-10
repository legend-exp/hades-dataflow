from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from dbetto.utils import load_dict
from legenddataflowscripts.workflow import subst_vars

from hadesflow.methods.patterns import get_pattern_tier
from hadesflow.scripts.flow.build_filelist import (
    build_filelist,
    get_filelist,
    get_ignored_keys,
    get_keys,
)

MEAS = "th_HS2_top_psa"
STAMPS = ["240328T104237", "240328T114237"]
KEYS = [f"char_data-V11947B-{MEAS}-r001-20{s[:6]}T{s[7:]}Z" for s in STAMPS]


@pytest.fixture
def setup(tmp_path):
    config = load_dict(Path(__file__).parents[1] / "templates/default.yaml")
    subst_vars(config, var_values={"_": str(tmp_path)})
    daq = tmp_path / "daq/V11947B/c1" / MEAS
    daq.mkdir(parents=True)
    for stamp in STAMPS:
        (daq / f"char_data-V11947B-{MEAS}-run0001-{stamp}.fcio").touch()
    return config


def filelist(setup, tier, ignore=None):
    search = get_pattern_tier(setup, "daq", check_in_cycle=False)
    return build_filelist(setup, get_keys("-char_data-V11947B-c1"), search, tier, ignore)


def test_get_keys_wildcard_run_is_not_duplicated():
    assert len(get_keys("-char_data-V11947B-c1")) == 1
    # a concrete run is also searched with its DAQ name
    runs = [k.run for k in get_keys("-char_data-V11947B-c1-th_HS2_top_psa-r001")]
    assert runs == ["r001", "run0001"]
    # and a concrete timestamp with its DAQ format
    keys = get_keys(f"-char_data-V11947B-c1-{MEAS}-r001-20240328T104237Z")
    assert [(k.run, k.timestamp) for k in keys] == [
        ("r001", "20240328T104237Z"),
        ("run0001", "240328T104237"),
    ]


@pytest.mark.parametrize("tier", ["daq", "raw"])
def test_build_filelist_lists_each_file_once(setup, tier):
    files = filelist(setup, tier)

    assert len(files) == len(STAMPS)
    assert files == sorted(set(files))
    assert all(Path(f).name.startswith("char_data-V11947B-") for f in files)


@pytest.mark.parametrize(("tier", "n_left"), [("raw", 1), ("dsp", 0)])
def test_build_filelist_ignore_keys_dict(setup, tier, n_left):
    ignore = {"removed": [KEYS[0]], "unprocessable": [KEYS[1]]}

    # the raw tier only uses the unprocessable section
    assert len(filelist(setup, tier, ignore)) == n_left
    # the input is not modified
    assert ignore == {"removed": [KEYS[0]], "unprocessable": [KEYS[1]]}


@pytest.mark.parametrize("ignore", [None, []])
def test_build_filelist_no_ignore_keys(setup, ignore):
    assert len(filelist(setup, "raw", ignore)) == len(STAMPS)


def test_build_filelist_ignore_keys_list(setup, tmp_path):
    keylist = tmp_path / "ignore.keylist"
    keylist.write_text(f"{KEYS[0]}  # bad file\n\n")
    ignore = get_ignored_keys(keylist)
    assert isinstance(ignore, list)

    assert len(filelist(setup, "raw", ignore)) == 1


@pytest.mark.parametrize(
    ("label", "n_files"),
    [
        ("all", 2),
        ("all-char_data-V11947B-c1", 2),
        ("all-char_data-V11947B-c1-bkg", 0),
        (f"all-char_data-V11947B-c1-{MEAS}-r001", 2),
        (f"all-char_data-V11947B-c1-{MEAS}-r001-20240328T104237Z", 1),
    ],
)
def test_get_filelist_label(setup, label, n_files):
    search = get_pattern_tier(setup, "daq", check_in_cycle=False)
    wildcards = SimpleNamespace(label=label, tier="raw")
    assert len(get_filelist(wildcards, setup, search)) == n_files


def test_get_filelist_label_too_long(setup):
    search = get_pattern_tier(setup, "daq", check_in_cycle=False)
    wildcards = SimpleNamespace(label="all-a-b-c-d-e-f-g", tier="raw")
    with pytest.raises(ValueError, match="does not match"):
        get_filelist(wildcards, setup, search)
