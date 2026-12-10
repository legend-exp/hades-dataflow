"""Accessors to the ``paths`` section of the dataflow configuration."""

from __future__ import annotations


def tier_daq_path(setup):
    return setup["paths"]["tier_daq"]


def tier_path(setup):
    return setup["paths"]["tier"]


def tier_dsp_path(setup):
    return setup["paths"]["tier_dsp"]


def get_tier_path(setup, tier):
    """Folder of the ``raw``, ``dsp`` or ``hit`` tier."""
    if tier not in ("raw", "dsp", "hit"):
        msg = f"no tier matching: {tier}"
        raise ValueError(msg)
    return setup["paths"][f"tier_{tier}"]


def get_pars_path(setup, tier):
    """Folder of the ``dsp`` or ``hit`` parameters."""
    if tier not in ("dsp", "hit"):
        msg = f"no parameter tier matching: {tier}"
        raise ValueError(msg)
    return setup["paths"][f"par_{tier}"]


def pars_path(setup):
    return setup["paths"]["par"]


def config_path(setup):
    return setup["paths"]["config"]


def tmp_par_path(setup):
    return setup["paths"]["tmp_par"]


def tmp_plts_path(setup):
    return setup["paths"]["tmp_plt"]


def plts_path(setup):
    return setup["paths"]["plt"]


def log_path(setup):
    return setup["paths"]["log"]


def tmp_log_path(setup):
    return setup["paths"]["tmp_log"]


def benchmarks_path(setup):
    return setup["paths"]["benchmarks"]


def filelist_path(setup):
    return setup["paths"]["tmp_filelists"]
