"""
Snakemake rule for the dsp tier: runs the processing chain on each raw file,
with the dsp parameters from the Th-228 measurement of the detector.
"""

from hadesflow.methods.patterns import (
    get_pattern_tier,
    get_pattern_benchmark,
    get_pattern_log,
)


rule build_dsp:
    input:
        raw_file=get_pattern_tier(config, "raw", check_in_cycle=False),
        pars_file=lambda wildcards: get_par_file(wildcards, "dsp"),
    output:
        tier_file=get_pattern_tier(config, "dsp", check_in_cycle=check_in_cycle),
    log:
        get_pattern_log(config, "tier_dsp", start_time),
    benchmark:
        get_pattern_benchmark(config, "tier_dsp")
    group:
        "tier-dsp"
    resources:
        runtime=300,
        mem_swap=30,
    params:
        raw_file=lambda wildcards, input: ro(input.raw_file),
        pars_file=lambda wildcards, input: ro(input.pars_file),
        tier_file=lambda wildcards, output: scratch(output.tier_file),
        to_scratch=lambda wildcards, output: to_scratch(output.tier_file),
        from_scratch=lambda wildcards, output: from_scratch(output.tier_file),
        config_file=lambda wildcards: get_config_files(
            dataflow_configs_texdb,
            wildcards.timestamp,
            wildcards.measurement,
            wildcards.detector,
            "tier_dsp",
            "processing_chain",
        ),
        log_config=lambda wildcards: get_log_config(
            dataflow_configs_texdb,
            wildcards.timestamp,
            wildcards.measurement,
            "tier_dsp",
        ),
    shell:
        "{params.to_scratch}"
        "build-dsp-hades --log {log} "
        "--log-config {params.log_config} "
        "--input {params.raw_file} "
        "--output {params.tier_file} "
        "--processing-chain {params.config_file} "
        "--database {params.pars_file}"
        "{params.from_scratch}"
