from __future__ import annotations

import contextlib
import io
from collections import Counter
from pathlib import Path

import pytest
from dbetto.utils import load_dict, write_dict
from snakemake import api as smkapi

repo = Path(__file__).parents[1]
config_repo = repo / "inputs/dataprod/config"

# the first DAQ file of each measurement of detector V11947B, as named in the
# HADES DAQ directory at NERSC
daq_runs = {
    "am_HS1_lat_dlt": "240421T062701",
    "am_HS1_lat_ssh": "240422T183443",
    "am_HS1_top_dlt": "240420T151550",
    "am_HS1_top_ssh": "240421T163956",
    "am_HS6_top_dlt": "240415T224335",
    "ba_HS4_top_dlt": "240327T111802",
    "bkg": "240328T161006",
    "co_HS5_top_hvs": "240326T114021",
    "th_HS2_lat_psa": "240326T155213",
    "th_HS2_top_psa": "240328T104237",
}


@pytest.mark.skipif(
    not config_repo.is_dir(),
    reason="needs hades-dataflow-config cloned in inputs/dataprod/config",
)
@pytest.mark.parametrize(
    ("raw_outside_cycle", "nersc_io"), [(False, False), (True, False), (False, True)]
)
def test_dry_run_one_detector(tmp_path, raw_outside_cycle, nersc_io):
    # dataflow-config.yaml sets all paths relative to its own folder ($_), so
    # its copy puts the whole production in tmp_path. Without
    # hades_metadata_version the workflow leaves the checked out version of
    # the metadata repository as it is
    config = load_dict(repo / "dataflow-config.yaml")
    del config["hades_metadata_version"]
    if raw_outside_cycle:
        config["paths"]["tier_raw"] = str(tmp_path / "other_cycle/raw")
    if nersc_io:
        config["read_only_fs_sub_pattern"] = ["^/global", "/dvs_ro"]
        config["scratch"] = str(tmp_path / "scratch")
    write_dict(config, tmp_path / "dataflow-config.yaml")
    (tmp_path / "inputs/dataprod").mkdir(parents=True)
    (tmp_path / "inputs/dataprod/config").symlink_to(config_repo)

    # empty input files, no data is read in a dry run. Raw files outside the
    # cycle are inputs: the DAQ files are not needed
    for meas, timestamp in daq_runs.items():
        if raw_outside_cycle:
            path = tmp_path / (
                f"other_cycle/raw/V11947B/c1/{meas}/"
                f"char_data-V11947B-{meas}-r001-20{timestamp}Z-tier_raw.lh5"
            )
        else:
            path = (
                tmp_path
                / f"daq/V11947B/c1/{meas}/char_data-V11947B-{meas}-run0001-{timestamp}.fcio"
            )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()

    with smkapi.SnakemakeApi(smkapi.OutputSettings(verbose=False)) as api:
        wf_api = api.workflow(
            snakefile=repo / "workflow/Snakefile",
            workdir=tmp_path,
            config_settings=smkapi.ConfigSettings(
                configfiles=(tmp_path / "dataflow-config.yaml",)
            ),
            storage_settings=smkapi.StorageSettings(),
            # no job runs: the cores only have to fit the largest job group
            resource_settings=smkapi.ResourceSettings(cores=64),
        )
        dag = wf_api.dag(
            dag_settings=smkapi.DAGSettings(targets={"all-char_data-V11947B-hit.gen"})
        )
        # the dry-run executor prints every job to stdout
        with contextlib.redirect_stdout(io.StringIO()):
            dag.execute_workflow(executor="dryrun")
        # the public API gives no access to the jobs
        jobs = Counter(
            (job.rule.name, dict(job.wildcards).get("measurement"))
            for job in wf_api._workflow.dag.jobs
        )

    # one job per input file in each tier, the DSP and hit parameters from the
    # Th-228 lateral measurement, the Am-241 energy calibration from the Am-241
    # lateral measurement
    expected = Counter(
        [(rule, meas) for rule in ("build_dsp", "build_hit") for meas in daq_runs]
        + [("build_raw", meas) for meas in daq_runs if not raw_outside_cycle]
        + [
            (rule, "th_HS2_lat_psa")
            for rule in (
                "build_pars_dsp_pz_geds",
                "build_pars_evtsel_geds",
                "build_pars_dsp_eopt_geds",
                "par_hit_qc",
                "build_energy_calibration",
                "build_aoe_calibration",
                "build_lq_calibration",
            )
        ]
        + [("par_hit_qc", "am_HS1_lat_dlt"), ("build_energy_calibration_am", "am_HS1_lat_dlt")]
        + [("gen_filelist", None)] * 4
        + [("autogen_output", None)]
    )
    assert jobs == expected
