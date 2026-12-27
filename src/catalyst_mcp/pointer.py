"""A project's `catalyst.toml`: the one file catalyst keeps in a project, naming its criterion."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

POINTER = "catalyst.toml"


class OldLayoutError(ValueError):
    """A `catalyst.toml` in catalyst's old layout, without sections, which nothing here reads."""

    def __init__(self, path: Path) -> None:
        super().__init__(
            f"{path} is in catalyst's old layout, without sections: run `catalyst migrate --apply --sections` in the "
            "project (catalyst 0.140.0 or later; sync an older project first)"
        )


def read_pointer(repo: Path) -> dict[str, Any]:
    """The sections of `repo`'s `catalyst.toml`. {} without the file; `tomllib.TOMLDecodeError` when it cannot be
    parsed, `OldLayoutError` when it has no `[project]` section."""
    path = repo / POINTER
    try:
        with path.open("rb") as fh:
            data = tomllib.load(fh)
    except FileNotFoundError:
        return {}
    if data and not isinstance(data.get("project"), dict):
        raise OldLayoutError(path)
    return data


def project_name(pointer: dict[str, Any]) -> str | None:
    """The name `pointer`'s project gives itself, its criterion's name; None when it gives none."""
    name = (pointer.get("project") or {}).get("name")
    return name if isinstance(name, str) else None


def is_served(pointer: dict[str, Any]) -> bool:
    """Whether `pointer`'s criterion is shared through `catalyst serve`."""
    criterion = pointer.get("criterion")
    return isinstance(criterion, dict) and criterion.get("share") == "serve"
