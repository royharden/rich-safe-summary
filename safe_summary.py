"""Render only fixed synthetic check labels and bounded integer counts."""
from collections.abc import Mapping
from io import StringIO

from rich.console import Console
from rich.text import Text

INVALID_INPUT = "INVALID_INPUT"
LABELS = ("pass", "fail", "skip")


def render_summary(counts: Mapping[str, int], output: StringIO) -> str | None:
    """Write one summary; invalid counts return a fixed code without rendering.

    The injected output is caller-owned. A successful call returns None.
    Validation precedes Console construction, so rejected input writes no bytes.
    No input value is formatted unless it is an exact built-in bounded integer.
    """
    if not isinstance(counts, Mapping):
        return INVALID_INPUT
    if len(counts) != 3 or set(counts) != set(LABELS):
        return INVALID_INPUT
    values = tuple(counts[label] for label in LABELS)
    if any(type(value) is not int or not 0 <= value <= 9999 for value in values):
        return INVALID_INPUT
    text = Text("\n".join(f"{label}: {value}" for label, value in zip(LABELS, values)))
    console = Console(file=output, width=60, color_system=None,
                      force_terminal=False, markup=False, highlight=False)
    console.print(text)
    return None
