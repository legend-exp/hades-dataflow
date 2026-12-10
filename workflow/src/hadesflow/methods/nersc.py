"""Faster file I/O at NERSC.

Enabled by the ``nersc`` block of the dataflow configuration:

- ``dvs_ro: true``: read inputs through ``/dvs_ro``, the faster read-only
  mount of ``/global``;
- ``scratch: <folder>`` (for example ``$SCRATCH/hades-dataflow``): write tier
  files on this fast scratch disk and copy them to their final place at the
  end of the job.

Without them, all functions leave the paths and commands unchanged.
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path


def _nersc(config) -> dict:
    """Return the ``nersc`` block of `config`, empty if missing."""
    return config.get("nersc") or {}


def dvs_ro(config, path):
    """Turn ``/global/...`` paths into ``/dvs_ro/...``, the read-only mount.

    `path` is a path or a list of paths. Returns `path` itself if
    ``config["nersc"]["dvs_ro"]`` is not true.
    """
    if not _nersc(config).get("dvs_ro"):
        return path

    if isinstance(path, list | tuple):
        return [dvs_ro(config, p) for p in path]

    return re.sub("^/global", "/dvs_ro", str(path))


def on_scratch(config, path, run_dir: str) -> str:
    """Return the path on scratch where a job writes `path`.

    The path is ``{scratch}/{run_dir}/{path}``, with `path` made relative. Use a
    `run_dir` unique to the workflow run (like its start time), so that a file
    left behind by a failed job is never reused. Returns `path` itself if
    ``config["nersc"]["scratch"]`` is not set.
    """
    scratch = _nersc(config).get("scratch")
    if not scratch:
        return str(path)

    return str(Path(scratch) / run_dir / Path(path).as_posix().lstrip("/"))


def mkdir_on_scratch(config, path, run_dir: str) -> str:
    """Return the shell command that creates the scratch folder of `path`.

    To prepend to the command of a job: ``"mkdir -p <folder> && "``, or an
    empty string if ``config["nersc"]["scratch"]`` is not set.
    """
    if not _nersc(config).get("scratch"):
        return ""

    folder = Path(on_scratch(config, path, run_dir)).parent
    return shlex.join(["mkdir", "-p", str(folder)]) + " && "


def copy_from_scratch(config, path, run_dir: str) -> str:
    """Return the shell commands that copy `path` from scratch to its place.

    To append to the command of a job: ``" && cp -v <scratch> <path> && rm -f
    <scratch>"``, or an empty string if ``config["nersc"]["scratch"]`` is not
    set. A copy is a new file, so it takes the group of the destination folder
    (if it has the setgid bit), unlike a move.
    """
    if not _nersc(config).get("scratch"):
        return ""

    scratch_path = on_scratch(config, path, run_dir)
    return (
        " && "
        + shlex.join(["cp", "-v", scratch_path, str(path)])
        + " && "
        + shlex.join(["rm", "-f", scratch_path])
    )
