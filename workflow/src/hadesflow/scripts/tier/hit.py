from __future__ import annotations

import argparse

from dbetto import Props
from legenddataflowscripts.utils import build_log
from pygama.hit import build_hit


def build_hit_hades():
    argparser = argparse.ArgumentParser()
    argparser.add_argument("--config", help="hit config file(s)", required=True, nargs="*")
    argparser.add_argument(
        "--pars",
        help="hit parameter file(s), their 'pars' entries are added to the config",
        required=True,
        nargs="*",
    )
    argparser.add_argument("--log", help="log file name")
    argparser.add_argument("--log-config", help="log config file")
    argparser.add_argument("--input", help="dsp tier file")
    argparser.add_argument("--output", help="hit tier file")
    args = argparser.parse_args()

    build_log(args.log_config, args.log)

    db = Props.read_from(args.config)
    pars = Props.read_from(args.pars)["pars"]
    db = Props.add_to(db, pars)

    build_hit(args.input, hit_config=db, outfile=args.output, lh5_tables=["/dsp"])
