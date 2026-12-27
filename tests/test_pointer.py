"""catalyst.toml: its sections, and the old layout refused."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from catalyst_mcp.pointer import POINTER, OldLayoutError, is_served, project_name, read_pointer


def fields(repo: Path, toml: str) -> tuple[str | None, bool]:
    (repo / POINTER).write_text(toml)
    data = read_pointer(repo)
    return project_name(data), is_served(data)


def test_the_name_and_the_sharing_come_from_their_sections(tmp_path: Path) -> None:
    assert fields(tmp_path, '[project]\nname = "app"\n\n[criterion]\nshare = "serve"\n') == ("app", True)
    assert fields(tmp_path, '[project]\nname = "app"\n\n[criterion]\nshare = "git"\n') == ("app", False)
    assert fields(tmp_path, '[project]\nname = "app"\n') == ("app", False)
    assert fields(tmp_path, "[project]\n") == (None, False)


def test_the_old_layout_is_refused_with_what_converts_it(tmp_path: Path) -> None:
    for toml in ('project_name = "app"\nshare = "serve"\n', 'project_name = "app"\n[criterion]\nshare = "serve"\n'):
        with pytest.raises(OldLayoutError, match="catalyst migrate --apply --sections"):
            fields(tmp_path, toml)


def test_no_file_is_no_field_and_a_broken_one_an_error(tmp_path: Path) -> None:
    assert read_pointer(tmp_path) == {}
    assert project_name({}) is None and not is_served({})
    with pytest.raises(tomllib.TOMLDecodeError):
        fields(tmp_path, "[project\n")
