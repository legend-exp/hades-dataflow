import glob
from pathlib import Path

from dbetto import Props
import hadesflow.methods.patterns as patt
from hadesflow.methods import FileKey
from hadesflow.methods.utils import convert_to_daq_run


def get_ignored_keys(ignore_keys_file):
    """
    This function reads in the ignore_keys and analysis_runs files and returns the dictionaries
    """
    ignore_keys = []

    if ignore_keys_file is not None:
        if Path(ignore_keys_file).is_file():
            if Path(ignore_keys_file).suffix in (".json", ".yaml", ".yml"):
                ignore_keys = Props.read_from(ignore_keys_file)
            elif Path(ignore_keys_file).suffix == ".keylist":
                with Path(ignore_keys_file).open() as f:
                    ignore_keys = f.read().splitlines()
                ignore_keys = [  # remove any comments in the keylist
                    key.split("#")[0].strip() if "#" in key else key.strip() for key in ignore_keys
                ]

            else:
                msg = "ignore_keys_file file not in json, yaml or keylist format"
                raise ValueError(msg)

        else:
            msg = f"no ignore_keys file found: {ignore_keys_file}"
            raise ValueError(msg)

    return ignore_keys


def get_keys(
    keypart,
):
    key = FileKey.parse_keypart(keypart)

    item_list = []
    for name, item in key.items():
        _item = [item]
        if name == "run" and convert_to_daq_run(item) != item:
            _item.append(convert_to_daq_run(item))
        item_list.append(_item)

    filekeys = []
    for i in item_list[0]:  # experiment
        for j in item_list[1]:  # detector
            for k in item_list[2]:  # campaign
                for i2 in item_list[3]:  # measurement
                    for j2 in item_list[4]:  # run
                        for k2 in item_list[5]:  # timestamp
                            filekeys.append(FileKey(i, j, k, i2, j2, k2))

    return filekeys


def build_filelist(
    config,
    filekeys,
    search_pattern,
    tier,
    ignore_keys=None,
):
    """
    This function builds the filelist for the given filekeys, search pattern
    and tier. It ignores the keys in `ignore_keys`, either a list of keys or a
    dictionary of lists of keys organized in sections. For the raw tier only
    the "unprocessable" section is used.
    """
    if isinstance(ignore_keys, dict):
        sections = ["unprocessable"] if tier == "raw" else ["removed", "unprocessable"]
        ignore_keys = [k for section in sections for k in ignore_keys.get(section, [])]
    ignore_keys = set(ignore_keys or [])

    fn_pattern = patt.get_pattern_tier(config, tier, check_in_cycle=False)
    filenames = []

    if not isinstance(search_pattern, list):
        search_pattern = [search_pattern]

    for key in filekeys:
        for search_pat in search_pattern:
            for f in glob.glob(key.get_path_from_filekey(search_pat)[0]):
                _key = FileKey.get_filekey_from_pattern(f, search_pat)
                # ignored keys are written like file names, without campaign
                if _key.get_path_from_filekey(FileKey.key_pattern)[0] not in ignore_keys:
                    filenames += FileKey.get_path_from_filekey(_key, fn_pattern)

    return sorted(filenames)


def get_filelist(wildcards, config, search_pattern, ignore_keys_file=None):
    # remove the file selection ("all") from the label, keep the key
    keypart = wildcards.label.removeprefix(wildcards.label.split("-")[0])
    ignore_keys = get_ignored_keys(ignore_keys_file)
    filekeys = get_keys(keypart)

    return build_filelist(
        config,
        filekeys,
        search_pattern,
        wildcards.tier,
        ignore_keys,
    )


def get_filelist_full_wildcards(
    wildcards,
    config,
    search_pattern,
    tier,
    ignore_keys_file=None,
):
    keypart = f"-{wildcards.experiment}-{wildcards.detector}-{wildcards.campaign}-{wildcards.measurement}-{wildcards.run}"

    ignore_keys = get_ignored_keys(ignore_keys_file)

    filekeys = get_keys(keypart)
    return build_filelist(
        config,
        filekeys,
        search_pattern,
        tier,
        ignore_keys,
    )
