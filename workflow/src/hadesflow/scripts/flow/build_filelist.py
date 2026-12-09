from __future__ import annotations

import glob
from pathlib import Path

from dbetto import Props

import hadesflow.methods.patterns as patt
from hadesflow.methods import FileKey
from hadesflow.methods.utils import convert_to_daq_run, convert_to_daq_timestamp


def get_ignored_keys(ignore_keys_file):
    """Read the keys to ignore from a JSON/YAML file or a keylist (one key per line, ``#`` starts a comment)."""
    if ignore_keys_file is None:
        return []

    path = Path(ignore_keys_file)
    if not path.is_file():
        msg = f"no ignore_keys file found: {path}"
        raise ValueError(msg)
    if path.suffix in (".json", ".yaml", ".yml"):
        return Props.read_from(path)
    if path.suffix == ".keylist":
        return [line.split("#")[0].strip() for line in path.read_text().splitlines()]

    msg = "ignore_keys_file file not in json, yaml or keylist format"
    raise ValueError(msg)


def get_keys(keypart):
    """Return the key of `keypart` and, if different, the same key as written in DAQ file names."""
    key = FileKey.parse_keypart(keypart)
    daq_key = key._replace(
        run=convert_to_daq_run(key.run),
        timestamp=(
            key.timestamp if key.timestamp == "*" else convert_to_daq_timestamp(key.timestamp)
        ),
    )
    return [key] if daq_key == key else [key, daq_key]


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
            # the pattern has wildcards in the folder names too
            for f in glob.glob(key.get_path_from_filekey(search_pat)[0]):  # noqa: PTH207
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
