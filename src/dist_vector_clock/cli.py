"""CLI for dist-vector-clock."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import VectorClock


def build_parser():
    p = argparse.ArgumentParser(
        prog="dist-vector-clock", description="Compare and merge vector clocks."
    )
    p.add_argument("--a", required=True, help='clock A JSON object, e.g. {"n1":2}')
    p.add_argument("--b", required=True, help="clock B JSON object")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        clock_a = VectorClock("n1", json.loads(args.a))
        clock_b = VectorClock("n2", json.loads(args.b))
        result = {"relation": clock_a.compare(clock_b), "merged": clock_a.merge(clock_b).to_dict()}
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"{result['relation']} merged={result['merged']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
