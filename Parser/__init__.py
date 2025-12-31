"""Parser module for AquaLang compiler."""

from .parser import parse_code, parse_code_with_diagnostics
from .codegen import generate_intermediate_code
from .semantic import SemanticAnalyzer

__all__ = [
    "parse_code",
    "parse_code_with_diagnostics",
    "generate_intermediate_code",
    "SemanticAnalyzer",
]
