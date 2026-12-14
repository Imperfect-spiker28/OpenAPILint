"""Zero-dependency OpenAPI 3.x specification linter and $ref validator."""

from .linter import Finding, Report, lint_openapi

__all__ = ["Finding", "Report", "lint_openapi"]
__version__ = "0.1.0"
