from __future__ import annotations

from hadesflow.methods.scratch import copy_from_scratch, mkdir_on_scratch, on_scratch

OUT = "/prod/generated/tier/dsp/V11947B/c1/bkg/file.lh5"


def test_scratch_disabled():
    for config in ({}, {"scratch": None}, {"scratch": False}):
        assert on_scratch(config, OUT, "run") == OUT
        assert mkdir_on_scratch(config, OUT, "run") == ""
        assert copy_from_scratch(config, OUT, "run") == ""


def test_scratch_enabled(tmp_path):
    config = {"scratch": str(tmp_path / "my scratch")}
    scratch_path = tmp_path / "my scratch/run/prod/generated/tier/dsp/V11947B/c1/bkg/file.lh5"

    assert on_scratch(config, OUT, "run") == str(scratch_path)
    assert not scratch_path.parent.exists()

    assert mkdir_on_scratch(config, OUT, "run") == f"mkdir -p '{scratch_path.parent}' && "

    assert copy_from_scratch(config, OUT, "run") == (
        f" && cp -v '{scratch_path}' {OUT} && rm -f '{scratch_path}'"
    )
