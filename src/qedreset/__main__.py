"""Command line: python -m qedreset {figures,timeline,verify}."""

import argparse
import sys
from pathlib import Path

import matplotlib

from .data import ROOT, verify


def main(argv=None):
    parser = argparse.ArgumentParser(prog="qedreset", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    figures = commands.add_parser("figures", help="redraw the data figures of the report")
    figures.add_argument("numbers", nargs="*", type=int, help="figure numbers (default: all)")
    timeline = commands.add_parser("timeline", help="redraw the project timeline")
    for command in (figures, timeline):
        command.add_argument("--out", type=Path, default=ROOT / "build",
                             help="output folder (default: build/)")
    commands.add_parser("verify", help="check the archived data against SHA256SUMS")
    args = parser.parse_args(argv)

    if args.command == "verify":
        result = verify()
        for name, matches in result.items():
            print(f"{'ok  ' if matches else 'FAIL'}  {name}")
        return 0 if result and all(result.values()) else 1

    matplotlib.use("Agg")
    args.out.mkdir(parents=True, exist_ok=True)
    if args.command == "timeline":
        from .timeline import render
        print(render(args.out))
        return 0

    from .figures import FIGURES, render
    unknown = set(args.numbers) - set(FIGURES)
    if unknown:
        parser.error(f"no data figure {sorted(unknown)}; choose from {sorted(FIGURES)}")
    for number in args.numbers or FIGURES:
        print(render(number, args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
