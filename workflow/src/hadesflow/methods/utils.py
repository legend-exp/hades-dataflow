"""
Conversions of run and timestamp between keys (r001, 20240328T161006Z) and
DAQ file names (run0001, 240328T161006).
"""

from __future__ import annotations

import re
from datetime import datetime


def convert_to_daq_timestamp(value):
    return datetime.strftime(datetime.strptime(value, "%Y%m%dT%H%M%SZ"), "%y%m%dT%H%M%S")


def convert_to_legend_timestamp(value):
    return datetime.strftime(datetime.strptime(value, "%y%m%dT%H%M%S"), "%Y%m%dT%H%M%SZ")


def convert_to_legend_run(value):
    return re.sub(r"run\d{1}(\d{3})", r"r\1", value)


def convert_to_daq_run(value):
    return re.sub(r"r(\d{3})", r"run0\1", value)
