# hades-dataflow

Automatic data processing flow for HADES HPGe detector characterization data,
based on [Snakemake](https://snakemake.readthedocs.io/). It converts DAQ files
(`fcio`) to the `raw` tier, then to `dsp` (signal processing) and `hit`
(calibrated energies and quality cuts), and derives the needed parameters.

## Installation

The workflow uses two Python environments:

- the environment that runs Snakemake;
- the job environment. Every job runs the tier and parameter scripts from
  `{paths.install}/bin`, where `paths.install` is set in
  `dataflow-config.yaml` (default `.snakemake/legend-dataflow/venv`).

First install this package in the Snakemake environment:

```shell
pip install -e ".[runprod]"   # run the production
pip install -e ".[dev]"       # development: also tests and pre-commit
pre-commit install            # development only
```

This also installs the `dataflow` command. Then create the job environment:

```shell
dataflow install dataflow-config.yaml
```

This creates a virtual environment in `paths.install` and installs this
repository and its dependencies into it. Options:

- `--editable` (`-e`): install in editable mode, so that changes to the code in
  `workflow/src` apply to the jobs without reinstalling. Use it for
  development.
- `--remove` (`-r`): delete the job environment before installing. Use it to
  rebuild the environment after a change of the dependencies in
  `pyproject.toml`.
- `--system <name>` (`-s`): build the environment inside the execution
  environment `<name>` (default `bare`, see [Running](#running)). Use the same
  system as for running the workflow.

With the `bare` system, the job environment uses the Python interpreter that
runs `dataflow`.

## Configuration

The site-dependent settings are in `dataflow-config.yaml`. In this file, `$_`
stands for the folder that contains the file itself, so all paths are relative
to the repository by default.

The processing metadata (detector parameters, validity ranges, list of ignored
files) is in the
[hades-dataflow-config](https://github.com/legend-exp/hades-dataflow-config)
repository. On the first run, Snakemake clones it into
`inputs/dataprod/config` and checks out the version set by
`hades_metadata_version` in `dataflow-config.yaml` (default `main`). Later runs
never pull: update the metadata with `git pull` in `inputs/dataprod/config`.

## Input and output files

DAQ files are read from `daq/` (setting `paths.tier_daq`), organized as

```
daq/{detector}/{campaign}/{measurement}/char_data-{detector}-{measurement}-run0001-{YYMMDDTHHMMSS}.fcio
```

All outputs are written to `generated/`: tier files in `generated/tier`,
parameters in `generated/par`, plots in `generated/plt` and logs in
`generated/log`.

## Running

```shell
snakemake --workflow-profile workflow/profiles/default <target>
```

The `default` profile runs on the local machine with all available cores.

The `execenv` section of `dataflow-config.yaml` defines how the jobs run the
scripts. There are three execution environments:

- `bare`: directly on the host (used by the `default` profile).
- `lngs`: inside the LEGEND software container with Apptainer, on the LNGS
  computing cluster.
- `nersc`: inside the LEGEND software container with Shifter, at NERSC.

Select one with `--config system=<name>`. Put it after the target, since
`--config` reads all the arguments that follow it. Build the job environment
for the same system. For example, at LNGS:

```shell
dataflow install --system lngs dataflow-config.yaml
snakemake --workflow-profile workflow/profiles/default <target> --config system=lngs
```

A target has the form

```
all[-{experiment}[-{detector}[-{campaign}[-{measurement}[-{run}[-{timestamp}]]]]]]-{tier}.gen
```

where `{experiment}` is `char_data`, `{campaign}` is like `c1`, `{run}` is like
`r001`, `{timestamp}` is the time stamp in the DAQ file name written as
`YYYYMMDDTHHMMSSZ` (like `20231004T153000Z`) and `{tier}` is `raw`, `dsp` or
`hit`. Omitted parts select everything available in the DAQ folder. The
workflow lists the matching DAQ files and produces all outputs up to the
requested tier. For example:

```shell
# everything for one detector, up to the hit tier
snakemake --workflow-profile workflow/profiles/default all-char_data-V11947B-hit.gen

# one measurement, up to the dsp tier
snakemake --workflow-profile workflow/profiles/default all-char_data-V06649A-c1-bkg-dsp.gen
```

Add `-n` to Snakemake for a dry run, which only lists the jobs.

## Tests

```shell
pytest
```

The dry-run test needs the metadata repository in `inputs/dataprod/config` and
is skipped otherwise.
