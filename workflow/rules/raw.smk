"""Snakemake rule for the raw tier: converts each DAQ file to LH5."""

from hadesflow.methods.patterns import (
    get_pattern_benchmark,
    get_pattern_log,
    get_pattern_tier,
)


rule build_raw:
    """Convert a DAQ file to a raw tier file."""
    input:
        daq_file=get_daq_file,
    output:
        tier_file=protected(
            get_pattern_tier(config, "raw", check_in_cycle=check_in_cycle)
        ),
    log:
        get_pattern_log(config, "tier_raw", start_time),
    benchmark:
        get_pattern_benchmark(config, "tier_raw")
    group:
        "tier-raw"
    params:
        daq_file=lambda wildcards, input: ro(input.daq_file),
        tier_file=lambda wildcards, output: scratch(output.tier_file),
        to_scratch=lambda wildcards, output: to_scratch(output.tier_file),
        from_scratch=lambda wildcards, output: from_scratch(output.tier_file),
        config_file=lambda wildcards: get_config_files(
            dataflow_configs_texdb,
            wildcards.timestamp,
            wildcards.measurement,
            wildcards.detector,
            "tier_raw",
            "raw_config",
        ),
    shell:
        "{params.to_scratch}"
        "legend-daq2lh5 "
        "--out-spec {params.config_file} "
        "{params.daq_file} "
        "--kwargs " + "'" + '{{"filekey":' + '"{params.tier_file}"' + "}}'"
        " > {log} 2>&1"
        "{params.from_scratch}"
