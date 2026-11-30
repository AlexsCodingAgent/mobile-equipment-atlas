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

## What is in it, and what is not

Nine domains, 359 entries, 484 citations, every one of them found as a heading in the file it names:

    card-interface       12    ETSI TS 102 221
    cat-toolkit          38    ETSI TS 102 223
    usim-euicc           48    3GPP TS 31.102 and 31.103, GSMA SGP.22 and SGP.32
    nas-5gs              50    3GPP TS 24.501, 23.501, 23.502, 23.122, 33.501
    nas-eps-legacy       45    3GPP TS 24.301, 24.008, 23.060, 23.401
    as-radio             44    3GPP TS 38.331, 38.300, 38.321, 38.304, 36.304, 45.008
    services             44    3GPP TS 23.040, 24.080, 23.041, 24.011, 31.111, 23.501
    advanced             38    3GPP TS 38.300, 38.331, 23.501, 23.122, 36.300, 43.059
    management-testing   40    3GPP TS 27.007, 27.005, 27.010, ETSI TS 102 225 and 102 226, GSMA SGP.23

**The gaps are real and they are specific.** These documents are not in the corpus, so nothing here cites
them, and the entries in those areas rest on the architecture and access stratum clauses that were available:

* IMS protocol detail (3GPP TS 23.228, 24.229, 26.114): the IMS entries cite TS 23.501 §5.16, which says what
  the device must be configured with, not how SIP or SDP are carried.
* Stage 2 for sidelink and proximity (TS 23.287, 23.304, 23.247): the sidelink entries cite the NR RRC and
  architecture clauses that define the behaviour, not the service layer documents.
* Device management and service entitlement (TS 24.305, GSMA TS.43): management entries cite the OTA card
  specifications and the RSP certification documents instead.
* Conformance test specifications (TS 51.010, 36.521, 38.521, 31.121, 31.124, ETSI TS 102 230): the testing
  entries cite the certification schemes and the RSP test specification, not the per-case test lists.
* ISO/IEC 7816 series: the ATR's own structure is ISO 7816-3, which is not held here. The card interface entry
  says so rather than implying TS 102 221 defines it.

An entry in one of those areas is a statement about what could be read, and the citation shows exactly how far
that reading went.

## Measured against an implementation

`docs/te-coverage.md` is the atlas joined to `tuddenham_TE` (a terminal emulator for a live eUICC): every entry
gets one verdict, performed, simulated, partial, decoded or absent, and the page names the entries behind each
count. `scripts/build_te_coverage.py` refuses to run if a single entry has no verdict, so the number can never
drift ahead of the table.

The short version, at te `c596b61`: **141 of 359 entries do or simulate (39 percent)**, 22 partial, 10 decoded
and 186 absent. Twelve of those moved when `tuddenham_TE` gained a network model: the registration procedure,
its authentication, the cell criterion, the handover and the slice negotiation now run, in order, over a
configured cell. The absent half is almost entirely the radio and the network: no RRC, no NAS to a network, no
IMS, no positioning. The card side is where that repository is strongest, which is the shape of the thing: a
terminal reads a card, it does not carry a call.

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
