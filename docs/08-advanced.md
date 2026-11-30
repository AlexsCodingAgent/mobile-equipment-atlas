# Advanced capabilities

Capabilities a device may or may not have: direct links between devices, group delivery from the network, slices, non-public and closed access networks, satellite access, reduced capability variants, positioning, deterministic transport and the emergency call mode. Each one is optional or conditional, which is why the interesting question is never whether the standard defines it but whether this device implements it, and what it does when it does not.

38 entries. Generated from `catalogue/70-advanced.yaml`; edit that file, not this page.

## Contents

- [PC5 cast modes, unicast, groupcast and broadcast](#pc5-cast-modes-unicast-groupcast-and-broadcast)
- [Sidelink resource allocation mode 1 and mode 2](#sidelink-resource-allocation-mode-1-and-mode-2)
- [Sensing and autonomous resource selection](#sensing-and-autonomous-resource-selection)
- [PC5-RRC connection and sidelink radio link failure](#pc5-rrc-connection-and-sidelink-radio-link-failure)
- [Sidelink synchronisation reference](#sidelink-synchronisation-reference)
- [Sidelink HARQ feedback on PSFCH](#sidelink-harq-feedback-on-psfch)
- [Sidelink DRX](#sidelink-drx)
- [Sidelink UE information](#sidelink-ue-information)
- [LTE V2X sidelink communication](#lte-v2x-sidelink-communication)
- [LTE sidelink communication for public safety](#lte-sidelink-communication-for-public-safety)
- [Sidelink discovery](#sidelink-discovery)
- [UE-to-network relay over sidelink](#ue-to-network-relay-over-sidelink)
- [MBS multicast reception](#mbs-multicast-reception)
- [MBS broadcast reception](#mbs-broadcast-reception)
- [S-NSSAI and the NSSAI sets](#s-nssai-and-the-nssai-sets)
- [Requested NSSAI at registration](#requested-nssai-at-registration)
- [Slice mapping in a visited network](#slice-mapping-in-a-visited-network)
- [Slice-based cell reselection](#slice-based-cell-reselection)
- [Stand-alone non-public network selection](#stand-alone-non-public-network-selection)
- [Scanning for a non-public network](#scanning-for-a-non-public-network)
- [Closed access group selection](#closed-access-group-selection)
- [Cell reselection toward closed access cells](#cell-reselection-toward-closed-access-cells)
- [Satellite access](#satellite-access)
- [Timing advance and frequency pre-compensation](#timing-advance-and-frequency-pre-compensation)
- [Camping and reselection on a moving cell](#camping-and-reselection-on-a-moving-cell)
- [Satellite switch with resynchronisation](#satellite-switch-with-resynchronisation)
- [Discontinuous satellite coverage](#discontinuous-satellite-coverage)
- [Reduced capability device definition](#reduced-capability-device-definition)
- [Reduced capability access restrictions](#reduced-capability-access-restrictions)
- [Ranging based services](#ranging-based-services)
- [Sidelink positioning reference signals](#sidelink-positioning-reference-signals)
- [Downlink positioning measurements](#downlink-positioning-measurements)
- [Timing advance and observed time difference in GERAN](#timing-advance-and-observed-time-difference-in-geran)
- [The device as a port of a time sensitive bridge](#the-device-as-a-port-of-a-time-sensitive-bridge)
- [Manual network selection](#manual-network-selection)
- [Forbidden network lists](#forbidden-network-lists)
- [Emergency call only mode and its inactivity state](#emergency-call-only-mode-and-its-inactivity-state)
- [URLLC transmission restrictions and duplication](#urllc-transmission-restrictions-and-duplication)

### PC5 cast modes, unicast, groupcast and broadcast

`adv.sidelink-cast-modes` · optional

Chooses between the three transmission modes NR sidelink offers for a pair of source and destination Layer-2 identities. In unicast it holds one PC5-RRC connection with the peer, runs sidelink HARQ feedback and transmit power control, and watches the link for radio link failure. Groupcast puts a group of receivers on one transmission with feedback, and broadcast sends to any receiver in range with none.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.9.1

**Decided by**

- Destination Layer-2 ID, and for unicast the peer's source Layer-2 ID, both held above the access stratum
- Whether the service is authorised for the PLMN or SNPN the device is registered with

**Visible as**

- A PC5-RRC connection on a unicast pair and none on a groupcast or broadcast pair
- PSFCH feedback returning from receivers in unicast and groupcast, and silence in broadcast

See also `adv.sidelink-pc5-rrc`, `adv.sidelink-harq-feedback`.

> Broadcast still carries a source and a destination Layer-2 ID. What it lacks is a connection and any acknowledgement, so a capture shows a one-way conversation that looks identical whether or not anyone is listening.

### Sidelink resource allocation mode 1 and mode 2

`adv.sidelink-resource-allocation` · optional

In mode 1 it asks the network for resources and transmits where the grant says. In mode 2 it selects from a pool itself. A mode 1 grant arrives as a dynamic allocation on the sidelink RNTI, as a configured grant written by RRC, or as a configured grant whose periodicity comes from RRC and whose activation comes from the control channel, and the device keeps the three apart because their identities and release rules differ.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.9.3.2
- 3GPP TS 38.321 vj40, clause 5.22.1.1

**Decided by**

- Scheduled or configured sidelink configuration, which decides whether the device asks the network at all
- Sidelink RNTI and configured scheduling RNTI, and the pool from SIB12 or dedicated signalling

**Visible as**

- Control information with a cyclic redundancy check scrambled by the sidelink RNTI
- More than one configured sidelink grant active at once on a transmitting carrier

See also `adv.sidelink-ue-information`.

> Mode 1 needs a serving cell and a connection. Mode 2 works from pre-configuration out of coverage, which is the whole point: a device that has never seen the network can still transmit.

### Sensing and autonomous resource selection

`adv.sidelink-sensing` · optional

In mode 2 it reads the control information other devices are sending, builds a picture of which resources are reserved or recently busy, and selects from what nobody else claimed. When the channel busy ratio rises it re-selects, and when it has no valid sensing result it may fall back to random selection from the exceptional pool rather than stay silent.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.9.3.3

**Decided by**

- Reference signal received power thresholds per priority, which decide which reservations are honoured
- Channel busy ratio and channel occupancy ratio limits, and whether partial sensing is used

**Visible as**

- Transmissions that move within the pool without a network grant
- Reported channel busy ratio from the device, and dropped transmissions when the occupancy limit is reached

See also `adv.sidelink-resource-allocation`.

> The pool can be scoped to a validity area, so a device that moves inside the area keeps the same pool. Leaving the area is what forces a re-acquisition, not crossing a cell boundary.

### PC5-RRC connection and sidelink radio link failure

`adv.sidelink-pc5-rrc` · optional

Runs the sidelink RRC procedures that only unicast needs: configuring the peer, transferring sidelink capabilities in both directions, and releasing the connection when upper layers are finished with it. It also decides when the peer has gone, either from a failure report or from the absence of any response for a configured time, and reports the failure upward instead of retrying quietly.

**Specification**

- 3GPP TS 38.331 vj40, clause 5.8.9.1
- 3GPP TS 38.331 vj40, clause 5.8.9.3

**Decided by**

- Sidelink radio link failure timers and constants
- Whether the device accepts a direct reconfiguration from the peer or insists on network control

**Visible as**

- A sidelink reconfiguration and its completion, then a release, all on the PC5 link
- A failure indication and no further sidelink traffic toward that destination

See also `adv.sidelink-cast-modes`.

### Sidelink synchronisation reference

`adv.sidelink-sync` · optional

Decides what to synchronise to before it can transmit: the serving cell, a satellite navigation system, or another device that is already transmitting synchronisation. The order comes from the priority configured for the frequency, and a device that loses its chosen reference selects again rather than drifting on a stale one.

**Specification**

- 3GPP TS 38.331 vj40, clause 5.8.6.2
- 3GPP TS 38.331 vj40, clause 5.8.5.3

**Decided by**

- Synchronisation priority per frequency, set to the network or to the satellite system
- The list of frequencies on which the device is allowed to synchronise

**Visible as**

- Synchronisation signals and the sidelink broadcast channel at their configured period
- No transmission at all while the device hunts for a reference it can trust

> Out of coverage the reference is another device, so a capture from an isolated area shows one device broadcasting its own view of the frame timing to the rest.

### Sidelink HARQ feedback on PSFCH

`adv.sidelink-harq-feedback` · optional

Sends and reads feedback on the physical sidelink feedback channel. In the first option the receiver answers with an acknowledgement or a negative acknowledgement on a resource reserved for it, which serves unicast and groupcast. In the second the groupcast receiver answers only when it failed, or stays silent, on a resource shared with the other receivers. A transmitting device under network control forwards what it received to the network.

**Specification**

- 3GPP TS 38.300 vj40, clause 5.7.4
- 3GPP TS 38.321 vj40, clause 5.22.2

**Decided by**

- Feedback option per priority, and the period of the feedback channel
- Whether received feedback is reported to the network on the uplink control or shared channel

**Visible as**

- A feedback symbol pair near the end of the slot, after the data
- A retransmission that does not happen because an acknowledgement was accepted

See also `adv.sidelink-cast-modes`.

> The negative-acknowledgement-only option is not available in shared spectrum, so a deployment on unlicensed spectrum cannot assume it and must not be tested as though it could.

### Sidelink DRX

`adv.sidelink-drx` · optional

Sleeps between the monitoring windows it has agreed to. Unicast uses the cycle and on-duration the peer proposed and this device accepted, while groupcast and broadcast use the separate cycle and timer the network configures. When the device is also running discontinuous reception on the network link, the two have to be aligned, because a receiver that is asleep for one cannot answer the other.

**Specification**

- 3GPP TS 38.321 vj40, clause 5.28
- 3GPP TS 38.331 vj40, clause 5.8.3.2

**Decided by**

- Cycle, on-duration and slot offset, and the separate groupcast and broadcast cycle
- Whether the network link and the sidelink cycles are aligned

**Visible as**

- Control information monitored only inside the on-duration, with gaps in between
- A reported sidelink cycle in the sidelink information message after accepting the peer's proposal

See also `adv.sidelink-ue-information`.

> The peer proposes and this device accepts, so a mismatch is a negotiation that failed rather than a configuration the network got wrong.

### Sidelink UE information

`adv.sidelink-ue-information` · optional

Tells the serving cell what sidelink work it wants to do: the frequencies it wants to transmit or receive on, the destination identities and services it cares about, whether it needs dedicated configuration or is content with the broadcast pool, and which sidelink receive cycles it has accepted. It must hold a valid version of the cell's sidelink system information before it sends anything.

**Specification**

- 3GPP TS 38.331 vj40, clause 5.8.3.2
- 3GPP TS 38.331 vj40, clause 5.8.2

**Decided by**

- Whether the device has acquired the sidelink system information of its cell
- The frequencies and services upper layers have asked for

**Visible as**

- A sidelink information message on the signalling bearer, answered by a reconfiguration carrying dedicated sidelink configuration

See also `adv.sidelink-resource-allocation`.

> A connected device that never sends this message still transmits, but only on the broadcast pool and only within what that pool allows.

### LTE V2X sidelink communication

`adv.lte-v2x-sidelink` · optional

Carries vehicle to vehicle, vehicle to infrastructure, vehicle to network and vehicle to pedestrian traffic over the PC5 interface using the LTE sidelink physical layer, with semi-persistent scheduling or autonomous selection and with the packet priority carried alongside the data. A device that supports both radio generations can keep a service on LTE sidelink when the newer pool is not available.

**Specification**

- 3GPP TS 36.300 vj20, clause 23.14.1.1

**Decided by**

- The V2X resource pool from system information or dedicated signalling
- The mapping from packet priority to the sidelink configuration, and the semi-persistent interval

**Visible as**

- Sidelink control information in the V2X pool at a period that matches the semi-persistent grant
- A semi-persistent activation on the downlink control channel addressed to the V2X scheduling identity

See also `adv.sidelink-resource-allocation`.

> LTE and NR sidelink can share a carrier, and the coexistence rules decide whether a pool may also be used for relaying. A pool that carries both is not automatically usable for a relay.

### LTE sidelink communication for public safety

`adv.lte-sidelink-communication` · optional

Runs ProSe direct communication over the LTE PC5 interface, inside network coverage and outside it, and only when the device is authorised for public safety operation. Out of coverage it can become the synchronisation source, transmitting the sidelink broadcast channel with the essential system information next to the synchronisation signal.

**Specification**

- 3GPP TS 36.300 vj20, clause 23.10.1

**Decided by**

- Authorisation for public safety use, from the USIM and from the network
- Whether the device may act as a synchronisation source when it has no coverage

**Visible as**

- A broadcast channel and synchronisation signal at a fixed 40 ms period from a device with no serving cell
- Direct traffic between two devices with no uplink to the network at all

See also `adv.sidelink-discovery`.

> Still deployed by public safety fleets. The access stratum has no notion of the service beyond the destination identity, so the interesting fields are all above it.

### Sidelink discovery

`adv.sidelink-discovery` · optional

Monitors the discovery pools and announces on them, treating the announcement as opaque: upper layers decide whether it is public safety or commercial, and which model it follows. In NR the device is pointed at receive and transmit pools by system information or dedicated signalling, and what it monitors is the sidelink control information together with the data that follows it.

**Specification**

- 3GPP TS 38.331 vj40, clause 5.8.13.2
- 3GPP TS 36.300 vj20, clause 23.11.1

**Decided by**

- The discovery configuration from system information or dedicated signalling, and the receive pool
- The announcement type, which upper layers signal and the access stratum only forwards

**Visible as**

- Announcements on the pool with no PC5-RRC connection and no feedback
- A monitor that hears nothing, indistinguishable in the capture from a monitor that was not listening

See also `adv.prose-relay`.

> A discovery message carries no acknowledgement, so absence of evidence and evidence of absence look the same on the wire. Only the transmit side can tell you whether anything was announced.

### UE-to-network relay over sidelink

`adv.prose-relay` · optional

Acts as one end of a relay: a remote device keeps its network signalling through a relay device over PC5, and the relay must be connected to the network to forward unicast data. The remote device's traffic and the relay's own traffic are separated onto different network side channels, and one unicast link exists between one relay and one remote, extended hop by hop when the relay is multi-hop.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.12.1
- 3GPP TS 38.331 vj40, clause 5.8.14.2

**Decided by**

- Relay selection thresholds, and whether the device offers itself as a relay, uses one, or both
- Which relay architecture the network deploys, since the two differ in what the network can see

**Visible as**

- A PC5 unicast link carrying a signalling container, then network side traffic for the remote identity
- A relay that stays connected while every remote it serves is idle or inactive

See also `adv.sidelink-pc5-rrc`, `adv.sidelink-discovery`.

> The layer 2 relay may be idle or inactive as long as all the remotes it serves are also idle or inactive. That combination breaks the assumption that anything carrying traffic for another device must be connected for that device's sake.

### MBS multicast reception

`adv.mbs-multicast-reception` · optional

Receives a multicast session it has joined either on a point-to-point leg scheduled for it alone or on a point-to-multipoint leg scheduled for a group, and where both are configured the network decides per packet which leg to use based on quality, load and how many devices have joined. The device keeps one quality treatment across both legs and reports reception quality so that the choice is informed.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.10.5.4

**Decided by**

- Whether both legs are configured, and the group identity to monitor
- The joined session and its quality requirements, which follow the device across a leg change

**Visible as**

- Group addressed scheduling in parallel with scheduling addressed to the device
- Feedback on the group leg, and a leg change with no interruption in the session

See also `adv.mbs-broadcast-reception`.

> In the inactive state only the point-to-multipoint leg is available and semi-persistent scheduling is not used, so a device that resumes inside a multicast session sees a different transport than it did while connected.

### MBS broadcast reception

`adv.mbs-broadcast-reception` · optional

Receives a broadcast session in idle, inactive or connected, taking its configuration from the multicast control channel rather than from signalling addressed to it, and only if doing so does not disturb unicast or multicast reception it already has. It tells the network which broadcast sessions it is receiving and how it ranks them against unicast when it is connected.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.10.6.2
- 3GPP TS 38.331 vj40, clause 5.9.4.1

**Decided by**

- Which sessions the cell offers, as announced in the broadcast configuration
- The priority the device gives broadcast against unicast and multicast, which it can change at any time

**Visible as**

- Control channel reception addressed to the broadcast identity, then data on the configured bearer
- An interest indication after the device changes which session it cares about

See also `adv.mbs-multicast-reception`.

> No join is needed and no session state exists in the device, which is why a broadcast session can appear in a capture with nothing preceding it in the non-access stratum.

### S-NSSAI and the NSSAI sets

`adv.slice-s-nssai` · mandatory

Holds a slice identity as a service type plus an optional differentiator, and keeps four sets apart: configured, allowed, requested and rejected. A standard value means the same thing everywhere; a non-standard value means something only inside one network, which is why the device must not carry one across a network boundary unmodified.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.15.2.1

**Decided by**

- The configured set per network, from the USIM or provisioned by the network
- The default values used when a network has given the device no configured set at all

**Visible as**

- The requested set in the registration request, and the allowed and rejected sets in the accept

See also `adv.slice-requested-nssai`.

> A rejected slice is remembered for that network and registration area. A second registration that asks for it again is the device's mistake, not the network's.

### Requested NSSAI at registration

`adv.slice-requested-nssai` · mandatory

Builds the requested set from what it has been configured with and what it was previously allowed, and sends it with the registration request. Values that are pending from an earlier attempt are not repeated, and the device sends nothing at all when it has neither a configured nor an allowed set for that network.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.15.5.2.1

**Decided by**

- Whether a configured or allowed set exists for this network and access type
- The pending set from an earlier registration that did not complete

**Visible as**

- A registration request carrying slice values, or one carrying none
- A registration area where some requested slices are not supported at all

See also `adv.slice-s-nssai`, `adv.slice-roaming-mapping`.

### Slice mapping in a visited network

`adv.slice-roaming-mapping` · standardised

When it registers outside its home network, it applies the mapping it was given between the values usable in the visited network and the subscribed values in the home network, and includes that mapping with the requested set. Standard values travel unchanged; non-standard values do not, which is why the mapping exists at all.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.15.6

**Decided by**

- Whether a mapping has been stored for this visited network
- Whether the device sends standard values only, in which case no mapping is needed

**Visible as**

- A requested set with each value paired with the value it maps to in the home network
- A slice that works at home and is rejected abroad because the visited network has no equivalent

See also `adv.slice-requested-nssai`.

> The mapping is the visited network's decision, delivered to the device. A device that invents its own mapping will look correct in its own log and wrong on the network side.

### Slice-based cell reselection

`adv.slice-nsag-reselection` · optional

Derives reselection priorities from the slices it is actually using rather than from frequency priority alone. It takes the slice to cell mapping group information from the network layer, combines it with the per frequency slice information and the per group priorities broadcast or signalled to it, and ranks cells on that basis.

**Specification**

- 3GPP TS 38.304 vj30, clause 5.2.4.11
- 3GPP TS 23.501 vk30, clause 5.15.14

**Decided by**

- Whether the network supplies per frequency slice information and group priorities
- Which slices the network layer has told the device it may use for reselection

**Visible as**

- A reselection that contradicts the plain frequency priorities and follows the group priorities
- Measurement of a frequency the ordinary priorities would have skipped

See also `adv.slice-requested-nssai`.

> Without the per frequency slice information the device falls back to the ordinary priorities, so a cell that prefers a slice cannot tell the device to prefer it.

### Stand-alone non-public network selection

`adv.snpn-selection` · optional

Selects a stand-alone non-public network from a list of subscriber data it holds itself, each entry naming the network and the credentials to use, which may come from a credentials holder rather than from a card. It may also be provisioned for onboarding, where it attaches to such a network only to be provisioned, and for access to localized services.

**Specification**

- 3GPP TS 23.122 vk10, clause 4.9.3.0
- 3GPP TS 23.122 vk10, clause 3.9

**Decided by**

- The list of subscriber data in the device, and its priority order
- Whether an entry is for onboarding only, and whether credentials come from a holder rather than a card

**Visible as**

- A registration directed at a non-public network with no public network selection attempt at all
- A refusal recorded against that network alone, leaving the public list untouched

See also `adv.snpn-cell-search`, `adv.plmn-manual`.

> Selection of a non-public network is its own procedure, with its own forbidden handling and its own reselection rules. Reusing the public procedure here produces a device that looks almost right.

### Scanning for a non-public network

`adv.snpn-cell-search` · optional

Scans every channel its capabilities allow, reads the system information of the strongest cell on each carrier to learn which non-public networks that cell belongs to, and reports the result upward. It may stop on request, and it may reuse stored frequencies and cell parameters to shorten the next scan, but the final choice of which cell to camp on follows the ordinary suitability rules.

**Specification**

- 3GPP TS 38.304 vj30, clause 5.1.2.2

**Decided by**

- Stored frequencies and cell parameters from earlier scans
- Whether shared spectrum operation requires reading more than the strongest cell

**Visible as**

- System information read on many carriers in sequence, with no registration between them
- A cell selection restricted to the network that was chosen rather than the strongest cell overall

See also `adv.snpn-selection`.

> Reading only the strongest cell per carrier misses a network that shares the carrier with a stronger cell, which is exactly the case in shared spectrum.

### Closed access group selection

`adv.cag-selection` · optional

Keeps a list of allowed closed access group identifiers per network, optionally with the periods during which each is valid, and refuses a cell whose identifier is not in it. When the list carries the indication that only such cells may be used, every other cell is unsuitable even if it is the strongest one measured.

**Specification**

- 3GPP TS 23.122 vk10, clause 3.8

**Decided by**

- The allowed list per network, and the time validity attached to each identifier
- Whether the device is restricted to such cells entirely

**Visible as**

- A cell rejected during suitability while its measured level is the best available
- A cell that becomes usable when a validity period opens

See also `adv.cag-reselection`.

> A device restricted to these cells looks broken to anyone watching the radio: it sits beside a perfectly good cell and refuses it. The reason is in the network layer, not in the measurement.

### Cell reselection toward closed access cells

`adv.cag-reselection` · optional

May run an autonomous search for closed access cells on the serving and on other frequencies, but acts on a result only when it also satisfies the ordinary reselection criteria for the dedicated priorities. The search widens what the device looks at; it does not overrule the ranking.

**Specification**

- 3GPP TS 38.304 vj30, clause 5.2.4.10

**Decided by**

- Whether autonomous search is enabled for the device
- The dedicated priorities that still decide the outcome

**Visible as**

- Measurements of frequencies that the priorities would not have led to, and no reselection after them

See also `adv.cag-selection`.

### Satellite access

`adv.ntn-access` · optional

Reaches the network through a satellite payload, either transparent, where the payload only forwards what it receives to the gateway, or regenerative, where the payload terminates the radio interface and the network interfaces behind it. It must hold a valid satellite navigation fix, ephemeris and common timing advance before it connects at all, and it treats the service link as its own problem and the feeder link as the network's.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.4.11.1
- 3GPP TS 38.300 vj40, clause 16.14.1

**Decided by**

- Whether the payload type is transparent or regenerative, which the radio cannot tell it
- The bands the device supports for satellite access

**Visible as**

- A registration carrying a satellite radio access type such as low, medium or geostationary orbit
- No uplink transmission at all while the navigation fix or the ephemeris is invalid

See also `adv.ntn-timing-advance`, `adv.ntn-idle-mobility`.

> Both payload types share one set of access type values, so a trace cannot separate them. Only the operator configuration knows which is in use.

### Timing advance and frequency pre-compensation

`adv.ntn-timing-advance` · standardised

Computes the round trip to the payload's reference point from its own position, the broadcast ephemeris and the common timing advance, and applies that before it transmits. It also computes the Doppler shift of the service link and pre-compensates for it, and it keeps both current for as long as it is connected, reporting the timing advance when the network asks.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.14.2.2

**Decided by**

- Validity of the navigation fix and of the ephemeris, both of which must hold before any uplink
- Whether timing advance reporting is configured, and on which trigger

**Visible as**

- A timing advance far larger than any terrestrial cell, changing as the satellite moves
- An uplink frequency offset that drifts, and corrections when the compensation is stale

See also `adv.ntn-access`.

> The device compensates the service link only. Feeder link Doppler and transponder error belong to the network, so a device that over-compensates will be corrected rather than thanked.

### Camping and reselection on a moving cell

`adv.ntn-idle-mobility` · standardised

Camps on a cell whose footprint moves, where one cell may carry several tracking area codes for a single network, and reads whether the cell is non-terrestrial from a barring flag in the first system information block rather than from a list. It takes the ephemeris and the neighbours' ephemerides from the satellite block, and may skip terrestrial measurements where the cell says no terrestrial coverage is expected.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.14.3.1

**Decided by**

- Whether to skip terrestrial measurement using the broadcast coverage information
- Whether the device accepts redirection toward a terrestrial or another satellite frequency

**Visible as**

- A tracking area update after the broadcast code changes with no cell change
- Reselection driven by a time window rather than by a measured level

See also `adv.ntn-access`, `adv.ntn-satellite-switch`.

> The tracking area code change is not synchronised with the beam's real illumination, so the device can see the code move before the footprint does.

### Satellite switch with resynchronisation

`adv.ntn-satellite-switch` · optional

Prepares for a change of serving satellite without releasing the connection: when the system information announces a switch and a service end time, it may acquire downlink synchronisation with the next satellite inside the window before that time and then move at it. Whether it can begin early depends on whether it supports the soft form of the procedure or only the hard one.

**Specification**

- 3GPP TS 38.331 vj40, clause 5.7.19
- 3GPP TS 38.300 vj40, clause 16.14.3.2.1

**Decided by**

- Support for soft switch, or hard switch only
- The service start and end times broadcast for the serving cell

**Visible as**

- Downlink synchronisation with a second satellite before the serving one's service time ends
- No re-establishment at the switch, where a hard switch would show one

See also `adv.ntn-idle-mobility`.

> Dual connectivity style seamless handover is not supported for satellite access, so the usual terrestrial tricks for hiding a change of cell are not available.

### Discontinuous satellite coverage

`adv.ntn-discontinuous-coverage` · optional

Uses coverage availability information, delivered over a data connection or by message, to know when and where coverage is expected, so that it stops searching during a gap instead of spending power on a satellite below the horizon. It also follows whatever mobility and power saving handling the network applies for the gap.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.4.13.2

**Decided by**

- The availability information the device has been given, and the period it applies it to
- Whether the device has a data connection or message service to receive updates over

**Visible as**

- No network search during a scheduled gap, then an attach when the window opens
- A device that searches anyway, which means the availability information never arrived

See also `adv.ntn-access`.

> The format of the availability information is not defined in this release, so the device can only trust the schedule as far as its provisioning service and the network agree on it.

### Reduced capability device definition

`adv.redcap-definition` · optional

Declares itself a reduced capability device with a fixed ceiling: 20 MHz of bandwidth in the lower frequency range and 100 MHz in the upper one, eight data radio bearers as the mandatory maximum, and 12 bit sequence numbers unless it signals otherwise. Those limits come from the capability definition, not from whatever the network happens to schedule.

**Specification**

- 3GPP TS 38.306 vj40, clause 4.2.21.1

**Decided by**

- Which reduced capability set is signalled, since the enhanced variant has its own definition
- Whether the device signals the optional wider bandwidths within its ceiling

**Visible as**

- A capability message carrying the bandwidth and bearer limits, followed by a configuration inside them

See also `adv.redcap-access-restrictions`.

> The enhanced variant has its own definition and its own identification. A network that knows the difference will not treat a device that signals one as though it signalled the other.

### Reduced capability access restrictions

`adv.redcap-access-restrictions` · mandatory

Identifies itself during random access, by a dedicated preamble or occasion and by a logical channel identity in the third message, and then obeys the access restrictions the cell broadcasts. If the cell provides no identifier band for its class, the device may not access it at all, and a device with one receiver branch applies the offset to the broadcast thresholds that its branch count requires.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.13.3

**Decided by**

- One or two receiver branches, and whether the device is half duplex
- Whether the cell admits this class at all, which it states in the first system information block

**Visible as**

- A random access preamble taken from a restricted occasion, and a rejection when the cell does not admit it
- A camping device that cannot access, while the cell serves other devices normally

See also `adv.redcap-definition`.

> The gate is in system information, so a device that camps and then cannot access is behaving correctly. The cell simply does not admit it, and no amount of retrying changes that.

### Ranging based services

`adv.ranging-services` · optional

Runs a ranging service over the direct link, measuring the round trip to a peer and exposing the distance to whatever asked for it. The measurement is a sidelink positioning reference signal transmission and reception, so the device needs the frequency and pool information for sidelink positioning before it can range at all.

**Specification**

- 3GPP TS 23.501 vk30, clause 4.2.17
- 3GPP TS 38.331 vj40, clause 5.8.18.1

**Decided by**

- Whether sidelink positioning is permitted on the frequency at all
- The reference signal pool the device may use, from system information or dedicated signalling

**Visible as**

- Reference signal exchanges with a peer and no user data, followed by a distance reported upward

See also `adv.sl-prs`.

> The service architecture is defined in TS 23.586, which is not in this corpus, and clause 4.2.17 of TS 23.501 only points at it. What can be cited is the access stratum behaviour, and an entry that went further would be invention.

### Sidelink positioning reference signals

`adv.sl-prs` · optional

Transmits and measures the sidelink positioning reference signal, either on a pool reserved for it or on a shared pool where it travels with the data and the control information says whether a reference signal accompanies the transmission. It reports the measurements upward, and it does not run this alongside discontinuous reception, because the two are not applied at the same time.

**Specification**

- 3GPP TS 38.321 vj40, clause 5.22.1
- 3GPP TS 38.300 vj40, clause 5.7.6

**Decided by**

- A reserved pool or a shared one, which changes what the control information has to carry
- The positioning frequency list from system information

**Visible as**

- A reference signal in a slot with no transport block on the shared channel
- Control information that flags a reference signal alongside a data transmission

See also `adv.ranging-services`, `adv.positioning-dl-prs`.

> Discontinuous reception and a reserved reference signal pool are mutually exclusive by configuration, so a device configured for the former will never use the latter.

### Downlink positioning measurements

`adv.positioning-dl-prs` · standardised

Measures the downlink positioning reference signal to produce a time difference, a received power, or a receive to transmit time difference, depending on which method is running. It treats the measurements as of opportunity: the same signals serve time difference of arrival, angle of departure and multi cell round trip, and the device does not choose the method.

**Specification**

- 3GPP TS 38.300 vj40, clause 5.2.6

**Decided by**

- Which measurement the positioning function asks for, and the assistance data it supplies
- Whether carrier phase measurements are supported, which several methods depend on

**Visible as**

- Measurement reports carrying a time difference or a reference signal power with a timestamp
- A position fix computed with no uplink data traffic at all

See also `adv.sl-prs`.

> The synchronisation and channel state signals can also serve an enhanced cell identity fix, which is why a device with no positioning reference signal configured can still be located, badly.

### Timing advance and observed time difference in GERAN

`adv.positioning-geran-lcs` · standardised

Makes the downlink measurements the location method needs: observed time differences between bursts from pairs of base stations, or the timing advance the serving cell already holds. Where the device has the base station coordinates it computes its own position, and where it does not it reports measurements and lets the network compute it.

**Specification**

- 3GPP TS 43.059 vj00, clause 4.2.2
- 3GPP TS 43.059 vj00, clause 4.2.1

**Decided by**

- Whether the device holds the assistance data needed to compute a fix itself
- Which method the network has chosen, since the measurements differ

**Visible as**

- A call set up only to read the timing advance, with no ringing indication to the user
- Reports of observed time differences against neighbouring cells the device is not served by

See also `adv.positioning-dl-prs`.

> The older of the two positioning families in the corpus, and still running. A device reporting a position from observed time differences is measuring its neighbours, not listening to satellites.

### The device as a port of a time sensitive bridge

`adv.tsn-bridge` · optional

Presents the device side of a bridge between the network and a time sensitive network: its port attaches to that network, and its capabilities, together with those of the port on the network side, are reported so the bridge can be registered and scheduled. It therefore has to expose port properties and hold one Ethernet session per port.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.28.1
- 3GPP TS 38.300 vj40, clause 16.17

**Decided by**

- An Ethernet session type, and the port configuration on the device side
- The bridge identifier the network assigns, which is bound to the user plane function

**Visible as**

- Port management messages exchanged over the user plane with no addressable traffic beside them
- Two devices behind the same user plane function landing in the same bridge

> Bridge granularity is per user plane function and network instance, so two devices that share one land in the same bridge whether or not the deployment intended it.

### Manual network selection

`adv.plmn-manual` · mandatory

Presents the networks it can actually see, with their access technologies, and then registers only on the one the user picked, holding that choice until the user changes it or coverage is lost. In this mode it does not fall back to a higher priority network on its own, and when the chosen one refuses it reports the refusal instead of moving quietly.

**Specification**

- 3GPP TS 23.122 vk10, clause 4.4.3.2.0
- 3GPP TS 23.122 vk10, clause 4.3.1.2

**Decided by**

- Whether the user's choice is stored and reused at the next switch-on
- The list of networks the scan offered, which the user chose from

**Visible as**

- A registration on a low priority network while the home network is measurable
- No automatic attempt on any other network after a refusal

See also `adv.plmn-forbidden-lists`.

> A failed manual selection leaves the device without service while a suitable cell sits beside it. That is the mode working, not a fault, and it is the most common support call about network selection.

### Forbidden network lists

`adv.plmn-forbidden-lists` · mandatory

Adds a visited network to the forbidden list when a registration is refused with a cause that says so, and keeps that list across switch-off and card removal, unlike the forbidden location area lists which it drops. It removes an entry after a later successful manual registration, after the periodic timer expires, or once the retry counter for that network has run out.

**Specification**

- 3GPP TS 23.122 vk10, clause 3.1

**Decided by**

- Whether the device keeps a per network attempt counter, and the periodic removal timer
- Whether an extension of the list is kept in the device rather than on the card

**Visible as**

- No further attempts on a network that is still broadcasting, for as long as the entry survives
- A first attempt after the timer expires, followed by success and the entry disappearing

See also `adv.plmn-manual`.

> The home network is never added to the list, so a device refusing to register on its own network is failing for some other reason, and the forbidden list will not show it.

### Emergency call only mode and its inactivity state

`adv.ecall-only-mode` · regional

Runs as a device configured for emergency calls only, a configuration held in the card: when its timers expire it enters an inactivity state from which it can start only emergency calls and test or reconfiguration calls. It leaves that state when such a call starts, and returns to it when the timers run again, so it neither registers nor updates its location in between.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.4.7
- 3GPP TS 24.008 vk00, clause 19.11

**Decided by**

- The card configuration that marks the device as emergency call only
- The two inactivity timers, and the test and reconfiguration call allowance

**Visible as**

- A device camped and silent, with no attach and no periodic update, then an emergency setup
- A return to silence once the timers expire again

> The in band modem that carries the minimum set of data, and the call control used by the packet switched emergency call, are specified outside this corpus in TS 26.267 and the call control texts. This entry covers only the state machine TS 24.008 defines.

### URLLC transmission restrictions and duplication

`adv.urllc` · standardised

Gets its latency and reliability from configuration rather than from its own effort: logical channel restrictions that keep a bearer on a subset of cells, numerologies and transmission durations, duplication of a bearer across two radio link entities with a primary and a secondary leg, and a scheduling request configuration per logical channel. It applies what it was given and does not invent a second leg.

**Specification**

- 3GPP TS 38.300 vj40, clause 16.1.2
- 3GPP TS 38.300 vj40, clause 16.1.3

**Decided by**

- Logical channel restrictions, and whether a logical channel may use a configured grant
- Duplication activation, which is meant to follow need rather than to stay on

**Visible as**

- The same packet data unit on two cells at once, with one leg acknowledged and the other discarded
- A low latency bearer that never lands on the slow numerology

See also `adv.tsn-bridge`.

> Duplication spends spectrum to buy reliability. A device with it permanently activated passes its latency test and fails its capacity one, which is a configuration decision rather than a defect.
