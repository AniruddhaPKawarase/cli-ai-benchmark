"""Task definitions for each benchmark category."""

from __future__ import annotations

from dataclasses import dataclass

VALID_CATEGORIES = frozenset({
    "single_file_fix",
    "multi_file_refactor",
    "feature_implementation",
    "codebase_qa",
    "rapid_prototyping",
})

VALID_DIFFICULTIES = frozenset({"easy", "medium", "hard"})


@dataclass(frozen=True)
class BenchmarkTask:
    """A single benchmark task definition."""

    name: str
    description: str
    expected_output_pattern: str
    category: str
    difficulty: str

    def __post_init__(self) -> None:
        if self.category not in VALID_CATEGORIES:
            raise ValueError(
                f"Invalid category '{self.category}'. "
                f"Must be one of: {sorted(VALID_CATEGORIES)}"
            )
        if self.difficulty not in VALID_DIFFICULTIES:
            raise ValueError(
                f"Invalid difficulty '{self.difficulty}'. "
                f"Must be one of: {sorted(VALID_DIFFICULTIES)}"
            )
        if not self.name.strip():
            raise ValueError("Task name must not be empty")
        if not self.description.strip():
            raise ValueError("Task description must not be empty")


# --- Single-File Fix ---

TASK_FIX_OFF_BY_ONE = BenchmarkTask(
    name="fix_off_by_one",
    description=(
        "Fix an off-by-one error in a Python function that computes "
        "pagination offsets. The function returns incorrect results "
        "for the last page."
    ),
    expected_output_pattern=r"def paginate\(.+\).*return.*offset",
    category="single_file_fix",
    difficulty="easy",
)

TASK_FIX_NULL_HANDLING = BenchmarkTask(
    name="fix_null_handling",
    description=(
        "Fix a TypeScript function that crashes on null input. "
        "Add proper null checks and return a default value."
    ),
    expected_output_pattern=r"(if|===\s*null|\?\?|optional chaining)",
    category="single_file_fix",
    difficulty="medium",
)

# --- Multi-File Refactor ---

TASK_EXTRACT_SERVICE = BenchmarkTask(
    name="extract_service_layer",
    description=(
        "Extract business logic from a Flask route handler into a "
        "separate service module. Update imports and ensure all "
        "existing tests still pass."
    ),
    expected_output_pattern=r"class\s+\w+Service",
    category="multi_file_refactor",
    difficulty="hard",
)

TASK_RENAME_ACROSS_FILES = BenchmarkTask(
    name="rename_across_files",
    description=(
        "Rename a class from UserManager to UserService across 4 files: "
        "model, controller, test, and config. All references must update."
    ),
    expected_output_pattern=r"UserService",
    category="multi_file_refactor",
    difficulty="medium",
)

# --- Feature Implementation ---

TASK_ADD_PAGINATION = BenchmarkTask(
    name="add_pagination_endpoint",
    description=(
        "Add a paginated GET endpoint to an Express.js API. "
        "Support page and limit query params with sensible defaults."
    ),
    expected_output_pattern=r"(page|limit|offset|pagination)",
    category="feature_implementation",
    difficulty="medium",
)

TASK_ADD_AUTH_MIDDLEWARE = BenchmarkTask(
    name="add_auth_middleware",
    description=(
        "Implement JWT authentication middleware for a FastAPI app. "
        "Validate tokens, extract user claims, return 401 on failure."
    ),
    expected_output_pattern=r"(jwt|token|401|Unauthorized)",
    category="feature_implementation",
    difficulty="hard",
)

# --- Codebase Q&A ---

TASK_EXPLAIN_ARCHITECTURE = BenchmarkTask(
    name="explain_architecture",
    description=(
        "Given a Django project with 12 apps, explain the data flow "
        "from HTTP request to database write for the order creation endpoint."
    ),
    expected_output_pattern=r"(view|serializer|model|database|request)",
    category="codebase_qa",
    difficulty="medium",
)

TASK_FIND_SECURITY_ISSUE = BenchmarkTask(
    name="find_security_issue",
    description=(
        "Review a Node.js codebase and identify an SQL injection "
        "vulnerability in the search endpoint. Explain the fix."
    ),
    expected_output_pattern=r"(SQL injection|parameterized|prepared statement)",
    category="codebase_qa",
    difficulty="hard",
)

# --- Rapid Prototyping ---

TASK_PROTOTYPE_CLI_TOOL = BenchmarkTask(
    name="prototype_cli_tool",
    description=(
        "Generate a Python CLI tool using argparse that converts "
        "CSV files to JSON. Support stdin, file input, and pretty printing."
    ),
    expected_output_pattern=r"(argparse|csv|json|ArgumentParser)",
    category="rapid_prototyping",
    difficulty="easy",
)

TASK_PROTOTYPE_REST_API = BenchmarkTask(
    name="prototype_rest_api",
    description=(
        "Generate a minimal Flask REST API with CRUD endpoints for "
        "a 'notes' resource. Include in-memory storage and input validation."
    ),
    expected_output_pattern=r"(Flask|route|POST|GET|DELETE)",
    category="rapid_prototyping",
    difficulty="medium",
)

# --- All Tasks ---

ALL_TASKS: tuple[BenchmarkTask, ...] = (
    TASK_FIX_OFF_BY_ONE,
    TASK_FIX_NULL_HANDLING,
    TASK_EXTRACT_SERVICE,
    TASK_RENAME_ACROSS_FILES,
    TASK_ADD_PAGINATION,
    TASK_ADD_AUTH_MIDDLEWARE,
    TASK_EXPLAIN_ARCHITECTURE,
    TASK_FIND_SECURITY_ISSUE,
    TASK_PROTOTYPE_CLI_TOOL,
    TASK_PROTOTYPE_REST_API,
)

TASKS_BY_CATEGORY: dict[str, tuple[BenchmarkTask, ...]] = {}
for _task in ALL_TASKS:
    _existing = TASKS_BY_CATEGORY.get(_task.category, ())
    TASKS_BY_CATEGORY[_task.category] = (*_existing, _task)
