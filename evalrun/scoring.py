"""Scoring helpers for prompt evaluation runs."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .cases import Case

_WHITESPACE = re.compile(r"\s+")


def normalize(text: str) -> str:
    return _WHITESPACE.sub(" ", text.strip().lower())


def exact(expected: str, actual: str) -> bool:
    return normalize(expected) == normalize(actual)


def contains(expected: str, actual: str) -> bool:
    return normalize(expected) in normalize(actual)


SCORERS = {"exact": exact, "contains": contains}


@dataclass(frozen=True)
class Result:
    name: str
    passed: bool
    expected: str
    actual: str


@dataclass
class Report:
    scorer: str
    results: list[Result]

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def passed(self) -> int:
        return sum(1 for result in self.results if result.passed)

    @property
    def accuracy(self) -> float:
        return self.passed / self.total if self.total else 0.0

    def to_dict(self) -> dict:
        return {
            "scorer": self.scorer,
            "total": self.total,
            "passed": self.passed,
            "accuracy": round(self.accuracy, 4),
            "results": [
                {
                    "name": result.name,
                    "passed": result.passed,
                    "expected": result.expected,
                    "actual": result.actual,
                }
                for result in self.results
            ],
        }


def score_cases(cases: list[Case], responses: dict[str, str], scorer_name: str = "exact") -> Report:
    try:
        scorer = SCORERS[scorer_name]
    except KeyError:
        raise ValueError(f"unknown scorer {scorer_name!r}; choose from {sorted(SCORERS)}") from None
    results: list[Result] = []
    for case in cases:
        actual = responses.get(case.prompt, "")
        results.append(Result(case.name, scorer(case.expected, actual), case.expected, actual))
    return Report(scorer=scorer_name, results=results)
