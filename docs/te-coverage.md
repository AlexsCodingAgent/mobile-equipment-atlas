# What tuddenham_TE can do

Measured against `~/Repos/tuddenham_TE` at commit `44abc67` on 2026-12-02: 308 behaviour identifiers across 24 areas, with its own capability model in `src/reference_profile.rs` and `src/profile_audit.rs` as the authority where one exists.

| Verdict | Entries | Share of 359 |
| --- | --- | --- |
| performed | 129 | 36% |
| simulated | 32 | 9% |
| partial | 32 | 9% |
| decoded | 11 | 3% |
| absent | 156 | 43% |
| **do or simulate** | **161** | **45%** |

`performed` means the emulator executes the equipment side and the bytes are real. `simulated` means it fabricates the counterpart so the card or the host sees the behaviour without a network behind it. The two are added because the question was what it can do or simulate, and they are never added silently: the domain table keeps them apart.

## By domain

| Domain | Performed | Simulated | Partial | Decoded | Absent | Do or simulate |
| --- | --- | --- | --- | --- | --- | --- |
| card-interface | 10 | 0 | 2 | 0 | 0 | 10 of 12 (83%) |
| cat-toolkit | 33 | 0 | 3 | 0 | 2 | 33 of 38 (87%) |
| usim-euicc | 37 | 0 | 1 | 10 | 0 | 37 of 48 (77%) |
| nas-5gs | 3 | 24 | 10 | 0 | 14 | 27 of 51 (53%) |
| nas-eps-legacy | 0 | 3 | 0 | 1 | 41 | 3 of 45 (7%) |
| as-radio | 0 | 2 | 0 | 0 | 42 | 2 of 44 (5%) |
| services | 19 | 0 | 8 | 0 | 17 | 19 of 44 (43%) |
| advanced | 0 | 3 | 0 | 0 | 35 | 3 of 38 (8%) |
| management-testing | 27 | 0 | 8 | 0 | 5 | 27 of 40 (68%) |

## By domain, entry by entry

### card-interface

10 of 12.

**Performed**

- `card.character-frame` Character framing and the I/O line
- `card.protocol-t0` Transmission protocol T=0
- `card.atr` Answer to reset
- `card.terminal-capability` TERMINAL CAPABILITY before the first selection
- `card.status` STATUS and the polling loop
- `card.select` SELECT by file identifier and by DF name
- `card.read-binary` READ BINARY
- `card.read-record` READ RECORD and record addressing
- `card.get-response` GET RESPONSE
- `card.verify` VERIFY and the CHV retry counters

**Partial**

- `card.protocol-t1` Transmission protocol T=1. T=1 block framing is implemented in src/t1.rs, but the PC/SC path measures dwActiveProtocol = 1 (T=0) and the reader refuses a T=1 request with SCARD_E_PROTO_MISMATCH.
- `card.manage-channel` MANAGE CHANNEL and supplementary channels. channels open and the channel number comes back, and every read on the channel answers 6F00, which is the card's limit rather than the crate's.

### cat-toolkit

33 of 38.

**Performed**

- `cat.terminal-profile` TERMINAL PROFILE, the equipment's declaration of what it can do
- `cat.polling` Status polling and POLL INTERVAL
- `cat.display-text` DISPLAY TEXT
- `cat.get-inkey` GET INKEY
- `cat.get-input` GET INPUT
- `cat.more-time` MORE TIME
- `cat.play-tone` PLAY TONE
- `cat.set-up-menu` SET UP MENU
- `cat.select-item` SELECT ITEM
- `cat.set-up-call` SET UP CALL
- `cat.refresh` REFRESH
- `cat.provide-local-information` PROVIDE LOCAL INFORMATION
- `cat.set-up-event-list` SET UP EVENT LIST
- `cat.perform-card-apdu` PERFORM CARD APDU
- `cat.power-off-card` POWER OFF CARD and POWER ON CARD
- `cat.timer-management` TIMER MANAGEMENT
- `cat.idle-mode-text` SET UP IDLE MODE TEXT
- `cat.run-at-command` RUN AT COMMAND
- `cat.send-dtmf` SEND DTMF
- `cat.language-notification` LANGUAGE NOTIFICATION
- `cat.open-channel` OPEN CHANNEL, the bearer independent protocol
- `cat.close-channel` CLOSE CHANNEL
- `cat.receive-data` RECEIVE DATA
- `cat.send-data` SEND DATA
- `cat.get-channel-status` GET CHANNEL STATUS
- `cat.service-search` SERVICE SEARCH and DECLARE SERVICE
- `cat.mt-call-event` MT call event
- `cat.call-connected-event` Call connected and call disconnected events
- `cat.location-status-event` Location status event
- `cat.data-available-event` Data available event
- `cat.channel-status-event` Channel status event
- `cat.timer-expiration-event` Timer expiration event
- `cat.user-activity-event` User activity event

**Partial**

- `cat.send-short-message` SEND SHORT MESSAGE. The TPDU builder and +CMGS send a message, and with --network attached the proactive command reaches a network that checks the message type before accepting it. Without the flag the terminal answers without sending.
- `cat.get-reader-status` GET READER STATUS. the engine has the handler and a reader-status event, and the CLI wires no second reader to report on.
- `cat.access-technology-event` Access technology change event. the technology is reported from the session, but there is no radio to change it, so the event can only fire when the bench is told to.

**Absent**

- `cat.launch-browser` LAUNCH BROWSER
- `cat.browser-termination-event` Browser termination event

### usim-euicc

37 of 48.

**Performed**

