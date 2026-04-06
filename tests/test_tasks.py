"""Tests for task definitions."""

import pytest

from src.tasks import (
    ALL_TASKS,
    TASKS_BY_CATEGORY,
    VALID_CATEGORIES,
    VALID_DIFFICULTIES,
    BenchmarkTask,
)


class TestTaskFields:
    """Verify all tasks have required fields populated."""

    @pytest.mark.parametrize("task", ALL_TASKS, ids=lambda t: t.name)
    def test_task_has_name(self, task: BenchmarkTask) -> None:
        assert task.name.strip() != ""

    @pytest.mark.parametrize("task", ALL_TASKS, ids=lambda t: t.name)
    def test_task_has_description(self, task: BenchmarkTask) -> None:
        assert task.description.strip() != ""

    @pytest.mark.parametrize("task", ALL_TASKS, ids=lambda t: t.name)
    def test_task_has_expected_output_pattern(self, task: BenchmarkTask) -> None:
        assert task.expected_output_pattern.strip() != ""

    @pytest.mark.parametrize("task", ALL_TASKS, ids=lambda t: t.name)
    def test_task_has_valid_category(self, task: BenchmarkTask) -> None:
        assert task.category in VALID_CATEGORIES

    @pytest.mark.parametrize("task", ALL_TASKS, ids=lambda t: t.name)
    def test_task_has_valid_difficulty(self, task: BenchmarkTask) -> None:
        assert task.difficulty in VALID_DIFFICULTIES


class TestTaskUniqueness:
    """Verify no duplicate task names."""

    def test_no_duplicate_names(self) -> None:
        names = [t.name for t in ALL_TASKS]
        assert len(names) == len(set(names)), f"Duplicate names: {names}"


class TestTaskCategories:
    """Verify category coverage."""

    def test_all_categories_have_tasks(self) -> None:
        for cat in VALID_CATEGORIES:
            assert cat in TASKS_BY_CATEGORY, f"No tasks for category: {cat}"
            assert len(TASKS_BY_CATEGORY[cat]) >= 1

    def test_total_task_count(self) -> None:
        assert len(ALL_TASKS) == 10

    def test_tasks_per_category(self) -> None:
        for cat in VALID_CATEGORIES:
            assert len(TASKS_BY_CATEGORY[cat]) == 2, (
                f"Expected 2 tasks for {cat}, got {len(TASKS_BY_CATEGORY[cat])}"
            )


class TestTaskValidation:
    """Test that invalid tasks raise errors."""

    def test_invalid_category_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid category"):
            BenchmarkTask(
                name="bad",
                description="bad task",
                expected_output_pattern=".*",
                category="nonexistent",
                difficulty="easy",
            )

    def test_invalid_difficulty_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid difficulty"):
            BenchmarkTask(
                name="bad",
                description="bad task",
                expected_output_pattern=".*",
                category="single_file_fix",
                difficulty="impossible",
            )

    def test_empty_name_raises(self) -> None:
        with pytest.raises(ValueError, match="Task name must not be empty"):
            BenchmarkTask(
                name="   ",
                description="desc",
                expected_output_pattern=".*",
                category="single_file_fix",
                difficulty="easy",
            )

    def test_empty_description_raises(self) -> None:
        with pytest.raises(ValueError, match="Task description must not be empty"):
            BenchmarkTask(
                name="valid_name",
                description="   ",
                expected_output_pattern=".*",
                category="single_file_fix",
                difficulty="easy",
            )

    def test_frozen(self) -> None:
        task = ALL_TASKS[0]
        with pytest.raises(AttributeError):
            task.name = "changed"  # type: ignore[misc]
