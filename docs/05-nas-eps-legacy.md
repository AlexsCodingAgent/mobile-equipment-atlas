# NAS for EPS and legacy 2G and 3G

What the modem does in the non-access-stratum: EMM and ESM in EPS, and GMM and SM in A/Gb and Iu mode. Registration and release, area updating, the common security procedures, the session management messages that build and change bearers and PDP contexts, and the identity and APN choices that decide which network the modem reaches. The EPS clauses come from 24.301 k10 and the legacy clauses from 24.008 k00, with 23.060 and 23.401 for the rules that the network applies and the modem has to satisfy. The corpus holds both generations, so nothing here is reconstructed from a later release.

45 entries. Generated from `catalogue/40-nas-eps-legacy.yaml`; edit that file, not this page.

## Contents

- [EMM states in the equipment](#emm-states-in-the-equipment)
- [Attach for EPS services](#attach-for-eps-services)
- [Attach accepted and the ATTACH COMPLETE](#attach-accepted-and-the-attach-complete)
- [Attach not accepted](#attach-not-accepted)
- [Combined attach for EPS and non-EPS services](#combined-attach-for-eps-and-non-eps-services)
- [Detach initiated by the equipment](#detach-initiated-by-the-equipment)
- [Detach initiated by the network](#detach-initiated-by-the-network)
- [Tracking area update, normal and periodic](#tracking-area-update-normal-and-periodic)
- [Combined tracking area update](#combined-tracking-area-update)
- [GUTI reallocation](#guti-reallocation)
- [EPS authentication and key agreement](#eps-authentication-and-key-agreement)
- [Authentication failure and re-synchronisation](#authentication-failure-and-re-synchronisation)
- [NAS security mode control](#nas-security-mode-control)
- [NAS COUNT and replay protection](#nas-count-and-replay-protection)
- [Service request](#service-request)
- [Paging for EPS services](#paging-for-eps-services)
- [Paging for CS fallback](#paging-for-cs-fallback)
- [Mobile originating CS fallback](#mobile-originating-cs-fallback)
- [SMS over SGs](#sms-over-sgs)
- [Default EPS bearer context activation](#default-eps-bearer-context-activation)
- [Dedicated EPS bearer context activation](#dedicated-eps-bearer-context-activation)
- [EPS bearer context modification](#eps-bearer-context-modification)
- [EPS bearer context deactivation](#eps-bearer-context-deactivation)
- [PDN connectivity request](#pdn-connectivity-request)
- [PDN type selection](#pdn-type-selection)
- [Bearer resource modification requested by the equipment](#bearer-resource-modification-requested-by-the-equipment)
- [ESM information request](#esm-information-request)
- [ESM causes and what the equipment does with them](#esm-causes-and-what-the-equipment-does-with-them)
- [Access point name selection and construction](#access-point-name-selection-and-construction)
- [The initial APN and the default APN](#the-initial-apn-and-the-default-apn)
- [The IMS APN and a second PDN connection](#the-ims-apn-and-a-second-pdn-connection)
- [GMM states in the equipment](#gmm-states-in-the-equipment)
- [GPRS attach for a device that still supports 2G](#gprs-attach-for-a-device-that-still-supports-2g)
- [Combined GPRS attach](#combined-gprs-attach)
- [Routing area update](#routing-area-update)
- [Combined routing area and location area update](#combined-routing-area-and-location-area-update)
- [GPRS detach](#gprs-detach)
- [P-TMSI reallocation](#p-tmsi-reallocation)
- [PDP context activation](#pdp-context-activation)
- [Secondary PDP context activation](#secondary-pdp-context-activation)
- [PDP context modification](#pdp-context-modification)
- [SM causes](#sm-causes)
- [Paging for GPRS services](#paging-for-gprs-services)
- [Service request in Iu mode](#service-request-in-iu-mode)
- [Initial direct transfer on UTRAN](#initial-direct-transfer-on-utran)

### EMM states in the equipment

`naslegacy.emm-states` · mandatory

Runs the EPS mobility management state machine that decides what the modem may send. It sits in EMM-NULL with EPS services disabled, in EMM-DEREGISTERED with no context, in one of the initiated states while a procedure is outstanding, and in EMM-REGISTERED once a context exists. Every EMM procedure is legal only in some of those states, and the modem refuses the rest without sending anything.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.1.3.2

**Decided by**

- Whether EPS services are enabled, which is the difference between EMM-NULL and EMM-DEREGISTERED at power on
- The stored GUTI, last visited TAI and TAI list, which pick the substate after a fallback from 5G
- Whether the modem offered EMM-REGISTERED without PDN connection, which allows registration with no default bearer

**Visible as**

- An ATTACH REQUEST from EMM-DEREGISTERED within seconds of power on
- A DETACH REQUEST from EMM-REGISTERED-INITIATED when the user powers off during an attach
- State names in the modem's own log that match the specification wording

See also `naslegacy.attach-initial`, `naslegacy.detach-ue`.

> EMM-REGISTERED normally implies an active default EPS bearer context, and the exception is negotiated: a modem can sit in EMM-REGISTERED with no PDN connection only when both it and the MME supported that during attach.

### Attach for EPS services

`naslegacy.attach-initial` · mandatory

Sends ATTACH REQUEST to register for EPS services, starts T3410, and enters EMM-REGISTERED-INITIATED. It chooses the EPS mobile identity deliberately: a valid GUTI when it has one, a GUTI mapped from a P-TMSI and RAI when it came from 2G or 3G, and the IMSI only when neither is available.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.5.1.2.2
- 3GPP TS 23.401 vk10, clause 5.3.2.1

**Decided by**

- The TIN setting, which decides between a native GUTI and a mapped GUTI built from the P-TMSI and RAI
- AttachWithIMSI, which forces the IMSI when the selected PLMN is neither the registered PLMN nor an equivalent
- The EPS attach type, which is EPS attach, combined EPS/IMSI attach, or an emergency or RLOS attach

**Visible as**

- ATTACH REQUEST carrying the EPS mobile identity, the UE network capability and the last visited registered TAI
- A PDN CONNECTIVITY REQUEST inside the ESM message container
- One ATTACH REQUEST per T3410 period, with retransmissions and no second identity

See also `naslegacy.attach-accepted`, `naslegacy.combined-attach`.

> An IMSI in the clear is the normal fallback when no valid GUTI survives, so its presence is not evidence of a fault. A test rig that always sees the IMSI is usually erasing the UE context between runs.

### Attach accepted and the ATTACH COMPLETE

`naslegacy.attach-accepted` · mandatory

Handles ATTACH ACCEPT: stores the GUTI, the TAI list and the T3412 value, and passes the ESM message container to the session management layer. It sends ATTACH COMPLETE only once that layer reports the default EPS bearer active, and carries the bearer accept inside that same message.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.5.1.2.4

**Decided by**

- Whether to accept the offered T3412 or ask for a longer periodic timer
- Whether the modem has EMM-REGISTERED without PDN connection and can therefore accept an ESM DUMMY MESSAGE
- Whether the accept carried an ESM DUMMY MESSAGE instead of a default bearer, which happens when a PDN connection is restricted

**Visible as**

- ATTACH ACCEPT with a GUTI, a TAI list and T3412
- ATTACH COMPLETE carrying ACTIVATE DEFAULT EPS BEARER CONTEXT ACCEPT
- The next TRACKING AREA UPDATE REQUEST using the GUTI that was just assigned

See also `naslegacy.default-bearer-activation`, `naslegacy.guti-reallocation`.

> The two levels complete separately. A trace that shows ATTACH ACCEPT and no ATTACH COMPLETE is an ESM failure, not an EMM one, and the modem's own log usually says the bearer accept was rejected.

### Attach not accepted

`naslegacy.attach-rejected` · mandatory

Reads the EMM cause in an ATTACH REJECT, increments the attach attempt counter, stores any forbidden tracking area list, and decides between an immediate retry, a retry after T3411, a longer pause on T3402, and disabling the E-UTRA capability for the PLMN after five failures.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.5.1.2.5

**Decided by**

- The attach attempt counter, which reaches five before the modem stops trying in that PLMN
- Whether to disable the E-UTRA capability after the counter reaches five
- Whether the SIM is retained for emergency attach in a PLMN that rejected normal service

**Visible as**

- ATTACH REJECT with an EMM cause, most often
- A repeated ATTACH REQUEST with a different identity after the reject
- No further ATTACH REQUEST in that PLMN until the user moves or the timer expires

See also `naslegacy.emm-states`, `naslegacy.tau-normal`.

> A reject with cause #22 congestion is not the same event: the modem stays registered and honours the back off timer T3346 instead of counting a failed attach.

### Combined attach for EPS and non-EPS services

`naslegacy.combined-attach` · optional

Asks for EPS and non-EPS services in one procedure when it needs circuit switched fallback or SMS over SGs. The ATTACH REQUEST then carries the TMSI status, the old location area identification and the TMSI based NRI container, and the additional update type says whether it wants everything or only SMS.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.5.1.3.2

**Decided by**

- Whether the modem operates in CS/PS mode 1 or mode 2, which decides whether it asks for a combined attach
- Whether it asks for SMS only, which keeps SMS over SGs without CS fallback
- Whether a valid TMSI is stored, which decides the TMSI status IE

**Visible as**

- ATTACH REQUEST with EPS attach type combined EPS/IMSI attach
- ATTACH ACCEPT with an EPS attach result of combined EPS/IMSI attach or SMS only
- An ATTACH ACCEPT that reports EPS attach only, which means the CS domain was not reached

See also `naslegacy.sms-over-sgs`, `naslegacy.cs-fallback`.

> A combined attach answered with EPS attach only is not a failure of the attach: it means the network has no CS domain for this subscriber, so the modem has neither CS fallback nor SMS over SGs from this registration.

### Detach initiated by the equipment

`naslegacy.detach-ue` · mandatory

Sends DETACH REQUEST with a detach type that says whether this is a switch off and whether it covers EPS services only, non-EPS services only, or both. It also sets the type of security context flag, and starts T3421 only when the detach is not a switch off.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.5.2.2.1

**Decided by**

- Whether the detach is a switch off, which decides whether a DETACH ACCEPT is awaited
- The detach type, which selects EPS only, non-EPS only, or combined
- The type of security context flag, native or mapped

**Visible as**

- DETACH REQUEST with the switch off bit set at power down and no DETACH ACCEPT afterwards
- T3421 running after a detach that is not a switch off
- The EPS mobile identity carrying the GUTI, or the IMSI when no GUTI is valid

See also `naslegacy.emm-states`, `naslegacy.detach-network`.

> A modem that is switched off in enhanced coverage keeps trying to send the request for longer than five seconds, so a power down that looks stuck can be a detach in progress rather than a firmware hang.

### Detach initiated by the network

`naslegacy.detach-network` · mandatory

On DETACH REQUEST from the MME, reads the EMM cause and the detach type and acts on both. Re-attach required sends it back to attach immediately, re-attach not required leaves the decision to the upper layers, and a detach for non-EPS services only leaves the EPS registration standing.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.5.2.3.1

**Decided by**

- Whether to honour re-attach required by starting a new attach at once
- Whether cause
- Whether the SIM is retained for a later attach after a detach for non-EPS services

**Visible as**

- DETACH REQUEST with detach type re-attach required and an EMM cause
- DETACH ACCEPT from the modem, followed by an ATTACH REQUEST
- EMM cause

See also `naslegacy.detach-ue`, `naslegacy.attach-initial`.

> An implicit detach is silent: the network drops the context and says nothing until the modem next sends something. A modem that shows "no service" after hours of idle time has usually met cause #10, not a radio fault.

### Tracking area update, normal and periodic

`naslegacy.tau-normal` · mandatory

Sends TRACKING AREA UPDATE REQUEST when the current TAI leaves its registered list, when T3412 expires, when the TIN still says P-TMSI after a change of system, or when its capabilities or DRX parameters change. It starts T3430, and takes the new TAI list from the accept.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.5.3.2.2
- 3GPP TS 23.401 vk10, clause 5.3.3.0

**Decided by**

- T3412, which sets the periodic interval, and whether the modem asks for a longer value at attach
- The EPS update type, which is TA updating, periodic updating, or combined TA/LA updating
- Whether the modem sets the active flag to keep its bearers after the update

**Visible as**

- TRACKING AREA UPDATE REQUEST with EPS update type periodic updating
- TRACKING AREA UPDATE ACCEPT with a fresh TAI list
- T3430 retransmissions, then the tracking area updating attempt counter

See also `naslegacy.tau-combined`, `naslegacy.attach-accepted`.

> The EPS bearer context status IE is the modem's report of which bearers it still believes active. Leaving it out is not neutral when bearers were torn down locally, because the network keeps the ones it was never told about.

### Combined tracking area update

`naslegacy.tau-combined` · optional

Sends a combined TA and LA update when it is IMSI attached and the location area changes, so that CS fallback and SMS over SGs keep working across the move. The request carries the location area identification and, when needed, the additional update type for SMS only.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.5.3.3.2

**Decided by**

- Whether the modem is IMSI attached, which decides whether a TAU has to update the location area as well
- Whether it asks for SMS only, which keeps a CS service without full fallback

**Visible as**

- TRACKING AREA UPDATE REQUEST with EPS update type combined TA/LA updating
- TRACKING AREA UPDATE ACCEPT with an EPS update result of combined TA/LA updated
- A reject with cause

See also `naslegacy.tau-normal`, `naslegacy.combined-attach`.

> A network in network operation mode I can update the visitor location register on the modem's behalf, so a combined update completes without any circuit switched signalling from the handset.

### GUTI reallocation

`naslegacy.guti-reallocation` · standardised

Stores the GUTI, the TAI list and any dedicated core network identity from a GUTI REALLOCATION COMMAND, answers GUTI REALLOCATION COMPLETE, and uses the new temporary identity in every later message. It must accept the command while EMM-REGISTERED even when no other procedure is running.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.4.1.2
- 3GPP TS 23.003 vk10, clause 2.8

**Decided by**

- Whether the new identity is stored in non-volatile memory for the next power cycle
- Whether a UE radio capability ID sent in the same command is retained with its PLMN

**Visible as**

- GUTI REALLOCATION COMMAND, then GUTI REALLOCATION COMPLETE
- The new GUTI in the next TRACKING AREA UPDATE REQUEST
- A stale GUTI after a reallocation that was not acknowledged, which shows up as an attach with cause

See also `naslegacy.p-tmsi-reallocation`, `naslegacy.attach-accepted`.

> Reallocation is a common procedure, not a procedure triggered by an event the user can see, so it can arrive in an otherwise idle trace. A modem that only stores the identity at attach loses it on the next power cycle.

### EPS authentication and key agreement

`naslegacy.authentication` · mandatory

Passes the RAND and AUTN from AUTHENTICATION REQUEST to the USIM, has the USIM verify the AUTN and return RES, CK and IK, and derives KASME with the serving network name. It answers AUTHENTICATION RESPONSE with RES and a fresh KSI, and keeps the resulting security context for the security mode command that follows.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.4.2.3
- 3GPP TS 33.401 vj20, clause 8.0

**Decided by**

- The AKA variant the USIM supports, which decides whether the response is 4, 8 or 16 octets of RES
- The KSI bookkeeping, which decides whether the next security context is new or re-used

**Visible as**

- AUTHENTICATION REQUEST with RAND and AUTN, answered with AUTHENTICATION RESPONSE carrying RES
- A new KSI asme in the following NAS SECURITY MODE COMMAND
- Repeated runs against a test USIM with known Ki, which give repeatable RES values

See also `naslegacy.security-mode`, `naslegacy.authentication-failure`.

> The modem computes nothing here that the USIM can compute: RES comes back from the card. A test harness that expects a fixed RES from a production USIM is testing the wrong element.

### Authentication failure and re-synchronisation

`naslegacy.authentication-failure` · mandatory

When the USIM rejects AUTN, sends AUTHENTICATION FAILURE with an EMM cause. It reports #20 for a MAC failure and #21 for a sequence number the USIM considers out of range, with the AUTS token in the second case, and it starts T3418 rather than retrying with the same challenge.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.4.2.6

**Decided by**

- Whether the failure is reported from the USIM or from the ME, which changes the cause
- Whether the modem answers a follow-up IDENTITY REQUEST with the IMSI after a MAC failure

**Visible as**

- AUTHENTICATION FAILURE with EMM cause
- T3418 running, and no immediate ATTACH REQUEST retry
- A new AUTHENTICATION REQUEST with a corrected sequence number, which is the network recovering

See also `naslegacy.authentication`, `naslegacy.emm-states`.

> Cause #21 is the network's sequence number counter being behind the USIM, which is routine on a test USIM that has been used against several test networks, and it is not a sign of a cloned card.

### NAS security mode control

`naslegacy.security-mode` · mandatory

On NAS SECURITY MODE COMMAND, checks that the replayed UE security capabilities are exactly what it sent, accepts the chosen ciphering and integrity algorithms, derives the NAS keys from KASME, and answers NAS SECURITY MODE COMPLETE with its IMEISV when the network asked for it.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.4.3.3
- 3GPP TS 33.401 vj20, clause 8.1.2

**Decided by**

- The UE security capabilities bitmap the modem advertises, which the network has to replay unchanged
- Whether EEA0 or EIA0 is offered, which some networks require for emergency bearer services
- Whether the IMEISV may be sent, which is a privacy setting as well as a protocol one

**Visible as**

- NAS SECURITY MODE COMMAND with the replayed capabilities and the selected algorithms
- NAS SECURITY MODE COMPLETE carrying an IMEISV
- NAS SECURITY MODE REJECT with EMM cause

See also `naslegacy.authentication`, `naslegacy.nas-count`.

> The replayed bitmap is the whole downgrade defence in EPS NAS. A modem that ignores the comparison will accept a null ciphering offer it never advertised, and nothing later in the session will notice.

### NAS COUNT and replay protection

`naslegacy.nas-count` · mandatory

Maintains the uplink and downlink NAS COUNT that feed the integrity and ciphering algorithms, and rejects a downlink message whose sequence number has already been seen. The count survives a change of cell and is reset only by a new security context, and it wraps with defined behaviour.

**Specification**

- 3GPP TS 24.301 vk10, clause 4.4.3.2

**Decided by**

- Whether the security context is native or mapped, which decides the starting count
- Whether a replayed message is discarded silently or reported as a status message

**Visible as**

- NAS COUNT values in a modem log alongside each protected message
- A discarded downlink message with no response, which is replay protection working
- A restart of the count after a new security mode command

See also `naslegacy.security-mode`.

> A duplicate downlink message with a valid MAC and an old count is either a retransmission at the radio layer or an attacker replaying a capture. The NAS layer cannot tell which, so it drops both.

### Service request

`naslegacy.service-request` · mandatory

Moves from EMM-IDLE to EMM-CONNECTED by sending SERVICE REQUEST, or EXTENDED SERVICE REQUEST when a service type is needed, and starts T3417 or T3417ext. It uses the procedure for uplink data, uplink signalling, and for answering a page, so almost every data session begins with one.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.6.1.2.1
- 3GPP TS 23.401 vk10, clause 5.3.4.1

**Decided by**

- Whether the modem is configured for NAS signalling low priority, which selects EXTENDED SERVICE REQUEST
- Whether the network indicated support for EXTENDED SERVICE REQUEST for packet services
- Whether the modem has uplink data or only signalling pending

**Visible as**

- SERVICE REQUEST with a KSI and a short MAC and no identity, when the GUTI is still valid
- SERVICE ACCEPT followed by radio bearer setup
- SERVICE REJECT with an EMM cause and an incrementing service request attempt counter

See also `naslegacy.paging-eps`, `naslegacy.emm-states`.

> A reject with cause #9 or #10 sends the modem back to EMM-DEREGISTERED, while a reject with cause #22 congestion leaves it registered and starts the back off timer. The two look identical in a list of rejects.

### Paging for EPS services

`naslegacy.paging-eps` · mandatory

Watches for a page addressed by its S-TMSI with the core network domain set to packet switched, and answers with a service request. It ignores pages for an S-TMSI that is not its own, and it answers only in the paging occasions that its negotiated DRX cycle defines.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.6.2.2.1

**Decided by**

- The DRX cycle agreed at the last attach or tracking area update, which sets when the receiver wakes
- Whether power saving mode or extended DRX is active, which can remove the modem from the paging channel for minutes
- Whether paging restriction is configured, which the MME honours

**Visible as**

- A page carrying the S-TMSI and the packet switched domain indicator, followed by a SERVICE REQUEST
- No answer at all while the modem is in power saving mode sleep
- A page addressed by IMSI, which the network uses when the S-TMSI cannot be used

See also `naslegacy.service-request`, `naslegacy.gmm-paging`.

> A modem that has lost its EMM context cannot answer a page addressed by IMSI either, because it has no context to answer with. The recovery is an attach, not a page response.

### Paging for CS fallback

`naslegacy.paging-cs-fallback` · optional

On a page with the core network domain set to circuit switched, answers with EXTENDED SERVICE REQUEST carrying the mobile terminating CS fallback service type and a CSFB response, then follows the redirect or handover to A/Gb or Iu mode to take the call.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.6.2.3.1

**Decided by**

- Whether the modem registered for CS fallback at all, which follows from the combined attach result
- The paging restriction preferences the MME stored for this modem
- Whether a CS fallback rejection is allowed while the user is on an emergency call

**Visible as**

- A page with the circuit switched domain indicator
- EXTENDED SERVICE REQUEST with CSFB response set to accepted or rejected by the UE
- An RRC connection release with redirection to GERAN or UTRAN

See also `naslegacy.cs-fallback`, `naslegacy.combined-attach`.

> The page carries no calling party information. The CS SERVICE NOTIFICATION message does, and the network sends it only when a NAS signalling connection already exists, which is why caller display is missing on some fallback calls and not others.

### Mobile originating CS fallback

`naslegacy.cs-fallback` · optional

Requests fallback for an outgoing call by sending EXTENDED SERVICE REQUEST with the mobile originating CS fallback service type, and reports the outcome to the network with the CSFB response information element. It leaves E-UTRAN by redirect or handover, completes the call in the CS domain, and returns with a tracking area update.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.6.1.1
- 3GPP TS 24.301 vk10, clause 9.9.3.5

**Decided by**

- The voice domain preference, which decides between CS fallback and IMS voice for an outgoing call
- Whether the modem is in CS/PS mode 1 or mode 2, which decides how it behaves when fallback fails
- Whether it disables the E-UTRA capability when neither fallback nor IMS voice is available

**Visible as**

- EXTENDED SERVICE REQUEST with service type mobile originating CS fallback
- A CSFB response value of accepted or rejected by the UE
- A return to E-UTRA after the call, with a TRACKING AREA UPDATE REQUEST

See also `naslegacy.paging-cs-fallback`, `naslegacy.sms-over-sgs`.

> The CSFB response is a report, not a request. A modem that sets it to rejected has already decided the call will not happen, and the network cancels the fallback instead of proceeding with it.

### SMS over SGs

`naslegacy.sms-over-sgs` · optional

Receives a short message through the circuit switched domain while registered in EPS, by being paged for SMS when it is IMSI attached for non-EPS services or attached for SMS only. It has no short message transport of its own over NAS, so every SMS in EPS depends on that page arriving.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.6.2.4
- 3GPP TS 24.301 vk10, clause 5.5.1.3.2

**Decided by**

- Whether the modem asked for SMS only or for full CS fallback at attach
- Whether it is in NB-S1 mode, where SMS only is the only circuit switched service on offer
- How it reports an SMS only registration to the user interface

**Visible as**

- A page for SMS, then the paging response and the CS paging that follows
- ATTACH ACCEPT with an EPS attach result of SMS only
- No page at all when the modem registered for EPS services only

See also `naslegacy.combined-attach`, `naslegacy.paging-cs-fallback`.

> SGs itself runs between the MME and the MSC and is outside this corpus. What the modem sees is a page and a circuit switched message, never an SGs signalling message, so an SGs fault appears as a message that never arrives.

### Default EPS bearer context activation

`naslegacy.default-bearer-activation` · mandatory

Accepts ACTIVATE DEFAULT EPS BEARER CONTEXT REQUEST with an EPS bearer identity, the access point name the network chose, a PDN address and a QoS, configures its IP stack, and answers ACTIVATE DEFAULT EPS BEARER CONTEXT ACCEPT. It rejects with an ESM cause when it cannot carry the bearer the network offered.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.4.1.2

**Decided by**

- The PDN type it is willing to accept, which decides whether a downgraded offer is taken
- The APN it expects, which should match the one it asked for or the default APN it omitted
- The QoS it can support, which decides between accept and reject

**Visible as**

- ACTIVATE DEFAULT EPS BEARER CONTEXT REQUEST with EPS bearer identity 5 and an APN containing both identifier parts
- ACCEPT carrying the PDN address and the QoS actually granted
- ACTIVATE DEFAULT EPS BEARER CONTEXT REJECT with ESM cause

See also `naslegacy.attach-accepted`, `naslegacy.pdn-connectivity`.

> During attach this message travels inside ATTACH ACCEPT, and during a standalone request it travels alone. The modem's answer follows the same path, so the bearer accept hides inside ATTACH COMPLETE in one case and stands alone in the other.

### Dedicated EPS bearer context activation

`naslegacy.dedicated-bearer-activation` · standardised

Accepts ACTIVATE DEDICATED EPS BEARER CONTEXT REQUEST, which names the default bearer in the linked EPS bearer identity and carries a QoS and usually an uplink traffic flow template. It installs the template, adds the bearer alongside the default one, and answers ACCEPT.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.4.2.2

**Decided by**

- The number of bearers it can hold, one per EPS bearer identity
- The packet filters it installs, which decide which uplink packets use the new bearer
- Whether it can honour the guaranteed bit rate that the QoS requests

**Visible as**

- ACTIVATE DEDICATED EPS BEARER CONTEXT REQUEST with a linked EPS bearer identity and a traffic flow template
- ACCEPT with the new EPS bearer identity
- That identity appearing in the EPS bearer context status of the next tracking area update

See also `naslegacy.default-bearer-activation`, `naslegacy.bearer-modification`.

> A dedicated bearer whose template matches nothing stays active and idle for the life of the PDN connection. That looks like a network fault and is usually a filter naming the wrong port or the wrong direction.

### EPS bearer context modification

`naslegacy.bearer-modification` · standardised

Accepts MODIFY EPS BEARER CONTEXT REQUEST, which carries an EPS bearer identity with a new QoS, a new traffic flow template, or both, and answers MODIFY EPS BEARER CONTEXT ACCEPT with the QoS it can actually honour. When the request answers a bearer resource modification from the modem, the same PTI comes back.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.4.3.2

**Decided by**

- Whether a lower QoS is accepted silently, which is the normal answer
- Whether a template update replaces filters or adds to them, which follows the operation code
- What it does when the new QoS is outside what the radio can deliver

**Visible as**

- MODIFY EPS BEARER CONTEXT REQUEST with a new QoS and a traffic flow template
- ACCEPT echoing the granted QoS
- MODIFY EPS BEARER CONTEXT REJECT with an ESM cause when the QoS cannot be met

See also `naslegacy.bearer-resource-modification`, `naslegacy.bearer-deactivation`.

> The QCI and the guaranteed bit rate are the two values that change how the radio treats the bearer. A modification that moves the QCI can move the bearer between classes, not merely change a threshold.

### EPS bearer context deactivation

`naslegacy.bearer-deactivation` · standardised

On DEACTIVATE EPS BEARER CONTEXT REQUEST, removes the bearer, answers ACCEPT, and reports the loss to the upper layers so that applications see the socket close. Deactivation of the default bearer ends the PDN connection and removes every dedicated bearer that shared it.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.4.4.2

**Decided by**

- Whether the modem keeps the PDN connection when only a dedicated bearer goes
- Its local deactivation policy when the radio link is already gone
- Whether it asks for the PDN connection again after an unexpected deactivation

**Visible as**

- DEACTIVATE EPS BEARER CONTEXT REQUEST with an EPS bearer identity and an ESM cause
- ACCEPT, then no traffic on that bearer
- A PDN DISCONNECT REQUEST from the modem when the upper layers closed the connection instead

See also `naslegacy.default-bearer-activation`, `naslegacy.pdn-connectivity`.

> One deactivation can remove several bearers when the default bearer is the target, so a context count that drops by more than one is consistent with a single message.

### PDN connectivity request

`naslegacy.pdn-connectivity` · mandatory

Sends PDN CONNECTIVITY REQUEST to open an additional PDN connection, starts T3482, and fills in the PDN type, the request type and an access point name. It omits the access point name when the request travels inside an attach, and when it wants the default APN of the subscription.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.5.1.2

**Decided by**

- The request type, which is initial request, handover, emergency, or RLOS
- Whether to set the ESM information transfer flag so that the APN and protocol configuration options travel ciphered
- The PTI it allocates, which ties the request to the bearer that answers it

**Visible as**

- PDN CONNECTIVITY REQUEST with PDN type IPv4v6 and request type initial request
- T3482 running until ACTIVATE DEFAULT EPS BEARER CONTEXT REQUEST arrives
- PDN CONNECTIVITY REJECT with ESM cause

See also `naslegacy.pdn-type-selection`, `naslegacy.initial-apn`.

> The request carries no access point name when it is piggybacked on the attach, and that is deliberate: the network selects the default APN there, and the modem names an APN only for a PDN connection it adds later.

### PDN type selection

`naslegacy.pdn-type-selection` · mandatory

Chooses the PDN type from its own IP stack: IPv4v6 when it can do both and holds no address for that APN, IPv4 or IPv6 when it can do only one, and non IP or Ethernet when the upper layers ask for them. After the network narrows the type with cause #50, #51 or #52, it repeats the request with the single address type it was allowed.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.2.2

**Decided by**

- Whether an address already exists for this APN, which narrows the next request
- Whether the upper layers asked for non IP or Ethernet connectivity rather than IP
- Whether DHCPv4 is used for the address, which is signalled in the protocol configuration options

**Visible as**

- PDN type IPv4v6 on the first request for an APN
- PDN type IPv6 on a request that follows ESM cause
- PDN type non IP for a machine type APN

See also `naslegacy.pdn-connectivity`, `naslegacy.esm-cause`.

> Causes #50 and #51 arrive inside an accept, not a reject. A modem that treats the accept as a failure never brings the connection up, and the trace shows a bearer active while the interface stays down.

### Bearer resource modification requested by the equipment

`naslegacy.bearer-resource-modification` · optional

Asks the network to change an existing bearer by sending BEARER RESOURCE MODIFICATION REQUEST with an EPS bearer identity, a PTI, and either new QoS or traffic flow template operations. It waits for MODIFY EPS BEARER CONTEXT REQUEST carrying the same PTI, and treats a reject as the end of that attempt only.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.5.4.2

**Decided by**

- The PTI it allocates, which must not collide with another open transaction
- Whether it asks for new filters, a QoS change, or both in one message
- Whether it retries after a busy reject or reports the failure upward

**Visible as**

- BEARER RESOURCE MODIFICATION REQUEST with a PTI and a template operation
- MODIFY EPS BEARER CONTEXT REQUEST echoing the same PTI
- BEARER RESOURCE MODIFICATION REJECT with ESM cause

See also `naslegacy.bearer-modification`, `naslegacy.esm-cause`.

> The PTI is the only thing that ties the answer to the request, so two open requests with one PTI produce a reject rather than two answers. Modems with a single hard coded PTI fail here first.

### ESM information request

`naslegacy.esm-information-request` · standardised

Defers an access point name or protocol configuration options that must be ciphered by setting the ESM information transfer flag in the PDN CONNECTIVITY REQUEST, then answers ESM INFORMATION REQUEST with an ESM INFORMATION RESPONSE once security is established. The response replaces anything sent earlier in clear.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.6.1.2.2

**Decided by**

- Whether the APN or the configuration options are sensitive enough to defer
- The PTI it echoes from the request
- What it does when the request never arrives and the attach stalls

**Visible as**

- ESM INFORMATION REQUEST with no EPS bearer identity assigned
- ESM INFORMATION RESPONSE carrying the APN and the protocol configuration options
- PDN CONNECTIVITY REJECT with ESM cause

See also `naslegacy.pdn-connectivity`, `naslegacy.esm-cause`.

> The flag exists because the ESM container in ATTACH REQUEST travels before ciphering starts. A modem that puts a private APN in that container in clear has published it to the radio interface.

### ESM causes and what the equipment does with them

`naslegacy.esm-cause` · mandatory

Reads the two octet ESM cause and turns it into behaviour. It retries later on #26 insufficient resources, treats #27 missing or unknown APN as a configuration fault, accepts #50 to #52 as a reduced PDN type, and reports #53 as its own information never arriving.

**Specification**

- 3GPP TS 24.301 vk10, clause 9.9.4.4

**Decided by**

- The back off timer T3396, which the network sets per APN with cause
- Whether to retry the same APN or fall back to a configured alternative
- Whether a cause reported in an accept is surfaced to the user or applied silently

**Visible as**

- PDN CONNECTIVITY REJECT with cause
- T3396 running against one APN while another APN still connects
- A retry with a single address PDN type after cause

See also `naslegacy.pdn-type-selection`, `naslegacy.sm-cause`.

> ESM and EMM causes share the number space but not the meaning. #26 is insufficient resources in session management and non-EPS authentication unacceptable in mobility management, so one table cannot serve both.

### Access point name selection and construction

`naslegacy.apn-selection` · mandatory

Builds the access point name it puts in a request: a network identifier from configuration, a profile on the USIM, or the upper layers, with an operator identifier only when the profile supplies one. It leaves the field out entirely when it wants the subscription's default APN, and lets the network do the rest of the selection.

**Specification**

- 3GPP TS 23.060 vj00, clause A.2
- 3GPP TS 24.301 vk10, clause 9.9.4.1

**Decided by**

- The APN string from the modem's own configuration or the USIM profile, which decides the PDN it reaches
- Whether it appends an operator identifier itself or leaves it to the network
- Whether the APN is per SIM, per slot, or per application

**Visible as**

- The APN information element in label form, one length octet per label
- An APN in the request that differs from the configured one, which points at the profile selection
- A full APN in ACTIVATE DEFAULT EPS BEARER CONTEXT REQUEST that combines the network and operator identifiers

See also `naslegacy.initial-apn`, `naslegacy.ims-apn`.

> The selection rules that decide the outcome are the network's, in Annex A of TS 23.060, where the APN the user sent, the subscribed APN and the wild card APN compete. The modem only names a candidate and the network resolves it.

### The initial APN and the default APN

`naslegacy.initial-apn` · standardised

At the first attach it either omits the access point name and accepts the default APN marked in the subscription, or includes the APN that its profile says must carry the first PDN connection. It never sends more than one PDN connection request inside one attach.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.5.1.2
- 3GPP TS 23.401 vk10, clause 3.1

**Decided by**

- Whether the profile names an APN in the first PDN CONNECTIVITY REQUEST or leaves the field out
- Which PDN type the default APN is subscribed for, which decides the PDN type it asks for
- Whether it includes the access point name because the default APN needs PAP or CHAP authentication

**Visible as**

- An ATTACH REQUEST whose ESM container holds a PDN CONNECTIVITY REQUEST with no APN information element
- ACTIVATE DEFAULT EPS BEARER CONTEXT REQUEST carrying the default APN in full, both identifier parts included
- ESM cause

See also `naslegacy.apn-selection`, `naslegacy.pdn-connectivity`.

> Omitting the APN is usually right, because the network then uses the default APN that the subscription marks. The exception is a default APN that needs authentication, where the modem has to name it to send credentials.

### The IMS APN and a second PDN connection

`naslegacy.ims-apn` · optional

Opens a second PDN connection for IMS with the operator's IMS APN, and asks for P-CSCF addresses in the protocol configuration options so that SIP can register. It keeps that connection separate from the internet one, and discovers its P-CSCF addresses from the accept rather than from a static list.

**Specification**

- 3GPP TS 24.301 vk10, clause 6.5.1.2
- 3GPP TS 24.008 vk00, clause 10.5.6.3

**Decided by**

- The IMS APN string, which comes from the operator profile rather than from the USIM
- Whether it requests P-CSCF IPv4 addresses, IPv6 addresses, or both
- Whether it can re-select a P-CSCF without rebuilding the PDN connection

**Visible as**

- A second PDN CONNECTIVITY REQUEST with an APN such as ims
- ACTIVATE DEFAULT EPS BEARER CONTEXT REQUEST whose protocol configuration options carry a P-CSCF address
- P-CSCF IPv4 or IPv6 address containers in the additional parameters list, up to three of each

See also `naslegacy.apn-selection`, `naslegacy.pdn-connectivity`.

> The IMS profile that names the APN and the options to request is a GSMA document outside this corpus. What TS 24.301 fixes is the mechanism: a named APN on an additional PDN connection, and P-CSCF addresses returned in the protocol configuration options.

### GMM states in the equipment

`naslegacy.gmm-states` · mandatory

Runs the GPRS mobility management state machine for A/Gb and Iu mode. It moves from GMM-NULL to GMM-DEREGISTERED when GPRS is enabled, through the initiated states during attach, routing area update and service request, and into GMM-REGISTERED once attached for GPRS services.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.1.3.1

**Decided by**

- Whether GPRS is enabled at all, which separates GMM-NULL from GMM-DEREGISTERED
- The GPRS update status GU1, GU2 or GU3, which decides whether it presents a P-TMSI or an IMSI
- Whether the network operates in mode I, which decides whether combined procedures apply

**Visible as**

- An ATTACH REQUEST from GMM-DEREGISTERED after a reselection to GERAN
- GMM-REGISTERED with no PDP context, which is a normal and common state
- A GMM STATUS message when a procedure arrives in a state that does not allow it

See also `naslegacy.gprs-attach`, `naslegacy.emm-states`.

> GMM-REGISTERED means attached for GPRS, not connected to a PDN. A modem in that state with no PDP context is registered, reachable for paging, and has no IP address at all.

### GPRS attach for a device that still supports 2G

`naslegacy.gprs-attach` · standardised

Sends ATTACH REQUEST in A/Gb or Iu mode with a P-TMSI and routing area identity when it holds them, a GUTI mapped into a P-TMSI and RAI when it has just come from E-UTRAN, or the IMSI when it has neither. It starts T3310 and enters GMM-REGISTERED-INITIATED.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.7.3.1.1
- 3GPP TS 23.060 vj00, clause 6.5.1

**Decided by**

- The TIN, which decides between a mapped GUTI and a native P-TMSI
- Whether the modem supports S1 mode, which changes the identity rules completely
- Whether it requests power saving mode, extended DRX, or neither
- The DRX parameters, including whether split paging cycle on the common control channel is supported

**Visible as**

- ATTACH REQUEST with P-TMSI type set to native P-TMSI or mapped P-TMSI
- ATTACH ACCEPT carrying a P-TMSI, a routing area identity and T3312
- T3310 retransmissions, then the GPRS attach attempt counter

See also `naslegacy.gmm-states`, `naslegacy.gprs-combined-attach`.

> A modem that supports both LTE and 2G presents a mapped P-TMSI after an LTE attach, and the network uses the P-TMSI type information element to tell a mapped identity from a native one. A trace reader that ignores that element decodes the identity wrongly.

### Combined GPRS attach

`naslegacy.gprs-combined-attach` · optional

Asks for GPRS and non-GPRS services in one attach when it needs circuit switched paging, carrying the TMSI status and the old location area identification. It is a combined procedure only where the network runs in network operation mode I, and the modem in mode A or B relies on it there.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.7.3.2.1
- 3GPP TS 23.060 vj00, clause 6.5.3

**Decided by**

- The MS operation mode, which decides whether a combined attach is possible
- Whether the modem needs circuit switched paging at all
- Whether it is IMSI attached, which the combined procedure establishes

**Visible as**

- ATTACH REQUEST with attach type combined GPRS/IMSI attach
- ATTACH ACCEPT with attach result Combined GPRS/IMSI attached
- ATTACH ACCEPT with attach result GPRS only attached, when the non-GPRS half failed

See also `naslegacy.gprs-attach`, `naslegacy.rau-combined`.

> The two attach results are the whole point of the procedure: one says both halves succeeded and the other says only the packet half did. A trace that reads both as success hides a lost circuit switched registration.

### Routing area update

`naslegacy.rau` · standardised

Sends ROUTING AREA UPDATE REQUEST when the routing area changes or when the periodic timer expires, with a P-TMSI and old routing area identity, or with a GUTI mapped into those fields. It starts T3330, and in Iu mode it may also include the P-TMSI in its own information element.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.7.5.1.1

**Decided by**

- T3312, the periodic routing area update timer
- Whether it sets the follow on request pending indicator to keep its signalling connection open
- Whether it derives a UMTS security context from the EPS one when it comes from E-UTRAN

**Visible as**

- ROUTING AREA UPDATE REQUEST with update type periodic updating
- ROUTING AREA UPDATE ACCEPT with a new P-TMSI and routing area identity
- A P-TMSI signature in the request, holding a NAS token after an inter-system change

See also `naslegacy.rau-combined`, `naslegacy.tau-normal`.

> The P-TMSI signature is what stops a stale identity from being accepted after a change of serving node. It is optional in the accept, and the modem has to keep the old one when a new one does not arrive.

### Combined routing area and location area update

`naslegacy.rau-combined` · optional

Sends a combined routing area and location area update when it is IMSI attached and the location area changes, so that the serving node and the visitor location register stay in step and circuit switched paging keeps working across the move.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.7.5.2.1
- 3GPP TS 23.060 vj00, clause 6.3.2

**Decided by**

- Whether the modem is IMSI attached, which decides whether the location area is updated too
- Whether it includes the location area identification, which drives the update of the visitor location register
- Whether it needs circuit switched paging in this routing area

**Visible as**

- ROUTING AREA UPDATE REQUEST with update type combined RA/LA updating
- ROUTING AREA UPDATE ACCEPT with update result combined RA/LA updated
- A GMM cause

See also `naslegacy.rau`, `naslegacy.gprs-combined-attach`.

> In network operation mode I the serving node updates the visitor location register on the modem's behalf, so a combined update completes with no circuit switched signalling from the handset.

### GPRS detach

`naslegacy.gprs-detach` · standardised

Sends DETACH REQUEST with a detach type and, for a power off, the switch off bit, and then releases its own GMM context locally. A detach for GPRS services only leaves any non-GPRS registration in place.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.7.4.1.1

**Decided by**

- Whether the detach covers GPRS only, non-GPRS only, or both
- Whether it is a switch off, which decides whether an answer is awaited
- Whether any PDP context is deactivated first

**Visible as**

- DETACH REQUEST with a detach type that includes switch off
- No DETACH ACCEPT after a switch off
- PDP context deactivations in the same trace, before the detach

See also `naslegacy.gprs-attach`, `naslegacy.detach-ue`.

> In a network that runs mode I, the modem in mode A or B detaches from the circuit switched side through GMM rather than through the mobility management procedure, so the trace shows one message where two were expected.

### P-TMSI reallocation

`naslegacy.p-tmsi-reallocation` · standardised

On P-TMSI REALLOCATION COMMAND, stores the new P-TMSI, routing area identity and optional signature, deletes the old signature when a new one arrives, keeps the old one when none does, and answers P-TMSI REALLOCATION COMPLETE.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.7.6.1

**Decided by**

- Whether it stores the dedicated core network identity that can arrive in the same command
- Where it keeps the P-TMSI and routing area identity between power cycles
- Whether it keeps the old signature when the command carries none

**Visible as**

- P-TMSI REALLOCATION COMMAND, then P-TMSI REALLOCATION COMPLETE
- The new P-TMSI in the next ATTACH REQUEST or ROUTING AREA UPDATE REQUEST
- A P-TMSI reallocation abandoned when it arrives in the middle of a routing area update

See also `naslegacy.guti-reallocation`, `naslegacy.rau`.

> A reallocation that arrives during a routing area update is a conflict, and the resolution is to abort the reallocation and finish the update. A modem that answers both leaves the network and itself holding different identities.

### PDP context activation

`naslegacy.pdp-context-activation` · standardised

Sends ACTIVATE PDP CONTEXT REQUEST with a network service access point identifier, a PDP type, a requested QoS and an access point name when one is needed, starts T3380 and enters PDP-ACTIVE-PENDING. It sets the request type so that the network can tell a fresh PDN connection from a handover.

**Specification**

- 3GPP TS 24.008 vk00, clause 6.1.3.1.1
- 3GPP TS 23.060 vj00, clause A.2

**Decided by**

- The request type, which is initial request, handover, or emergency
- The requested QoS class, which is subscribed, interactive or background when it supports S1 mode
- The NSAPI it allocates, which must not already be in use in the modem
- Whether it offers local IP address support in traffic flow templates

**Visible as**

- ACTIVATE PDP CONTEXT REQUEST with NSAPI 5 and PDP type IPv4
- ACTIVATE PDP CONTEXT ACCEPT with a PDP address, then traffic on the context
- ACCEPT carrying SM cause

See also `naslegacy.secondary-pdp-context`, `naslegacy.pdp-modification`.

> An accept can carry a cause and still be an accept. Causes #50 to #52 report a PDP type that the network reduced, and the modem must use the reduced type instead of retrying with the original one.

### Secondary PDP context activation

`naslegacy.secondary-pdp-context` · optional

Sends ACTIVATE SECONDARY PDP CONTEXT REQUEST with a new network service access point identifier, a linked transaction identifier naming the primary context, a QoS profile and a traffic flow template. The new context reuses the primary PDP address and access point name with a different service class.

**Specification**

- 3GPP TS 24.008 vk00, clause 6.1.3.2.1

**Decided by**

- The linked transaction identifier, which must name an active primary context
- The bearer control mode, MS only or MS and network, which decides who writes the template
- The packet filter identifiers it allocates for the filters it sends

**Visible as**

- ACTIVATE SECONDARY PDP CONTEXT REQUEST with a linked identifier and a traffic flow template
- ACCEPT with a new NSAPI on the same PDP address
- REJECT with SM cause

See also `naslegacy.pdp-context-activation`, `naslegacy.pdp-modification`.

> No access point name selection and no address negotiation happen here, because the context reuses both from the primary. A modem that sends an access point name in this message is asking for something the message cannot carry.

### PDP context modification

`naslegacy.pdp-modification` · standardised

Accepts or requests a change to an active PDP context: a new QoS profile, new traffic flow template filters, or a new PDP address in the network initiated case. It answers MODIFY PDP CONTEXT ACCEPT with the QoS it can support, or deactivates the context when it cannot support the change at all.

**Specification**

- 3GPP TS 24.008 vk00, clause 6.1.3.3

**Decided by**

- Whether a lower QoS is accepted, which is normally required to keep the context
- The traffic flow template it installs for uplink filtering
- Whether it deactivates instead of accepting when the new QoS is outside its range

**Visible as**

- MODIFY PDP CONTEXT REQUEST with a new QoS profile
- ACCEPT echoing the negotiated QoS
- A PDP context deactivation in place of an accept, which is legal and looks like a fault

See also `naslegacy.pdp-context-activation`, `naslegacy.bearer-modification`.

> Deactivating a context that cannot be modified is allowed, so a trace that shows deactivation where a modification was expected is not necessarily a defect. The negotiated QoS is what decides.

### SM causes

`naslegacy.sm-cause` · mandatory

Reads the session management cause in a reject, in an accept that reduced the request, and in a network initiated activation, and maps each value to a retry or a failure. It keeps the per APN back off timer apart from the context it is trying to build.

**Specification**

- 3GPP TS 24.008 vk00, clause 10.5.6.6

**Decided by**

- The back off timer T3396, which the network sets per APN with cause
- Whether it retries the same APN or tries a configured alternative
- Whether it reports cause

**Visible as**

- ACTIVATE PDP CONTEXT REJECT with SM cause
- ACCEPT carrying cause
- A retry for the same APN only after T3396 expires

See also `naslegacy.esm-cause`, `naslegacy.pdp-context-activation`.

> Cause #26 with a back off timer is congestion control, not a fault, and it applies per APN. A modem that retries immediately on the same APN doubles the load that caused the reject.

### Paging for GPRS services

`naslegacy.gmm-paging` · standardised

Answers a page for GPRS services addressed by its P-TMSI, on the packet paging channel in A/Gb mode or the paging channel of the packet domain in Iu mode. It answers only in its own paging occasions, which follow from the P-TMSI and the negotiated DRX cycle.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.7.9.1
- 3GPP TS 23.060 vj00, clause 6.1.1

**Decided by**

- The DRX cycle and whether split paging cycle on the common control channel is supported
- The GPRS update status, which decides whether a page can be answered at all
- Whether the modem is in READY state, where the network already knows its cell

**Visible as**

- A page for GPRS services carrying the P-TMSI
- A page response, then the LLC frame that follows
- Repeated pages that the modem never answers while it is in READY state

See also `naslegacy.paging-eps`, `naslegacy.gmm-states`.

> In A/Gb mode there is no NAS message that answers a page; the modem responds in the radio layer and the network then sends the LLC frame. A trace that waits for a NAS page response on GERAN waits forever.

### Service request in Iu mode

`naslegacy.iu-service-request` · standardised

Sends SERVICE REQUEST in Iu mode to move from PMM-IDLE to PMM-CONNECTED and to get radio access bearers for its PDP contexts. The message carries a service type and the P-TMSI, and the network answers with a service accept before assigning bearers.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.7.13.1

**Decided by**

- Whether the service type is data or signalling, which decides what the network sets up
- Whether the follow on request pending indicator is set
- Whether it has uplink data or only a response to a page

**Visible as**

- SERVICE REQUEST with service type data and the P-TMSI
- SERVICE ACCEPT, then radio access bearer assignment on Iu
- SERVICE REJECT with a GMM cause, and a service request attempt counter

See also `naslegacy.gprs-attach`, `naslegacy.service-request`.

> A/Gb mode has no equivalent message: a modem on GERAN sends its first LLC frame and the network pages it when it has downlink data. The procedure exists in Iu mode because the signalling connection has to be requested explicitly.

### Initial direct transfer on UTRAN

`naslegacy.umts-initial-direct-transfer` · standardised

Hands the first non-access-stratum message to the radio layer as an INITIAL DIRECT TRANSFER and lets the radio connection be established first. It sets the establishment cause from what the mobility or session layer asked for, and it does not start a second transfer while one is outstanding.

**Specification**

- 3GPP TS 25.331 vj01, clause 8.1.8

**Decided by**

- The establishment cause passed down from the mobility or session layer, which becomes the radio cause
- The core network domain, circuit or packet switched, which decides which core network the connection reaches
- Whether access is barred, in which case the transfer fails before any message is sent

**Visible as**

- RRC CONNECTION REQUEST carrying an establishment cause
- INITIAL DIRECT TRANSFER carrying the ATTACH REQUEST or the ROUTING AREA UPDATE REQUEST
- A failed radio connection establishment with no non-access-stratum message at all

See also `naslegacy.gprs-attach`, `naslegacy.iu-service-request`.

> On UTRAN the non-access-stratum message travels inside a direct transfer rather than inside the radio message, which is why a NAS trace and an RRC trace of one attach do not line up message for message.
