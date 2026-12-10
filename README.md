# hades-dataflow

Automatic data processing flow for HADES HPGe detector characterization data,
based on [Snakemake](https://snakemake.readthedocs.io/). It converts DAQ files
(`fcio`) to the `raw` tier, then to `dsp` (signal processing) and `hit`
(calibrated energies and quality cuts), and derives the needed parameters.

## Installation

The software environment is managed with [pixi](https://pixi.sh). Install
pixi, then clone this repository:

```shell
git clone https://github.com/legend-exp/hades-dataflow
cd hades-dataflow
```

Pixi installs the environment in `.pixi/` the first time a pixi task runs.
It contains Snakemake, this package (in editable mode) and the LEGEND software.
All jobs run in this environment. To load it in your shell, run `pixi shell`.

For development only (not for productions), a plain virtual environment also
works:

```shell
uv venv && uv pip install -e ".[dev]"
pre-commit install
```

## Configuration

The site-dependent settings are in `dataflow-config.yaml`, in the root of the
repository. To start, copy a template from the `templates/` folder and edit it:

```shell
cp templates/default.yaml dataflow-config.yaml  # or templates/nersc.yaml
```

In this file, `$_` stands for the folder that contains the file itself, so all
paths are relative to the repository by default.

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
parameters in `generated/par`, plots in `generated/plt`, logs in
`generated/log` and the Snakemake benchmark of each job (run time, memory,
data read and written) in `generated/benchmarks`.

## Running

Run the workflow through the pixi tasks:

```shell
pixi run prod <target> [profile]   # produce a target
pixi run dry <target>              # list the jobs, run nothing
pixi run touch <target>            # mark existing outputs as up-to-date
```

`profile` is a folder in `workflow/profiles` (default `default`, which runs on
the local machine with all available cores). Pass more Snakemake options after
`--`:

```shell
pixi run prod all-char_data-V11947B-hit.gen default -- --cores 8
```

Before Snakemake starts, the `warmup` task imports the LEGEND software and
compiles its Numba functions once, so that parallel jobs do not compile the
same function at the same time. Pixi repeats it only after the environment
changes. Do not call `snakemake` directly, since that skips the warmup. Use
`pixi run snakemake [options]` instead.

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
pixi run prod all-char_data-V11947B-hit.gen

# one measurement, up to the dsp tier
pixi run prod all-char_data-V06649A-c1-bkg-dsp.gen
```

### Computing clusters

Home directories on computing clusters are often small or slow. Keep the pixi
installation, its package cache and the environments on a large file system
(for example `/data1/users/<user>` at LNGS, `$SCRATCH` at NERSC):

```shell
export SWPREFIX=<large file system>/software
export PIXI_HOME="$SWPREFIX/pixi"
export PIXI_CACHE_DIR="$SWPREFIX/cache/pixi"
export NUMBA_CACHE_DIR="$SWPREFIX/cache/numba"
```

Then tell pixi to keep the environments there, instead of in `.pixi/` in the
repository:

```shell
pixi config set --global detached-environments "$SWPREFIX/pixi/envs"
```

Pixi does not expand environment variables in its configuration file, so let
this command write the full path. At NERSC, also disable the HDF5 file locking:

```shell
export HDF5_USE_FILE_LOCKING=FALSE
```

The I/O of the Community File System (CFS) at NERSC is slow. The `nersc` block
of `dataflow-config.yaml` makes the jobs faster (both settings are off in
`templates/default.yaml` and on in `templates/nersc.yaml`):

```yaml
nersc:
  dvs_ro: true
  scratch: $SCRATCH/hades-dataflow
```

`dvs_ro` makes the jobs read their inputs through `/dvs_ro`, the faster
read-only mount of `/global`. `scratch` makes the tier jobs (`raw`, `dsp`,
`hit`) write their files in `$SCRATCH/hades-dataflow/{start time of the
workflow}/` and copy them to their final place at the end of the job. Files of
failed jobs stay on scratch: delete these folders once the workflow is done.

## Tests

```shell
pixi run -e test test       # all tests
pixi run -e test test-dry   # only the dry run of one detector
```

The dry-run test needs the metadata repository in `inputs/dataprod/config` and
is skipped otherwise.
