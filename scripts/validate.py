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

CLAUSE_AT_LINE_START = re.compile(r"^\s*{clause}(?![\d.])", re.MULTILINE)


def load_sources() -> set[str]:
    path = ROOT / "sources" / "specs.yaml"
    if not path.exists():
        return set()
    data = yaml.safe_load(path.read_text()) or {}
    return {entry["path"] for entry in data.get("specifications", [])}


def clause_present(text: str, clause: str) -> bool:
    """Whether a clause number appears where a clause number belongs.

    Two forms are accepted, because specifications use both: the number at the start of a line (the heading of
    the clause itself, or a row in a table of contents), and the phrase "clause X" in running text.
    """
    pattern = CLAUSE_AT_LINE_START.pattern.format(clause=re.escape(clause))
    if re.search(pattern, text, re.MULTILINE):
        return True
    return re.search(rf"clause\s+{re.escape(clause)}(?![\d.])", text, re.IGNORECASE) is not None


def main() -> int:
    schema = json.loads(SCHEMA.read_text())
    validator = Draft202012Validator(schema)
    known_sources = load_sources()

    problems: list[str] = []
    seen: dict[str, str] = {}
    totals = {"files": 0, "entries": 0, "citations": 0, "clauses_verified": 0}
    cache: dict[Path, str] = {}

    files = sorted(CATALOGUE.glob("*.yaml"))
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
                if clause_present(cache[source], spec["clause"]):
                    totals["clauses_verified"] += 1
                else:
                    problems.append(
                        f"{path.name}: {identifier}: {spec['spec']} clause {spec['clause']} "
                        f"not found in {spec['source']}"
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
