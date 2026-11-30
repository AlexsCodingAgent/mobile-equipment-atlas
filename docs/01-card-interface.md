# Card interface

The wire between the equipment and the UICC: character framing, the two transmission protocols, activation and the answer to reset, and the commands a terminal sends before any application exists. Everything else in this catalogue happens through what is defined here.

12 entries. Generated from `catalogue/10-card-interface.yaml`; edit that file, not this page.

## Contents

- [Character framing and the I/O line](#character-framing-and-the-io-line)
- [Transmission protocol T=0](#transmission-protocol-t=0)
- [Transmission protocol T=1](#transmission-protocol-t=1)
- [Answer to reset](#answer-to-reset)
- [TERMINAL CAPABILITY before the first selection](#terminal-capability-before-the-first-selection)
- [STATUS and the polling loop](#status-and-the-polling-loop)
- [SELECT by file identifier and by DF name](#select-by-file-identifier-and-by-df-name)
- [READ BINARY](#read-binary)
- [READ RECORD and record addressing](#read-record-and-record-addressing)
- [GET RESPONSE](#get-response)
- [MANAGE CHANNEL and supplementary channels](#manage-channel-and-supplementary-channels)
- [VERIFY and the CHV retry counters](#verify-and-the-chv-retry-counters)

### Character framing and the I/O line

`card.character-frame` · mandatory

Drives the single bidirectional line: the terminal is always the master, the card always answers. It decides the character frame, keeps the interval between characters inside the timing the card allows, and handles the low impedance behaviour the card uses to acknowledge a byte.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 7.2.1

**Decided by**

- Clock frequency supplied on CLK, which sets every timing in the character frame
- The I/O pull-up the reader provides, which decides whether a card's acknowledgement can be seen

**Visible as**

- Character timing on a logic analyser or SIMtrace capture
- Retransmission or a card that stops answering when guard time is too tight

> Half duplex, one line, and the master is the terminal. A bus contention fault looks like a card fault and is almost always the reader.

### Transmission protocol T=0

`card.protocol-t0` · standardised

Sends command headers, reads procedure bytes, and performs the GET RESPONSE dance the protocol requires when the card has data to return. The terminal must handle procedure byte 60, the null byte, without treating it as an answer.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 7.2.2

**Decided by**

- The case mapping the terminal uses for a command whose length it does not know in advance

**Visible as**

- A 6C xx answer, then a re-issued command with the length the card asked for
- A 61 xx answer, then GET RESPONSE

See also `card.get-response`.

> Most PC/SC stacks negotiate T=0 by default, so an APDU trace from a handset may be T=0 even when the card and the modem both support T=1.

### Transmission protocol T=1

`card.protocol-t1` · standardised

Builds blocks with node addressing, sequence numbers, a block waiting time and an error detection code, and retransmits a block when the card asks for it. The terminal also negotiates the information field size so that long responses do not need chaining.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 7.2.3

**Decided by**

- IFSC and IFSD before the first block is sent
- BWT and CWT, from the work waiting time the card declares

**Visible as**

- R blocks in a capture when the timing is marginal
- Chaining bits set in the PCB byte for responses longer than the information field

### Answer to reset

`card.atr` · mandatory

Powers the card, releases reset, and reads the answer to reset: the convention, the interfaces present, the historical bytes that name the card type, and whether a checksum is included. The terminal must not send a command before the ATR has arrived in full.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 8.4.0

**Decided by**

- Supply voltage class offered at activation, and the order in which earlier classes are tried

**Visible as**

- The ATR itself, which does not change between cold resets of the same card

> The ATR's own structure is defined in ISO/IEC 7816-3, which is not in this corpus; the claim here is the UICC's state after it, which TS 102 221 does define. The ATR describes the card, not the session. A card that answers the same ATR after every reset is a card behaving normally; the session state is what changed.

### TERMINAL CAPABILITY before the first selection

`card.terminal-capability` · mandatory

Tells the card what the terminal can supply and do: the power supply class and current, the clock frequency, extended logical channels, additional interfaces, and the eUICC capability objects for SGP.22 and SGP.32. Sent once per card session, before the first application selection, and only when the card asked for it.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.19

**Decided by**

- Tag 80, power supply class byte and maximum current in mA, then the actual clock frequency
- Tag 81, extended logical channel support
- Tag 83, SGP.22 eUICC capabilities, which is how a consumer device says it has an LPA
- Tag 84, SGP.32 eUICC capabilities, bit b1 of the first byte meaning IPAd supported

**Visible as**

- 80 AA 00 00 Lc A9 ... on the wire, answered 9000
- A card that then behaves differently about power or channels

> Tag 84 b1 is the clearest single bit in the ecosystem for telling a consumer handset from an IoT device: a handset sets 83 and clears 84, an IoT device with its own IPA sets 84 b1 to 1.

### STATUS and the polling loop

`card.status` · mandatory

Asks the card whether it has a command waiting, either for the current application or for a named file. This is the loop that runs for the life of the session, and the answer carries the status word, not the command itself: the terminal fetches with FETCH once the card says something is pending.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.2

**Decided by**

- Poll interval, normally negotiated rather than assumed
- Whether the terminal asks for the FCI template in P2 or for nothing

**Visible as**

- 80 F2 00 00 answered 91 xx when a command is pending
- A 63 xx or 9000 answer when the card has nothing to say

See also `cat.poll-interval`.

### SELECT by file identifier and by DF name

`card.select` · mandatory

Navigates the card's file system: selects the master file, a dedicated file by identifier, or an application by AID. The P1 and P2 forms are not interchangeable, and selecting by name is how the terminal reaches an application that is not in the current directory.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.5

**Decided by**

- Whether to request the FCI in the response, and in which template

**Visible as**

- 00 A4 00 0C for the master file, 00 A4 04 00 with an AID for an application
- 6A82 for an application the card does not have

### READ BINARY

`card.read-binary` · mandatory

Reads a transparent file, either from a 15 bit offset or through a short file identifier, in chunks the card's response size allows. A zero length field means 256 octets, not nothing, and a card shorter than that answers 6C xx with the length it does have.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.3

**Decided by**

- Chunk size, bounded by the card's maximum response length and by the transport's own limit

**Visible as**

- 00 B0 00 00 0A for ten octets of a file at offset zero
- 6C xx followed by a re-read with the shorter length

> A reader that ignores 6C xx records files as absent. It is the most common false negative in a card analysis tool, and it looks exactly like a missing file.

### READ RECORD and record addressing

`card.read-record` · mandatory

Reads a linear fixed file record by record, absolute or relative, and knows that the end of a file is 6A83 rather than an error. The terminal keeps track of which file is selected, because the command carries only the record number.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.4

**Decided by**

- Read mode, absolute or next, which decides whether the record number in P1 is used

**Visible as**

- 00 B2 01 04 00 for record one in absolute mode
- 6A83 when the record number is past the end

See also `card.select`.

### GET RESPONSE

`card.get-response` · standardised

Collects the data a card has ready, after a 61 xx status word or a procedure byte that says more is coming. The terminal reads the length from the status word and asks for exactly that many octets.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.6

**Visible as**

- 00 C0 00 00 xx after a 61 xx answer

See also `card.protocol-t0`.

### MANAGE CHANNEL and supplementary channels

`card.manage-channel` · standardised

Opens and closes logical channels so that two applications can be addressed at once, which is how a handset keeps the USIM and the ISIM both live. The channel number is either requested or left to the card, and every later command carries the channel in its class byte.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.17

**Decided by**

- Whether the terminal uses the CLA bits or the 41 to 4F form, which some cards support and some do not

**Visible as**

- 00 70 00 00 01 answered with the channel number
- 6881 when the card does not support the addressing form used

> A card can answer MANAGE CHANNEL with success and then fail every read on the channel it just opened. The open is not proof that the channel works, and a test that stops at the open will report a capability the card does not have.

### VERIFY and the CHV retry counters

`card.verify` · standardised

Presents a PIN or asks how many attempts remain before a PIN is blocked. A terminal should check the remaining attempts rather than spend one, and must never retry a failed VERIFY with a guess.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.9

**Decided by**

- PIN reference, and whether it is the application PIN or the universal one

**Visible as**

- 63 Cx, where x is the number of attempts left
- 69 83 when the PIN is blocked
