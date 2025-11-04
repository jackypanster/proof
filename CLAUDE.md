# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

<!-- OPENSPEC:START -->
# OpenSpec Instructions

These instructions are for AI assistants working in this project.

Always open `@/openspec/AGENTS.md` when the request:
- Mentions planning or proposals (words like proposal, spec, change, plan)
- Introduces new capabilities, breaking changes, architecture shifts, or big performance/security work
- Sounds ambiguous and you need the authoritative spec before coding

Use `@/openspec/AGENTS.md` to learn:
- How to create and apply change proposals
- Spec format and conventions
- Project structure and guidelines

Keep this managed block so 'openspec update' can refresh the instructions.

<!-- OPENSPEC:END -->

## Project Overview

**Proof CLI** - A Click-based command line tool that inspects local git repositories for GitHub fingerprints. It wraps shell checks and reports whether a repository likely originated from GitHub.

**Tech Stack:**
- Python 3.9+ with Click framework
- Package manager: `uv` (version 0.6+)
- No test framework currently configured

## Core Commands

### Setup
```bash
uv sync  # Install dependencies and create .venv/
```

### Running the CLI
```bash
# Audit a repository for GitHub fingerprints
uv run proof audit /path/to/repo

# Test on this repository itself
uv run proof audit .
```

### Exit Codes
- `0` - No suspicious GitHub fingerprints detected
- `2` - One or more heuristics suggest GitHub origin
- `1` - Command failed (invalid path, git error, check crashed)

## Architecture

### Entry Point
- **CLI entry:** `src/proof/cli.py` defines the Click command group and `audit` command
- **Package config:** `pyproject.toml` exposes `proof = "proof.cli:cli"` as console script

### Core Logic (`src/proof/cli.py`)

The `audit` command executes 5 checks sequentially defined in the `CHECKS` tuple (key, label, command, allowed_returncodes):

1. **Git remotes** - `git remote -v`
2. **Merge signatures** - searches commit history for GitHub-specific patterns (web-flow, PR merges, Co-authored-by)
3. **Noreply emails** - finds `@noreply.github.com` addresses in commit metadata
4. **GitHub directory** - tests for `.github/` and lists files
5. **Source references** - Python-based recursive file scan for `github.com` or `actions/` strings (ignores `node_modules`, `dist`, `.git`, `.venv`)

### Key Functions

- `_ensure_git_repository(repo_path)` - Validates the target is a git repository via `git rev-parse --is-inside-work-tree`
- `_run_command(repo_path, command)` - Executes shell commands in bash with `LC_ALL=C` environment
- `_search_source_references(repo_path)` - Custom Python scanner that walks the file tree (limit 50 matches)

### Design Patterns

- **Fast-fail approach:** Any check returning stderr or an unexpected exit code raises `ClickException` immediately
- **Suspicious flag tracking:** Output from any check increments the `suspicious` counter; >0 results in exit code 2
- **Shell command execution:** Uses `subprocess.run` with `bash -lc` for shell checks; Python's `os.walk` for file scanning
- **Error handling:** Minimal try-catch; relies on subprocess return codes and Click's exception handling

## Development Notes

### Code Style
- Uses Chinese for user-facing messages and docstrings
- Type hints via `from __future__ import annotations`
- Follows Pythonic patterns: list comprehensions, f-strings, context managers

### Adding New Checks
Append to the `CHECKS` tuple in `cli.py`:
```python
("check-key", "Display Label", "shell command", (0, 1))  # allowed return codes
```

For Python-based checks like `source-references`, add a helper function and handle it specially in the audit loop.

### No Tests Currently
The project has no test files. Manual testing:
```bash
uv run proof audit .  # Should exit 2 due to .github/ presence
```

## Important Constraints

- Requires git to be installed and accessible in PATH
- Requires bash shell for command execution
- Requires `egrep`, `grep`, `find`, and `test` utilities
- File scanning ignores binary files (uses `encoding='utf-8', errors='ignore'`)
