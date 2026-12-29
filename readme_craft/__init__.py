"""readme-craft: Zero-dependency GitHub README engineering toolkit."""

from .api import compare, fix, lint, scan, score, setup_ci

__version__ = "1.9.0"

__all__ = [
    "__version__",
    "score",
    "compare",
    "lint",
    "fix",
    "scan",
    "setup_ci",
]
