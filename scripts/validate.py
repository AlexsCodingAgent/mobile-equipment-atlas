#!/usr/bin/env python3
"""Validate the catalogue: schema, unique identifiers, and citations that exist.

A citation is checked against the text it names, not against a memory of the standard. An entry that cites a
clause the file does not contain fails here, which is the only defence this repository has against a plausible
looking reference that nobody ever read.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "catalogue"
SCHEMA = ROOT / "schema" / "entry.schema.json"
HOME = Path.home()

CLAUSE_AT_LINE_START = re.compile(r"^[ \t]*{clause}(?![\d.])", re.MULTILINE)


def load_inventory() -> dict[str, dict]:
    path = ROOT / "sources" / "specs.yaml"
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text()) or {}
    return {entry["path"]: entry for entry in data.get("specifications", [])}


def load_sources() -> set[str]:
    path = ROOT / "sources" / "specs.yaml"
    if not path.exists():
        return set()
    data = yaml.safe_load(path.read_text()) or {}
    return {entry["path"] for entry in data.get("specifications", [])}


CLAUSE_LIKE_START = re.compile(r"^\d+(\.\d+)+\s")
DIGITS_AT_END = re.compile(r"\s\d{1,3}\s*$")


def heading_is_followed_by_prose(lines: list[str], index: int, clause: str) -> bool:
    """Whether the line after a heading looks like body text rather than another contents row.

    This is the discriminator that works across conversions: a contents block is a run of lines that each start
    with a clause number, so the line after a contents row is another row. Prose after a heading does not begin
    with a clause number and is not a title followed by a page number.
    """
    for following in lines[index + 1: index + 4]:
        text = following.strip()
        if not text:
            continue
        # A sub-heading of this clause means the body begins here, whatever the contents looked like.
        if text.startswith(f"{clause}."):
            return True
        # A table or a rule means the body begins here too.
        if text[0] in "+|-":
            return True
        if CLAUSE_LIKE_START.match(text):
            return False
        if DIGITS_AT_END.search(text) and len(text) < 90:
            return False
        return len(text) >= 20
    return False


_CONTENTS_END: dict[int, int] = {}


def contents_end(lines: list[str]) -> int:
    """The last line that looks like a contents row, considered within the first half of the document.

    Contents length varies wildly with document size, so a fixed fraction is wrong: 23.122 has a contents
    list far longer than a quarter of its pages. The end is where the last row that ends in a page number is.
    """
    key = id(lines)
    if key in _CONTENTS_END:
        return _CONTENTS_END[key]
    last = 0
    for index, line in enumerate(lines[: len(lines) // 2]):
        if "...." in line or (len(line) < 120 and re.search(r"\s{2,}\d{1,3}\s*$", line)):
            last = index
    _CONTENTS_END[key] = last
    return last


def clause_present(text: str, clause: str) -> bool:
    """Whether the clause number appears as a heading in the body, not only in the contents.

    Three things are required, because each alone is fooled by these text conversions: the number starts a
    line, the line is not a contents row (no dot leaders, no column of spaces before a page number), and prose
    follows it rather than another contents row. Running text that says "clause X" is accepted as well, since
    that is a statement about the clause rather than a listing of it.
    """
    lines = text.splitlines()
    pattern = re.compile(rf"^[ \t]*{re.escape(clause)}(?![\d.])")
    boundary = contents_end(lines)
    for index, line in enumerate(lines):
        if not pattern.match(line):
            continue
        if "...." in line:
            continue
        if heading_is_followed_by_prose(lines, index, clause):
            return True
        # Contents live at the front. A line-start match well past them is the body heading itself, whatever
        # the next line happens to be: a figure, a table caption, or a numbered list.
        if index > boundary:
            return True
    return re.search(rf"clause\s+{re.escape(clause)}(?![\d.])", text, re.IGNORECASE) is not None


def main() -> int:
    schema = json.loads(SCHEMA.read_text())
    validator = Draft202012Validator(schema)
    inventory = load_inventory()
    known_sources = set(inventory)

    problems: list[str] = []
    seen: dict[str, str] = {}
    totals = {"files": 0, "entries": 0, "citations": 0, "clauses_verified": 0}
    cache: dict[Path, str] = {}

    files = sorted(CATALOGUE.glob("*.yaml"))
    known_ids: set[str] = set()
    for path in files:
        try:
            data = yaml.safe_load(path.read_text()) or {}
        except yaml.YAMLError:
            continue
        for entry in data.get("entries", []) or []:
            if isinstance(entry, dict) and isinstance(entry.get("id"), str):
                known_ids.add(entry["id"])
    if not files:
        print("no catalogue files found", file=sys.stderr)
        return 1

    for path in files:
        totals["files"] += 1
        try:
            data = yaml.safe_load(path.read_text())
        except yaml.YAMLError as error:
            problems.append(f"{path.name}: not YAML: {error}")
            continue

        errors = sorted(validator.iter_errors(data), key=lambda error: list(error.path))
        for error in errors:
            where = "/".join(str(part) for part in error.path)
            problems.append(f"{path.name}: {where or '<root>'}: {error.message}")
        if errors:
            continue

        domain = data["domain"]
        for entry in data["entries"]:
            totals["entries"] += 1
            identifier = entry["id"]
            if identifier in seen:
                problems.append(f"{path.name}: duplicate id {identifier} (also in {seen[identifier]})")
            seen[identifier] = path.name

            for other in entry.get("related", []):
                if other not in known_ids:
                    problems.append(f"{path.name}: {identifier}: related entry does not exist: {other}")

            for spec in entry["specs"]:
                totals["citations"] += 1
                source = HOME / spec["source"]
                if spec["source"] not in known_sources:
                    problems.append(
                        f"{path.name}: {identifier}: source not in sources/specs.yaml: {spec['source']}"
                    )
                if not source.exists():
                    problems.append(f"{path.name}: {identifier}: source does not exist: {source}")
                    continue
                if source not in cache:
                    cache[source] = source.read_text(errors="ignore")
                head = cache[source][:4000]
                stated = spec["version"] in head or spec["version"] == inventory.get(
                    spec["source"], {}
                ).get("file_version")
                if not stated:
                    problems.append(
                        f"{path.name}: {identifier}: version {spec['version']} is not what "
                        f"{spec['source']} states about itself"
                    )
                if clause_present(cache[source], spec["clause"]):
                    totals["clauses_verified"] += 1
                else:
                    # The text length and the count of line-start matches go into the message: a heading that is
                    # absent and a file that was read short look identical from the outside, and one run in this
                    # repository reported a missing clause that two later runs found. Instrumentation beats a shrug.
                    starts = sum(
                        1
                        for line in cache[source].splitlines()
                        if re.match(rf"^[ \t]*{re.escape(spec['clause'])}(?![\d.])", line)
                    )
                    problems.append(
                        f"{path.name}: {identifier}: {spec['spec']} clause {spec['clause']} "
                        f"not found in {spec['source']} "
                        f"({len(cache[source])} characters read, {starts} line-start matches)"
                    )

    print(
        f"{totals['files']} domains, {totals['entries']} entries, "
        f"{totals['citations']} citations, {totals['clauses_verified']} clauses verified in the text"
    )
    if problems:
        print(f"\n{len(problems)} problem(s):", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
