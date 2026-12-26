"""catalyst.toml read in either layout."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from catalyst_mcp.pointer import POINTER, read_pointer


def fields(repo: Path, toml: str) -> tuple[object, object]:
    (repo / POINTER).write_text(toml)
    data = read_pointer(repo)
    return data.get("project_name"), data.get("share")


def test_both_layouts_give_the_same_fields(tmp_path: Path) -> None:
    flat = fields(tmp_path, 'project_name = "app"\nshare = "serve"\n')
    assert flat == ("app", "serve")
    assert fields(tmp_path, '[project]\nname = "app"\n\n[criterion]\nshare = "serve"\n') == flat
    assert fields(tmp_path, 'project_name = "app"\n') == fields(tmp_path, '[project]\nname = "app"\n') == ("app", None)


def test_only_a_project_section_makes_the_file_sectioned(tmp_path: Path) -> None:
    assert fields(tmp_path, 'project_name = "app"\n[criterion]\nshare = "serve"\n') == ("app", None)


def test_no_file_is_no_field_and_a_broken_one_an_error(tmp_path: Path) -> None:
    assert read_pointer(tmp_path) == {}
    with pytest.raises(tomllib.TOMLDecodeError):
        fields(tmp_path, "[project\n")