- `usim.iccid` ICCID
- `usim.imsi` IMSI
- `usim.ad-mnc-length` Administrative data and MNC length
- `usim.ust` USIM service table
- `usim.est` Enabled services table
- `usim.spn` Service provider name
- `usim.plmnwact` User controlled PLMN selector with access technology
- `usim.oplmnwact` Operator controlled PLMN selector with access technology
- `usim.hplmnwact` HPLMN selector with access technology
- `usim.fplmn` Forbidden PLMN list
- `usim.ehplmn` Equivalent HPLMN list
- `usim.pnn` PLMN network name
- `usim.opl` Operator PLMN list
- `usim.spdi` Service provider display information
- `usim.loci` Location information for circuit switched service
- `usim.psloci` Packet switched location information
- `usim.epsloci` EPS location information
- `usim.initialisation` USIM initialisation order
- `usim.authenticate` AUTHENTICATE in a 3G, EPS or 5G context
- `usim.authenticate-5g-keys` 5G key hierarchy from an authentication run
- `usim.pin-state` PIN state at application selection
- `usim.pin-unblock` UNBLOCK PIN and the unblock counter
- `isim.impi` ISIM private user identity
- `isim.impu` ISIM public user identity
- `euicc.isd-r` ISD-R as the only entry point to the eUICC
- `euicc.isd-r-selection` Selecting the issuer security domain root
- `euicc.es10-channel` The ES10 transport command
- `euicc.device-capabilities` Declaring the local profile assistant to the card
- `euicc.profiles-list` Listing installed profiles
- `euicc.enable-profile` Enabling a profile
- `euicc.disable-profile` Disabling a profile
- `euicc.notifications` Pending notifications and their sequence number
- `euicc.profile-policy-rules` Profile policy rules
- `euicc.ipad-ipa-split` IPAd and IPAe, and which side runs the assistant
- `euicc.ipa-capabilities` IPA capabilities sent to the eIM
- `euicc.eim-config` eIM configuration data on the card
- `euicc.eim-package` Fetching and executing an eUICC package

**Partial**

- `euicc.notification-delivery` Delivering notifications to the eIM. the notifications are listed from the card (ListNotification); delivering them to the eIM over ESipa is not implemented, and the eIM queue has always been empty on the bench.

**Decoded**

- `usim.get-identity` GET IDENTITY and SUCI calculation on the card. the command and the SUCI calculation are described in the corpus, and the card's GET IDENTITY is exercised; the concealed identifier itself is not rebuilt by the terminal.
- `usim.5gs3gpploci` 5GS location information for 3GPP access. the file is selected and read in the boot sweep; a 6A82 is reported as absent rather than the contents being interpreted.
- `usim.5gs3gppnsc` 5GS NAS security context for 3GPP access. read in the sweep and reported, not decoded into a security context.
- `usim.5gauthkeys` 5G authentication keys. read in the sweep and reported, not decoded into a key set.
- `usim.uac-aic` Unified access control access identities. read in the sweep and reported, not applied to access control.
- `usim.suci-calc-info` SUCI calculation information. read and reported; no SUCI is built from it.
- `usim.opl5g` 5GS operator PLMN list. read and reported; the list is not applied to selection.
- `usim.supi-nai` SUPI as a network access identifier. present as a name in the file table, not decoded.
- `usim.routing-indicator` Routing indicator. present as a name in the file table, not decoded.
- `usim.ursp` UE route selection policy. the file identifier and read path exist; the policy rules are not decoded into routes.

### nas-5gs

27 of 51.

**Performed**

- `nas5gs.authentication-cause` Security causes the equipment itself raises. src/network.rs sends AUTHENTICATION FAILURE with the 5GMM cause and the AUTS when the card reports a synchronisation failure. AuthenticationFailure in src/nas5g.rs carries both, and the test asserts a twenty octet message (one of cause, fourteen of AUTS) that decodes back; it does not assert which cause value came out.
- `nas5gs.edrx` Extended idle mode DRX. src/nas5g.rs encodes IEI 6E into the registration request and decodes the negotiated value from the accept (test a_subscription_that_asks_for_edrx_gets_it_in_the_request_and_the_accept).
- `nas5gs.psm` Power saving mode through MICO mode with active time. src/nas5g.rs writes the active time (IEI 6A) in the registration request and reads the awarded T3512 (5E) from the accept, with all eight GPRS timer 3 units (test a_subscription_that_asks_for_power_saving_gets_an_active_time_and_a_t3512).

**Simulated**

