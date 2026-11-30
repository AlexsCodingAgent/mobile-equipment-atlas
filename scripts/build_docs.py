#!/usr/bin/env python3
"""Turn the catalogue into pages.

`docs/` is generated so that a page and its data cannot disagree. Each domain becomes one page, and INDEX.md
carries the counts, because a count written by hand is wrong within a week.
"""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "catalogue"
DOCS = ROOT / "docs"


def bullet_list(items: list[str], indent: str = "") -> str:
    return "\n".join(f"{indent}- {item}" for item in items)


def entry_markdown(entry: dict) -> str:
    lines = [f"### {entry['title']}", "", f"`{entry['id']}` · {entry['status']}", "", entry["me_role"].strip(), ""]

    lines.append("**Specification**")
    lines.append("")
    for spec in entry["specs"]:
        reference = f"{spec['spec']} v{spec['version']}, clause {spec['clause']}"
        note = f" ({spec['note']})" if spec.get("note") else ""
        lines.append(f"- {reference}{note}")
    lines.append("")

    if entry.get("config"):
        lines.append("**Decided by**")
        lines.append("")
        lines.append(bullet_list(entry["config"]))
        lines.append("")

    if entry.get("observable"):
        lines.append("**Visible as**")
        lines.append("")
        lines.append(bullet_list(entry["observable"]))
        lines.append("")

    if entry.get("related"):
        links = ", ".join(f"`{other}`" for other in entry["related"])
        lines.append(f"See also {links}.")
        lines.append("")

    if entry.get("notes"):
        lines.append(f"> {entry['notes'].strip()}")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    DOCS.mkdir(exist_ok=True)
    files = sorted(CATALOGUE.glob("*.yaml"))

    domains = []
    for path in files:
        data = yaml.safe_load(path.read_text())
        data.setdefault("order", 999)
        domains.append((data["order"], data["domain"], data, path))
    domains.sort(key=lambda item: (item[0], item[1]))

    index_rows = []
    spec_usage: dict[tuple[str, str], int] = {}
    total_entries = 0

    for number, (_, domain, data, path) in enumerate(domains, start=1):
        entries = data["entries"]
        total_entries += len(entries)
        page = DOCS / f"{number:02d}-{domain}.md"

        body = [
            f"# {data['title']}",
            "",
            data["summary"].strip(),
            "",
            f"{len(entries)} entries. Generated from `catalogue/{path.name}`; edit that file, not this page.",
            "",
            "## Contents",
            "",
        ]
        body += [f"- [{entry['title']}](#{anchor(entry['title'])})" for entry in entries]
        body.append("")
        for entry in entries:
            body.append(entry_markdown(entry))
            for spec in entry["specs"]:
                key = (spec["spec"], spec["version"])
                spec_usage[key] = spec_usage.get(key, 0) + 1

        page.write_text("\n".join(body).rstrip() + "\n")
        index_rows.append((number, domain, data["title"], len(entries), page.name))

    write_index(index_rows, total_entries)
    write_specs_used(spec_usage)

    print(f"{len(domains)} pages, {total_entries} entries -> docs/")
    return 0


def anchor(title: str) -> str:
    slug = title.lower()
    for character in ".,/()?:'\"·":
        slug = slug.replace(character, "")
    return slug.replace(" ", "-")


def write_index(rows: list[tuple[int, str, str, int, str]], total: int) -> None:
    lines = [
        "# Index",
        "",
        f"{len(rows)} domains, {total} entries. Every entry cites a clause that `scripts/validate.py` has found "
        "in the text it names.",
        "",
        "| # | Domain | Entries | Page |",
        "| --- | --- | --- | --- |",
    ]
    for number, domain, title, count, page in rows:
        lines.append(f"| {number} | {title} (`{domain}`) | {count} | [{page}](docs/{page}) |")
    lines.append("")
    lines.append(
        "Specifications cited, with counts: [docs/specifications.md](docs/specifications.md). "
        "The wider corpus this was read from is in `sources/specs.yaml`."
    )
    lines.append("")
    (ROOT / "INDEX.md").write_text("\n".join(lines))


def write_specs_used(usage: dict[tuple[str, str], int]) -> None:
    lines = [
        "# Specifications cited",
        "",
        "Counted from the catalogue. A specification appears here because an entry cites it, not because it is in",
        "the corpus: the inventory in `sources/specs.yaml` is the wider list.",
        "",
        "| Specification | Version | Entries |",
        "| --- | --- | --- |",
    ]
    for (spec, version), count in sorted(usage.items(), key=lambda item: (-item[1], item[0])):
        lines.append(f"| {spec} | {version} | {count} |")
    lines.append("")
    (DOCS / "specifications.md").write_text("\n".join(lines))


if __name__ == "__main__":
    raise SystemExit(main())
