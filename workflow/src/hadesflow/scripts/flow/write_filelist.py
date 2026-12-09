# ruff: noqa: T201

from pathlib import Path

from snakemake.script import snakemake  # snakemake > 8.16

message = f"INFO: found {len(snakemake.input)} files\n"
if len(snakemake.input) == 0:
    message += (
        f"WARNING: no files found for the given pattern: {snakemake.wildcards.label}. "
        "make sure patterns follows the format: "
        "all-{experiment}-{detector}-{campaign}-{measurement}-{run}-{timestamp}-{tier}.gen\n"
    )
print(message, end="")
Path(snakemake.log[0]).write_text(message)

with Path(snakemake.output[0]).open("w") as f:
    for fn in snakemake.input:
        f.write(f"{fn}\n")
