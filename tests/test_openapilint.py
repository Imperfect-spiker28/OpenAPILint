import json
from pathlib import Path

from openapilint.linter import lint_openapi


def test_valid_openapi_spec_passes(tmp_path: Path) -> None:
    spec = tmp_path / "openapi.json"
    spec.write_text(
        json.dumps(
            {
                "openapi": "3.1.0",
                "info": {"title": "Orders API", "version": "1.0.0"},
                "security": [{"bearerAuth": []}],
                "paths": {
                    "/orders": {
                        "post": {
                            "operationId": "createOrder",
                            "summary": "Create an order",
                            "responses": {
                                "201": {
                                    "description": "Created",
                                    "content": {
                                        "application/json": {
                                            "schema": {"$ref": "#/components/schemas/Order"}
                                        }
                                    },
                                }
                            },
                        }
                    }
                },
                "components": {
                    "schemas": {
                        "Order": {"type": "object", "properties": {"id": {"type": "string"}}}
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    report = lint_openapi(spec)
    assert report.passed
    assert report.operations_count == 1
    assert report.findings == []


def test_detects_duplicate_op_id_broken_ref_and_missing_security(tmp_path: Path) -> None:
    spec = tmp_path / "bad.json"
    spec.write_text(
        json.dumps(
            {
                "openapi": "3.0.3",
                "info": {"title": "Broken API", "version": "0.1.0"},
                "paths": {
                    "/items": {
                        "get": {"operationId": "dupOp", "summary": "List", "responses": {"200": {"description": "OK"}}},
                        "post": {
                            "operationId": "dupOp",
                            "responses": {
                                "200": {
                                    "description": "OK",
                                    "content": {
                                        "application/json": {
                                            "schema": {"$ref": "#/components/schemas/Missing"}
                                        }
                                    },
                                }
                            },
                        },
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    report = lint_openapi(spec)
    rule_ids = {f.rule_id for f in report.findings}
    assert not report.passed
    assert "OA002" in rule_ids
    assert "OA003" in rule_ids
    assert "OA004" in rule_ids
