from hadesflow.methods.paths import (
    filelist_path,
    log_path,
    tmp_log_path,
)


rule autogen_output:
    """Main target of the data production.

    `all-{experiment}[-{detector}[-{campaign}[-{measurement}[-{run}[-{timestamp}]]]]]-{tier}.gen`
    asks for all files of the tier in "{label}-{tier}.filelist". Once they
    exist, the errors and warnings of all log files are collected in a
    summary file.
    """
    input:
        filelist=Path(filelist_path(config)) / "{label}-{tier}.filelist",
    output:
        gen_output="{label}-{tier}.gen",
        summary_log=f"{log_path(config)}/summary-{{label}}-{{tier}}-{start_time}.log",
        warning_log=f"{log_path(config)}/warning-{{label}}-{{tier}}-{start_time}.log",
    params:
        log_path=tmp_log_path(config),
        config=config,
    script:
        "../src/hadesflow/scripts/flow/complete_run.py"
