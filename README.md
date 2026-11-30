# mobile-equipment-atlas

What a piece of mobile equipment is allowed to do, in one place, with a citation for every claim.

This repository catalogues the behaviour of the equipment side of a mobile network: the handset, the modem,
the eSIM, the toolkit, the radio, the core-facing procedures, the services above them, and the management and
conformance machinery around all of it. It is a map of the standards, not a summary of anyone's reading of
them. Every entry carries the specification, the version, the clause and the file the clause was read from, and
`scripts/validate.py` fails the build when a clause cannot be found in the text it names.

## What is here

    catalogue/     the data: one file per domain, entries with citations
    schema/        the JSON Schema an entry must satisfy
    docs/          generated pages, one per domain, plus the index
    sources/       the specification inventory this was built against
    scripts/       validate, build, inventory

Nothing in `docs/` is written by hand. Edit `catalogue/*.yaml`, run `python3 scripts/build_docs.py`, and the
pages follow. A hand-written page beside a generated one is a page that goes stale first and is noticed last.

## Use

    python3 scripts/inventory.py       # refresh sources/specs.yaml from the local corpus
    python3 scripts/validate.py        # schema, unique ids, citations that exist
    python3 scripts/build_docs.py      # regenerate docs/ and INDEX.md

## Scope, and the honest edges of it

* **Equipment side only.** A feature appears because the equipment does something: negotiates it, requests it,
  configures it, reports it, or refuses it. Network-only behaviour is out of scope unless knowing it is what
  tells the equipment what to send.
* **Specifications in the local corpus only.** An entry cites a file that exists in `sources/specs.yaml`.
  Anything we could not read is not claimed. That is a real limit and it is visible: the inventory is short
  next to the full 3GPP and ETSI catalogue.
* **Clause granularity, not sentence granularity.** A citation points at the clause that defines the
  behaviour. Where a clause is long, the entry says which part of it matters.
* **Status is not a judgement.** `standardised` means the specification defines it, not that any network
  deploys it or any device implements it.

## Adding a domain

1. Copy the shape of an existing file in `catalogue/`. The `domain` field is a slug and must be unique.
2. Write entries. Every `specs[]` item needs `spec`, `version`, `clause` and `source`, and `source` must be a
   file listed in `sources/specs.yaml`.
3. Run `python3 scripts/validate.py`. It checks the schema, unique ids, and that each clause is actually in the
   file named beside it. A citation that fails this check is not a formatting problem, it is a wrong claim.
4. Run `python3 scripts/build_docs.py`.

## Licence

CC BY-SA 4.0 for the text here. The specifications belong to their owners; nothing in this repository
reproduces more than a clause number and a description of the behaviour.
