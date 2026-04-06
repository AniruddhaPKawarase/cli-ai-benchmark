"""Scoring logic for CLI AI benchmarks."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class ScoreCard:
    """Individual task score."""

    completion: float  # 0-10
    correctness: float  # 0-10
    time_seconds: float

    def __post_init__(self) -> None:
        if not (0 <= self.completion <= 10):
            raise ValueError(f"completion must be 0-10, got {self.completion}")
        if not (0 <= self.correctness <= 10):
            raise ValueError(f"correctness must be 0-10, got {self.correctness}")
        if self.time_seconds < 0:
            raise ValueError(f"time_seconds must be >= 0, got {self.time_seconds}")

    @property
    def total(self) -> float:
        return self.completion + self.correctness


@dataclass(frozen=True)
class CategoryScore:
    """Aggregated score for one category and one tool."""

    category: str
    tool_name: str
    total_score: float
    max_possible: float

    @property
    def normalized(self) -> float:
        if self.max_possible == 0:
            return 0.0
        return (self.total_score / self.max_possible) * 100


@dataclass(frozen=True)
class OverallScore:
    """Overall score aggregating all categories for one tool."""

    tool_name: str
    category_scores: tuple[CategoryScore, ...]

    @property
    def total(self) -> float:
        return sum(cs.total_score for cs in self.category_scores)

    @property
    def max_possible(self) -> float:
        return sum(cs.max_possible for cs in self.category_scores)

    @property
    def normalized(self) -> float:
        if self.max_possible == 0:
            return 0.0
        return (self.total / self.max_possible) * 100


def compute_category_score(
    category: str,
    tool_name: str,
    score_cards: Sequence[ScoreCard],
    max_score_per_task: float = 20.0,
) -> CategoryScore:
    """Compute a CategoryScore from a sequence of ScoreCards."""
    total = sum(sc.total for sc in score_cards)
    max_possible = max_score_per_task * len(score_cards)
    return CategoryScore(
        category=category,
        tool_name=tool_name,
        total_score=total,
        max_possible=max_possible,
    )


def compute_overall_score(
    tool_name: str,
    category_scores: Sequence[CategoryScore],
) -> OverallScore:
    """Aggregate category scores into an overall score."""
    return OverallScore(
        tool_name=tool_name,
        category_scores=tuple(category_scores),
    )


def rank_tools(overall_scores: Sequence[OverallScore]) -> list[OverallScore]:
    """Return overall scores sorted by total descending (best first)."""
    return sorted(overall_scores, key=lambda os: os.total, reverse=True)
