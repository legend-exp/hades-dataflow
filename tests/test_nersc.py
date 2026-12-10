from __future__ import annotations

from pathlib import Path

from hadesflow.methods.nersc import (
    copy_from_scratch,
    dvs_ro,
    mkdir_on_scratch,
    on_scratch,
)

OUT = "/prod/generated/tier/dsp/V11947B/c1/bkg/file.lh5"
CFS = "/global/cfs/cdirs/m2676/prod/file.lh5"


def test_disabled():
    for config in (
        {},
        {"nersc": None},
        {"nersc": {}},
        {"nersc": {"dvs_ro": False, "scratch": False}},
    ):
        assert dvs_ro(config, CFS) == CFS
        assert dvs_ro(config, [CFS]) == [CFS]
        assert on_scratch(config, OUT, "run") == OUT
        assert mkdir_on_scratch(config, OUT, "run") == ""
        assert copy_from_scratch(config, OUT, "run") == ""


def test_dvs_ro():
    config = {"nersc": {"dvs_ro": True}}
    ro = "/dvs_ro/cfs/cdirs/m2676/prod/file.lh5"

    assert dvs_ro(config, CFS) == ro
    assert dvs_ro(config, Path(CFS)) == ro
    assert dvs_ro(config, [CFS, OUT]) == [ro, OUT]
    assert dvs_ro(config, "/pscratch/global/file.lh5") == "/pscratch/global/file.lh5"


def test_scratch_enabled(tmp_path):
    config = {"nersc": {"scratch": str(tmp_path / "my scratch")}}
    scratch_path = tmp_path / "my scratch/run/prod/generated/tier/dsp/V11947B/c1/bkg/file.lh5"

    assert on_scratch(config, OUT, "run") == str(scratch_path)
    assert not scratch_path.parent.exists()

    assert mkdir_on_scratch(config, OUT, "run") == f"mkdir -p '{scratch_path.parent}' && "

    assert copy_from_scratch(config, OUT, "run") == (
        f" && cp -v '{scratch_path}' {OUT} && rm -f '{scratch_path}'"
    )
