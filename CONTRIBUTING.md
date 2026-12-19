# Contributing to Ultron

Thank you for your interest in contributing to Ultron! This guide covers everything you need to know — from why to contribute, to how to submit your first pull request.

---

## Why Contribute?

Contributing isn't just about code — it's about building the future of on-device AI together.

### Paper Acknowledgment

All contributors with merged pull requests will be acknowledged as contributors on the Ultron paper release.

### Path to Maintainership

Consistent contributors can grow into project maintainers:

- **Contributor** — anyone with a merged PR
- **Reviewer** — invited after 3+ merged PRs in a domain area, can review PRs
- **Maintainer** — reviewers who demonstrate sustained engagement and good judgment

### Recognition

Contributors are recognized in release notes and on the GitHub repository.

---

## Ways to Contribute

### Good First Contributions

- Documentation improvements and typo fixes
- Bug reports with reproducible steps
- New eval datasets and scorers
- Test coverage improvements

### Ideal Contributions

- Bug fixes with tests
- Performance improvements
- New tools, engines, or agents following the [registry pattern](docs/development/contributing.md#registry-pattern)
- New channel integrations (Telegram, Discord, Slack, etc.)

### Harder to Review

For major extensions, large refactors, or changes to core abstractions, open an issue for discussion before starting a PR.

### May Not Be Accepted

- Changes that break backwards compatibility in the public API
- Significant new dependencies without justification
- Changes that add friction to the user experience

---

## Getting Started

### Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.11–3.13 | Supported by pyproject.toml |
| [uv](https://docs.astral.sh/uv/) | Latest | Python package manager |
| Node.js | 22+ | Needed for frontend and some integrations |
| Rust | Stable | Needed only to build the native extension |

### Setup

For core development and linting:

```
uv sync --extra dev
```

For server tests, also install the server dependencies:

```
uv sync --extra dev --extra server
```

The repository has many optional integrations. Installing only dev does not install every optional provider, channel, browser, desktop, or ML dependency.

---

## Testing

**Choose the test command for your operating system. Do not run the entire unfiltered test tree on Windows.** The test tree includes live/cloud/hub tests and optional integrations, and the project CI deliberately uses different test groups on Linux and Windows.

### Windows

Run the same Python test groups used by the Windows CI job, plus the local-brain regression tests:

```
.\scripts\test-windows.ps1
```

This script installs the extras required by each group, excludes live/cloud tests where CI does so, and stops on the first failure. It does not build the optional Rust extension.

### Linux

The CI full-suite environment installs the dependencies and filters out tests that require live services, cloud credentials, or hub downloads:

```
uv sync --extra dev --extra framework-comparison --extra server --extra inference-cloud
uv run pytest tests/ -n auto -q --tb=short -m "not live and not cloud and not hub" --cov=ultron --cov-report=term-missing
```

### Focused tests

For a focused change, run the relevant test file first. For the local Ollama desktop brain:

```
uv sync --extra dev --extra server
uv run pytest tests/test_brain_providers.py -q
```

### Lint and formatting

```
uv run ruff check src/ tests/
uv run ruff format --check src/ tests/
```

---

## Pre-commit Hooks

Install the hooks with:

```
uv run pre-commit install
```

For detailed development setup, code conventions, and project structure, see the [Development Guide](docs/development/contributing.md).

---

## Proposing Changes

For non-trivial features or refactors, open an issue for discussion first. Use the appropriate issue template:

- **Bug Report** — for reproducible bugs
- **Feature Request** — for new functionality
- **New Eval Dataset** — for evaluation datasets

---

## Pull Request Process

Before submitting:

1. Run the operating-system-appropriate tests above.
2. Run Ruff lint and formatting checks.
3. Add tests for new functionality.
4. Follow the registry pattern for new components.

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add FAISS memory backend
fix: handle empty tool responses in orchestrator
docs: update engine discovery documentation
test: add coverage for BM25 backend
```

Keep the first line under 72 characters and reference relevant issues when applicable.

---

## Contribution Areas

| Area | What to Build | Guide |
|---|---|---|
| **Intelligence** | Model catalog entries, routing strategies | [Dev Guide](docs/development/contributing.md) |
| **Engines** | New inference backends | [Dev Guide](docs/development/contributing.md) |
| **Agents** | New agent types and improvements | [Dev Guide](docs/development/contributing.md) |
| **Tools** | Browser and API integrations | [Dev Guide](docs/development/contributing.md) |
| **Learning** | Router policies and reward functions | [Dev Guide](docs/development/contributing.md) |
| **Evals** | Datasets, scorers, benchmarks | [Dev Guide](docs/development/contributing.md) |
| **Channels** | Telegram, Discord, Slack, and others | [Dev Guide](docs/development/contributing.md) |
| **Rust Port** | PyO3 bindings and crate parity | See rust/ |

---

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you agree to uphold it.
