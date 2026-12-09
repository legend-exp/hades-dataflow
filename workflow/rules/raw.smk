"""Snakemake rule for the raw tier: converts each DAQ file to LH5."""

from hadesflow.methods.patterns import (
    get_pattern_tier,
    get_pattern_log,
)
from legenddataflowscripts.workflow import execenv_pyexe


rule build_raw:
    """Convert a DAQ file to a raw tier file."""
    input:
        get_daq_file,
    output:
        protected(get_pattern_tier(config, "raw", check_in_cycle=check_in_cycle)),
    log:
        get_pattern_log(config, "tier_raw", start_time),
    group:
        "tier-raw"
    params:
        config_file=lambda wildcards: get_config_files(
            dataflow_configs_texdb,
            wildcards.timestamp,
            wildcards.measurement,
            wildcards.detector,
            "tier_raw",
            "raw_config",
        ),
    shell:
        execenv_pyexe(config, "legend-daq2lh5") + " "
        "--out-spec {params.config_file} "
        "{input} "
        "--kwargs " + "'" + '{{"filekey":' + '"{output}"' + "}}'"
        " > {log} 2>&1"
