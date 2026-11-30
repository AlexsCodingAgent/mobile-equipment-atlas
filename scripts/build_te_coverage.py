#!/usr/bin/env python3
"""Measure the atlas against tuddenham_TE, and write the page.

The verdicts live in analysis/te-coverage.yaml; this script joins them to the catalogue, refuses to run when a
catalogue entry has no verdict, and writes docs/te-coverage.md. A count that cannot name the entries it is made
of is not a measurement.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "catalogue"
VERDICTS = ROOT / "analysis" / "te-coverage.yaml"
PAGE = ROOT / "docs" / "te-coverage.md"

STATUSES = ["performed", "simulated", "partial", "decoded", "absent"]
ORDER = {name: index for index, name in enumerate(STATUSES)}


def load_catalogue() -> tuple[dict[str, dict], dict[str, list[str]]]:
    entries: dict[str, dict] = {}
    domains: dict[str, list[str]] = {}
    for path in sorted(CATALOGUE.glob("*.yaml")):
        data = yaml.safe_load(path.read_text())
        domains[data["domain"]] = []
        for entry in data["entries"]:
            entries[entry["id"]] = entry
            domains[data["domain"]].append(entry["id"])
    return entries, domains


def flatten(verdicts: dict) -> dict[str, tuple[str, str]]:
    """id -> (status, reason). Reasons exist for the states that need explaining."""
    flat: dict[str, tuple[str, str]] = {}
    for domain, body in verdicts["domains"].items():
        for status in STATUSES:
            block = body.get(status) or []
            if isinstance(block, dict):
                for identifier, reason in block.items():
                    flat[identifier] = (status, reason)
            else:
                for identifier in block:
                    flat[identifier] = (status, "")
    return flat


def main() -> int:
    entries, domains = load_catalogue()
    verdicts = yaml.safe_load(VERDICTS.read_text())
    flat = flatten(verdicts)

    missing = [i for i in entries if i not in flat]
    unknown = [i for i in flat if i not in entries]
    wrong_domain = [
        f"{i} ({d})" for d, body in verdicts["domains"].items() for s in STATUSES
        for i in (body.get(s) or {}) if i in entries and i not in domains.get(d, [])
    ]
    if missing or unknown or wrong_domain:
        for label, items in (("no verdict", missing), ("not in the catalogue", unknown), ("wrong domain", wrong_domain)):
            if items:
                print(f"{len(items)} {label}: {', '.join(items)}", file=sys.stderr)
        return 1

    totals = {status: 0 for status in STATUSES}
    for status, _ in flat.values():
        totals[status] += 1
    reachable = totals["performed"] + totals["simulated"]

    lines = [
        "# What tuddenham_TE can do",
        "",
        f"Measured against `~/Repos/tuddenham_TE` at commit `{verdicts['source'].get('commit', 'unknown')}` on "
        f"{verdicts['source'].get('measured', 'an unrecorded date')}: "
        f"{verdicts['source']['behaviours']} behaviour identifiers across {verdicts['source']['areas']} areas, "
        "with its own capability model in `src/reference_profile.rs` and `src/profile_audit.rs` as the authority "
        "where one exists.",
        "",
        "| Verdict | Entries | Share of 359 |",
        "| --- | --- | --- |",
    ]
    for status in STATUSES:
        lines.append(f"| {status} | {totals[status]} | {totals[status] / len(entries):.0%} |")
    lines += [
        f"| **do or simulate** | **{reachable}** | **{reachable / len(entries):.0%}** |",
        "",
        "`performed` means the emulator executes the equipment side and the bytes are real. `simulated` means it "
        "fabricates the counterpart so the card or the host sees the behaviour without a network behind it. The "
        "two are added because the question was what it can do or simulate, and they are never added silently: "
        "the domain table keeps them apart.",
        "",
        "## By domain",
        "",
        "| Domain | Performed | Simulated | Partial | Decoded | Absent | Do or simulate |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]

    domain_rows = []
    for domain, ids in domains.items():
        counts = {status: 0 for status in STATUSES}
        for identifier in ids:
            counts[flat[identifier][0]] += 1
        reach = counts["performed"] + counts["simulated"]
        domain_rows.append((domain, counts, reach, len(ids)))
        lines.append(
            f"| {domain} | {counts['performed']} | {counts['simulated']} | {counts['partial']} | "
            f"{counts['decoded']} | {counts['absent']} | {reach} of {len(ids)} ({reach / len(ids):.0%}) |"
        )

    lines += ["", "## By domain, entry by entry", ""]
    for domain, counts, reach, total in domain_rows:
        lines += [f"### {domain}", "", f"{reach} of {total}.", ""]
        for status in STATUSES:
            chosen = [i for i in domains[domain] if flat[i][0] == status]
            if not chosen:
                continue
            lines.append(f"**{status.title()}**")
            lines.append("")
            for identifier in chosen:
                title = entries[identifier]["title"]
                reason = flat[identifier][1]
                if reason:
                    lines.append(f"- `{identifier}` {title}. {reason}")
                else:
                    lines.append(f"- `{identifier}` {title}")
            lines.append("")

    lines += [
        "## How the verdicts were reached",
        "",
        "* Where the crate declares its own capability, that declaration decides: `CLAIMS`, "
        "`INTERPRETED_NOT_PERFORMED` and `EVENT_FACILITIES_NOT_OBSERVED` in `src/reference_profile.rs`, and the "
        "`Performer` rows in `src/profile_audit.rs`. A command the crate reads and does not perform is `decoded` "
        "or `absent`, never `performed`, whatever handler arm exists.",
        "* Where it does not, the module that would have to contain the behaviour was read. No RRC, SIB, random "
        "access or handover code exists in the tree, so the whole access stratum is `absent`; that is a property "
        "of the crate, not a judgement about the effort.",
        "* `simulated` covers two things, and both are named in the reason beside the entry. The modem layer "
        "fabricates state at the AT surface: registration, operator selection, signal quality, context "
        "configuration. The network model in `src/network.rs` runs a procedure for real: Milenage "
        "authentication checked against the challenge the network issued, an S criterion computed on a "
        "configured signal, a registration that ends with a GUTI and a PDU session. What neither does is "
        "encode the NAS octets or transmit anything.",
        "* A verdict of `absent` means no code and no transport that could carry it. It does not mean the "
        "behaviour is unimportant, and several absent entries are the reason the crate cannot be used as a "
        "handset.",
        "",
        "## What this says about the crate",
        "",
        "* The card side is where the code is. All 12 card interface entries have code, 10 of them outright and 2 "
        "with a named gap (T=1 framing exists and the reader will not run it; a supplementary channel opens and "
        "the card refuses to read on it). All 48 USIM and eUICC entries have code, 10 of them reading and "
        "reporting rather than interpreting. 32 of the 38 toolkit entries have code.",
        "* The gap is the modem, not the card. There is no radio, no NAS wire codec, no IMS and no "
        f"positioning, so {totals['absent']} of 359 entries have no home here. The {totals['simulated']} that "
        "look like network behaviour are the AT surface reporting state, plus the network model running a "
        "procedure over a configured cell.",
        "* SET UP CALL and SEND SS are the commands deliberately not performed: the crate answers them as a "
        "terminal with no call stack and no supplementary service set. SEND SHORT MESSAGE sits between the two: "
        "the TPDU builder and +CMGS can send a message, and the proactive command does not.",
    ]
    PAGE.write_text("\n".join(lines))
    print(
        f"{reachable} of {len(entries)} do or simulate "
        f"({totals['performed']} performed, {totals['simulated']} simulated), "
        f"{totals['partial']} partial, {totals['decoded']} decoded, {totals['absent']} absent -> {PAGE.relative_to(ROOT)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
