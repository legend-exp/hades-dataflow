# ruff: noqa: T201

import datetime as dt
import os
from pathlib import Path

try:
    from snakemake.script import snakemake  # snakemake > 8.16
except ImportError:  # not running inside a Snakemake job (e.g. unit tests)
    snakemake = None


def check_log_files(log_path, output_file, gen_output, warning_file=None):
    """Summarize errors and warnings of all log files, then delete the logs.

    A Python traceback counts as an error, reported by its last line.
    """
    now = dt.datetime.now(dt.UTC).strftime("%d/%m/%y %H:%M")

    errors = []
    warnings = []
    for file in Path(log_path).rglob("*.log"):
        in_traceback = False
        for line in Path(file).read_text().splitlines():
            if line.startswith("Traceback (most recent call last):"):
                in_traceback = True
            elif in_traceback:
                # the first line without indentation is the exception
                if line.strip() and line[0] not in " \t":
                    errors.append(f"{file.name} : {line}\n")
                    in_traceback = False
            elif "ERROR" in line:
                errors.append(f"{file.name} : {line}\n")
            elif "WARNING" in line:
                warnings.append(f"{file.name} : {line}\n")
        Path(file).unlink()

    def write_summary(path, lines, label):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with Path(path).open("w") as f:
            f.write(
                f"{gen_output} successfully generated at {now} with "
                f"{label if lines else 'no ' + label} \n"
            )
            f.writelines(lines)

    write_summary(output_file, errors, "errors")
    if warning_file is not None:
        write_summary(warning_file, warnings, "warnings")

    walk = list(os.walk(log_path))
    for path, _, _ in walk[::-1]:
        if len(list(Path(path).iterdir())) == 0:
            Path(path).rmdir()


if snakemake is not None:
    print("INFO: dataflow ran successfully, now few final checks and scripts")

    if snakemake.params.config.get("check_log_files", True):
        print("INFO: ...checking log files")
        check_log_files(
            snakemake.params.log_path,
            snakemake.output.summary_log,
            snakemake.output.gen_output,
            warning_file=snakemake.output.warning_log,
        )
    else:
        # the rule declares both logs as outputs
        for log in (snakemake.output.summary_log, snakemake.output.warning_log):
            Path(log).parent.mkdir(parents=True, exist_ok=True)
            Path(log).touch()

    Path(snakemake.output.gen_output).touch()
