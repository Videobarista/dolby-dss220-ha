"""Tests for the translation files.

strings.json is the source. Like Home Assistant core, it refers to a text that
already exists with a [%key:...%] reference instead of repeating it, because
hassfest warns about a config or options flow text that appears twice. Home
Assistant only fills in those references for core integrations, so the
translations in translations/ stay written out in full.
"""

from __future__ import annotations

from collections.abc import Iterator
import json
from pathlib import Path
import re
from typing import Any

from custom_components.dolby_dss220.const import DOMAIN

INTEGRATION_DIR = Path(__file__).parent.parent / "custom_components" / DOMAIN
REFERENCE = re.compile(r"\[%key:([^%]+)%\]")
OWN_PREFIX = f"component::{DOMAIN}::"


def _load(name: str) -> dict[str, Any]:
    return json.loads((INTEGRATION_DIR / name).read_text(encoding="utf-8"))


def _lookup(strings: dict[str, Any], key: str) -> Any:
    """Return the text a reference key points to within this integration."""
    node: Any = strings
    for part in key.removeprefix(OWN_PREFIX).split("::"):
        node = node[part]
    return node


def _resolve(strings: dict[str, Any], node: Any) -> Any:
    """Return node with every reference replaced by the text it points to."""
    if isinstance(node, dict):
        return {key: _resolve(strings, value) for key, value in node.items()}
    match = REFERENCE.fullmatch(node)
    return node if match is None else _lookup(strings, match.group(1))


def _references(node: Any) -> Iterator[str]:
    if isinstance(node, dict):
        for value in node.values():
            yield from _references(value)
    elif (match := REFERENCE.fullmatch(node)) is not None:
        yield match.group(1)


def _flow_texts(strings: dict[str, Any]) -> Iterator[tuple[str, str, str]]:
    """Yield (kind, path, text) of every flow text, the original of a pair first.

    Config comes before options, the user step before the other steps, the
    remaining steps in alphabetical order; as in the hassfest rule.
    """
    for flow in ("config", "options"):
        section = strings.get(flow, {})
        steps = section.get("step", {})
        for step in sorted(steps, key=lambda name: (name != "user", name)):
            body = steps[step]
            if "description" in body:
                yield "description", f"{flow}::step::{step}::description", body["description"]
            for kind in ("data", "data_description"):
                for field, text in body.get(kind, {}).items():
                    yield kind, f"{flow}::step::{step}::{kind}::{field}", text
        for kind in ("abort", "error"):
            for key, text in section.get(kind, {}).items():
                yield kind, f"{flow}::{kind}::{key}", text


def test_references_point_one_level_deep_into_this_integration() -> None:
    """Every reference names an existing, written-out text of this integration."""
    strings = _load("strings.json")
    references = list(_references(strings))
    assert references
    for key in references:
        assert key.startswith(OWN_PREFIX), key
        target = _lookup(strings, key)
        assert isinstance(target, str), key
        assert REFERENCE.fullmatch(target) is None, f"{key} points to another reference"


def test_english_translation_matches_strings() -> None:
    """translations/en.json is strings.json with the references filled in."""
    strings = _load("strings.json")
    assert _load("translations/en.json") == _resolve(strings, strings)


def test_dutch_translation_has_the_same_keys() -> None:
    """translations/nl.json translates every text, and nothing more."""

    def keys(node: Any, prefix: str = "") -> set[str]:
        if not isinstance(node, dict):
            return {prefix}
        return {key for name, value in node.items() for key in keys(value, f"{prefix}/{name}")}

    assert keys(_load("translations/nl.json")) == keys(_load("translations/en.json"))


def test_no_flow_text_appears_twice() -> None:
    """A config or options flow text is written out once; repeats are references."""
    seen: dict[tuple[str, str], str] = {}
    duplicates: list[str] = []
    for kind, path, text in _flow_texts(_load("strings.json")):
        if REFERENCE.fullmatch(text):
            continue
        original = seen.setdefault((kind, text), path)
        if original != path:
            duplicates.append(f"{path} repeats {original}")
    assert not duplicates, duplicates
