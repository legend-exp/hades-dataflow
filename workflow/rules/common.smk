"""
Helper functions for running data production
"""

from functools import cache

import snakemake as smk
from dbetto import AttrsDict, TextDB
from hadesflow.methods.utils import (
    convert_to_daq_timestamp,
    convert_to_daq_run,
)
from hadesflow.methods import FileKey
from hadesflow.methods.patterns import (
    get_pattern_pars,
    get_pattern_tier_daq,
    get_pattern_tier,
)
from hadesflow.methods.nersc import (
    copy_from_scratch,
    dvs_ro,
    mkdir_on_scratch,
    on_scratch,
)
from hadesflow.scripts.flow.build_filelist import get_filelist_full_wildcards


def ro(path):
    """Path(s) to read `path` from: via /dvs_ro if ``config.nersc.dvs_ro`` is true."""
    return dvs_ro(config, path)


def scratch(path):
    """Path where a job writes `path`: on scratch if ``config.nersc.scratch`` is set."""
    return on_scratch(config, path, start_time)


def to_scratch(path):
    """Shell command that creates the scratch folder of `path` (or nothing)."""
    return mkdir_on_scratch(config, path, start_time)


def from_scratch(path):
    """Shell commands that copy `path` from scratch to its place (or nothing)."""
    return copy_from_scratch(config, path, start_time)


def get_search_pattern(tier):
    """Return the pattern of the files from which the files of `tier` are listed.

    These are the DAQ files. If the raw tier lies outside ``paths.tier``, the
    raw files are produced elsewhere and are listed in their place.
    """
    raw = get_pattern_tier(config, "raw", check_in_cycle=False)
    if tier == "daq" or raw == get_pattern_tier(config, "raw"):
        return get_pattern_tier(config, "daq", check_in_cycle=False)
    return raw


def get_daq_file(wildcards):
    wildcards = dict(wildcards)
    wildcards["timestamp"] = convert_to_daq_timestamp(wildcards["timestamp"])
    wildcards["run"] = convert_to_daq_run(wildcards["run"])
    return smk.io.expand(get_pattern_tier_daq(config), **wildcards)[0]


@cache
def expand_wildcard_to_file(experiment, detector, campaign, measurement, tier):
    """Return the `tier` parameter file of the first file of a measurement."""
    wildcards = AttrsDict(
        {
            "experiment": experiment,
            "detector": detector,
            "campaign": campaign,
            "measurement": measurement,
            "run": "*",
        }
    )
    files = get_filelist_full_wildcards(
        wildcards,
        config,
        get_search_pattern("raw"),
        "raw",
        ignore_keys_file=Path(dataflow_configs) / "ignored_cycles.yaml",
    )
    if not files:
        msg = (
            f"no DAQ or raw file found for detector {detector}, "
            f"campaign {campaign}, measurement {measurement}"
        )
        raise FileNotFoundError(msg)
    return FileKey.get_full_path_from_filename(
        files[0],
        get_pattern_tier(config, "raw", check_in_cycle=False),
        get_pattern_pars(config, tier, check_in_cycle=False),
    )[0]


def get_par_file(wildcards, tier):
    """Return the `tier` parameter files used to process the measurement in `wildcards`."""
    # parameters from the Th-228 lateral measurement, or from the top one if
    # there is no lateral measurement
    lateral_dir = Path(
        str(get_search_pattern("raw").parent)
        .replace("{campaign}", wildcards.campaign)
        .replace("{detector}", wildcards.detector)
        .replace("{measurement}", "th_HS2_lat_psa")
    )
    th_measurement = "th_HS2_lat_psa" if lateral_dir.is_dir() else "th_HS2_top_psa"

    key = (wildcards.experiment, wildcards.detector, wildcards.campaign)
    files = [expand_wildcard_to_file(*key, th_measurement, tier)]

    # the Am-241 measurements also use the hit parameters of am_HS1_lat_dlt
    if tier == "hit" and wildcards.measurement in [
        "am_HS1_lat_ssh",
        "am_HS1_top_ssh",
        "am_HS1_lat_dlt",
        "am_HS1_top_dlt",
    ]:
        files.append(expand_wildcard_to_file(*key, "am_HS1_lat_dlt", tier))
    return files


def get_config_files(config_db, timestamp, measurement, channel, rule_name, field):
    if isinstance(config_db, (str, Path)):
        config_db = TextDB(config_db, lazy=True)
    rule_dict = config_db.valid_for(timestamp, category=measurement)["snakemake_rules"][
        rule_name
    ]["inputs"][field]

    return ro(rule_dict[channel] if channel in rule_dict else rule_dict["__default__"])


def get_log_config(config_db, timestamp, measurement, rule_name):
    if isinstance(config_db, (str, Path)):
        config_db = TextDB(config_db, lazy=True)
    return ancient(
        ro(
            config_db.valid_for(timestamp, category=measurement)["snakemake_rules"][
                rule_name
            ]["options"]["logging"]
        )
    )
