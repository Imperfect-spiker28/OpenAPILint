#!/usr/bin/env bash
echo '### OpenAPILint Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
