# 5G non-access stratum

What the equipment does in the 5G mobility and session management protocols after the radio connection exists: how it picks a network, registers, authenticates, establishes NAS security, exchanges identity, keeps its tracking areas, requests and keeps PDU sessions, receives policy, and survives the reject causes and power saving modes that decide whether it is reachable at all.

51 entries. Generated from `catalogue/30-nas-5gs.yaml`; edit that file, not this page.

## Contents

- [PLMN selection and the automatic attempt order](#plmn-selection-and-the-automatic-attempt-order)
- [SNPN selection in SNPN access mode](#snpn-selection-in-snpn-access-mode)
- [CAG cell selection and access control](#cag-cell-selection-and-access-control)
- [Storage and update of the CAG information list](#storage-and-update-of-the-cag-information-list)
- [Unified access control and the access category](#unified-access-control-and-the-access-category)
- [Limited service state after a refusal](#limited-service-state-after-a-refusal)
- [Reselection after a tracking area or roaming reject](#reselection-after-a-tracking-area-or-roaming-reject)
- [Initial registration request](#initial-registration-request)
- [Mobility and periodic registration update](#mobility-and-periodic-registration-update)
- [Registration area and the TAI list](#registration-area-and-the-tai-list)
- [5G-GUTI composition and reuse](#5g-guti-composition-and-reuse)
- [Registration reject for subscription and network reasons](#registration-reject-for-subscription-and-network-reasons)
- [Configuration update command and its complete](#configuration-update-command-and-its-complete)
- [Identity rejects and the implicit deregistration cause](#identity-rejects-and-the-implicit-deregistration-cause)
- [Equipment initiated deregistration](#equipment-initiated-deregistration)
- [Network initiated deregistration](#network-initiated-deregistration)
- [Service request and the PDU session list](#service-request-and-the-pdu-session-list)
- [Answering a page](#answering-a-page)
- [Connection management states and their triggers](#connection-management-states-and-their-triggers)
- [Identity request and the identity response](#identity-request-and-the-identity-response)
- [SUCI construction and the protection scheme](#suci-construction-and-the-protection-scheme)
- [Authentication request and the 5G AKA challenge](#authentication-request-and-the-5g-aka-challenge)
- [Authentication response and the response value](#authentication-response-and-the-response-value)
- [Authentication failure with a cause and AUTS](#authentication-failure-with-a-cause-and-auts)
- [Resynchronisation after a sequence number failure](#resynchronisation-after-a-sequence-number-failure)
- [Security causes the equipment itself raises](#security-causes-the-equipment-itself-raises)
- [Key hierarchy and what the equipment holds](#key-hierarchy-and-what-the-equipment-holds)
- [NAS security mode command and complete](#nas-security-mode-command-and-complete)
- [Initial NAS security context establishment](#initial-nas-security-context-establishment)
- [NAS integrity protection](#nas-integrity-protection)
- [NAS ciphering](#nas-ciphering)
- [NAS counters and replay protection](#nas-counters-and-replay-protection)
- [Handling a failed integrity check](#handling-a-failed-integrity-check)
- [Protection of the initial NAS message](#protection-of-the-initial-nas-message)
- [Requested NSSAI in the registration request](#requested-nssai-in-the-registration-request)
- [Allowed NSSAI and the rejected slices](#allowed-nssai-and-the-rejected-slices)
- [NSSAI inclusion mode in the access stratum](#nssai-inclusion-mode-in-the-access-stratum)
- [PDU session establishment](#pdu-session-establishment)
- [PDU session modification](#pdu-session-modification)
- [PDU session release](#pdu-session-release)
- [Session management causes and the retry they imply](#session-management-causes-and-the-retry-they-imply)
- [The user plane a session provides](#the-user-plane-a-session-provides)
- [UE policy delivery over NAS](#ue-policy-delivery-over-nas)
- [Visited network URSP configuration](#visited-network-ursp-configuration)
- [What survives a power cycle](#what-survives-a-power-cycle)
- [Emergency registration and the support indications](#emergency-registration-and-the-support-indications)
- [Emergency services fallback](#emergency-services-fallback)
- [Control plane CIoT optimisation](#control-plane-ciot-optimisation)
- [Extended idle mode DRX](#extended-idle-mode-drx)
- [Power saving mode through MICO mode with active time](#power-saving-mode-through-mico-mode-with-active-time)
- [SMS over NAS](#sms-over-nas)

### PLMN selection and the automatic attempt order

`nas5gs.plmn-selection` · mandatory

Builds the candidate list from the registered PLMN, the HPLMN and equivalent lists, the user controlled and operator controlled selector lists, and the highest priority PLMN timer, then attempts registration on the first candidate the radio layer reports as suitable. It moves down the list on a reject and starts the timer that brings it back to a higher priority PLMN later.

**Specification**

- 3GPP TS 23.122 vk10, clause 4.4.3.1.1
- 3GPP TS 23.122 vk10, clause 3.1

**Decided by**

- The operator controlled and user controlled PLMN selector lists on the USIM, with their access technology restrictions
- The HPLMN search period, which sets how often the equipment looks for a better PLMN while roaming
- Whether the user has selected automatic or manual mode

**Visible as**

- A sequence of RRC connection attempts, each with a different selected PLMN
- Cause values in the rejects that follow each attempt, in the order the candidate list was walked

See also `nas5gs.registration-initial`, `nas5gs.limited-service`.

> The list, not the radio, decides which network the equipment tries first. A device that keeps going back to the same failing PLMN is usually honouring a selector list entry, not a stale configuration of the modem.

### SNPN selection in SNPN access mode

`nas5gs.snpn-selection` · optional

When SNPN access mode is enabled, selects a stand-alone non-public network instead of a PLMN: first the SNPN it was last registered with while that validity information holds, then the SNPNs in the credentials holder controlled priority list, then any SNPN broadcasting a group identifier on that list. It attempts registration on each in turn and falls back on manual selection when the user named an SNPN.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.30.2.4.2
- 3GPP TS 23.122 vk10, clause 3.9

**Decided by**

- The SNPN identity as PLMN identity plus network identifier, and the list of subscriber data or the credentials holder entry that applies to it
- The credentials holder controlled lists of preferred SNPNs and preferred group identifiers, with their validity information
- Whether SNPN access mode is enabled at all, which on many devices is a user setting

**Visible as**

- Registration attempts carrying the NID alongside the PLMN identity
- Cause

> An SNPN cell and a PLMN cell can share the same MCC and MNC, so a log that prints only the PLMN identity makes two different networks look identical. The NID is the only field that separates them.

### CAG cell selection and access control

`nas5gs.cag-selection` · optional

Compares the closed access group identifier a cell broadcasts against the allowed CAG list for the selected PLMN, and evaluates the time validity attached to the matching identifier before it camps. When the entry carries the indication that the subscription allows access through CAG cells only, it restricts itself to those cells and treats a normal PLMN cell as unusable.

**Specification**

- 3GPP TS 23.122 vk10, clause 3.8
- 3GPP TS 23.501 vk30, clause 5.30.3.4

**Decided by**

- The allowed CAG list per PLMN, and the time validity periods attached to each identifier when the device supports enhanced CAG information
- The indication that the device may access the network through CAG cells only
- Whether the device supports CAG at all, which it signals during registration

**Visible as**

- A cell broadcasting a CAG identifier the list does not contain, never selected and never seen in a NAS message
- A reselection at the moment a time validity period expires, with no change in radio conditions
- Cause

See also `nas5gs.cag-information-list`.

### Storage and update of the CAG information list

`nas5gs.cag-information-list` · optional

Stores the CAG information list the network provisions in its own non-volatile memory, as entries of a PLMN identity, an allowed CAG list and the optional indication that the subscription allows CAG cells only. It keeps the entries for other PLMNs when it moves network, and it applies an update from the network without waiting for the next registration.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.30.3.3
- 3GPP TS 23.122 vk10, clause 3.8

**Decided by**

- The allowed CAG list per PLMN, which the home network narrows to the serving PLMN when the device roams
- The CAG only indication, which decides whether normal PLMN cells stay usable

**Visible as**

- A UE configuration update carrying a new CAG information list
- A device that stops using the current cell immediately after the update, with no reject and no radio error

See also `nas5gs.cag-selection`, `nas5gs.nas-context-storage`.

### Unified access control and the access category

`nas5gs.unified-access-control` · mandatory

Derives an access category and the access identities for the request it is about to make, passes both to the radio layer, and obeys the barring parameters that the cell broadcasts for that category before it sends the initial NAS message. It also applies the operator-defined access category definitions the network provisioned, and treats a barring exemption for emergency calls as overriding the check.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.2.5
- 3GPP TS 38.304 vj30, clause 5.3.2

**Decided by**

- The access identities programmed in the USIM, which mark the subscription as priority, emergency or test
- The operator-defined access category definitions, stored per PLMN and applied with the precedence the network gave them
- Whether the device is allowed to override extended access barring, which is a USIM setting

**Visible as**

- A barring timer running with no RRC connection attempt at all
- An RRC establishment attempt that never becomes a NAS message, because the radio layer dropped it at the barring check

> A blocked access attempt produces exactly the same NAS trace as a device that has nothing to send. The only evidence is at the radio layer, in the barring parameters and in the category the equipment chose.

### Limited service state after a refusal

`nas5gs.limited-service` · mandatory

Enters limited service when it cannot obtain normal service: no suitable cell, an illegal ME or illegal UE answer, a PLMN not allowed answer, or no valid subscription. In that state it offers only emergency calls and keeps the reason, so that it can decide later whether a reselection or a timer expiry lifts the restriction.

**Specification**

- 3GPP TS 23.122 vk10, clause 3.5

**Decided by**

- The forbidden PLMN and forbidden tracking area lists, and the timers that hold entries in them
- Whether a valid USIM is present, or an entry in the list of subscriber data for an SNPN or an eSIM profile

**Visible as**

- The device camping on any acceptable cell with an emergency indication only
- Emergency calls still completing while registration is refused, which is the point of the state

See also `nas5gs.registration-reject`, `nas5gs.reject-identity`.

### Reselection after a tracking area or roaming reject

`nas5gs.reselection-after-reject` · mandatory

Distinguishes the rejects that forbid a tracking area from the ones that forbid a PLMN. A roaming not allowed in this tracking area answer sends it to another tracking area of the same network, while a tracking area not allowed answer sends it elsewhere in the PLMN or to an equivalent one; the no suitable cells answer sends it looking for another area in the same or an equivalent network.

**Specification**

- 3GPP TS 23.122 vk10, clause 4.4.5
- 3GPP TS 24.501 vk10, clause A.2

**Decided by**

- The equivalent PLMN list, which decides where the device may go next
- The forbidden tracking area list, with the timer that holds each entry

**Visible as**

- Cause
- Cause

> Causes #12 and #15 differ only in what the device does next, not in what it tells the user. A log that records the cause but not the following attempt hides the whole distinction.

### Initial registration request

`nas5gs.registration-initial` · mandatory

Sends the registration request with a registration type of initial and an identity chosen in order of preference: a 5G-GUTI mapped from an EPS GUTI, a native 5G-GUTI from the same PLMN, one from an equivalent PLMN, one from another PLMN, and only then the SUCI. It adds the requested NSSAI, its security capabilities, the UE policy container, and the optional indications for MICO mode, follow-on request and active time.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.2.2.2.2

**Decided by**

- The stored 5G-GUTI and its associated GUAMI, which decide whether the identity goes out as a temporary one
- The default configured NSSAI and the configured NSSAI, which build the requested NSSAI when the device has no allowed one
- The UE MM core network capability bits, including whether control plane CIoT optimisation is supported

**Visible as**

- A registration request whose mobile identity is the SUCI, which means no usable temporary identity was stored
- A registration request carrying a follow-on request, which asks the network to keep the connection after registration

See also `nas5gs.registration-update`, `nas5gs.suci`, `nas5gs.requested-nssai`.

### Mobility and periodic registration update

`nas5gs.registration-update` · mandatory

Repeats the registration request with a type of mobility registration update when it changes tracking area, changes radio capabilities, or needs a different set of network slices, and with a type of periodic registration update when its periodic timer expires. In both cases it keeps its 5G-GUTI, includes the last visited tracking area when it has one, and reports the status of its PDU sessions.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.3.2.2.3
- 3GPP TS 23.122 vk10, clause 4.5.3

**Decided by**

- The periodic registration timer the network assigned in the last registration accept
- The tracking area identity of the last visited registered area, stored with the 5G-GUTI

**Visible as**

- A registration request with the mobility type and a last visited tracking area that no longer matches the serving cell
- A periodic update arriving at the interval in the accept message, or not arriving at all when the device is in MICO mode

See also `nas5gs.registration-initial`, `nas5gs.registration-area`.

### Registration area and the TAI list

`nas5gs.registration-area` · mandatory

Keeps the tracking area list from the registration accept as its registration area and performs a mobility registration update only when it leaves that area. It holds one list per access type, treats a tracking area that is not on the list as a reason to update, and never assumes that a listed area belongs to a different SNPN.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.3.2.3

**Decided by**

- The tracking area identity list, which can be a list of areas or a range around a reference area
- The allowed and non-allowed area lists, which restrict service inside the registration area

**Visible as**

- No registration update on a cell change that stays inside the list
- A registration update immediately after a cell change that crosses the list boundary

See also `nas5gs.registration-update`.

### 5G-GUTI composition and reuse

`nas5gs.5g-guti` · mandatory

Stores the temporary identity the network assigned and presents it as the mobile identity in later requests. It decomposes the identity into the globally unique AMF identifier and the 5G temporary mobile subscriber identity, so that a request reaches the AMF that holds the context, and maps it to and from an EPS GUTI when it moves between systems.

**Specification**

- 3GPP TS 23.003 vk10, clause 2.10

**Decided by**

- The stored 5G-GUTI together with the tracking area in which it was assigned
- Whether the device performs the mapping to an EPS GUTI, which decides its identity after an inter-system change

**Visible as**

- A 5G-GUTI in the registration request that matches the one in the previous registration accept
- A 5G-GUTI mapping failure that shows as a registration request with the SUCI instead

> A 5G-GUTI is only meaningful together with the registration area it was issued in. A device that presents it outside that area hands the network an identity it cannot resolve, and gets cause #9 back.

### Registration reject for subscription and network reasons

`nas5gs.registration-reject` · mandatory

Reads the 5GMM cause in the registration reject and acts on it: marks the PLMN forbidden, marks the tracking area forbidden, drops to limited service, or redirection to the EPC, depending on the cause. It writes the cause into its stored 5GS update status so that a later attempt does not repeat a refusal that is still in force.

**Specification**

- 3GPP TS 24.501 vk10, clause A.2

**Decided by**

- The forbidden PLMN list and the forbidden tracking area list, and the timers that release entries from them
- The 5GS update status stored with the subscription

**Visible as**

- Cause
- Cause
- Cause

See also `nas5gs.reselection-after-reject`, `nas5gs.limited-service`.

> Cause #27, N1 mode not allowed, is the awkward one: the radio looks perfect, the registration is refused, and the device must fall back rather than stay. A handset that keeps retrying in N1 mode against cause #27 is burning battery to no purpose.

### Configuration update command and its complete

`nas5gs.configuration-update` · mandatory

Reads a configuration update command from the network, applies the new 5G-GUTI, allowed NSSAI, TAI list or service area list it carries, and answers with a configuration update complete when the acknowledgement bit of the configuration update indication asks for one. A terminal that ignores the registration-requested bit keeps using a configuration the network has already replaced.

**Specification**

- 3GPP TS 24.501 vk10, clause 8.2.19

**Decided by**

- The stored 5G-GUTI, allowed NSSAI, TAI list and service area list, each of which this command can replace
- The acknowledgement bit, which decides whether the terminal answers at all

**Visible as**

- A new 5G-GUTI in the next registration request or service request
- A configuration update complete within the network's timer when the ACK bit is set
- No complete when the command carried no indication asking for one

See also `nas5gs.registration-area`, `nas5gs.5g-guti`.

> The indication is a type 1 element: the half-octet identifier 1101 above two spare zero bits, then the registration-requested bit and the acknowledgement bit. D1 means acknowledge without re-registering and D2 means re-register without acknowledging, and a terminal that reads the two bits as one flag will either stay on a configuration it was told to leave or answer when nobody asked.

### Identity rejects and the implicit deregistration cause

`nas5gs.reject-identity` · mandatory

Handles the causes that say the network does not accept the identity: illegal UE, illegal ME, identity that cannot be derived, and implicitly deregistered. For the first three it puts the subscription or the equipment on the appropriate forbidden state, and for the implicitly deregistered cause it discards the 5G-GUTI and performs a fresh initial registration.

**Specification**

- 3GPP TS 24.501 vk10, clause A.1

**Decided by**

- The stored 5G-GUTI, which cause
- The list of forbidden ME identities, which is what cause

**Visible as**

- Cause
- Cause

See also `nas5gs.5g-guti`, `nas5gs.registration-reject`.

### Equipment initiated deregistration

`nas5gs.deregistration-ue` · mandatory

Sends a deregistration request naming the access type it is leaving and whether the subscription is being switched off, then waits for the accept before it considers the 5GMM context gone. It keeps the PDU sessions it does not name, so that a deregistration over one access type does not tear down a session on the other.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.2.2.3.2

**Decided by**

- The switch-off flag, which decides whether the network keeps the subscription context
- The access type, which decides whether the 3GPP or the non-3GPP context is removed

**Visible as**

- A deregistration request at power down, immediately before the radio releases
- No deregistration request at all when the battery is pulled, which leaves an implicit deregistration timer to expire

See also `nas5gs.deregistration-network`.

### Network initiated deregistration

`nas5gs.deregistration-network` · mandatory

Accepts a deregistration request from the network, answers it, and acts on the cause: it deletes the 5GMM context, keeps the subscription data, and on the re-registration required indication it starts a fresh initial registration instead of a mobility update. On an SNPN it also handles the variant that carries the deregistration cause for a subscription that is no longer valid.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.2.2.3.3

**Decided by**

- Whether the device treats the request as a full context deletion or as a request to re-register
- The stored registration area, which is discarded with the context

**Visible as**

- A deregistration accept followed by an initial registration with the SUCI
- Cause

See also `nas5gs.deregistration-ue`, `nas5gs.reject-identity`.

### Service request and the PDU session list

`nas5gs.service-request` · mandatory

Moves from idle to connected with a service request that names the PDU sessions whose user plane it wants back, the status of the sessions it still holds, and its 5G-S-TMSI. It filters the list so that it only asks for sessions whose slices are in the allowed NSSAI for that access, and it does not start the procedure while a service gap timer is running.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.2.3.2

**Decided by**

- The service gap timer, which blocks a new request after the last one
- Whether the device is a multi-USIM device using the release request indication to leave connected state

**Visible as**

- A service request with a list of PDU sessions to activate and a matching PDU session status
- A service accept that resynchronises session state, or a service reject carrying a cause that sends the device back to registration

See also `nas5gs.paging-response`, `nas5gs.pdu-session-establishment`.

### Answering a page

`nas5gs.paging-response` · mandatory

Answers a page carrying its 5G-S-TMSI with a service request, unless it cannot complete that procedure, in which case it performs a registration update instead. When the page names an access type, it answers over the 3GPP access and lists only the sessions that can be reactivated there. A multi-USIM device may instead reject the page and state the paging restriction it wants applied.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.2.3.3

**Decided by**

- The paging restriction information, which narrows what the device is willing to be paged for
- Whether the device answers pages at all while in MICO mode, which it does not

**Visible as**

- A page for a 5G-S-TMSI followed within the same second by a service request
- A page that goes unanswered, with the device in MICO mode or outside its registration area

See also `nas5gs.service-request`, `nas5gs.cm-idle`.

### Connection management states and their triggers

`nas5gs.cm-idle` · mandatory

Tracks whether it has a NAS signalling connection, and moves to idle when the radio releases it or the network sends a release command. In idle it keeps its registration, keeps its PDU sessions without user plane, and only returns to connected when it has uplink data, a response to a page, or a procedure the network starts.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.3.3.2.2

**Decided by**

- Whether the device uses RRC inactive, which keeps the connection management state at connected while the radio is suspended
- The active time value, which delays entry into MICO mode after the connection releases

**Visible as**

- A connection release and no NAS message until the next uplink data
- A RAN paging attempt for a device that is in RRC inactive, which is not a NAS paging at all

See also `nas5gs.service-request`, `nas5gs.psm`.

### Identity request and the identity response

`nas5gs.identity-request` · mandatory

Answers an identity request for the SUCI by computing a fresh concealed identity from the subscription permanent identifier with the home network public key, and returns it in the identity response. It limits how often it will produce a fresh SUCI for the same 5G-GUTI, and it uses the null scheme when it registers for emergency services.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.12.4

**Decided by**

- The home network public key and the protection scheme identifier provisioned by the home network
- The rate limit the equipment applies to repeated identity requests for one temporary identity

**Visible as**

- An identity request for the SUCI and a response whose scheme output changes on every exchange
- An identity response whose scheme output is the plain subscription identifier, meaning the null scheme was used

See also `nas5gs.suci`.

> A fresh SUCI per request is the privacy property. Two responses with the same scheme output to the same request mean either the null scheme is in use or the equipment is replaying a stored value.

### SUCI construction and the protection scheme

`nas5gs.suci` · mandatory

Builds the concealed identifier from the subscription identifier part of the permanent identifier, runs the protection scheme with the home network public key, and assembles the result with the identifier type, the home network identifier and the routing indicator. It leaves the home network identifier and the routing indicator in the clear so that the network can route the request home.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.12.2

**Decided by**

- The protection scheme identifier, where the null scheme sends the identifier unprotected and the elliptic curve schemes conceal it
- The home network public key identifier, which the network uses to pick the private key for de-concealment
- The routing indicator, which is provisioned in the USIM and not concealed

**Visible as**

- An SUCI whose scheme output length matches the key size of the scheme rather than the length of the identifier
- A de-concealment failure at the network, which reaches the device as an authentication reject rather than as a cause of its own

See also `nas5gs.identity-request`, `nas5gs.authentication-request`.

### Authentication request and the 5G AKA challenge

`nas5gs.authentication-request` · mandatory

Receives the authentication request carrying the random challenge, the authentication token, the key set identifier and the anti-bidding-down parameter, and forwards the challenge and token to the USIM for verification. It does not verify the token itself: the USIM decides whether the sequence number is fresh and whether the message authentication code holds.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.1.3.2

**Decided by**

- The ngKSI in the message, which names the key set the network wants used for the resulting context
- Whether the USIM or the equipment holds the authentication application that can answer the challenge

**Visible as**

- An authentication request followed by a USIM command carrying the random value and token
- An authentication request with a key set identifier already in use, which the device answers with cause

See also `nas5gs.authentication-response`, `nas5gs.suci`.

### Authentication response and the response value

`nas5gs.authentication-response` · mandatory

Sends back the response value the USIM computed from the challenge, and from that exchange derives the anchor key with the serving network name. The network compares its expected response against the one the device returned, and only a match lets it continue to the security mode command.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.1.3.2.0

**Decided by**

- The serving network name used in the key derivation, which binds the anchor key to the visited network
- The key set identifier carried forward from the request

**Visible as**

- An authentication response followed immediately by a security mode command
- An authentication reject instead, when the response did not match

See also `nas5gs.authentication-request`, `nas5gs.key-hierarchy`.

### Authentication failure with a cause and AUTS

`nas5gs.authentication-failure` · mandatory

Sends an authentication failure with a cause that names the reason the USIM rejected the challenge, and includes the resynchronisation token when the failure was a sequence number mismatch. It does not invent a response: with a MAC failure it reports the failure and leaves the decision to the network.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.1.3.3.1

**Decided by**

- The cause value the USIM returned, which the equipment passes on rather than interprets
- Whether the USIM supplies a resynchronisation token, which only happens on a sequence number failure

**Visible as**

- An authentication failure with cause
- An authentication failure with cause

See also `nas5gs.resynchronisation`, `nas5gs.authentication-cause`.

### Resynchronisation after a sequence number failure

`nas5gs.resynchronisation` · standardised

Waits after a synchronisation failure for the network to fetch a fresh vector using the random value it sent and the token the device returned, then answers the new authentication request. It sends nothing further on its own: the resynchronisation is completed by the network, not by a retry from the equipment.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.1.3.3.2

**Decided by**

- The resynchronisation token the USIM generated, which the network needs together with the original random value
- The retry limit the equipment applies before it abandons the attempt

**Visible as**

- Two authentication requests in a row, the second with a different challenge
- A device that sends a second failure and then goes to limited service

See also `nas5gs.authentication-failure`.

> The token is only valid with the random value from the same exchange, so a log needs both messages to make sense of the recovery. A capture that starts after the failure shows a successful authentication with no visible reason for it.

### Security causes the equipment itself raises

`nas5gs.authentication-cause` · mandatory

Raises these causes rather than receiving them: it names what the USIM or its own check found, and sends that named cause to the network instead of a generic error. A failed message authentication code gives cause #20, an out of range sequence number gives cause #21, a replayed security capability gives cause #23, and a key set identifier already bound to a stored context gives cause #71.

**Specification**

- 3GPP TS 24.501 vk10, clause A.3

**Decided by**

- The key set identifiers already associated with stored security contexts, which decide whether cause
- The security capabilities the equipment sent in its registration request, which cause

**Visible as**

- Cause
- Cause

See also `nas5gs.authentication-failure`, `nas5gs.security-mode-command`.

> These causes travel uplink. A trace tool that only indexes causes arriving from the network will show an authentication failure with an unexplained cause value and miss that the device was the one reporting the fault.

### Key hierarchy and what the equipment holds

`nas5gs.key-hierarchy` · mandatory

Holds the anchor key, the serving network key derived from it, and the access and mobility management key that the key set identifier points at, and derives the NAS integrity and ciphering keys from that. It keeps the keys with the security context and discards them when the context is deleted, which is what makes a deregistration a security event and not only a state change.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.2.2.2

**Decided by**

- The key set identifier, which names the access and mobility management key in use
- Whether the anchor key is stored on the USIM or in the equipment's non-volatile memory

**Visible as**

- A changed key set identifier in the security mode command after a mobility update
- A registration after a restart that goes back to authentication because no anchor key survived

See also `nas5gs.authentication-response`, `nas5gs.nas-context-storage`.

### NAS security mode command and complete

`nas5gs.security-mode-command` · mandatory

Verifies the security mode command before it answers: it checks that the replayed security capabilities match the ones it sent, and that the integrity protection over the message holds with the indicated algorithm and key. Then it sends the security mode complete, integrity protected and ciphered with the selected algorithms, and starts using them in both directions.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.7.2

**Decided by**

- The selected NAS integrity and ciphering algorithms, which the network chooses from the ones the device offered
- The request for the complete initial NAS message, which the equipment repeats in a container when asked
- The key change flag, which tells the equipment to derive a new key and reset its counters

**Visible as**

- A security mode command that is integrity protected but not ciphered, followed by a ciphered security mode complete
- A security mode reject, which a capability mismatch or a failed integrity check produces

See also `nas5gs.initial-nas-security-context`, `nas5gs.nas-integrity`.

> The command carries the device's own capabilities back to it. That replay is the whole defence against a bidding down attack, and it is why a mismatch is fatal rather than a warning.

### Initial NAS security context establishment

`nas5gs.initial-nas-security-context` · mandatory

Takes the key set identifier and the selected algorithms from the security mode command as the start of a fresh native context, derives the NAS keys, and sets both counters to zero because the key is new. On a mobility update that reuses an existing key it keeps the counters running instead, and only resets them when the network asks for a new key.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.7.1.1

**Decided by**

- Whether the context is a full native one or a mapped one carried over from the packet core
- The key change flag in the security mode command, which decides between a fresh key and the stored one

**Visible as**

- A security mode command with a key set identifier that differs from the one in the previous context
- Uplink and downlink counters starting from zero on the first protected message

See also `nas5gs.security-mode-command`, `nas5gs.nas-count`.

### NAS integrity protection

`nas5gs.nas-integrity` · mandatory

Activates integrity protection during the security mode command procedure and from then on refuses any unprotected NAS message, with the exceptions the protocol allows before activation. It also activates replay protection with the same counters, so that a message it has already accepted cannot be accepted a second time under the same key.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.4.3.2

**Decided by**

- The selected integrity algorithm, including the null algorithm, which the network may select only within the limits of the subscription
- Whether the message is an exception that may be accepted without protection before the context exists

**Visible as**

- A NAS message with a message authentication code on every message after the security mode command
- A discarded message and no response, when the code does not verify

See also `nas5gs.security-mode-command`, `nas5gs.integrity-failure`.

### NAS ciphering

`nas5gs.nas-ciphering` · mandatory

Activates ciphering during the security mode command procedure and ciphers the payload of every later NAS message, while leaving the header readable so that the network can route it. It keeps ciphering active until the security context is deleted, and it does not accept an unenciphered message once ciphering is on.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.4.4.2

**Decided by**

- The selected ciphering algorithm, which can be the null algorithm when the network chooses it
- The bearer identity and direction that go into the keystream computation alongside the counter

**Visible as**

- A protocol discriminator and message type in the clear with an opaque body after the security mode command
- The security mode command itself in the clear body, because it is the message that turns ciphering on

See also `nas5gs.nas-integrity`, `nas5gs.initial-nas-message`.

### NAS counters and replay protection

`nas5gs.nas-count` · mandatory

Keeps a separate uplink and downlink counter for each NAS connection under the same key, and never resets them while the key survives. It uses the counter as input to both the integrity and the ciphering algorithms, and it relies on the counter, not on the sequence of messages, to reject a replay.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.4.5

**Decided by**

- The NAS connection identifier, which separates the counters of two connections that share one key
- The stored counter values, which must survive a power cycle together with the key

**Visible as**

- A counter that continues from its previous value after a reconnection with the same key
- A counter that restarts at zero exactly when the key set identifier changes

See also `nas5gs.initial-nas-security-context`, `nas5gs.nas-integrity`.

> A device that resets its counters on every connection while keeping the same key is producing keystream reuse. It will interoperate with a forgiving network and fail against a strict one, which makes it look like a network fault.

### Handling a failed integrity check

`nas5gs.integrity-failure` · mandatory

Discards a message whose integrity check fails, and takes the specific action the protocol requires for the few messages that are not simply discarded. It does not answer the message and does not fall back to an unprotected exchange, so the failure surfaces as a procedure that stops rather than as a visible error.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.4.3.3

**Decided by**

- The exceptions list, which decides whether a message with a faulty code is discarded or answered
- The retry behaviour after a discard, which the mobility management protocol defines per procedure

**Visible as**

- A downlink message in the capture that the device never answers
- A procedure that restarts from the registration request with no reject anywhere in the trace

See also `nas5gs.nas-integrity`, `nas5gs.security-mode-command`.

### Protection of the initial NAS message

`nas5gs.initial-nas-message` · mandatory

Sends the first message after idle with a limited set of cleartext information elements, and with the rest of the message inside a container that only the network can open. When it holds a security context it integrity protects the whole message, and it repeats the complete message in the security mode complete when the network asks for it.

**Specification**

- 3GPP TS 33.501 vk20, clause 6.4.6

**Decided by**

- Whether the device has a security context, which decides between cleartext elements only and a protected container
- Whether the network has asked for the complete initial message, which the equipment supplies in the security mode complete

**Visible as**

- A registration request with a short cleartext part and a container, then the same request in full inside the security mode complete
- A container sent a second time when the network could not find the context

See also `nas5gs.security-mode-command`, `nas5gs.nas-ciphering`.

> This is why the same registration request can appear twice in one trace with different contents. The first copy is the protected container, the second is the complete message the network asked for.

### Requested NSSAI in the registration request

`nas5gs.requested-nssai` · standardised

Builds the requested NSSAI from the allowed NSSAI of the last registration where it has one, and otherwise from the configured NSSAI of the current PLMN, so that the network can select an AMF that supports the slices in the request. It marks the request as coming from a default configured NSSAI when it had no configured slices for that PLMN at all.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.15.5.2.1

**Decided by**

- The configured NSSAI per PLMN, which is provisioned by the home network and stored with the subscription
- The default configured NSSAI, which applies when no configured NSSAI exists for the visited PLMN

**Visible as**

- A registration request with a requested NSSAI that matches the configured NSSAI of the selected PLMN
- A request with no NSSAI at all, which is what a device with no slice configuration sends

See also `nas5gs.allowed-nssai`, `nas5gs.nssai-inclusion-mode`.

### Allowed NSSAI and the rejected slices

`nas5gs.allowed-nssai` · standardised

Stores the allowed NSSAI from the registration accept, together with the rejected S-NSSAIs and the reasons, and uses it as the only set of slices it may request PDU sessions for on that access. It applies the mapping of the allowed S-NSSAIs to the home network values when it is roaming, so that an application's slice identifier still resolves.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.15.4.1.1

**Decided by**

- The allowed NSSAI per access type, stored with the registration area it belongs to
- The configured NSSAI, which replaces nothing and only supplies candidates for the next request

**Visible as**

- A registration accept with an allowed NSSAI smaller than the requested one, and the rejected slices listed with causes
- A PDU session request for a slice that is not in the allowed NSSAI, refused by the device before any message goes out

See also `nas5gs.requested-nssai`, `nas5gs.pdu-session-establishment`.

> Cause #62, no network slices available, is the reject that comes back when the allowed NSSAI ends up empty. The device has to re-register rather than retry the session request.

### NSSAI inclusion mode in the access stratum

`nas5gs.nssai-inclusion-mode` · optional

Obeys the inclusion mode the network set for the PLMN and access type, which decides whether it puts the allowed NSSAI, the slices that triggered the connection, or nothing at all into the radio connection establishment. It stores the mode per PLMN and access type and applies it to the next connection, not to the current one.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.15.9

**Decided by**

- The inclusion mode per PLMN and access type, which is part of the network slicing configuration
- The home network indication that a visited network may use a mode other than the privacy preserving one

**Visible as**

- An RRC establishment that carries no slice information at all, which is mode d
- An establishment that carries only the slices of the sessions being reactivated, which is mode b

See also `nas5gs.allowed-nssai`.

> Mode d is the privacy setting: the network has told the device never to put slice information on the air. In that mode a radio capture shows no slices even though the session uses one.

### PDU session establishment

`nas5gs.pdu-session-establishment` · mandatory

Requests a session with a session identifier it chooses, the slice it wants, a data network name and a session type, and waits for the accept before it passes any user data. It treats a session identifier already in use as a protocol error, and it maps the reject causes onto behaviour: a temporary refusal may be retried after a backoff, a permanent one moves the request to another slice or stops the attempt.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.3.2.2

**Decided by**

- The session identifier, allocated by the device and unique among its sessions
- The data network name, taken from the route selection policy when the device has one
- The requested session type, which the network can narrow to IPv4 only, IPv6 only or Ethernet only

**Visible as**

- A PDU session establishment request carrying a slice, a data network name and a session identifier
- Cause

See also `nas5gs.pdu-session-modification`, `nas5gs.vps-ursp`.

### PDU session modification

`nas5gs.pdu-session-modification` · mandatory

Asks for a change to an existing session, or accepts one the network started: new or removed quality of service flows, new packet filters, a different session and service continuity mode, or a change of the session's slice. It acknowledges with a command complete that repeats the transaction identifier it was given, and it updates its own quality of service rules from the message rather than keeping the old ones.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.3.3.2

**Decided by**

- The quality of service rules signalled with the session, and the limit on how many packet filters the device supports
- The session and service continuity mode, which decides whether an address survives a change of anchor

**Visible as**

- A modification command from the network followed by a command complete with the same transaction identifier
- Cause

See also `nas5gs.pdu-session-establishment`, `nas5gs.pdu-session-release`.

### PDU session release

`nas5gs.pdu-session-release` · mandatory

Releases a session on its own initiative or on the network's, and answers a release command with a release complete that carries the session identifier. It treats the releasing of the last session as a normal state rather than an error, and it keeps the address until the release is acknowledged so that a pending uplink packet is not sent on a session that no longer exists.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.3.4.2

**Decided by**

- The session identifier, which both sides use to name the session being released
- Whether the device releases the session or asks for it to be released, which changes who sends the first message

**Visible as**

- A release request from the device with cause
- Cause

See also `nas5gs.pdu-session-modification`, `nas5gs.5gsm-causes`.

### Session management causes and the retry they imply

`nas5gs.5gsm-causes` · mandatory

Reads the session management cause in a reject or a release and decides whether the request can be retried, must wait, or must not be repeated: insufficient resources and slice congestion allow a backoff, a missing or unsupported data network name does not, and a user authentication failure ends the attempt until credentials change.

**Specification**

- 3GPP TS 24.501 vk10, clause B.1

**Decided by**

- The backoff timer the network supplies with the cause, which applies to all sessions of the same slice and data network name
- The session identifier the cause refers to, which decides whether the failure is local to one session

**Visible as**

- Cause
- Cause
- Cause

See also `nas5gs.pdu-session-establishment`, `nas5gs.pdu-session-release`.

> The backoff timer is per slice and data network name, not per session. A device that retries a different session on the same pair while the timer runs is violating the instruction and will be rejected again.

### The user plane a session provides

`nas5gs.pdu-session-user-plane` · mandatory

Treats each session as one packet data unit connectivity service to one data network, of exactly one type: IPv4, IPv6, IPv4v6, Ethernet or unstructured. It sends session management messages over the N1 reference point, embedded in NAS transport messages, and passes user data only after the session's user plane connection is active.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.6.1

**Decided by**

- The session type, which fixes what the equipment may send and what the address looks like
- The data network name, which selects the network the session connects to
- Whether the session uses control plane only transport, in which case no user plane is ever established

**Visible as**

- A session management message inside a NAS transport message rather than on its own
- User data that starts immediately after the session establishment accept, or only after a service request when the connection was idle

See also `nas5gs.pdu-session-establishment`, `nas5gs.control-plane-ciot`.

### UE policy delivery over NAS

`nas5gs.ue-policy-delivery` · standardised

Accepts a manage UE policy command from the network and applies its policy sections in the order the command gives. When any instruction fails it answers with a policy command reject that lists, for each failed instruction, the section identifier, the position of the instruction in the sublist, and the cause, and it names in that list only the instructions that failed.

**Specification**

- 3GPP TS 24.501 vk10, clause D.2.1.1
- 3GPP TS 24.501 vk10, clause D.2.1.4

**Decided by**

- The procedure transaction identifier, which ties the command and the response together
- The policy section identifiers the device already holds, which the network uses to decide what to send

**Visible as**

- A manage UE policy command carrying several sections, then a result list with one failure entry
- A command reject carried inside a NAS transport message rather than standing on its own

See also `nas5gs.vps-ursp`, `nas5gs.nas-context-storage`.

> Anything the result list does not name counts as successfully executed, so a device that omits a failed instruction from the list has told the network the opposite of what happened. That omission is invisible in a trace that shows only the message type.

### Visited network URSP configuration

`nas5gs.vps-ursp` · optional

Receives the visited network's route selection configuration as tuples of a network descriptor and policy section identifiers whose rules apply in that network, and applies those rules only while registered there. It keeps the home network's own rules separate, so that leaving the visited network restores the original policy without another download.

**Specification**

- 3GPP TS 24.501 vk10, clause D.5.1.3

**Decided by**

- The network descriptor in each tuple, which names one or more visited networks the rules apply to
- The policy section identifiers referenced by the tuple, which point at the sections holding the rules

**Visible as**

- A policy management command whose tuples name the visited PLMN and reference sections already stored
- A different set of route selection rules in force after a change of visited network

See also `nas5gs.ue-policy-delivery`, `nas5gs.pdu-session-establishment`.

> The rules are references, not copies. A device that applies a visited network's rules after leaving that network is applying a section that is still stored but no longer in scope.

### What survives a power cycle

`nas5gs.nas-context-storage` · mandatory

Stores the mobility management parameters that must survive a restart on the USIM where the files exist, and the rest in its own non-volatile memory: the 5G-GUTI, the last visited tracking area, the update status, the anchor and serving network keys with their counters, the configured and allowed NSSAIs, the CAG information list and the signalled route selection policy. It restores them at power up and treats a missing key or counter as a reason to authenticate from scratch.

**Specification**

- 3GPP TS 24.501 vk10, clause C.1

**Decided by**

- Whether the USIM carries the files and file extensions for the mobility management parameters, which decides where the device puts them
- Whether the equipment supports multiple stored security contexts for multiple registrations

**Visible as**

- A power cycle followed by a registration request with the same 5G-GUTI and no authentication
- A power cycle followed by an authentication request, because the keys were not stored or did not survive

See also `nas5gs.key-hierarchy`, `nas5gs.cag-information-list`.

### Emergency registration and the support indications

`nas5gs.emergency-registration` · mandatory

Registers for emergency services when it is in limited service state or when the user places an emergency call and the network indicated support for emergency services in the registration accept for that tracking area and radio access technology. When the network asks for its identity during that registration it answers with a null scheme concealed identity, because there is no subscription privacy to protect.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.13.4.1

**Decided by**

- The emergency services support indication per tracking area list and radio access technology, from the registration accept
- The emergency services fallback support indication, which changes what the device does next

**Visible as**

- A registration request with the emergency registration type and no requested NSSAI
- A registration accept that grants service with an allowed NSSAI the device would not normally receive

See also `nas5gs.emergency-fallback`, `nas5gs.identity-request`.

### Emergency services fallback

`nas5gs.emergency-fallback` · standardised

When the network indicated fallback support for the serving tracking area and radio access technology, sends a service request that says it needs emergency services fallback instead of waiting for a session. It leaves unrelated sessions out of the list of sessions to activate, because including them delays the fallback, and it then follows the redirection or handover the network performs.

**Specification**

- 3GPP TS 23.502 vk30, clause 4.13.4.2

**Decided by**

- The fallback support indication per tracking area and radio access technology, which decides whether the device asks at all
- Whether the device supports emergency services fallback, which it reports as a capability

**Visible as**

- A service request carrying the emergency services fallback indication, then a redirection to another radio access technology
- A fallback that takes several seconds because the request also listed unrelated sessions

See also `nas5gs.emergency-registration`, `nas5gs.service-request`.

### Control plane CIoT optimisation

`nas5gs.control-plane-ciot` · optional

Sends and receives user data as the payload of a NAS message instead of establishing a user plane, with the same integrity protection and ciphering that protects the signalling. It negotiates the feature during registration, and it honours a control plane only indication for a session by never asking for a user plane for that session at all.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.31.4.1

**Decided by**

- The preferred and supported network behaviour, which lists the CIoT optimisations the device wants to use
- The control plane only indication per session, which forbids establishing a user plane for it
- The header compression negotiated for IP and Ethernet payloads

**Visible as**

- User data inside a NAS transport message with no data radio bearer established
- A session that never produces a user plane activation, only uplink and downlink NAS payloads

See also `nas5gs.pdu-session-user-plane`, `nas5gs.psm`.

### Extended idle mode DRX

`nas5gs.edrx` · optional

Negotiates a longer paging cycle than the radio frame structure would allow, so that it listens for pages only in a paging time window once per hyperframe, and it computes that window from the identity and the cycle length it agreed. The result is a device that sleeps for minutes and is still reachable, at the cost of latency on the first downlink packet.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.31.7.2.1
- 3GPP TS 23.501 vk30, clause 5.31.7.1

**Decided by**

- The requested extended DRX parameters for the radio access technology in use, sent in the registration request
- The cycle length the network assigns, which the device uses with its paging time window

**Visible as**

- A paging occasion that arrives once per cycle, with no other downlink monitoring in between
- A page that is missed and repeated, because the device and the network disagree about the cycle

See also `nas5gs.psm`, `nas5gs.paging-response`.

### Power saving mode through MICO mode with active time

`nas5gs.psm` · optional

Requests MICO mode and an active time during registration, then starts a timer on entering idle: while the timer runs the device is still reachable, and when it expires the device enters MICO mode and stops listening for pages entirely until it has uplink data or the periodic update timer fires. Without an assigned active time it enters MICO mode as soon as the connection releases.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.31.7.4

**Decided by**

- The requested active time value in the registration request
- The assigned active time and periodic registration timer in the registration accept
- Whether MICO mode is allowed for the subscription, which the network decides

**Visible as**

- A registration request with a MICO indication and a requested active time
- A device that cannot be paged at all after the active time expires, and that answers only its own uplink

See also `nas5gs.edrx`, `nas5gs.paging-response`.

> A MICO device that stops answering pages is working as configured. The support question is usually not about the device but about whether the network was told to expect it, which is what the active time and the periodic timer exist to express.

### SMS over NAS

`nas5gs.sms-over-nas` · standardised

Indicates during registration that it supports SMS over NAS, and once the network answers that SMS is allowed it sends and receives short messages as the payload of NAS transport messages, over either access. It does not need a user plane and does not need an IMS registration, which is why the feature exists for devices that have neither.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.16.2.2

**Decided by**

- The SMS supported indication in the registration request
- Whether the subscription is registered with a short message service function, which the network decides
- The emergency numbers and their service types, which the network supplies at registration

**Visible as**

- A NAS transport message carrying a short message payload with no user plane in use
- A registration accept with the SMS allowed indication, or one without it and no SMS afterwards

See also `nas5gs.registration-initial`, `nas5gs.service-request`.
