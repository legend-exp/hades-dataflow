"""
This module contains classes to convert between keys and files using the patterns defined in patterns.py
"""

from __future__ import annotations

import re
from collections import namedtuple
from functools import cache

import snakemake as smk

from .patterns import key_pattern
from .utils import convert_to_legend_run, convert_to_legend_timestamp

# key_pattern -> key


def regex_from_filepattern(filepattern):
    f = []
    wildcards = []
    last = 0
    for match in re.compile(r"\{(?P<name>[\w]+)\}").finditer(filepattern):
        f.append(re.escape(filepattern[last : match.start()]))
        wildcard = match.group("name")
        if wildcard in wildcards:
            f.append(f"(?P={wildcard})")
        else:
            wildcards.append(wildcard)
            if wildcard == "ext":
                f.append(
                    f"(?P<{wildcard}>.*)"
                )  # this means ext will capture everything after 1st dot
            else:
                f.append(f"(?P<{wildcard}>" + r"[^\.\/]+)")
        last = match.end()
    f.append(re.escape(filepattern[last:]))
    f.append("$")
    return "".join(f)


@cache
def _compiled_regex(filepattern):
    return re.compile(regex_from_filepattern(filepattern))


class FileKey(
    namedtuple(
        "FileKey", ["experiment", "detector", "campaign", "measurement", "run", "timestamp"]
    )
):
    __slots__ = ()

    re_pattern = "(-(?P<experiment>[^-]+)(\\-(?P<detector>[^-]+)(\\-(?P<campaign>[^-]+)(\\-(?P<measurement>[^-]+)(\\-(?P<run>[^-]+)(\\-(?P<timestamp>[^-]+))?)?)?)?)?)?$"
    key_pattern = key_pattern()

    @property
    def name(self):
        return f"{self.experiment}-{self.detector}-{self.campaign}-{self.measurement}-{self.run}-{self.timestamp}"

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name

    @classmethod
    def get_filekey_from_pattern(cls, filename, pattern=None):
        pattern = str(cls.key_pattern) if pattern is None else str(pattern)
        match = _compiled_regex(pattern).match(filename)
        if match is None:
            msg = f"file name {filename} does not match the pattern {pattern}"
            raise ValueError(msg)
        d = match.groupdict()
        for entry in list(d):
            if entry not in cls._fields:
                d.pop(entry)
        for wildcard in cls._fields:
            if wildcard not in d:
                d[wildcard] = "*"
        if d["timestamp"] != "*" and not d["timestamp"].endswith("Z"):
            d["timestamp"] = convert_to_legend_timestamp(d["timestamp"])
        if "run" in d["run"]:
            d["run"] = convert_to_legend_run(d["run"])
        return cls(**d)

    @classmethod
    def parse_keypart(cls, keypart):
        match = re.match(cls.re_pattern, keypart)
        if match is None:
            msg = (
                f"key {keypart} does not match "
                "-{experiment}-{detector}-{campaign}-{measurement}-{run}-{timestamp}"
            )
            raise ValueError(msg)
        d = match.groupdict()
        for key in d:
            if d[key] is None:
                d[key] = "*"
        return cls(**d)

    def get_path_from_filekey(self, pattern, **kwargs):
        return smk.io.expand(pattern, **self._asdict(), **kwargs)

    @classmethod
    def get_full_path_from_filename(cls, filename, pattern, path_pattern):
        return cls.get_filekey_from_pattern(filename, pattern).get_path_from_filekey(path_pattern)
