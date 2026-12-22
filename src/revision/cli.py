from __future__ import annotations

import argparse

from revision.candidates import run_candidates
from revision.figures import BUILDERS, generate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MuMoMet revision figures. Analysis is the existing mumomet package.")
    commands = parser.add_subparsers(dest="command", required=True)
    candidates_parser = commands.add_parser("candidates", help="Write Fig. 1i candidate PDFs for the two GR takes")
    candidates_parser.add_argument("--signal", choices=("position", "velocity"), default="velocity")
    commands.add_parser("list", help="List figure ids this package can write")
    generate_parser = commands.add_parser("generate", help="Write figures from the existing estimators")
    generate_parser.add_argument("figures", nargs="+")
    generate_parser.add_argument(
        "--include-held",
        action="store_true",
        help="Also write edf07. fig04b_right and fig04c_right use the current peak rule and are marked NOT FINAL.",
    )
    args = parser.parse_args(argv)
    if args.command == "list":
        names = sorted(set(BUILDERS) | {"fig01", "fig02"}) + [
            "fig01h", "fig01i", "fig01j",
            "fig04a_left", "fig04a_right",
            "fig04b_left", "fig04b_right",
            "fig04c_left", "fig04c_right",
            "fig04d_left", "fig04d_right",
            "edf07",
        ]
        print("\n".join(names))
        return 0
    if args.command == "candidates":
        out = run_candidates(signal=args.signal)
        print(out)
        return 0
    generate(args.figures, include_held=args.include_held)
    return 0
