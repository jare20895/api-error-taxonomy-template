"""Command-line entry point: `check CATALOG.json` lists problems; `render CATALOG.json` prints the Markdown reference."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .catalog import CatalogError, check, load, render

EXIT_OK = 0
EXIT_PROBLEMS = 1
EXIT_INVALID = 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="api-error-taxonomy", description="Check and render an API error code catalog."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "render"):
        p = sub.add_parser(name)
        p.add_argument("catalog", type=Path)
    args = parser.parse_args(argv)
    try:
        entries = load(args.catalog)
    except CatalogError as exc:
        print(f"api-error-taxonomy: {exc}", file=sys.stderr)
        return EXIT_INVALID
    if args.command == "render":
        sys.stdout.write(render(entries))
        return EXIT_OK
    problems = check(entries)
    for problem in problems:
        print(f"problem: {problem}")
    if problems:
        return EXIT_PROBLEMS
    print(f"ok: {len(entries)} error codes")
    return EXIT_OK
