"""
Snakemake rule for the hit tier: computes the hit quantities of each dsp file,
with the hit parameters (calibrations) of the detector.
"""

from hadesflow.methods.patterns import (
    get_pattern_tier,
    get_pattern_log,
)
from legenddataflowscripts.workflow import execenv_pyexe


rule build_hit:
    input:
        dsp_file=get_pattern_tier(config, "dsp", check_in_cycle=False),
        pars_file=lambda wildcards: get_par_file(wildcards, "hit"),
    output:
        tier_file=get_pattern_tier(config, "hit", check_in_cycle=check_in_cycle),
    log:
        get_pattern_log(config, "tier_hit", start_time),
    group:
        "tier-hit"
    resources:
        runtime=300,
    params:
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
        execenv_pyexe(config, "build-hit-hades") + "--log {log} "
        "--log-config {params.log_config} "
        "--input {input.dsp_file} "
        "--config {params.config_file} "
        "--pars {input.pars_file} "
        "--output {output.tier_file} "
