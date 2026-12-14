"""CLI entrypoint for OpenAPILint."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from .linter import lint_openapi


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="openapilint",
        description="Validate OpenAPI 3.x JSON specifications, operationIds, $refs, and security.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    check_p = sub.add_parser("check", help="Lint an OpenAPI 3.x JSON spec.")
    check_p.add_argument("spec_path", help="Path to openapi.json.")
    check_p.add_argument("--strict", action="store_true", help="Fail on warnings.")
    check_p.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    report = lint_openapi(Path(args.spec_path).resolve())
    has_warnings = any(f.severity == "warning" for f in report.findings)
    passed = report.passed and (not args.strict or not has_warnings)

    if args.format == "json":
        payload = {
            "spec_path": report.spec_path,
            "openapi_version": report.openapi_version,
            "operations_count": report.operations_count,
            "findings": [asdict(f) for f in report.findings],
            "passed": passed,
        }
        print(json.dumps(payload, indent=2))
    else:
        print(f"OpenAPI {report.openapi_version or 'unknown'}: {report.spec_path} ({report.operations_count} ops)")
        for f in report.findings:
            print(f"[{f.severity.upper()}] {f.rule_id} ({f.pointer}): {f.message}")
        print(f"Result: {'PASS' if passed else 'FAIL'}")

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
