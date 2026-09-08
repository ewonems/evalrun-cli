"""Command line entry point for the prompt eval runner."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .cases import CaseError, load_cases
from .scoring import SCORERS, score_cases

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="evalrun",
        description="Score prompt cases against local stub responses.",
    )
    parser.add_argument("cases", type=Path, help="INI file with case sections")
    parser.add_argument("--scorer", default="exact", choices=sorted(SCORERS))
    parser.add_argument("--stubs", type=Path, help="JSON map of prompt to stub response")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--fail-under", type=float, default=None, metavar="RATIO")
    return parser


def load_stubs(path: Path | None) -> dict[str, str]:
    if path is None:
        return {}
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"cannot read stubs: {exc}")
    if not isinstance(data, dict):
        raise SystemExit("stubs file must contain a JSON object")
    return {str(key): str(value) for key, value in data.items()}


def render_table(report) -> str:
    lines = [f"scorer={report.scorer} passed={report.passed}/{report.total}"]
    for result in report.results:
        mark = "ok" if result.passed else "fail"
        lines.append(f"{mark:>4} {result.name}: expected {result.expected!r} got {result.actual!r}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cases = load_cases(args.cases)
    except (OSError, CaseError) as exc:
        print(f"evalrun: {exc}", file=sys.stderr)
        return EXIT_USAGE
    responses = load_stubs(args.stubs)
    report = score_cases(cases, responses, args.scorer)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(render_table(report))
    if args.fail_under is not None and report.accuracy < args.fail_under:
        return EXIT_FAILED
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
