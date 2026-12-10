"""
File name patterns of the data production. The curly brackets are Snakemake
wildcards.
"""

from __future__ import annotations

from pathlib import Path

from .paths import (
    benchmarks_path,
    get_pars_path,
    get_tier_path,
    pars_path,
    plts_path,
    tier_daq_path,
    tier_path,
    tmp_log_path,
    tmp_par_path,
    tmp_plts_path,
)


def key_pattern():
    return "{experiment}-{detector}-{measurement}-{run}-{timestamp}"


def _file_name(kind, tier, name, extension):
    """File name ``{key}-{kind}_{tier}[_{name}].{extension}``."""
    suffix = f"{tier}_{name}" if name is not None else tier
    return f"{key_pattern()}-{kind}_{suffix}.{extension}"


def get_pattern_tier_daq(setup):
    return (
        Path(tier_daq_path(setup))
        / "{detector}"
        / "{campaign}"
        / "{measurement}"
        / (key_pattern() + ".fcio")
    )


def get_pattern_tier(setup, tier, check_in_cycle=True):
    """Pattern of the files of a tier (``daq``, ``raw``, ``dsp`` or ``hit``).

    With `check_in_cycle`, a ``raw``, ``dsp`` or ``hit`` folder outside
    ``paths.tier`` gives a pattern in ``/tmp/{campaign}``.
    """
    if tier == "daq":
        return get_pattern_tier_daq(setup)
    folder = get_tier_path(setup, tier)
    file_name = key_pattern() + f"-tier_{tier}.lh5"
    if check_in_cycle and tier_path(setup) not in folder:
        return Path("/tmp/{campaign}") / file_name
    return Path(folder) / "{detector}" / "{campaign}" / "{measurement}" / file_name


def get_pattern_pars(setup, tier, name=None, extension="yaml", check_in_cycle=True):
    """Pattern of the final parameter files of a tier (``dsp`` or ``hit``).

    With `check_in_cycle`, a parameter folder outside ``paths.par`` gives a
    pattern in ``/tmp/{campaign}``.
    """
    folder = get_pars_path(setup, tier)
    file_name = _file_name("par", tier, name, extension)
    if check_in_cycle and pars_path(setup) not in folder:
        return Path("/tmp/{campaign}") / file_name
    return Path(folder) / "{detector}" / "{campaign}" / "{measurement}" / file_name


def get_pattern_pars_tmp(setup, tier, name=None, extension="yaml"):
    return Path(tmp_par_path(setup)) / "{campaign}" / _file_name("par", tier, name, extension)


def get_pattern_plts_tmp(setup, tier, name=None, extension="pkl"):
    return Path(tmp_plts_path(setup)) / "{campaign}" / _file_name("plt", tier, name, extension)


def get_pattern_plts(setup, tier, name=None):
    return (
        Path(plts_path(setup))
        / tier
        / "{detector}"
        / "{campaign}"
        / "{measurement}"
        / _file_name("plt", tier, name, "pkl")
    )


def get_pattern_benchmark(setup, processing_step):
    """Pattern of the Snakemake benchmark files of a processing step."""
    return (
        Path(benchmarks_path(setup))
        / processing_step
        / "{campaign}"
        / (key_pattern() + f"-{processing_step}.tsv")
    )


def get_pattern_log(setup, processing_step, start_time):
    """Pattern of the log files of a processing step.

    `start_time` is the start time of the workflow, all logs of one workflow
    run go in the same folder.
    """
    return (
        Path(tmp_log_path(setup))
        / start_time
        / processing_step
        / "{campaign}"
        / (key_pattern() + f"-{processing_step}.log")
    )
