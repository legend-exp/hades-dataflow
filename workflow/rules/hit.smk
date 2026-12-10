"""
Snakemake rule for the hit tier: computes the hit quantities of each dsp file,
with the hit parameters (calibrations) of the detector.
"""

from hadesflow.methods.patterns import (
    get_pattern_tier,
    get_pattern_benchmark,
    get_pattern_log,
)


rule build_hit:
    input:
        dsp_file=get_pattern_tier(config, "dsp", check_in_cycle=False),
        pars_file=lambda wildcards: get_par_file(wildcards, "hit"),
    output:
        tier_file=get_pattern_tier(config, "hit", check_in_cycle=check_in_cycle),
    log:
        get_pattern_log(config, "tier_hit", start_time),
    benchmark:
        get_pattern_benchmark(config, "tier_hit")
    group:
        "tier-hit"
    resources:
        runtime=300,
    params:
        dsp_file=lambda wildcards, input: ro(input.dsp_file),
        pars_file=lambda wildcards, input: ro(input.pars_file),
        tier_file=lambda wildcards, output: scratch(output.tier_file),
        to_scratch=lambda wildcards, output: to_scratch(output.tier_file),
        from_scratch=lambda wildcards, output: from_scratch(output.tier_file),
        config_file=lambda wildcards: get_config_files(
            dataflow_configs_texdb,
            wildcards.timestamp,
            wildcards.measurement,
            wildcards.detector,
            "tier_hit",
            "config_file",
        ),
        log_config=lambda wildcards: get_log_config(
            dataflow_configs_texdb,
            wildcards.timestamp,
            wildcards.measurement,
            "tier_hit",
        ),
    shell:
        "{params.to_scratch}"
        "build-hit-hades --log {log} "
        "--log-config {params.log_config} "
        "--input {params.dsp_file} "
        "--config {params.config_file} "
        "--pars {params.pars_file} "
        "--output {params.tier_file}"
        "{params.from_scratch}"
