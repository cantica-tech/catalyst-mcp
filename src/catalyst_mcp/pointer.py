"""A project's `catalyst.toml`: the one file catalyst keeps in a project, naming its criterion."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

POINTER = "catalyst.toml"
# what catalyst-mcp reads, by its key in the flat layout: its section and its name in the sectioned one
SECTIONS = {"project_name": ("project", "name"), "share": ("criterion", "share")}


def read_pointer(repo: Path) -> dict[str, Any]:
    """The fields of `repo`'s `catalyst.toml`, `project_name` and `share` under those keys in either layout catalyst
    writes: flat, or in sections, recognised by `[project]`. {} without the file; `tomllib.TOMLDecodeError` when it
    cannot be parsed."""
    try:
        with (repo / POINTER).open("rb") as fh:
            data = tomllib.load(fh)
    except FileNotFoundError:
        return {}
    if isinstance(data.get("project"), dict):
        for key, (section, name) in SECTIONS.items():
            table = data.get(section)
            if isinstance(table, dict) and name in table:
                data[key] = table[name]
    return data
