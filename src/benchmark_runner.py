"""Benchmark runner for CLI AI coding assistants."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Sequence

from tabulate import tabulate

from src.scoring import (
    CategoryScore,
    ScoreCard,
    compute_category_score,
    compute_overall_score,
    rank_tools,
)
from src.tasks import ALL_TASKS, TASKS_BY_CATEGORY, VALID_CATEGORIES, BenchmarkTask


@dataclass(frozen=True)
class TestCategory:
    """Definition of a benchmark category."""

    name: str
    description: str
    tasks: tuple[BenchmarkTask, ...]
    max_score: float


@dataclass(frozen=True)
class BenchmarkResult:
    """Result of running a single benchmark task."""

    task_name: str
    tool_name: str
    score_card: ScoreCard
    output: str


# Type alias for a function that runs a CLI tool on a task.
# Returns (completion_score, correctness_score, output_text).
ToolRunner = Callable[[BenchmarkTask], tuple[float, float, str]]


def _build_categories() -> tuple[TestCategory, ...]:
    """Build category definitions from the task registry."""
    categories: list[TestCategory] = []
    descriptions = {
        "single_file_fix": "Bug diagnosis and targeted repair in a single file",
        "multi_file_refactor": "Coordinated changes across multiple files",
        "feature_implementation": "Building a new feature from a spec",
        "codebase_qa": "Understanding and answering questions about a codebase",
        "rapid_prototyping": "Generating a working prototype from a brief",
    }
    for cat_name in sorted(VALID_CATEGORIES):
        tasks = TASKS_BY_CATEGORY.get(cat_name, ())
        categories.append(
            TestCategory(
                name=cat_name,
                description=descriptions.get(cat_name, ""),
                tasks=tasks,
                max_score=20.0 * len(tasks),
            )
        )
    return tuple(categories)


CATEGORIES: tuple[TestCategory, ...] = _build_categories()


class BenchmarkRunner:
    """Runs benchmark tasks against CLI AI tools and collects results."""

    def __init__(self) -> None:
        self._results: list[BenchmarkResult] = []
        self._categories: tuple[TestCategory, ...] = CATEGORIES

    @property
    def results(self) -> tuple[BenchmarkResult, ...]:
        return tuple(self._results)

    @property
    def categories(self) -> tuple[TestCategory, ...]:
        return self._categories

    def run_task(
        self,
        task: BenchmarkTask,
        tool_name: str,
        runner: ToolRunner,
    ) -> BenchmarkResult:
        """Run a single task with a tool runner and record the result."""
        start = time.monotonic()
        completion, correctness, output = runner(task)
        elapsed = time.monotonic() - start

        score_card = ScoreCard(
            completion=completion,
            correctness=correctness,
            time_seconds=elapsed,
        )
        result = BenchmarkResult(
            task_name=task.name,
            tool_name=tool_name,
            score_card=score_card,
            output=output,
        )
        self._results = [*self._results, result]
        return result

    def run_all(
        self,
        tool_name: str,
        runner: ToolRunner,
    ) -> tuple[BenchmarkResult, ...]:
        """Run all tasks for a given tool."""
        new_results: list[BenchmarkResult] = []
        for task in ALL_TASKS:
            result = self.run_task(task, tool_name, runner)
            new_results.append(result)
        return tuple(new_results)

    def compute_scores(self, tool_name: str) -> None:
        """Compute the overall score for a tool from recorded results."""
        tool_results = [r for r in self._results if r.tool_name == tool_name]
        category_scores: list[CategoryScore] = []

        for category in self._categories:
            cat_results = [
                r for r in tool_results
                if r.task_name in {t.name for t in category.tasks}
            ]
            score_cards = tuple(r.score_card for r in cat_results)
            cat_score = compute_category_score(
                category=category.name,
                tool_name=tool_name,
                score_cards=score_cards,
            )
            category_scores.append(cat_score)

        return compute_overall_score(tool_name, category_scores)

    def generate_summary(self, tool_names: Sequence[str]) -> dict:
        """Generate a summary report as a dict."""
        overall_scores = [self.compute_scores(name) for name in tool_names]
        ranked = rank_tools(overall_scores)

        rows = []
        for os in ranked:
            row = {"tool": os.tool_name, "total": os.total, "max": os.max_possible}
            for cs in os.category_scores:
                row[cs.category] = cs.total_score
            rows.append(row)

        return {
            "rankings": [
                {"rank": i + 1, "tool": os.tool_name, "score": os.normalized}
                for i, os in enumerate(ranked)
            ],
            "details": rows,
        }


def _mock_runner(task: BenchmarkTask) -> tuple[float, float, str]:
    """Stub runner for demonstration. Returns placeholder scores."""
    return (5.0, 5.0, f"Mock output for {task.name}")


def main() -> None:
    """Run benchmarks with the mock runner and print results."""
    runner = BenchmarkRunner()
    tools = ["gemini_cli", "claude_code", "codex"]

    for tool in tools:
        runner.run_all(tool, _mock_runner)

    summary = runner.generate_summary(tools)

    headers = ["Rank", "Tool", "Score"]
    table = [
        [r["rank"], r["tool"], f"{r['score']:.1f}/100"]
        for r in summary["rankings"]
    ]
    print(tabulate(table, headers=headers, tablefmt="github"))


if __name__ == "__main__":
    main()
