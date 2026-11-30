# Radio and access stratum

What the equipment does with the radio before any network function exists: finding a cell, reading what it broadcasts, choosing one and holding on to it. Then the access stratum proper, from random access and timing through power, measurement and beam management to handover. NR comes first, and the LTE and GSM equivalents follow, because the same job is done three different ways and the differences are where the field faults live.

44 entries. Generated from `catalogue/50-as-radio.yaml`; edit that file, not this page.

## Contents

- [Cell search and SSB acquisition](#cell-search-and-ssb-acquisition)
- [MIB on the broadcast channel](#mib-on-the-broadcast-channel)
- [SIB1, the cell's own advertisement](#sib1-the-cells-own-advertisement)
- [SIB scheduling and SI message acquisition](#sib-scheduling-and-si-message-acquisition)
- [PLMN search and the report to NAS](#plmn-search-and-the-report-to-nas)
- [Cell selection criterion S](#cell-selection-criterion-s)
- [Reselection priorities and thresholds](#reselection-priorities-and-thresholds)
- [Reselection measurement rules](#reselection-measurement-rules)
- [Intra-frequency ranking](#intra-frequency-ranking)
- [RRCSetupRequest](#rrcsetuprequest)
- [RRCSetup and RRCSetupComplete](#rrcsetup-and-rrcsetupcomplete)
- [RRCReconfiguration](#rrcreconfiguration)
- [Reconfiguration with sync](#reconfiguration-with-sync)
- [RRC re-establishment](#rrc-re-establishment)
- [RRCRelease](#rrcrelease)
- [Release with suspend and the inactive state](#release-with-suspend-and-the-inactive-state)
- [RRCResumeRequest](#rrcresumerequest)
- [RNA update](#rna-update)
- [Random access resource selection](#random-access-resource-selection)
- [Preamble transmission and power ramping](#preamble-transmission-and-power-ramping)
- [Random access response and contention resolution](#random-access-response-and-contention-resolution)
- [Timing advance and uplink time alignment](#timing-advance-and-uplink-time-alignment)
- [Uplink power control](#uplink-power-control)
- [Power management maximum power reduction](#power-management-maximum-power-reduction)
- [Measurement configuration and reporting](#measurement-configuration-and-reporting)
- [Measurement events A1 to A6 and B1 to B2](#measurement-events-a1-to-a6-and-b1-to-b2)
- [Beam management and beam level mobility](#beam-management-and-beam-level-mobility)
- [Beam failure detection and recovery](#beam-failure-detection-and-recovery)
- [Radio link monitoring](#radio-link-monitoring)
- [Radio link failure and the report](#radio-link-failure-and-the-report)
- [Discontinuous reception in connected mode](#discontinuous-reception-in-connected-mode)
- [Connected mode handover](#connected-mode-handover)
- [Reduced capability devices](#reduced-capability-devices)
- [NTN timing advance and Doppler pre-compensation](#ntn-timing-advance-and-doppler-pre-compensation)
- [NTN assistance information in SIB19](#ntn-assistance-information-in-sib19)
- [LTE PLMN search and report](#lte-plmn-search-and-report)
- [LTE cell selection criterion S](#lte-cell-selection-criterion-s)
- [LTE reselection priorities](#lte-reselection-priorities)
- [LTE reselection measurement rules](#lte-reselection-measurement-rules)
- [LTE intra-frequency ranking](#lte-intra-frequency-ranking)
- [LTE handover](#lte-handover)
- [GSM path loss criterion C1](#gsm-path-loss-criterion-c1)
- [GSM reselection criterion C2](#gsm-reselection-criterion-c2)
- [BCCH monitoring, BSIC confirmation and PLMN determination](#bcch-monitoring-bsic-confirmation-and-plmn-determination)

### Cell search and SSB acquisition

`nr.ssb-acquisition` · mandatory

Steps through the synchronisation raster of each band looking for a primary synchronisation signal, locks the secondary synchronisation signal for the physical cell identity, and reads the PBCH demodulation reference signal to learn the SSB index and the half frame it sits in. Until the cell says otherwise it assumes the half frames carrying SSBs repeat every two frames, and for an NTN cell it may extend that assumption to sixteen frames.

**Specification**

- 3GPP TS 38.213 v19.5.0, clause 4.1
- 3GPP TS 38.300 v19.4.0, clause 5.2.4

**Decided by**

- The GSCN raster and the SSB subcarrier spacing to try, both fixed per band by the band table
- A stored list of frequencies from earlier searches, which decides whether the search is fast or full

**Visible as**

- A physical cell identity in a scan log before any MIB is readable
- PBCH decoding failures while PSS and SSS are locked, which means beam or SSB index trouble rather than no cell

> A scanner that reports a cell from correlation alone has found a signal, not a cell. Nothing above the physical layer is usable until the PBCH decodes.

### MIB on the broadcast channel

`nr.mib` · mandatory

Decodes the master information block from the PBCH and takes from it the system frame number, the subcarrier spacing used for SIB1, the control resource set zero and search space zero that locate the Type0 PDCCH, and the two flags that say whether the cell is barred and whether the UE may stay on the frequency. It then retunes to exactly one monitoring occasion, because the MIB gives no other route to SIB1.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.2.2.3.1
- 3GPP TS 38.331 v19.4.0, clause 5.2.2.4.1

**Decided by**

- The controlResourceSetZero and searchSpaceZero indexes read from the block, which select a row in the Type0 PDCCH tables
- The multiplexing pattern between SSB and CORESET zero, which the block implies rather than states

**Visible as**

- cellBarred set to barred, which stops camping without any SIB1 ever being read
- A MIB that decodes cleanly and a SIB1 that never arrives, which is a monitoring occasion fault

See also `nr.ssb-acquisition`, `nr.sib1`.

> The MIB carries no PLMN identity and no cell identity. An analysis tool that reports a network name from the MIB is reporting something it inferred from elsewhere.

### SIB1, the cell's own advertisement

`nr.sib1` · mandatory

Decodes SIB1 from the PDSCH that the MIB pointed at, and takes from it the PLMN list with the tracking area code and cell identity, the cell selection parameters, the barring and reservation flags, the TDD pattern, and the scheduling of every other SIB. It keeps a stored copy for at most three hours and re-reads it whenever the value tag changes.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.2.2.3.1
- 3GPP TS 38.331 v19.4.0, clause 5.2.2.4.2

**Decided by**

- q-RxLevMin and q-QualMin, which set what counts as a usable cell at all
- cellReservedForOperatorUse, cellBarred and the intra-frequency reselection flag
- si-SchedulingInfo, which is the only route to any SIB beyond SIB1

**Visible as**

- PLMN identities, TAC and cell identity in a decode
- three or four PLMN entries in one cell, which is the normal shape of a shared or national roaming site

See also `nr.mib`, `nr.cell-selection-s`, `nr.si-message`.

> SIB1 is the last block a UE reads before deciding whether the cell is even a candidate. A cell that broadcasts a PLMN the device cannot use is still a cell, and the device still has to measure it.

### SIB scheduling and SI message acquisition

`nr.si-message` · mandatory

Works out from si-SchedulingInfo which SI message carries a SIB it needs, waits for that message's window, monitors the PDCCH with the SI radio network temporary identifier, and decodes the PDSCH the grant points at. A SIB delivered in a window it missed is not lost: the window repeats, and the UE re-reads rather than reporting a failure.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.2.2.3.2
- 3GPP TS 38.300 v19.4.0, clause 7.3.2

**Decided by**

- si-WindowLength and the si-Periodicity of each message
- The order of SIBs within a message, which is the list order and not the SIB number
- Whether the needed SIB is broadcast at all or must be requested on demand

**Visible as**

- An SI-RNTI grant at the start of each window, repeating at the configured period
- One SIB present in a decode and its neighbours absent, which points at the scheduling index rather than the radio

See also `nr.sib1`.

> The window is a duration, not a slot. A UE that expects a single occasion per period will report missing SIBs on a cell that is broadcasting them correctly.

### PLMN search and the report to NAS

`nr.plmn-selection` · mandatory

Scans the bands it supports when NAS asks, reads the system information of the strongest cell on each carrier, and reports back every PLMN it can read. A PLMN found on a cell measuring at or above minus one hundred and ten dBm RSRP goes up as a high quality PLMN with no measurement attached; anything weaker goes up with its RSRP so NAS can weigh it.

**Specification**

- 3GPP TS 38.304 v19.3.0, clause 5.1.1

**Decided by**

- The band list from the UE capability, which decides which carriers are searched at all
- Stored frequencies and cell parameters from earlier searches, which the UE may use to skip carriers
- Whether a manual selection also asks for CAG identities and their human readable names

**Visible as**

- An AS to NAS report listing PLMN, RSRP and CN type per entry
- A manual scan that lists a PLMN which then fails to register, because the cell was barred or reserved

See also `nr.sib1`, `nr.cell-selection-s`.

> The access stratum never selects a PLMN. It reports what it can hear and NAS decides, which is why a device can sit on a strong cell belonging to the wrong network while the scan list looks correct.

### Cell selection criterion S

`nr.cell-selection-s` · mandatory

Computes Srxlev from RSRP and Squal from RSRQ or SINR, subtracts the broadcast minimum for each along with its offset and the power compensation the UE derives from its own maximum output power, and treats a cell as suitable only when both results are positive. A temporary offset left behind by a release or a redirect is applied to the total.

**Specification**

- 3GPP TS 38.304 v19.3.0, clause 5.2.3.2
- 3GPP TS 38.304 v19.3.0, clause 5.2.3.1

**Decided by**

- q-RxLevMin and q-RxLevMinOffset from SIB1
- q-QualMin and q-QualMinOffset, which switch the quality half of the criterion on or off
- The power class and the maximum output power the UE assumes, which fix the compensation term
- Any Qoffset_temp applied to a cell after a redirect

**Visible as**

- Srxlev and Squal on an engineering screen, both required to be above zero
- A cell that carries data but never becomes suitable, which is Squal failing while Srxlev passes

See also `nr.sib1`, `nr.reselection-ranking`.

> The minimum offsets apply only during a periodic search for a higher priority PLMN while roaming, so the same cell can fail the criterion in one state and pass it in another. That is correct behaviour and it reads as flapping in a log.

### Reselection priorities and thresholds

`nr.reselection-priorities` · mandatory

Ranks frequencies by the absolute priority the network gives, taking dedicated priorities from a release message in preference to the broadcast ones, and treats the current frequency as the lowest priority when only other frequencies were signalled. It then applies the high and low thresholds that say when a higher priority frequency must be measured and when a lower priority one becomes worth measuring.

**Specification**

- 3GPP TS 38.304 v19.3.0, clause 5.2.4.1

**Decided by**

- cellReselectionPriority and cellReselectionSubPriority per frequency, broadcast or dedicated
- threshServingLow and threshServingLowQ, and the threshX-High and threshX-Low pair per target frequency
- The T320 timer that bounds how long dedicated priorities survive

**Visible as**

- A UE that measures a high priority layer continuously and a low priority one only when the serving cell sags
- A release message with a deprioritisation request, after which one frequency is ignored for its duration

See also `nr.reselection-measurement-rules`, `nr.reselection-ranking`.

> Dedicated priorities outrank broadcast ones for as long as T320 runs, and a device that has just been handed a set will behave quite unlike its neighbour that has not.

### Reselection measurement rules

`nr.reselection-measurement-rules` · mandatory

Decides how hard to look at the neighbours: it measures intra-frequency cells only when the serving cell falls below the intra-frequency search threshold, and inter-frequency cells of equal or lower priority only when it falls below the non-intra threshold. Relaxed rules let a stationary or non-cell-edge device measure even less, which is why an idle device can look deaf for minutes and still be behaving correctly.

**Specification**

- 3GPP TS 38.304 v19.3.0, clause 5.2.4.2

**Decided by**

- s-IntraSearchP and s-IntraSearchQ, and s-NonIntraSearchP and s-NonIntraSearchQ
- The relaxed monitoring parameters, including the stationary criteria
- Measurement bandwidth and the SSB based timing configuration used to schedule the measurements

**Visible as**

- Long gaps in neighbour measurements while the serving cell is strong
- A burst of measurements the moment the serving cell crosses a search threshold

See also `nr.reselection-priorities`.

> The thresholds are compared against Srxlev and Squal, not against raw RSRP. A device showing a healthy RSRP can still be measuring hard because its quality value is poor.

### Intra-frequency ranking

`nr.reselection-ranking` · mandatory

Ranks the serving cell and its neighbours on the same frequency and on equal priority frequencies, adding the hysteresis to the serving cell and the frequency and cell specific offsets to each neighbour, then reselects to the best neighbour only after it has stayed better for the reselection timer.

**Specification**

- 3GPP TS 38.304 v19.3.0, clause 5.2.4.6

**Decided by**

- q-Hyst, the hysteresis applied to the serving cell, and its speed dependent scaling
- q-OffsetCell and q-OffsetFreq, and any temporary offset
- t-ReselectionNR, the reselection timer, and its speed dependent scaling

**Visible as**

- A neighbour whose RSRP is a couple of dB above the serving cell and no reselection, because of hysteresis
- Ping-pong reselection when the hysteresis is set below the shadowing spread on the site

See also `nr.reselection-priorities`, `nr.reselection-measurement-rules`.

> Ranking only decides between cells the priority rules have already admitted. A layer with a higher priority wins on priority alone, however strong the ranked neighbour below it.

### RRCSetupRequest

`nr.rrc-setup-request` · mandatory

Sends the first message of a connection on SRB0 over the common control channel, carrying either the stored 5G S temporary mobile subscriber identity in shortened form or a thirty-nine bit random value when there is none, plus the establishment cause the request deserves. It starts T300 and monitors for the answer, and it must not send the same request twice with two different identities.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.3.3
- 3GPP TS 38.331 v19.4.0, clause 5.3.3.2

**Decided by**

- The establishment cause, chosen by NAS or by the access stratum for its own procedures
- The T300 value from SIB1, which bounds the whole attempt
- Any access barring check that must pass before a request may be sent at all

**Visible as**

- A random identity in the request, which tells an analysis tool the UE had no usable temporary identity
- Repeated requests with T300 restarted each time, which is a downstream failure that looks like a radio one

See also `nr.rrc-setup`.

> The message is small and the identity is not authenticated. Nothing in it proves the UE is who it says, which is why the network answers with a fresh temporary identity rather than trusting this one.

### RRCSetup and RRCSetupComplete

`nr.rrc-setup` · mandatory

Applies the radio bearer and master cell group configuration in RRCSetup, moves to SRB1, and answers with RRCSetupComplete carrying the selected PLMN identity and the NAS registration message. It also records the registered AMF, the GUAMI type and the network feature flags the message returns, because later mobility decisions depend on them.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.3.4

**Decided by**

- The selected PLMN identity and, where relevant, the cell group or network identifier
- Whether the completion carries an early security activation or waits for the security mode command

**Visible as**

- RRCSetup followed by RRCSetupComplete at the front of a signalling trace
- A setup that completes and a NAS message that is never acknowledged, which is a core network problem

See also `nr.rrc-setup-request`, `nr.rrc-reconfiguration`.

> A setup is not a connection. Until the security mode command has been applied and the reconfiguration that makes SRB2 and data bearers exist has arrived, the UE can still be dropped without a trace of user data.

### RRCReconfiguration

`nr.rrc-reconfiguration` · mandatory

Applies bearer additions and releases, measurement configuration, cell group and physical layer settings, and answers with RRCReconfigurationComplete once the configuration it was given is in place. Where it cannot comply it says so rather than failing silently, and where the message carries a synchronisation block it follows the mobility procedure instead.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.5.3
- 3GPP TS 38.331 v19.4.0, clause 5.3.5.1

**Decided by**

- radioBearerConfig, which decides which bearers exist and how they are ciphered
- measConfig, which is where every measurement and report is actually set up
- Whether the message is a full configuration, which discards rather than merges the previous state

**Visible as**

- Complete returned within a few frames of the reconfiguration on a healthy link
- An inability to comply response naming a specific field, which is the most useful failure in the protocol

See also `nr.rrc-setup`, `nr.reconfiguration-with-sync`, `nr.measurement-reporting`.

> A full configuration in the middle of a session looks like a fresh setup in a trace. Reading it as one is the usual reason a handover appears to be a re-establishment.

### Reconfiguration with sync

`nr.reconfiguration-with-sync` · mandatory

On a reconfiguration that carries reconfigurationWithSync, stops talking to the old cell, applies the new cell's identity and timing, starts T304, performs random access on the target and only then sends RRCReconfigurationComplete. If T304 expires first the attempt has failed and the UE falls back to re-establishment.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.5.5.2

**Decided by**

- The T304 value, which should be long enough for one random access and short enough to matter
- Whether the target is reached by contention free random access using a dedicated preamble
- rach-Skip, where the network lets the UE skip random access on the target

**Visible as**

- A random access on the target cell between the reconfiguration and its completion
- T304 expired in a log, followed by an RRCReestablishmentRequest, which is a handover that missed its window

See also `nr.handover`, `nr.ra-resource-selection`.

> The gap between the last frame from the source and the first from the target is the interruption, and it is the number that matters for a voice call. Everything else about a handover is bookkeeping around it.

### RRC re-establishment

`nr.rrc-reestablishment` · mandatory

Selects a cell after a radio link failure, a reconfiguration failure, integrity failure or a handover failure, starts T311, and sends RRCReestablishmentRequest with the old cell identity, the physical cell identity and a short message authentication code. It resumes SRB1 only if the network recognises the context, and it must not attempt this on a cell belonging to another network.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.7.2
- 3GPP TS 38.331 v19.4.0, clause 5.3.7.4

**Decided by**

- T311, which bounds the cell selection search
- The short message authentication code computed from the source physical cell identity and cell identity
- Whether the UE may fall back to a full setup when the request is rejected

**Visible as**

- A request naming a physical cell identity that the serving cell does not have, which proves the UE moved
- RRCSetup in answer to a re-establishment request, which means the network had already dropped the context

See also `nr.rlf`, `nr.rrc-setup-request`.

> Re-establishment is not a resume. It carries no NAS message, restores only SRB1, and has to redo security, which is why a call that survives one still shows a gap of a second or more.

### RRCRelease

`nr.rrc-release` · mandatory

Accepts the release, stops the connection, and keeps whatever the message tells it to keep: redirected carrier information, deprioritisation of a frequency for a fixed time, or a set of dedicated reselection priorities that outlive the connection. It then returns to idle and starts looking for a cell on the terms it was just given.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.8.3

**Decided by**

- redirectedCarrierInfo, which decides where the UE looks first
- deprioritisationReq and its timer, which suppress a frequency or a RAT for a while
- The dedicated cellReselectionPriority set, valid until T320 expires

**Visible as**

- A release with a redirect followed by a scan that skips every other carrier
- A device that stays off a frequency for minutes after one release, which is deprioritisation working

See also `nr.rrc-suspend`, `nr.reselection-priorities`.

### Release with suspend and the inactive state

`nr.rrc-suspend` · mandatory

On a release that carries suspendConfig, stores the UE inactive access stratum context, the resume identity, the ran paging cycle and the ran notification area, and enters RRC_INACTIVE. It keeps the context and the security keys so that a later resume can be authenticated without a fresh registration, and it listens for paging on the ran paging cycle it was given.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.8.3
- 3GPP TS 38.300 v19.4.0, clause 9.2.2.1

**Decided by**

- The full and short resume identities, which decide which resume message the UE may send
- ran-PagingCycle and the ran notification area identity list
- Whether the release also reconnects the UE to a new cell by redirect

**Visible as**

- A release carrying suspendConfig, then silence on the radio but a stored context
- A resume identity in a later request that matches the one in the release, which proves the context survived

See also `nr.rrc-release`, `nr.rrc-resume`, `nr.rna-update`.

> The inactive state is the one place where the access stratum keeps state across what looks like an idle period. A device that loses power here loses the context, and the next attempt is a full registration.

### RRCResumeRequest

`nr.rrc-resume` · mandatory

Sends RRCResumeRequest1 with the full resume identity when SIB1 allows it and the shorter form otherwise, with a resume cause and a short message authentication code computed over the stored context, then applies the answer: a resume restores the bearers, a release returns it to idle, and a setup means the context is gone and the connection has to start again.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.13.3
- 3GPP TS 38.331 v19.4.0, clause 5.3.13.4

**Decided by**

- useFullResumeID from SIB1, which selects the message and the identity length
- The resume cause reported to the network
- T319, which bounds the wait for the answer

**Visible as**

- A resume request answered with RRCRelease, which is the network declining to carry the context
- A resume request answered with RRCSetup, which shows the context was lost and costs a full registration

See also `nr.rrc-suspend`, `nr.rna-update`.

> A resume that is answered with a setup has done its job badly but correctly: the UE ends up connected. The cost is the extra round trips, and the cause is worth finding in the network rather than in the device.

### RNA update

`nr.rna-update` · mandatory

Runs a resume with the cause set to RAN area update when T380 expires or when SIB1 says the cell is outside the configured ran notification area. If the resume attempt cannot be completed it sets the pending update flag and tries again on the next suitable cell rather than dropping the context.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.13.8
- 3GPP TS 38.300 v19.4.0, clause 9.2.2.5

**Decided by**

- T380, the periodic update timer, which the network sets in the release
- The ran notification area identity list in the stored context
- Whether the cell's broadcast area identity appears anywhere in that list

**Visible as**

- A resume request with the RAN area update cause, with no user data behind it
- A pending flag that survives a failed attempt and produces the same request on the next cell

See also `nr.rrc-resume`, `nr.rrc-suspend`.

> The area identity is not a tracking area. A device can sit inside one tracking area and cross three ran notification areas, which is the point of the smaller area and the reason this procedure exists.

### Random access resource selection

`nr.ra-resource-selection` · mandatory

Picks the uplink carrier first, choosing the supplementary uplink when the downlink path loss is below the broadcast threshold, then picks the SSB or CSI-RS whose measurement clears the threshold, then the contention free resources if the network gave any, and finally the common preamble group. Group A or group B is decided by the size of the message it is about to send and by the path loss.

**Specification**

- 3GPP TS 38.321 v19.4.0, clause 5.1.2

**Decided by**

- rsrp-ThresholdSSB and rsrp-ThresholdSSB-SUL, which are the two decisions above
- ra-Msg3SizeGroupA together with the preamble group sizes and message power offsets
- Whether a four step or a two step random access is configured, and which one is preferred
- The association between SSB and PRACH occasions, set by the frequency division multiplexing pattern

**Visible as**

- A preamble sent on an occasion belonging to a beam other than the strongest, which is usually a threshold set too high
- Group A used for a message that clearly needed group B, which shows up as a failure at contention resolution

See also `nr.ra-preamble-transmission`, `nr.beam-failure-recovery`.

> Everything here is derived from measurements the UE already made, so a wrong choice is a configuration problem on the cell, not a receiver problem on the device. The exception is the path loss, which depends on the reference signal the cell told it to use.

### Preamble transmission and power ramping

`nr.ra-preamble-transmission` · mandatory

Transmits the selected preamble at a power derived from the target received power and the measured path loss, and on every failed attempt raises the power by the ramping step and retries, either on the same beam or on a newly selected one. It counts attempts against preambleTransMax and only gives up when the counter is spent.

**Specification**

- 3GPP TS 38.321 v19.4.0, clause 5.1.3

**Decided by**

- preambleReceivedTargetPower and powerRampingStep
- preambleTransMax, which bounds the whole procedure
- Whether the counter is shared across beams or kept per beam

**Visible as**

- A rising power sequence on a spectrum trace, one step per attempt
- preambleTransMax reached, reported upwards as a random access problem and one of the triggers for radio link failure

See also `nr.ra-resource-selection`, `nr.ra-response`, `nr.rlf`.

### Random access response and contention resolution

`nr.ra-response` · mandatory

Monitors the response window for a PDCCH addressed to the random access temporary identity derived from the occasion, takes the timing advance, the uplink grant and the temporary cell identity from the response, and then resolves contention by sending its identity in the third message and waiting for it to be echoed back. A preamble it did not send is ignored, however plausible the response looks.

**Specification**

- 3GPP TS 38.321 v19.4.0, clause 5.1.4
- 3GPP TS 38.321 v19.4.0, clause 5.1.5

**Decided by**

- ra-ResponseWindow, and ra-ContentionResolutionTimer
- The backoff indicator, which decides how long to wait before the next attempt
- The size of the third message grant, which decides whether the common control channel message fits

**Visible as**

- A response carrying a preamble index the UE did not transmit, which is a collision and not a fault
- Contention resolution failing repeatedly on a loaded cell, which backoff usually fixes

See also `nr.ra-preamble-transmission`, `nr.timing-advance`.

> The temporary identity from the response is not the UE's identity until contention resolution succeeds. Using it earlier is how two UEs end up believing they own the same grant.

### Timing advance and uplink time alignment

`nr.timing-advance` · mandatory

Applies the absolute timing advance from the random access response and then the six bit corrections sent in a timing advance command, converting them into a shift of its uplink transmission window. It runs one time alignment timer per timing advance group and stops all uplink transmission except the preamble when that timer expires.

**Specification**

- 3GPP TS 38.321 v19.4.0, clause 5.2
- 3GPP TS 38.213 v19.5.0, clause 4.2

**Decided by**

- timeAlignmentTimer per timing advance group
- The timing advance offset the network signals for the carrier, which sets the reference point
- The subcarrier spacing, which converts the commanded steps into time

**Visible as**

- A timing advance command roughly every second on a moving device and rarely on a still one
- Uplink grants arriving after the timer expired, and the UE not using them

See also `nr.ra-response`, `nr.ntn-timing-doppler`.

> The advance exists to make every UE's signal arrive at the same instant regardless of distance. On a terrestrial cell it never exceeds a fraction of a millisecond; a value an order of magnitude larger means the cell is not terrestrial.

### Uplink power control

`nr.uplink-power-control` · mandatory

Sets the transmit power of the shared channel, the control channel and the sounding reference signal from the target received power the cell nominates, the fraction of the path loss it is asked to compensate, the number of resource blocks it is given, and a closed loop correction. It caps the result at its own maximum output power and applies any reduction the cell has allowed.

**Specification**

- 3GPP TS 38.213 v19.5.0, clause 7.1

**Decided by**

- p0-NominalWithGrant and the p0-PUSCH-AlphaSet, which set the target and the compensation fraction
- The path loss reference signal, which may be the SSB or a CSI-RS
- Whether the closed loop accumulates or follows the last command
- The maximum output power assumed for the power class

**Visible as**

- Transmit power that steps with the grant size while the path loss is unchanged
- Power pinned at the maximum, which is the device asking for a smaller grant or a closer cell

See also `nr.p-mpr`, `nr.timing-advance`.

> Path loss compensation of one is full compensation and anything less leaves the cell to absorb the difference. The alpha value is therefore a cell planning decision that the device merely obeys.

### Power management maximum power reduction

`nr.p-mpr` · mandatory

Backs off its own transmit power when the configured transmission would exceed the exposure limit that applies to the device, and reports the amount of that backoff in a power headroom report when the change passes the reporting threshold. It also sends a preferred power reduction when it detects that a beam is pointed at the user.

**Specification**

- 3GPP TS 38.321 v19.4.0, clause 5.4.6
- 3GPP TS 38.300 v19.4.0, clause 10.4

**Decided by**

- phr-Tx-PowerFactorChange, the change that triggers a report
- mpe-Reporting-FR2, mpe-ProhibitTimer and mpe-Threshold, which govern the exposure report
- The power class, which fixes the ceiling the reduction is taken from

**Visible as**

- A power headroom report carrying a backoff with no corresponding path loss change
- Transmit power dropping while the channel is good, which is the device protecting the user

See also `nr.uplink-power-control`.

> The reduction is invisible to a scheduler that only reads the reported power headroom, so the network ends up scheduling for a power the device never used. That mismatch is a common cause of uplink stalls held close to the body.

### Measurement configuration and reporting

`nr.measurement-reporting` · mandatory

Builds measurements from the measurement configuration, filters them with the layer three coefficient the network chose, and sends a measurement report when a configured event or a periodic trigger fires. Each report carries the measurement identity that fired, the serving cell result, and the neighbour results the report is allowed to contain, sorted as the configuration demands.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.5.5.1
- 3GPP TS 38.300 v19.4.0, clause 9.2.4

**Decided by**

- The quantity configuration, RSRP, RSRQ or SINR, per measurement object
- The layer three filter coefficient, which decides how much history each result carries
- maxReportCells and whether beam level results are included
- The measurement gap pattern, where the device cannot receive its own cell while measuring

**Visible as**

- Reports at a steady cadence while the serving cell is strong, which is periodic reporting
- Reports that cluster in time on a moving device, which is event reporting doing its job

See also `nr.measurement-events`, `nr.handover`.

> A measurement report is a claim about the radio made with numbers the network cannot check. Every mobility decision on the network side rests on it, which is why the filtering and the quantity matter more than the trigger.

### Measurement events A1 to A6 and B1 to B2

`nr.measurement-events` · mandatory

Evaluates the entry and leaving conditions of the configured events: serving cell above or below a threshold, neighbour better than the serving cell by an offset, neighbour above a threshold, serving cell and neighbour together, neighbour better than a secondary cell, and the inter-RAT pair. It requires the condition to hold for the time to trigger before it reports.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.5.4.1
- 3GPP TS 38.331 v19.4.0, clause 5.5.4.4

**Decided by**

- The a3-Offset, hysteresis and timeToTrigger for the neighbour comparison event
- The a1 and a2 thresholds, which often switch measurement gaps and neighbour measurement on and off
- Whether the event reports on entry, on leaving, or both

**Visible as**

- A report naming event A3 with the neighbour and serving results a couple of dB apart
- Reports that never fire because the offset exceeds the difference the cells can show

See also `nr.measurement-reporting`, `nr.handover`.

> A3 is the workhorse for intra-frequency handover and B1 or B2 for leaving the RAT. An operator that sets A3 and expects inter-RAT mobility has configured nothing that can produce it.

### Beam management and beam level mobility

`nr.beam-management` · mandatory

Measures the beams the cell transmits, reports the strongest and their qualities, and follows the network's beam indication at the physical and medium access layers rather than through radio resource control. Beam level mobility includes the case where the best beam belongs to a transmission point with a different physical cell identity, which the access stratum handles without a handover.

**Specification**

- 3GPP TS 38.300 v19.4.0, clause 9.2.3.1

**Decided by**

- The SSB or CSI-RS resources and resource sets used for beam measurement
- The report configuration, whether the report is periodic, semi-persistent or triggered
- Whether inter-cell beam management is configured, and the additional physical cell identities involved

**Visible as**

- Beam level results inside a measurement report, one entry per beam index
- A change of serving beam with no handover in the signalling, which is beam mobility working as intended

See also `nr.beam-failure-recovery`, `nr.measurement-reporting`.

> Beam mobility is deliberately invisible to radio resource control, so a trace that only shows RRC messages will show a stable cell through a beam change that moved the device's whole serving direction.

### Beam failure detection and recovery

`nr.beam-failure-recovery` · mandatory

Counts beam failure instances reported by the physical layer until the configured maximum, where it declares a beam failure, then searches the candidate beam list for one whose measurement clears the threshold and either sends a dedicated preamble on it or asks for a grant through a scheduling request. It stops the countdown whenever a beam failure detection timer restarts.

**Specification**

- 3GPP TS 38.321 v19.4.0, clause 5.17
- 3GPP TS 38.300 v19.4.0, clause 9.2.8

**Decided by**

- beamFailureInstanceMaxCount and beamFailureDetectionTimer
- candidateBeamRSList and the RSRP threshold a candidate must clear
- Whether contention free recovery resources are configured, and the recovery search space

**Visible as**

- Beam failure recovery attempts in a trace with no radio link failure behind them
- Recovery failing and the counter running out, which then escalates to radio link failure

See also `nr.beam-management`, `nr.rlf`.

> A beam failure is a physical layer event that the medium access layer recovers from. Reaching radio link failure means recovery was tried and did not work, so the two must not be reported as the same thing.

### Radio link monitoring

`nr.rlm` · mandatory

Judges from the reference signal the network nominated whether the link is in sync or out of sync, and counts consecutive out-of-sync indications against N310 while T310 is stopped. On reaching N310 it starts T310, and counts consecutive in-sync indications against N311 to stop it again before the timer expires.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.10.1
- 3GPP TS 38.300 v19.4.0, clause 9.2.7

**Decided by**

- N310 and N311, and T310, all from the timers and constants in SIB1 or in dedicated signalling
- The radio link monitoring reference signal, which may be an SSB or a CSI-RS set
- Whether a non-cell-defining SSB is used, which changes what the device monitors inside the active bandwidth part

**Visible as**

- Out-of-sync indications in a physical layer log before any failure is declared
- T310 started and then stopped by in-sync indications, which is a link that went bad and came back

See also `nr.rlf`, `nr.beam-failure-recovery`.

> Out-of-sync is a prediction, not a measurement of failure. Counting it correctly is what lets a device hold a connection through a fade instead of rebuilding it.

### Radio link failure and the report

`nr.rlf` · mandatory

Declares radio link failure when T310 expires, when the medium access layer reports a random access problem, when the radio link control layer reports that retransmissions are exhausted, or when a reconfiguration or integrity check fails. It then selects a cell and attempts re-establishment, and if security was never activated it goes straight to idle.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.3.10.3

**Decided by**

- The maximum number of radio link control retransmissions, which sets how long the layer waits
- The random access attempt limit that produces the medium access layer indication
- Whether a radio link failure report is stored, and what it is allowed to record

**Visible as**

- A re-establishment request immediately after a gap with no signalling
- A stored report naming the failed cell, the cause and the measurements taken just before it

See also `nr.rlm`, `nr.rrc-reestablishment`.

> The four triggers have very different causes and the report distinguishes them. A tool that treats every re-establishment as coverage will miss the ones caused by a failed reconfiguration.

### Discontinuous reception in connected mode

`nr.drx` · mandatory

Wakes for the on-duration of each cycle, stays awake while an inactivity timer runs after a grant, and wakes again for retransmissions and for pending scheduling requests. Outside the active time it stops monitoring the control channel, which is the only reason a connected device can idle its receiver at all.

**Specification**

- 3GPP TS 38.321 v19.4.0, clause 5.7

**Decided by**

- drx-onDurationTimer, drx-SlotOffset, drx-LongCycleStartOffset and the short cycle pair
- drx-InactivityTimer, and the retransmission timers per downlink and uplink process
- Whether a wake up signal or a power saving indication is configured

**Visible as**

- Periodic receive bursts at the cycle length with silence between them
- Latency spikes at the start of a burst, which is the on-duration doing what it is configured to do

See also `nr.measurement-reporting`.

> The network knows the same cycle the device does, so a grant sent outside the active time is not a device fault. Traces that mark every missed grant as a problem are usually marking the schedule.

### Connected mode handover

`nr.handover` · mandatory

Reports what the network asked for, receives a reconfiguration that names the target cell, and moves: it detaches from the source, synchronises to the target, performs random access where the target requires it, and completes the reconfiguration there. User data is forwarded between the two nodes so that the interruption stays inside the budget the operator set.

**Specification**

- 3GPP TS 38.300 v19.4.0, clause 9.2.3.2

**Decided by**

- The measurement configuration that produced the report which triggered the handover
- Whether the target uses contention free random access with a dedicated preamble
- Whether conditional handover is configured, which turns one prepared target into a set

**Visible as**

- A measurement report, a reconfiguration, a random access on a new physical cell identity, and a completion
- A handover that completes with a data gap longer than the budget, which is a forwarding or transport problem

See also `nr.measurement-events`, `nr.reconfiguration-with-sync`.

> The decision belongs entirely to the network. A device cannot hand itself over, and a device that stays on a poor cell is reporting something the network chose to ignore rather than failing to notice.

### Reduced capability devices

`nr.redcap` · optional

Declares a narrower capability set: twenty megahertz of channel bandwidth in the lower bands and one hundred in the millimetre bands, no carrier aggregation, no dual connectivity and no dual active protocol stack. It identifies itself during random access so the cell can apply the restrictions it broadcasts, and it monitors the initial bandwidth part rather than the full carrier.

**Specification**

- 3GPP TS 38.300 v19.4.0, clause 16.13
- 3GPP TS 38.306 v19.4.0, clause 4.2.21.1

**Decided by**

- Whether the cell allows reduced capability access at all, indicated by an identity in SIB1
- The separate initial uplink bandwidth part and the separate random access resources
- Whether one receive branch or half duplex operation is allowed for the device
- For the further reduced variant, a peak rate of ten megabits per second and a five megahertz unicast bandwidth

**Visible as**

- A capability message with the reduced set and no band combinations
- Access refused on a cell that broadcasts no reduced capability identity, which is a policy decision not a fault

See also `nr.ra-resource-selection`, `nr.cell-selection-s`.

> The capability is a promise the device makes and the network has to check. Nothing prevents a reduced device from asking for resources it cannot use, so the cell bars it by identity rather than by trust.

### NTN timing advance and Doppler pre-compensation

`nr.ntn-timing-doppler` · optional

Computes the round trip time to the satellite from its own satellite navigation fix, the broadcast ephemeris and the common timing advance parameters, and pre-compensates its uplink timing by that amount before it transmits. It computes the Doppler shift of the service link the same way and pre-compensates the uplink frequency, and it refuses to transmit at all until both the position and the ephemeris are valid.

**Specification**

- 3GPP TS 38.300 v19.4.0, clause 16.14.2.2
- 3GPP TS 38.213 v19.5.0, clause 4.2

**Decided by**

- The common timing advance parameters and the satellite ephemeris, both broadcast
- Whether the cell is Earth fixed, quasi Earth fixed or Earth moving, which changes how often the fix is needed
- The timing offset the cell signals for scheduling, which covers the residual delay after pre-compensation

**Visible as**

- A device that will not transmit after losing its position fix, which is correct behaviour and looks like a fault
- A timing advance an order of magnitude larger than a terrestrial cell's
- Uplink frequency that drifts against the downlink by the Doppler rate of the pass

See also `nr.timing-advance`, `nr.ntn-ephemeris-sib19`.

> This is the one place where the device, not the network, owns a timing loop. The pre-compensation is only as good as the position fix, and the network cannot correct an error it cannot measure.

### NTN assistance information in SIB19

`nr.ntn-ephemeris-sib19` · optional

Reads the satellite ephemeris, the common timing advance, the epoch time and the timing offset from SIB19, starts the uplink synchronisation validity timer from the epoch time, and re-acquires the block before that timer runs out. Everything it needs to pre-compensate timing and frequency comes from this one SIB.

**Specification**

- 3GPP TS 38.331 v19.4.0, clause 5.2.2.4.21

**Decided by**

- ntn-UlSyncValidityDuration, which bounds how long the assistance information may be trusted
- epochTime, the reference instant the ephemeris and common timing advance are quoted against
- Whether the cell provides a reference location and a distance threshold instead of a timer

**Visible as**

- T430 started on receipt and re-acquisition before it expires
- Loss of uplink synchronisation when the device moves before the timer expires, which means the ephemeris went stale faster than the validity duration suggested

See also `nr.ntn-timing-doppler`, `nr.si-message`.

> SIB19 is an ordinary SIB, so an analysis tool that only decodes SIB1 and the common blocks will report a satellite cell with no configuration at all.

### LTE PLMN search and report

`lte.plmn-selection` · mandatory

Scans the E-UTRA bands on request from NAS, reads the system information of the strongest cell on each carrier, and reports every PLMN it can read, marking as high quality those on a cell measuring at or above minus one hundred and ten dBm RSRP. It also reports which core network type each PLMN can reach, so a device supporting both can be told which of the two identities on a shared cell to use.

**Specification**

- 3GPP TS 36.304 v19.3.0, clause 5.1.2.1

**Decided by**

- Whether the device supports connecting to the fifth generation core, which changes what it reports
- Stored carrier frequencies from earlier searches
- Whether the cell is barred for one core network type only, which removes those PLMNs from the report

**Visible as**

- Two PLMNs on one cell with different core network types, which is the normal shape of a shared LTE site
- A manual scan that offers a network the device cannot attach to on that cell

See also `nr.plmn-selection`, `lte.cell-selection-s`.

> The high quality threshold is identical to the NR one, by design. A scan list that ranks LTE and NR differently is applying its own rule.

### LTE cell selection criterion S

`lte.cell-selection-s` · mandatory

Computes Srxlev from RSRP and Squal from RSRQ against the broadcast minima, subtracts the compensation for its own maximum output power, and camps only when both are positive. It applies the same offsets as NR for a periodic higher priority search while roaming, so the criterion it uses is not always the one in SIB1.

**Specification**

- 3GPP TS 36.304 v19.3.0, clause 5.2.3.2

**Decided by**

- q-RxLevMin, q-RxLevMinOffset, q-QualMin and q-QualMinOffset from SIB1
- The power class and maximum output power, which fix the compensation
- Any temporary offset applied to the cell after a redirect

**Visible as**

- A cell strong enough for data that still fails the criterion, which is the quality half failing
- A rural site that only becomes suitable above a level well clear of its noise floor

See also `nr.cell-selection-s`, `lte.reselection-ranking`.

### LTE reselection priorities

`lte.reselection-priorities` · mandatory

Applies the absolute priorities that SIB5, SIB6 and SIB7 or a release message give to E-UTRA, UTRA and GERAN frequencies, preferring dedicated priorities while their timer runs, and then uses the serving cell thresholds and the per frequency high and low thresholds to decide when a cell on another priority becomes a candidate.

**Specification**

- 3GPP TS 36.304 v19.3.0, clause 5.2.4.1

**Decided by**

- cellReselectionPriority and the sub-priority per frequency
- threshServingLow and threshServingLowQ, plus threshX-High and threshX-Low per target
- The timer that bounds dedicated priorities, and any deprioritisation from a release

**Visible as**

- A device holding a low priority layer while a higher one is available and below threshold
- A sudden move to a higher priority layer exactly when the serving cell crosses threshServingLow

See also `nr.reselection-priorities`, `lte.reselection-measurement-rules`.

> LTE carries the priorities for three radio access technologies in three different SIBs, so a device can follow its NR layer while never having read the GERAN one.

### LTE reselection measurement rules

`lte.reselection-measurement-rules` · mandatory

Measures intra-frequency neighbours only when the serving cell falls below the intra-frequency threshold, and inter-frequency or inter-RAT neighbours only below the non-intra threshold, unless a frequency carries a higher priority than the serving one, in which case it measures that layer always. Relaxed monitoring allows a stationary device to measure still less.

**Specification**

- 3GPP TS 36.304 v19.3.0, clause 5.2.4.2

**Decided by**

- s-IntraSearchP and s-IntraSearchQ, and s-NonIntraSearchP and s-NonIntraSearchQ
- The relaxed monitoring parameters and the mobility state scaling
- Whether the device is required to measure a higher priority layer regardless of the serving cell level

**Visible as**

- Continuous measurement of a higher priority layer and occasional measurement of the serving layer
- No neighbour measurements at all on a healthy cell, which is the rule working

See also `lte.reselection-priorities`.

### LTE intra-frequency ranking

`lte.reselection-ranking` · mandatory

Ranks cells on the serving frequency and on equal priority frequencies, adding hysteresis to the serving cell and the cell and frequency offsets to each neighbour, and reselects to the best only after the reselection timer has run. It applies the speed dependent scaling to that timer when the device is moving quickly.

**Specification**

- 3GPP TS 36.304 v19.3.0, clause 5.2.4.6

**Decided by**

- q-Hyst, and the cell specific and frequency specific offsets
- The reselection timer per frequency, and its speed dependent scaling
- Whether the measurement quantity is RSRP or RSRQ, which the cell decides

**Visible as**

- A neighbour stronger than the serving cell with no reselection while the timer runs
- Repeated reselection between two cells of similar strength when hysteresis is set below the shadowing spread

See also `lte.reselection-measurement-rules`, `lte.cell-selection-s`.

### LTE handover

`lte.handover` · mandatory

Reports what the network asked for, receives a reconfiguration carrying mobility control information for the target, detaches from the source, synchronises, performs random access where the target requires it, and sends the reconfiguration complete on the target. T304 bounds the whole move and its expiry is a handover failure, not a radio link failure.

**Specification**

- 3GPP TS 36.331 v19.4.0, clause 5.3.5.4

**Decided by**

- The T304 value for the target, and the rach-ConfigDedicated preamble if one was given
- Whether the target is reached without random access on a synchronised reconfiguration
- The measurement configuration that produced the report behind the decision

**Visible as**

- A reconfiguration with mobility control information, a random access on a new cell, and a completion
- T304 expiry followed by a re-establishment attempt, which is a handover that ran out of time

See also `nr.handover`, `lte.reselection-ranking`.

> The message name is the same as an ordinary reconfiguration in LTE, and only the mobility control information inside it makes it a handover. A parser that keys on the message name will miss every one.

### GSM path loss criterion C1

`gsm.c1-cell-selection` · mandatory

Computes C1 as the received signal level minus the minimum access level, less the larger of zero and the difference between the maximum transmit power the cell allows and the device's own maximum. It treats the cell as a candidate only while C1 is positive, which makes the criterion a comparison of what the device hears against what it would have to shout to answer.

**Specification**

- 3GPP TS 45.008 v19.0.0, clause 6.4.1

**Decided by**

- RXLEV_ACCESS_MIN, the minimum received level the cell requires
- MS_TXPWR_MAX_CCH, the maximum power the device may use on the control channel
- The device's own maximum output power and power class
- The averaging window over which the received level is measured

**Visible as**

- A rural cell that is audible but never selected because C1 stays negative
- A high power device selecting a cell that a low power device next to it cannot

See also `gsm.c2-reselection`.

> The criterion is asymmetric between devices on purpose: the same cell can be unsuitable for a small terminal and perfectly usable for a larger one, and neither of them is wrong.

### GSM reselection criterion C2

`gsm.c2-reselection` · mandatory

Adds a cell reselection offset to C1 and subtracts a temporary offset while the penalty timer for that cell is still running, then reselects to the best cell on the list after the path loss criteria and timings have been satisfied. It restarts the penalty timer for a cell that has just been left, so a device does not bounce straight back to it.

**Specification**

- 3GPP TS 45.008 v19.0.0, clause 6.4.2

**Decided by**

- CELL_RESELECT_OFFSET, which shifts a whole band or a set of cells up or down
- TEMPORARY_OFFSET and PENALTY_TIME, which suppress a cell for a while after it is left
- The all ones penalty value, which inverts the sign of the offset instead of applying a timer

**Visible as**

- A device that refuses to return to its previous cell for the penalty duration
- Reselection onto a weaker cell because the stronger one carries a negative offset

See also `gsm.c1-cell-selection`, `gsm.bcch-monitoring`.

> The temporary offset exists to stop a device oscillating on a cell that keeps becoming marginally better. Reading it as a fault is the most common misinterpretation of a GSM reselection trace.

### BCCH monitoring, BSIC confirmation and PLMN determination

`gsm.bcch-monitoring` · mandatory

Decodes the serving cell's broadcast control channel at least every thirty seconds, monitors the six strongest neighbour carriers, re-confirms each base station identity code at least every thirty seconds so that it knows it is still watching the same cell, and re-reads the reselection parameters at least every five minutes. On request it determines which PLMNs are available within ten to twenty seconds, depending on the band.

**Specification**

- 3GPP TS 45.008 v19.0.0, clause 6.6.1.3
- 3GPP TS 45.008 v19.0.0, clause 6.6.1.4

**Decided by**

- The neighbour carrier list, from the broadcast allocation or from a channel release message
- The permitted network colour codes, which decide which identity codes may be used for reselection
- Whether the cell broadcasts the reselection parameters or leaves the device to read them from neighbours

**Visible as**

- An identity code that changes for a carrier, after which the device treats it as a different cell
- A manual network search that takes fifteen seconds on one band and twenty on another, which is the requirement

See also `gsm.c2-reselection`.

> The identity code is what distinguishes two cells sharing a carrier, so a stale one makes a device reselect onto a cell it already knows, or refuse one it does not. Nothing else in GSM monitoring depends so much on re-reading a value that almost never changes.
