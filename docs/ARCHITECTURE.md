# OpenAPILint Architecture

## Source Modules

- `src/openapilint/__init__.py`
- `src/openapilint/cli.py`
- `src/openapilint/linter.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