- `nas5gs.plmn-selection` PLMN selection and the automatic attempt order. the modem answers +COPS and +CPOL and keeps a registration state; no NAS registration is sent, because there is no network to send it to.
- `nas5gs.limited-service` Limited service state after a refusal. the bench can be told to report limited service, and the location status event carries it to the card.
- `nas5gs.registration-initial` Initial registration request. Encoded and sent: src/nas5g.rs builds the request octets (7E 00 41 79 00, the 5GS registration type, the key set identifier, a null-scheme SUCI) and te net --wire prints them. What is not modelled is the NSSAI and the packing rule for the two type-1 elements, which the doc names.
- `nas5gs.registration-update` Mobility and periodic registration update. Both kinds encoded: 7E 00 41 72 (mobility) and 73 (periodic), each carrying the last visited TAI at identifier 52 - a type 3 element with no length octet, PLMN packed as the GUTI packs it, three-octet TAC. The accept reuses the granted result and carries no GUTI, and a test asserts the terminal's identity is unchanged afterwards. Driven by te net --update [--periodic]. Not encoded: the TAI list and the NITZ time zone an update can also carry.
- `nas5gs.registration-area` Registration area and the TAI list. Simulated by the network model in tuddenham_TE src/network.rs. The step runs in order and the order is asserted; the NAS octets are not encoded.
- `nas5gs.5g-guti` 5G-GUTI composition and reuse. Encoded: a 5G-GUTI as a mobile identity with type 010, carrying the PLMN, AMF region, a ten-bit set identifier, a six-bit pointer and the 32-bit 5G-TMSI, eleven octets of value. It appears in the accept as a TLV-E element under 77, so the element is fourteen octets: identifier, two of length, eleven of value. A test asserts that against the 8.2.7 table's Length column, which is how the one-octet length it had been encoded with was found.
- `nas5gs.registration-reject` Registration reject for subscription and network reasons. Encoded: REGISTRATION REJECT with a 5GMM cause. All thirty-two causes of 9.11.3.2 are named, and te net --slices 9 sends 7E 00 44 3E (cause 62).
- `nas5gs.configuration-update` Configuration update command and its complete. Both directions encoded: command 7E 00 54 D1 77 00 0B <new guti> 15 02 01 01, complete 7E 00 55. The indication is read as the type 1 element it is (1101, two spare bits, registration-requested, acknowledgement). Driven by te net --config-update; the registration reports the new GUTI afterwards. TAI list, service area list and network name are not encoded.
- `nas5gs.reject-identity` Identity rejects and the implicit deregistration cause. The causes 5.5.1.2.5 distinguishes, each with its own state. 3, 6 and 7 make the USIM invalid for 5GS services until the terminal is switched off (a flag, not a forbidden PLMN: another cell does not recover it) and delete the equivalent PLMN list; 11 stores the PLMN; 12 stores the tracking area for regional provision, 13 and 15 for roaming; 22 leaves the terminal in the cell, resets the attempt counter and starts T3346; 27 disables N1 mode for the access; 31 also enables E-UTRA; 62 aborts and marks the update 5U2. The network sends the reject and the terminal applies it in the same call, every action recorded against its clause, and te net --reject <cause> prints the resulting state. Limits stated: T3346 takes only the value the message carries and records none otherwise, because the random range is in a timer table this corpus does not hold; invalid-until-switch-off is cleared by the caller's power cycle; and 10 is recorded as not applicable over 3GPP access rather than implemented as a GUTI deletion, since the clause scopes it to a 5G-RG on wireline access whose action is to abort.
- `nas5gs.deregistration-ue` Equipment initiated deregistration. Both directions encoded: 7E 00 45 F9 with switch off, 7E 00 46 for the accept. The type element is direction-aware: decode_from_ue accepts the switch-off bit and decode refuses it, and a network-originated request that sets it fails to encode. Driven by te net --deregister-ue --switch-off; the registration is cleared afterwards and the test asserts a second de-registration is refused.
- `nas5gs.deregistration-network` Network initiated deregistration. Both directions encoded: request 7E 00 47 F1 with an optional cause under 58, accept 7E 00 48. The type element's switch-off bit is refused by the decoder in this direction, since the clause makes it spare. Driven by te net --deregister. After the exchange the registration is cleared, and a test asserts that the service request, the configuration update and the de-registration itself all refuse without one.
- `nas5gs.service-request` Service request and the PDU session list. Both directions: request 7E 00 4C <key set|type> 00 07 <5G-S-TMSI>; accept 7E 00 4E 50 02 <bitmap>; reject 7E 00 4D <cause>. The identity is decoded out of the registration accept rather than copied. Service types are the grid's zero-based values (0 signalling, 1 data). T3346 and the EAP message in the reject are not encoded.
- `nas5gs.identity-request` Identity request and the identity response. Encoded both ways and answered for every type a network may ask for: 7E 00 5B 01/02/03/04 request SUCI, 5G-GUTI, IMEI and IMEISV, and the response 7E 00 5C <len> <value> carries what the terminal holds - SUCI from the SUPI, 5G-GUTI from the accept the network granted, IMEI and IMEISV from the equipment. The IMEI's fifteenth digit is a Luhn check digit over the other fourteen (TS 23.003 6.2.1), computed rather than copied, so 3B 65 39 08 53 46 83 90 reads back as 356938035643809. A terminal holding nothing of the kind asked for answers 000 no identity (7E 00 5C 00 01 00), and a network asking for 000 is refused because 000 is an answer. MAC address is answered as no identity, and no encrypted SUPI (protection scheme 1 or 2) is built.
- `nas5gs.authentication-request` Authentication request and the 5G AKA challenge. Encoded: AuthenticationRequest in src/nas5g.rs builds 7E 00 56 with ngKSI, ABBA as LV, RAND at 21 and AUTN at 20; te net --wire prints it. RES* is still the eight-octet Milenage RES, not the derived sixteen, and the doc says so.
- `nas5gs.authentication-response` Authentication response and the response value. Encoded and derived: the terminal sends a sixteen-octet RES*, computed per 33.501 Annex A.4 from CK||IK, the serving network name, RAND and RES, and the network compares XRES*. KAUSF, KSEAF and KAMF are derived as well. No KDF test vector exists in the corpus, so the derivation is pinned by construction.
- `nas5gs.authentication-failure` Authentication failure with a cause and AUTS. Encoded with a mandatory cause and the AUTS under 30 with fourteen octets: 7E 00 59 15 30 0E <conc 6><MAC-S 8> is cause 21, synch failure. AUTS is now computed rather than carried: Conc(SQN_MS) is the terminal's counter under f5* and MAC-S is f1* over an AMF of all zeros (33.102 6.3.3), built from the subscriber's K and OPc and verified by the network before it adopts the counter. Covered by the resynchronisation entry, which runs the loop end to end.
- `nas5gs.resynchronisation` Resynchronisation after a sequence number failure. The whole loop, not just the parameter. AUTS is built as 7E 00 59 15 30 0E followed by six octets of Conc(SQN_MS) (the terminal's counter under f5*) and eight of MAC-S (f1* over an AMF of all zeros, as 33.102 6.3.3 requires). The network un-conceals, verifies MAC-S before using the counter, adopts it and challenges again; te net --resync runs challenge, failure, challenge, and a test asserts that order plus the counter moving past the terminal's. Anchoring: the 35.208 vector in this corpus publishes MAC-S for an AMF of b9 b9, so it cannot pin the AUTS MAC-S; a test asserts the module does not reproduce it, and 35.208's resynchronisation vector, absent here, is what would pin the octets.
- `nas5gs.key-hierarchy` Key hierarchy and what the equipment holds. Derived: K_AUSF, K_SEAF, K_AMF (33.501 A.2, A.6, A.7), then K_gNB (A.9), the first NH (A.10), the NAS and RRC algorithm keys (A.8) and K_NG-RAN* for the serving cell (A.11), with SHA-256 and HMAC written in-tree. No RRC, no user-plane PDU and no integrity protection is computed: the keys exist, their use does not. No KDF test vector exists in the corpus, so the derivations are pinned by construction.
- `nas5gs.security-mode-command` NAS security mode command and complete. Both directions encoded: 7E 00 5D 22 00 02 E0 E0 selects NEA2 with NIA2 and replays the UE security capability as an LV element, and 7E 00 5E is the complete. The replay is the same object the registration request declares (2E 02 E0 E0), and a test decodes both messages and compares them, because the previous version carried four raw octets of EEA/EIA support with no 5GS algorithms at all. Nothing here activates AS security: the keys are derived, no RRC message is protected.
- `nas5gs.requested-nssai` Requested NSSAI in the registration request. Encoded: Nssai and S_Nssai in src/nas5g.rs build the element (IEI 2F, one to eight slices, each a length and a value) and the registration request carries it. te net --wire shows 2F 02 01 01.
- `nas5gs.allowed-nssai` Allowed NSSAI and the rejected slices. Both halves of the entry are now encoded. The allowed NSSAI travels under identifier 15 in the registration accept, and the rejected slices under 11: each rejected entry's own first octet carries its length in the high nibble and its cause in the low three bits, so 11 02 10 09 is one slice whose length is 1 and whose cause is 0, not available in the current PLMN. te net --slices 1,9 allows one slice and rejects the other in the same accept, and the transcript names the rejected slice with its cause. All three causes of 9.11.3.46 are named, the list is capped at the clause's eight, and reserved causes and lengths other than one or four are refused. Not encoded: the extended rejected NSSAI (9.11.3.75) with its per-entry back-off timer value, which needs a document this corpus lacks for the timer's unit.
- `nas5gs.pdu-session-establishment` PDU session establishment. Encoded both ways: request 2E 05 01 C1 01 01 11; accept 2E 05 01 C2 11 with a default QoS rule, Session-AMBR and the PDU address. Packet filter components are encoded from the clause's identifiers (01 match-all, 10/11 IPv4, 30 protocol, 40/41 local port and range, 50/51 remote, 60 SPI, 70 TOS, 80 flow label, 87 Ethertype) with the clause's exclusivity rules enforced at encode time.
- `nas5gs.pdu-session-release` PDU session release. Encoded both ways: release request 2E 05 02 D1 59 24 with cause 36, release complete 2E 05 02 D3, driven by te net --release. Releasing a session the network never granted is refused.
- `nas5gs.nas-context-storage` What survives a power cycle. src/nas_context.rs models Annex C.1 as the annex is written: every parameter the model carries is attributed to its storage place by the annex's own words (USIM if present, equipment memory with the SUPI, equipment memory optional), the six USIM-side parameters and the two NSSAIs that can be stored here are the state the model actually holds, and te net --context prints them as key=value lines with the restore verdict. The verdict implements the one rule the annex states: K_AUSF present with no SOR counter and no UE parameter update counter is reported as KausfWithoutCounters rather than deleting the key, because the clause says may and both choices comply. The store is round-tripped in a test and a missing line is refused rather than defaulted. Not implemented: writing the parameters to USIM files (EF_5GS3GPPN and neighbours are never written, so the card path is untested), multiple stored security contexts for multiple registrations, and the SOR-CMCI, URSP, CAG list, MINT and ProSeP/V2X parameters in the annex's longer lists, which this model does not carry at all.

**Partial**

- `nas5gs.paging-response` Answering a page. the terminal can send a service request with service type 'mobile terminated services', which is the NAS answer to paging; nothing receives or decodes a paging message, so nothing triggers it.
- `nas5gs.cm-idle` Connection management states and their triggers. SERVICE REQUEST is encoded with the granted 5G-S-TMSI and the service type, and the network answers with the sessions it still holds (tests a_service_request_names_the_tmsi_the_network_granted and the_service_request_is_answered_with_the_sessions_the_network_still_has). There is no connection management state, because CM-IDLE is an RRC state and this tree has no RRC, so the request is sent from nowhere.
- `nas5gs.suci` SUCI construction and the protection scheme. a SUCI is built with the null scheme only (Suci::null_scheme), so the MCC, MNC and MSIN go on the wire in the clear. Concealment needs the ECIES profiles of SGP.22 Annex A, which are absent, so a SUCI that hides the subscriber cannot be formed.
- `nas5gs.nssai-inclusion-mode` NSSAI inclusion mode in the access stratum. The element is encoded in both directions and nothing acts on it, which is the distinction the entry turns on. NSSAI inclusion mode is a type 1 element at half-octet identifier A-, so A0 is mode A and A2 is mode C, with bits 4 and 3 spare and refused when set; it closes the registration accept (7E 00 42 ... 15 02 01 01 A0) and is stored in the NAS context because Annex C.1 lists NSSAI inclusion mode among the parameters an equipment keeps. What is absent is the entry's actual subject, operating in the mode: the corpus holds the coding of 9.11.3.37A and not what modes A to D change on the air, so nothing in the model includes or omits an NSSAI because of the value. A terminal here can receive the instruction and cannot follow it.
- `nas5gs.pdu-session-modification` PDU session modification. The command now modifies: the Session-AMBR at 2A with six octets of value (unit 6 before each rate) and the authorised QoS rules at 7A as a type 6 element with a two-octet length, both encoded and both decoded, in the table's order after the optional cause at 59. 2E 05 03 C7 2A 06 06 00 C8 06 00 64 re-rates the session to 200/100, the model applies it to the session's own record, and te net --rate shows both. The terminal's own request (C5) is still four octets that ask for nothing: every element in its table is optional and none is encoded. Also absent: the authorised QoS flow descriptions (79), the mapped EPS bearer contexts (75) and the RQ timer value (56).
- `nas5gs.5gsm-causes` Session management causes and the retry they imply. Half of it is octets and half is behaviour. The causes themselves are all forty values of 9.11.4.2 with their descriptions, carried in the messages that must carry them: the authentication failure, the network's PDU session release command (2E psi pti D3 cause, cause mandatory) and the terminal's release request. What is missing is the decision the entry describes: no retry, wait or do-not-repeat classification is implemented, and the back-off timer value (37) is refused by name because its one octet packs a value and a unit whose encoding is in TS 24.008, which is not in this corpus. A terminal here can read why it was rejected and cannot tell how long to wait.
- `nas5gs.pdu-session-user-plane` The user plane a session provides. Two of the entry's three claims are on the wire. The session management message is now sent inside a NAS transport with container type N1 SM (7E 00 67 01 00 07 <seven octets of SM message> 12 05), which is what the entry's 'embedded in NAS transport messages' describes, and the session's type and address are the PDU address element's own octets (29 05 01 0A 2D 00 02) rather than a string. The third claim is untouched: no user data is passed, before or after a service request, because nothing in this repository carries a data path.
- `nas5gs.ue-policy-delivery` UE policy delivery over NAS. the payload container of §9.11.3.40 is encoded and decoded with UE policy as type 5, so a container can be carried and recognised; the policy inside it is not interpreted, and nothing requests one.
- `nas5gs.emergency-registration` Emergency registration and the support indications. the registration type encodes emergency (RegistrationKind::Emergency, 100) and a test asserts the octet; no procedure runs one, because the network model never registers a terminal for emergency services and no emergency PDU session follows.
- `nas5gs.sms-over-nas` SMS over NAS. Two of the three halves are on the wire: the terminal asks for SMS over NAS in the 5GS update type (53, bit 1, so the registration request ends 53 01 01), the network answers in bit 4 of the 5GS registration result, and the SMS indication (F-) in a configuration update takes it away again. What is missing is the short message: no SMS-SUBMIT or SMS-DELIVER from 23.040 is encoded, so the payload of a transport is the caller's bytes rather than something this codec built.

**Absent**

- `nas5gs.snpn-selection` SNPN selection in SNPN access mode
- `nas5gs.cag-selection` CAG cell selection and access control
- `nas5gs.cag-information-list` Storage and update of the CAG information list
- `nas5gs.unified-access-control` Unified access control and the access category
- `nas5gs.reselection-after-reject` Reselection after a tracking area or roaming reject
- `nas5gs.initial-nas-security-context` Initial NAS security context establishment
- `nas5gs.nas-integrity` NAS integrity protection
- `nas5gs.nas-ciphering` NAS ciphering
- `nas5gs.nas-count` NAS counters and replay protection
- `nas5gs.integrity-failure` Handling a failed integrity check
- `nas5gs.initial-nas-message` Protection of the initial NAS message
- `nas5gs.vps-ursp` Visited network URSP configuration
- `nas5gs.emergency-fallback` Emergency services fallback
- `nas5gs.control-plane-ciot` Control plane CIoT optimisation

### nas-eps-legacy

3 of 45.

**Simulated**

- `naslegacy.emm-states` EMM states in the equipment. the modem reports a registration state over +CEREG; no attach is performed.
- `naslegacy.apn-selection` Access point name selection and construction. +CGDCONT stores the context the host asks for, which is the AT face of APN selection and not the ESM procedure.
- `naslegacy.initial-apn` The initial APN and the default APN. the modem answers the initial context request with what it was configured with.

**Decoded**

- `naslegacy.esm-cause` ESM causes and what the equipment does with them. src/nas_eps.rs names every value of table 9.9.4.4.1 and refuses a value the table leaves blank; nothing acts on a rejection yet.

**Absent**

- `naslegacy.attach-initial` Attach for EPS services
- `naslegacy.attach-accepted` Attach accepted and the ATTACH COMPLETE
- `naslegacy.attach-rejected` Attach not accepted
- `naslegacy.combined-attach` Combined attach for EPS and non-EPS services
- `naslegacy.detach-ue` Detach initiated by the equipment
- `naslegacy.detach-network` Detach initiated by the network
- `naslegacy.tau-normal` Tracking area update, normal and periodic
- `naslegacy.tau-combined` Combined tracking area update
- `naslegacy.guti-reallocation` GUTI reallocation
- `naslegacy.authentication` EPS authentication and key agreement
- `naslegacy.authentication-failure` Authentication failure and re-synchronisation
- `naslegacy.security-mode` NAS security mode control
- `naslegacy.nas-count` NAS COUNT and replay protection
- `naslegacy.service-request` Service request
- `naslegacy.paging-eps` Paging for EPS services
- `naslegacy.paging-cs-fallback` Paging for CS fallback
- `naslegacy.cs-fallback` Mobile originating CS fallback
- `naslegacy.sms-over-sgs` SMS over SGs
- `naslegacy.default-bearer-activation` Default EPS bearer context activation
- `naslegacy.dedicated-bearer-activation` Dedicated EPS bearer context activation
- `naslegacy.bearer-modification` EPS bearer context modification
- `naslegacy.bearer-deactivation` EPS bearer context deactivation
- `naslegacy.pdn-connectivity` PDN connectivity request
- `naslegacy.pdn-type-selection` PDN type selection
- `naslegacy.bearer-resource-modification` Bearer resource modification requested by the equipment
- `naslegacy.esm-information-request` ESM information request
- `naslegacy.ims-apn` The IMS APN and a second PDN connection
- `naslegacy.gmm-states` GMM states in the equipment
- `naslegacy.gprs-attach` GPRS attach for a device that still supports 2G
- `naslegacy.gprs-combined-attach` Combined GPRS attach
- `naslegacy.rau` Routing area update
- `naslegacy.rau-combined` Combined routing area and location area update
- `naslegacy.gprs-detach` GPRS detach
- `naslegacy.p-tmsi-reallocation` P-TMSI reallocation
- `naslegacy.pdp-context-activation` PDP context activation
- `naslegacy.secondary-pdp-context` Secondary PDP context activation
- `naslegacy.pdp-modification` PDP context modification
- `naslegacy.sm-cause` SM causes
- `naslegacy.gmm-paging` Paging for GPRS services
- `naslegacy.iu-service-request` Service request in Iu mode
- `naslegacy.umts-initial-direct-transfer` Initial direct transfer on UTRAN

### as-radio

2 of 44.

**Simulated**

- `nr.cell-selection-s` Cell selection criterion S. Simulated. The cell criterion is the S criterion of TS 38.304 5.2.3.2 computed on a configured signal; the handover is a measurement report, a reconfiguration and a complete, with no radio.
- `nr.handover` Connected mode handover. Simulated. The cell criterion is the S criterion of TS 38.304 5.2.3.2 computed on a configured signal; the handover is a measurement report, a reconfiguration and a complete, with no radio.

**Absent**

- `nr.ssb-acquisition` Cell search and SSB acquisition
- `nr.mib` MIB on the broadcast channel
- `nr.sib1` SIB1, the cell's own advertisement
- `nr.si-message` SIB scheduling and SI message acquisition
- `nr.plmn-selection` PLMN search and the report to NAS
- `nr.reselection-priorities` Reselection priorities and thresholds
- `nr.reselection-measurement-rules` Reselection measurement rules
- `nr.reselection-ranking` Intra-frequency ranking
- `nr.rrc-setup-request` RRCSetupRequest
- `nr.rrc-setup` RRCSetup and RRCSetupComplete
- `nr.rrc-reconfiguration` RRCReconfiguration
- `nr.reconfiguration-with-sync` Reconfiguration with sync
- `nr.rrc-reestablishment` RRC re-establishment
- `nr.rrc-release` RRCRelease
- `nr.rrc-suspend` Release with suspend and the inactive state
- `nr.rrc-resume` RRCResumeRequest
- `nr.rna-update` RNA update
- `nr.ra-resource-selection` Random access resource selection
- `nr.ra-preamble-transmission` Preamble transmission and power ramping
- `nr.ra-response` Random access response and contention resolution
- `nr.timing-advance` Timing advance and uplink time alignment
- `nr.uplink-power-control` Uplink power control
- `nr.p-mpr` Power management maximum power reduction
- `nr.measurement-reporting` Measurement configuration and reporting
- `nr.measurement-events` Measurement events A1 to A6 and B1 to B2
- `nr.beam-management` Beam management and beam level mobility
- `nr.beam-failure-recovery` Beam failure detection and recovery
- `nr.rlm` Radio link monitoring
- `nr.rlf` Radio link failure and the report
- `nr.drx` Discontinuous reception in connected mode
- `nr.redcap` Reduced capability devices
- `nr.ntn-timing-doppler` NTN timing advance and Doppler pre-compensation
- `nr.ntn-ephemeris-sib19` NTN assistance information in SIB19
- `lte.plmn-selection` LTE PLMN search and report
- `lte.cell-selection-s` LTE cell selection criterion S
- `lte.reselection-priorities` LTE reselection priorities
- `lte.reselection-measurement-rules` LTE reselection measurement rules
- `lte.reselection-ranking` LTE intra-frequency ranking
- `lte.handover` LTE handover
- `gsm.c1-cell-selection` GSM path loss criterion C1
- `gsm.c2-reselection` GSM reselection criterion C2
- `gsm.bcch-monitoring` BCCH monitoring, BSIC confirmation and PLMN determination

### services

19 of 44.

**Performed**

- `sms.submit` SMS-SUBMIT and the mobile originated message
- `sms.deliver` SMS-DELIVER and storing a received message
- `sms.status-report` Status reports and the delivery receipt
- `sms.concatenation` Concatenated short messages
- `sms.data-coding` Data coding scheme and the alphabet of a message
- `sms.septet-packing` Septet packing of the default alphabet
- `sms.storage-ef-sms` Short message storage on the card
- `sms.parameters-ef-smsp` Service centre parameters on the card
- `sms.memory-full` Refusing a message when storage is full
- `sms.at-send` Sending a message from a terminal
- `sms.at-routing` Routing a new message to the terminal
- `cbs.message-structure` Cell broadcast message structure
- `cbs.search-list` The search list of message identifiers
- `cbs.data-download` Broadcast messages addressed to the card
- `ussd.mo-operation` An unstructured supplementary service session
- `ussd.at-cusd` Unstructured data from a terminal
- `ussd.card-download` A string addressed to the card
- `emergency.ecc-file` Emergency call codes on the card
- `emergency.ecc-bypass` The card cannot veto an emergency call

**Partial**

- `sms.rp-cp-layers` The relay and connection layers under a short message. the RP layer is built where the card asks for an acknowledgement (SMS-PP), and the CP layer to the network belongs to the modem, which has no packet service.
- `sms.port-addressing-mms` A multimedia message notification arriving as a port addressed message. the UDH is parsed for concatenation only; application port addressing is not decoded, so a multimedia notification arrives as text.
- `pws.message-identifiers` Public warning identifiers. warning identifiers are carried through +CBM and the download envelope without being classified as earthquake, tsunami or commercial alert.
- `cbs.duplicate-detection` Duplicate detection for broadcast messages. messages are delivered as they arrive; no serial-number window is kept across pages.
- `pws.etws-primary` Primary notification of an earthquake or tsunami warning. the cell broadcast envelope carries the message and its identifiers; a warning that needs a radio to arrive has nothing to arrive on.
- `pws.etws-secondary` Secondary notification and segment reassembly. segment reassembly is not modelled; the envelope path is.
- `pws.cmas` Commercial mobile alerts. identifiers and the download envelope exist, the warning channel does not.
- `pws.ngran` Public warning on the new radio access. no NR broadcast in the crate.

**Absent**

- `sms.over-nas` A short message carried inside mobility management signalling
- `sms.over-ims` A message sent over the packet voice connection
- `ss.facility-messages` Supplementary service control messages
- `ss.activate-interrogate` Activating, registering and interrogating a service
- `ss.notify` Notifications that change the service state
- `ims.apn-pcscf` IMS access point, proxy address and the route to registration
- `ims.voice-over-ps` The voice over packet indication
- `ims.eps-fallback` Voice falling back to the older access
- `voice.cs-setup` A circuit switched call
- `voice.conversational-qos` Bearers for conversational voice and video
- `emergency.network-list` Emergency numbers sent by the network
- `emergency.cs-setup` Setting up an emergency call in the circuit switched domain
- `emergency.ims-failure` When an emergency attempt over IMS fails
- `lcs.mo-lr` A location request from the equipment
- `lcs.geran-methods` Positioning methods on the older radio access
- `lcs.rrlp` The positioning protocol carried over radio resource signalling
- `lcs.pos-sib` Assistance data delivered in positioning system information

### advanced

3 of 38.

**Simulated**

- `adv.slice-requested-nssai` Requested NSSAI at registration. Simulated. The requested slice list is filtered against what the cell serves, and a list with no common slice is a reject.
- `adv.plmn-manual` Manual network selection. +COPS with a manual operator is stored and answered by the modem state machine, with no cell to select.
- `adv.plmn-forbidden-lists` Forbidden network lists. the forbidden list is held by the modem layer and not by NAS, and the card's own list is read from its file.

**Absent**

- `adv.sidelink-cast-modes` PC5 cast modes, unicast, groupcast and broadcast
- `adv.sidelink-resource-allocation` Sidelink resource allocation mode 1 and mode 2
- `adv.sidelink-sensing` Sensing and autonomous resource selection
- `adv.sidelink-pc5-rrc` PC5-RRC connection and sidelink radio link failure
- `adv.sidelink-sync` Sidelink synchronisation reference
- `adv.sidelink-harq-feedback` Sidelink HARQ feedback on PSFCH
- `adv.sidelink-drx` Sidelink DRX
- `adv.sidelink-ue-information` Sidelink UE information
- `adv.lte-v2x-sidelink` LTE V2X sidelink communication
- `adv.lte-sidelink-communication` LTE sidelink communication for public safety
- `adv.sidelink-discovery` Sidelink discovery
- `adv.prose-relay` UE-to-network relay over sidelink
- `adv.mbs-multicast-reception` MBS multicast reception
- `adv.mbs-broadcast-reception` MBS broadcast reception
- `adv.slice-s-nssai` S-NSSAI and the NSSAI sets
- `adv.slice-roaming-mapping` Slice mapping in a visited network
- `adv.slice-nsag-reselection` Slice-based cell reselection
- `adv.snpn-selection` Stand-alone non-public network selection
- `adv.snpn-cell-search` Scanning for a non-public network
- `adv.cag-selection` Closed access group selection
- `adv.cag-reselection` Cell reselection toward closed access cells
- `adv.ntn-access` Satellite access
- `adv.ntn-timing-advance` Timing advance and frequency pre-compensation
- `adv.ntn-idle-mobility` Camping and reselection on a moving cell
- `adv.ntn-satellite-switch` Satellite switch with resynchronisation
- `adv.ntn-discontinuous-coverage` Discontinuous satellite coverage
- `adv.redcap-definition` Reduced capability device definition
- `adv.redcap-access-restrictions` Reduced capability access restrictions
- `adv.ranging-services` Ranging based services
- `adv.sl-prs` Sidelink positioning reference signals
- `adv.positioning-dl-prs` Downlink positioning measurements
- `adv.positioning-geran-lcs` Timing advance and observed time difference in GERAN
- `adv.tsn-bridge` The device as a port of a time sensitive bridge
- `adv.ecall-only-mode` Emergency call only mode and its inactivity state
- `adv.urllc` URLLC transmission restrictions and duplication

### management-testing

27 of 40.

**Performed**

- `at.command-line` The AT command line
- `at.result-codes` Final, intermediate and unsolicited result codes
- `at.v250-basics` The V.250 layer underneath the plus commands
- `at.error-reporting` CMEE and the error surface
- `at.command-discovery` Discovering the surface with the command list
- `at.identity` Manufacturer, model, revision and serial number
- `at.functionality` Functionality level and the radio state
- `at.registration` Registration state and location
- `at.registration-5gs` Fifth generation registration and the allowed slice list
- `at.signal-quality` Signal strength and the extended measurements
- `at.operator-selection` Network selection and the access technology
- `at.pin-state` Card state and the retry counters
- `at.sim-apdu` Reaching the card with restricted and generic access
- `at.pdp-define` Defining a packet context
- `at.pdp-activate` Activating the context
- `at.pdp-dynamic` Reading back what the network granted
- `at.sms-text-mode` Sending a short message in text mode
- `at.sms-pdu-mode` Sending a short message as a protocol description unit
- `at.sms-indication` Announcing an arriving message
- `at.usat-control` Taking over the toolkit session
- `dm.secured-packet` The secured packet the card receives
- `dm.ota-bearer` The transports a card can be managed over
- `dm.remote-file-management` Remote file management
- `dm.remote-app-management` Remote application management
- `dm.refresh` Refresh and what the terminal does with it
- `dm.terminal-profile` The terminal profile as a declaration of capability
- `dm.eim-configuration` Association with a management server

**Partial**

- `at.mux-startup` Starting the multiplexer. +CMUX is catalogued and refused with a CME error; the crate has no multiplexer to put under it.
- `at.mux-frames` Multiplexer framing and the basic option. no multiplexer, so no framing to test; the command is refused rather than faked.
- `at.ppp-dial` Dial up compatibility for packet data. no packet interface behind the modem, so the dial commands are answered and no data path follows.
- `at.supplementary-services` Supplementary services from a device with no handset. call hold and a few facility commands are modelled; the supplementary service set is not.
- `at.positioning` Positioning over the command interface. the command surface exists, with no GNSS or network positioning behind it.
- `at.test-mode` Test mode for conformance. not a conformance test mode; the AT surface is a modem, not a test instrument.
- `dm.euicc-os-update` Replacing the embedded operating system in the field. the RSP documents and the ES10 path are read; an operating system replacement needs certified keys and is not attempted.
- `dm.test-profile` Test profiles and device test mode. test profiles are described in the corpus and not exercised by the crate.

**Absent**

- `conf.rsp-test-rules` Applicability rules for a certification campaign
- `conf.rsp-interface` Interface compliance tests for the card and the local agent
- `conf.rsp-behaviour` Behaviour and procedure tests
- `conf.compliance-scheme` Certification through industry schemes
- `conf.m2m-certification` Certification of the machine to machine chain

## How the verdicts were reached

* Where the crate declares its own capability, that declaration decides: `CLAIMS`, `INTERPRETED_NOT_PERFORMED` and `EVENT_FACILITIES_NOT_OBSERVED` in `src/reference_profile.rs`, and the `Performer` rows in `src/profile_audit.rs`. A command the crate reads and does not perform is `decoded` or `absent`, never `performed`, whatever handler arm exists.
* Where it does not, the module that would have to contain the behaviour was read. No RRC, SIB, random access or handover code exists in the tree, so the whole access stratum is `absent`; that is a property of the crate, not a judgement about the effort.
* `simulated` covers two things, and both are named in the reason beside the entry. The modem layer fabricates state at the AT surface: registration, operator selection, signal quality, context configuration. The network model in `src/network.rs` runs a procedure for real: Milenage authentication checked against the challenge the network issued, an S criterion computed on a configured signal, a registration that ends with a GUTI and a PDU session. What neither does is encode the NAS octets or transmit anything.
* A verdict of `absent` means no code and no transport that could carry it. It does not mean the behaviour is unimportant, and several absent entries are the reason the crate cannot be used as a handset.

## What this says about the crate

* The card side is where the code is. All 12 card interface entries have code, 10 of them outright and 2 with a named gap (T=1 framing exists and the reader will not run it; a supplementary channel opens and the card refuses to read on it). All 48 USIM and eUICC entries have code, 10 of them reading and reporting rather than interpreting. 32 of the 38 toolkit entries have code.
* The gap is the modem, not the card. There is no radio, no NAS wire codec, no IMS and no positioning, so 156 of 359 entries have no home here. The 32 that look like network behaviour are the AT surface reporting state, plus the network model running a procedure over a configured cell.
* SET UP CALL and SEND SS are the commands deliberately not performed: the crate answers them as a terminal with no call stack and no supplementary service set. SEND SHORT MESSAGE sits between the two: the TPDU builder and +CMGS can send a message, and the proactive command does not.