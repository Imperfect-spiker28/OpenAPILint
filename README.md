# OpenAPILint

Zero-dependency OpenAPI 3.x specification linter, `$ref` resolver, and security-gate CLI for CI/CD.

## Rules
- `OA001`: Validates OpenAPI `3.x` version, `info.title`, `info.version`, and non-empty `paths`.
- `OA002`: Ensures every operation has a unique `operationId` and non-empty `responses`.
- `OA003`: Flags missing `summary`/`description` and mutating operations (`POST`/`PUT`/`PATCH`/`DELETE`) without security definitions.
- `OA004`: Resolves local JSON Pointer `$ref` links (`#/components/...`) and reports broken references.

## Quick Start

```bash
pip install -e .
openapilint check openapi.json --format text
openapilint check openapi.json --strict --format json
```
