"""Load a bounded JSON trace and validate its wire types."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, NoReturn, TypeAlias

from chimeraforge.planner.replay import digest

Trace: TypeAlias = str | Path | dict[str, Any]
Scope: TypeAlias = tuple[str, str, str | None]
MAX_TRACE_BYTES = 16 * 1024 * 1024
MAX_EVENTS = 100_000
MAX_TOKENS = 1_000_000
MAX_INT = 2**63 - 1


class ReplayError(ValueError):
    """A trace or simulation parameter is inconsistent."""


def fail(message: str) -> NoReturn:
    raise ReplayError(message)


def fields(value: Any, expected: set[str], label: str) -> dict[str, Any]:
    if type(value) is not dict or set(value) != expected:
        fail(f"{label} must have exactly these fields: {', '.join(sorted(expected))}")
    return value


def integer(value: Any, label: str, *, minimum: int = 0) -> int:
    if type(value) is not int or not minimum <= value <= MAX_INT:
        fail(f"{label} must be an integer between {minimum} and {MAX_INT}")
    return value


def name(value: Any, label: str) -> str:
    if type(value) is not str or not value.strip() or len(value) > 256:
        fail(f"{label} must be a nonblank string up to 256 characters")
    return value


def scope(row: dict[str, Any], label: str) -> Scope:
    adapter = row["adapter"]
    return (
        name(row["namespace"], f"{label} namespace"),
        name(row["model"], f"{label} model"),
        None if adapter is None else name(adapter, f"{label} adapter"),
    )


def tokens(row: dict[str, Any], label: str, remaining: int) -> list[int]:
    values = row["tokens"]
    if type(values) is not list or not values or len(values) > remaining:
        fail(f"{label} requires tokens within the trace limit of {MAX_TOKENS}")
    if any(type(token) is not int or not 0 <= token <= MAX_INT for token in values):
        fail(f"{label} token IDs must be nonnegative integers up to {MAX_INT}")
    return values


def load(source: Trace, expected: set[str]) -> dict[str, Any]:
    """Read a file once, or accept a caller-owned JSON object without mutating it."""
    if isinstance(source, (str, Path)):
        from chimeraforge.api import _unique_object
        from chimeraforge.plan_bundle import _read

        try:
            raw = _read(Path(source).absolute(), MAX_TRACE_BYTES)
            source = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
        except (OSError, ValueError, RecursionError) as exc:
            raise ReplayError(f"cannot read replay input: {exc}") from exc
    return fields(source, expected, "trace")


def population(value: Any, label: str = "events") -> list[Any]:
    if type(value) is not list or not 1 <= len(value) <= MAX_EVENTS:
        fail(f"{label} must be a nonempty list with at most {MAX_EVENTS} entries")
    return value


def receipt(kind: str, data: dict[str, Any]) -> dict[str, Any]:
    """Bind a result to its validated input, independent of key order and spacing."""
    return {"kind": kind, "schema_version": 1, "input_sha256": digest(data)}
