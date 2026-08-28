"""Load prompt evaluation cases from an INI file."""

from __future__ import annotations

import configparser
from dataclasses import dataclass, field
from pathlib import Path


class CaseError(ValueError):
    """Raised when a case file is malformed or missing required fields."""


@dataclass(frozen=True)
class Case:
    name: str
    prompt: str
    expected: str
    tags: tuple[str, ...] = field(default_factory=tuple)


def _split_tags(raw: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in raw.split(",") if part.strip())


def parse_cases(text: str) -> list[Case]:
    parser = configparser.ConfigParser()
    try:
        parser.read_string(text)
    except configparser.Error as exc:
        raise CaseError(f"invalid INI: {exc}") from exc

    cases: list[Case] = []
    seen: set[str] = set()
    for section in parser.sections():
        if not section.startswith("case:"):
            raise CaseError(f"unexpected section {section!r}")
        name = section[len("case:"):].strip()
        if not name:
            raise CaseError("case name is empty")
        if name in seen:
            raise CaseError(f"duplicate case {name!r}")
        seen.add(name)
        prompt = parser.get(section, "prompt", fallback="").strip()
        expected = parser.get(section, "expected", fallback="").strip()
        if not prompt or not expected:
            raise CaseError(f"case {name!r} needs prompt and expected")
        tags = _split_tags(parser.get(section, "tags", fallback=""))
        cases.append(Case(name=name, prompt=prompt, expected=expected, tags=tags))
    if not cases:
        raise CaseError("no cases found")
    return cases


def load_cases(path: Path) -> list[Case]:
    return parse_cases(Path(path).read_text(encoding="utf-8"))
