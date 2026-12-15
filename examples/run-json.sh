#!/usr/bin/env bash
set -euo pipefail
echo 'Running OpenAPILint checks'
pytest -q
