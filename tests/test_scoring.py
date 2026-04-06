"""Tests for scoring logic."""

import pytest

from src.scoring import (
    CategoryScore,
    OverallScore,
    ScoreCard,
    compute_category_score,
    compute_overall_score,
    rank_tools,
)


class TestScoreCard:
    """Tests for ScoreCard validation and properties."""

    def test_valid_score_card(self) -> None:
        sc = ScoreCard(completion=8.0, correctness=7.0, time_seconds=12.5)
        assert sc.completion == 8.0
        assert sc.correctness == 7.0
        assert sc.time_seconds == 12.5
        assert sc.total == 15.0

    def test_perfect_score(self) -> None:
        sc = ScoreCard(completion=10.0, correctness=10.0, time_seconds=1.0)
        assert sc.total == 20.0

    def test_zero_score(self) -> None:
        sc = ScoreCard(completion=0.0, correctness=0.0, time_seconds=0.0)
        assert sc.total == 0.0

    def test_completion_out_of_range_raises(self) -> None:
        with pytest.raises(ValueError, match="completion must be 0-10"):
            ScoreCard(completion=11.0, correctness=5.0, time_seconds=1.0)

    def test_negative_completion_raises(self) -> None:
        with pytest.raises(ValueError, match="completion must be 0-10"):
            ScoreCard(completion=-1.0, correctness=5.0, time_seconds=1.0)

    def test_correctness_out_of_range_raises(self) -> None:
        with pytest.raises(ValueError, match="correctness must be 0-10"):
            ScoreCard(completion=5.0, correctness=10.1, time_seconds=1.0)

    def test_negative_time_raises(self) -> None:
        with pytest.raises(ValueError, match="time_seconds must be >= 0"):
            ScoreCard(completion=5.0, correctness=5.0, time_seconds=-1.0)

    def test_frozen(self) -> None:
        sc = ScoreCard(completion=5.0, correctness=5.0, time_seconds=1.0)
        with pytest.raises(AttributeError):
            sc.completion = 6.0  # type: ignore[misc]


class TestCategoryScore:
    """Tests for CategoryScore."""

    def test_normalized_score(self) -> None:
        cs = CategoryScore(
            category="single_file_fix",
            tool_name="test_tool",
            total_score=15.0,
            max_possible=20.0,
        )
        assert cs.normalized == 75.0

    def test_normalized_zero_max(self) -> None:
        cs = CategoryScore(
            category="empty",
            tool_name="test_tool",
            total_score=0.0,
            max_possible=0.0,
        )
        assert cs.normalized == 0.0


class TestOverallScore:
    """Tests for OverallScore aggregation."""

    def test_total_and_max(self) -> None:
        cs1 = CategoryScore("cat1", "tool", 15.0, 20.0)
        cs2 = CategoryScore("cat2", "tool", 18.0, 20.0)
        overall = OverallScore(tool_name="tool", category_scores=(cs1, cs2))
        assert overall.total == 33.0
        assert overall.max_possible == 40.0
        assert overall.normalized == 82.5

    def test_all_zeros(self) -> None:
        cs1 = CategoryScore("cat1", "tool", 0.0, 20.0)
        cs2 = CategoryScore("cat2", "tool", 0.0, 20.0)
        overall = OverallScore(tool_name="tool", category_scores=(cs1, cs2))
        assert overall.total == 0.0
        assert overall.normalized == 0.0

    def test_all_perfect(self) -> None:
        cs1 = CategoryScore("cat1", "tool", 20.0, 20.0)
        cs2 = CategoryScore("cat2", "tool", 20.0, 20.0)
        overall = OverallScore(tool_name="tool", category_scores=(cs1, cs2))
        assert overall.total == 40.0
        assert overall.normalized == 100.0

    def test_empty_categories(self) -> None:
        overall = OverallScore(tool_name="tool", category_scores=())
        assert overall.total == 0.0
        assert overall.normalized == 0.0


class TestComputeFunctions:
    """Tests for compute_category_score and compute_overall_score."""

    def test_compute_category_score(self) -> None:
        cards = [
            ScoreCard(completion=9.0, correctness=8.0, time_seconds=5.0),
            ScoreCard(completion=7.0, correctness=6.0, time_seconds=8.0),
        ]
        cs = compute_category_score("test_cat", "my_tool", cards)
        assert cs.category == "test_cat"
        assert cs.tool_name == "my_tool"
        assert cs.total_score == 30.0
        assert cs.max_possible == 40.0

    def test_compute_overall_score(self) -> None:
        cs1 = CategoryScore("cat1", "tool", 15.0, 20.0)
        cs2 = CategoryScore("cat2", "tool", 18.0, 20.0)
        overall = compute_overall_score("tool", [cs1, cs2])
        assert overall.tool_name == "tool"
        assert overall.total == 33.0


class TestRankTools:
    """Tests for ranking."""

    def test_ranking_order(self) -> None:
        low = OverallScore("low", (CategoryScore("c", "low", 5.0, 20.0),))
        mid = OverallScore("mid", (CategoryScore("c", "mid", 10.0, 20.0),))
        high = OverallScore("high", (CategoryScore("c", "high", 18.0, 20.0),))
        ranked = rank_tools([low, high, mid])
        assert [r.tool_name for r in ranked] == ["high", "mid", "low"]

    def test_ranking_tied(self) -> None:
        a = OverallScore("a", (CategoryScore("c", "a", 10.0, 20.0),))
        b = OverallScore("b", (CategoryScore("c", "b", 10.0, 20.0),))
        ranked = rank_tools([a, b])
        assert len(ranked) == 2
        assert ranked[0].total == ranked[1].total

    def test_ranking_empty(self) -> None:
        assert rank_tools([]) == []
