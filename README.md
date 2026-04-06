# CLI AI Benchmark Suite

Standardized benchmark framework for evaluating terminal-based AI coding assistants. Provides reproducible, scored comparisons across real-world development tasks.

## Overview

This suite measures how well CLI AI tools (Gemini CLI, Claude Code, Codex, etc.) perform on tasks that mirror actual developer workflows. Each tool is evaluated on **completion** and **correctness** across five categories, producing a normalized score out of 100.

## Benchmark Categories

| # | Category | What It Tests |
|---|----------|---------------|
| 1 | **Single-File Fix** | Bug diagnosis and targeted repair in a single file |
| 2 | **Multi-File Refactor** | Coordinated changes across multiple files while preserving behavior |
| 3 | **Feature Implementation** | Building a new feature from a natural-language spec |
| 4 | **Codebase Q&A** | Understanding and answering questions about an existing codebase |
| 5 | **Rapid Prototyping** | Generating a working prototype from a brief description |

Each category contains 2 benchmark tasks (10 tasks total).

## Scoring System

Every task is scored on two axes:

- **Completion** (0-10): Did the tool produce a full response that addresses the prompt?
- **Correctness** (0-10): Is the output functionally correct, idiomatic, and free of errors?

**Category score** = sum of (completion + correctness) for all tasks in that category.
**Overall score** = sum of all category scores, normalized to 100.

## Results Summary

| Tool | Single-File Fix | Multi-File Refactor | Feature Impl | Codebase Q&A | Rapid Prototyping | **Total** |
|------|:-:|:-:|:-:|:-:|:-:|:-:|
| **Gemini CLI** | 18/20 | 14/20 | 15/20 | 16/20 | 18/20 | **81/100** |
| **Claude Code** | 20/20 | 19/20 | 18/20 | 19/20 | 18/20 | **94/100** |
| **Codex** | 17/20 | 16/20 | 16/20 | 16/20 | 16/20 | **81/100** |

## Quick Start

```bash
# Clone the repo
git clone https://github.com/AniruddhaKawarase/cli-ai-benchmark.git
cd cli-ai-benchmark

# Install dependencies
pip install -r requirements.txt

# Run the benchmarks
python -m src.benchmark_runner

# Run tests
pytest tests/ -v
```

## Verdict

**Claude Code wins overall** with 94/100, demonstrating the strongest combination of completion accuracy and correctness across all categories.

**Gemini CLI wins speed and prototyping** -- it matches Claude Code on rapid prototyping and single-file fixes, and its speed advantage makes it the best choice for quick iterations.

**Optimal setup: use both.** Claude Code for complex multi-file work and feature implementation; Gemini CLI for fast prototyping and single-file tasks.

## Author

**Aniruddha Kawarase**
Companion repository for the Medium article: *Gemini CLI vs Claude Code vs Codex -- Which Terminal AI Actually Ships Code?*

## License

MIT
