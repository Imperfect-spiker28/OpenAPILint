"""Core OpenAPI 3.x JSON specification linter, $ref checker, and security auditor."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any

HTTP_METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
MUTATING_METHODS = {"post", "put", "patch", "delete"}


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    pointer: str
    message: str


@dataclass
class Report:
    spec_path: str
    openapi_version: str
    operations_count: int
    findings: list[Finding] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not any(f.severity == "error" for f in self.findings)


def _resolve_json_pointer(doc: dict[str, Any], ref: str) -> bool:
    if not ref.startswith("#/"):
        return True
    parts = [p.replace("~1", "/").replace("~0", "~") for p in ref[2:].split("/")]
    cur: Any = doc
    for part in parts:
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False
    return True


def _collect_refs(node: Any, pointer: str = "#") -> list[tuple[str, str]]:
    refs: list[tuple[str, str]] = []
    if isinstance(node, dict):
        if "$ref" in node and isinstance(node["$ref"], str):
            refs.append((pointer, node["$ref"]))
        for k, v in node.items():
            refs.extend(_collect_refs(v, f"{pointer}/{k}"))
    elif isinstance(node, list):
        for i, item in enumerate(node):
            refs.extend(_collect_refs(item, f"{pointer}/{i}"))
    return refs


def lint_openapi(spec_path: Path) -> Report:
    if not spec_path.is_file():
        return Report(
            spec_path=str(spec_path),
            openapi_version="",
            operations_count=0,
            findings=[Finding("OA000", "error", "#", f"Spec file not found: {spec_path}")],
        )

    try:
        doc = json.loads(spec_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return Report(
            spec_path=str(spec_path),
            openapi_version="",
            operations_count=0,
            findings=[Finding("OA000", "error", "#", f"Invalid JSON: {exc}")],
        )

    if not isinstance(doc, dict):
        return Report(
            spec_path=str(spec_path),
            openapi_version="",
            operations_count=0,
            findings=[Finding("OA001", "error", "#", "Root OpenAPI document must be a JSON object.")],
        )

    findings: list[Finding] = []
    version = str(doc.get("openapi", ""))
    if not version.startswith("3."):
        findings.append(
            Finding("OA001", "error", "#/openapi", f"Expected OpenAPI 3.x version, got '{version or 'missing'}'.")
        )

    info = doc.get("info")
    if not isinstance(info, dict) or not info.get("title") or not info.get("version"):
        findings.append(
            Finding("OA001", "error", "#/info", "info.title and info.version are required.")
        )

    global_security = doc.get("security")
    has_global_security = isinstance(global_security, list) and len(global_security) > 0

    paths = doc.get("paths")
    operations_count = 0
    seen_op_ids: dict[str, str] = {}

    if not isinstance(paths, dict) or not paths:
        findings.append(Finding("OA001", "error", "#/paths", "OpenAPI spec defines no paths."))
    else:
        for path_key, path_item in paths.items():
            if not isinstance(path_item, dict):
                continue
            for method, op in path_item.items():
                m_lower = method.lower()
                if m_lower not in HTTP_METHODS or not isinstance(op, dict):
                    continue
                operations_count += 1
                ptr = f"#/paths/{path_key}/{m_lower}"

                op_id = op.get("operationId")
                if not isinstance(op_id, str) or not op_id.strip():
                    findings.append(Finding("OA002", "error", ptr, "Missing operationId."))
                elif op_id in seen_op_ids:
                    findings.append(
                        Finding(
                            "OA002",
                            "error",
                            ptr,
                            f"Duplicate operationId '{op_id}' (already used at {seen_op_ids[op_id]}).",
                        )
                    )
                else:
                    seen_op_ids[op_id] = ptr

                responses = op.get("responses")
                if not isinstance(responses, dict) or not responses:
                    findings.append(Finding("OA002", "error", ptr, "Operation must define at least one response."))

                if not op.get("summary") and not op.get("description"):
                    findings.append(Finding("OA003", "warning", ptr, "Operation is missing summary or description."))

                op_sec = op.get("security")
                if m_lower in MUTATING_METHODS and not has_global_security and not (isinstance(op_sec, list) and op_sec):
                    findings.append(
                        Finding(
                            "OA003",
                            "warning",
                            ptr,
                            f"Mutating {m_lower.upper()} operation has no security requirement defined.",
                        )
                    )

    for ptr, ref in _collect_refs(doc):
        if not _resolve_json_pointer(doc, ref):
            findings.append(Finding("OA004", "error", ptr, f"Unresolved local $ref '{ref}'."))

    return Report(
        spec_path=str(spec_path),
        openapi_version=version,
        operations_count=operations_count,
        findings=findings,
    )
