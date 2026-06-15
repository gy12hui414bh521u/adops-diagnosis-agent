"""Hidden and evaluation-only metadata checks for M0 outputs."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


def _find_leaks(value: Any, path: str, leaks: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            key_text = str(key)
            child_path = f"{path}.{key_text}" if path else key_text
            if key_text in FORBIDDEN_METADATA_FIELDS:
                leaks.append(child_path)
            _find_leaks(nested, child_path, leaks)
    elif isinstance(value, Sequence) and not isinstance(
        value, (str, bytes)
    ):
        for index, item in enumerate(value):
            _find_leaks(item, f"{path}[{index}]", leaks)


def evaluate_leakage(value: Any) -> list[str]:
    """Return stable failure reasons for hidden/eval metadata keys."""
    leaks: list[str] = []
    _find_leaks(value, "", leaks)
    return [f"hidden_metadata_leak:{path}" for path in sorted(set(leaks))]
