from __future__ import annotations

import argparse

from dbetto import Props
from dspeed import build_dsp
from legenddataflowscripts.utils import build_log


def build_dsp_hades():
    argparser = argparse.ArgumentParser()
    argparser.add_argument(
        "--processing-chain", help="processing chain file(s)", required=True, nargs="*"
    )
    argparser.add_argument("--log", help="log file name")
    argparser.add_argument("--log-config", help="log config file")
    argparser.add_argument(
        "--database", help="dsp parameter file(s) of the detector", nargs="*", default=[]
    )
    argparser.add_argument("--input", help="raw tier file")
    argparser.add_argument("--output", help="dsp tier file")
    args = argparser.parse_args()

    build_log(args.log_config, args.log)

    db = Props.read_from(args.database)
    proc_chain = Props.read_from(args.processing_chain)

    build_dsp(
        args.input,
        args.output,
        proc_chain,
        database=db,
        write_mode="r",
        buffer_len=1000,
        block_width=16,
        lh5_tables="raw",
        base_group="",
    )
