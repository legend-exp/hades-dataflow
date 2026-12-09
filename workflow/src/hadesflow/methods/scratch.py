"""Write tier files on a fast scratch disk and copy them to their final place.

Enabled by the ``scratch`` key of the dataflow configuration (for example
``$SCRATCH/hades-dataflow`` at NERSC). Without it, all functions leave the
paths and commands unchanged.
"""

from __future__ import annotations

import shlex
from pathlib import Path


def on_scratch(config, path, run_dir: str) -> str:
    """Return the path on scratch where a job writes `path`.

    The path is ``{scratch}/{run_dir}/{path}``, with `path` made relative. Use a
    `run_dir` unique to the workflow run (like its start time), so that a file
    left behind by a failed job is never reused. Returns `path` itself if
    ``config["scratch"]`` is not set.
    """
    if not config.get("scratch"):
        return str(path)

    return str(Path(config["scratch"]) / run_dir / Path(path).as_posix().lstrip("/"))


def mkdir_on_scratch(config, path, run_dir: str) -> str:
    """Return the shell command that creates the scratch folder of `path`.

    To prepend to the command of a job: ``"mkdir -p <folder> && "``, or an
    empty string if ``config["scratch"]`` is not set.
    """
    if not config.get("scratch"):
        return ""

    folder = Path(on_scratch(config, path, run_dir)).parent
    return shlex.join(["mkdir", "-p", str(folder)]) + " && "


def copy_from_scratch(config, path, run_dir: str) -> str:
    """Return the shell commands that copy `path` from scratch to its place.

    To append to the command of a job: ``" && cp -v <scratch> <path> && rm -f
    <scratch>"``, or an empty string if ``config["scratch"]`` is not set. A copy
    is a new file, so it takes the group of the destination folder (if it has
    the setgid bit), unlike a move.
    """
    if not config.get("scratch"):
        return ""

    scratch_path = on_scratch(config, path, run_dir)
    return (
        " && "
        + shlex.join(["cp", "-v", scratch_path, str(path)])
        + " && "
        + shlex.join(["rm", "-f", scratch_path])
    )
