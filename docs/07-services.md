# User-facing services

What the equipment does after the radio and the card have done their work: short messages in both directions and their receipts, cell broadcast and the public warning systems built on it, unstructured supplementary service data, supplementary service control, packet and circuit switched voice including emergency calling, and the location procedures that answer where the equipment is. Every entry names the clause where the behaviour is defined, and says plainly when a layer above it is not in this corpus.

44 entries. Generated from `catalogue/60-services.yaml`; edit that file, not this page.

## Contents

- [SMS-SUBMIT and the mobile originated message](#sms-submit-and-the-mobile-originated-message)
- [SMS-DELIVER and storing a received message](#sms-deliver-and-storing-a-received-message)
- [Status reports and the delivery receipt](#status-reports-and-the-delivery-receipt)
- [Concatenated short messages](#concatenated-short-messages)
- [Data coding scheme and the alphabet of a message](#data-coding-scheme-and-the-alphabet-of-a-message)
- [Septet packing of the default alphabet](#septet-packing-of-the-default-alphabet)
- [The relay and connection layers under a short message](#the-relay-and-connection-layers-under-a-short-message)
- [A short message carried inside mobility management signalling](#a-short-message-carried-inside-mobility-management-signalling)
- [Short message storage on the card](#short-message-storage-on-the-card)
- [Service centre parameters on the card](#service-centre-parameters-on-the-card)
- [Refusing a message when storage is full](#refusing-a-message-when-storage-is-full)
- [Sending a message from a terminal](#sending-a-message-from-a-terminal)
- [Routing a new message to the terminal](#routing-a-new-message-to-the-terminal)
- [A multimedia message notification arriving as a port addressed message](#a-multimedia-message-notification-arriving-as-a-port-addressed-message)
- [A message sent over the packet voice connection](#a-message-sent-over-the-packet-voice-connection)
- [Cell broadcast message structure](#cell-broadcast-message-structure)
- [The search list of message identifiers](#the-search-list-of-message-identifiers)
- [Broadcast messages addressed to the card](#broadcast-messages-addressed-to-the-card)
- [Public warning identifiers](#public-warning-identifiers)
- [Duplicate detection for broadcast messages](#duplicate-detection-for-broadcast-messages)
- [Primary notification of an earthquake or tsunami warning](#primary-notification-of-an-earthquake-or-tsunami-warning)
- [Secondary notification and segment reassembly](#secondary-notification-and-segment-reassembly)
- [Commercial mobile alerts](#commercial-mobile-alerts)
- [Public warning on the new radio access](#public-warning-on-the-new-radio-access)
- [An unstructured supplementary service session](#an-unstructured-supplementary-service-session)
- [Unstructured data from a terminal](#unstructured-data-from-a-terminal)
- [A string addressed to the card](#a-string-addressed-to-the-card)
- [Supplementary service control messages](#supplementary-service-control-messages)
- [Activating, registering and interrogating a service](#activating-registering-and-interrogating-a-service)
- [Notifications that change the service state](#notifications-that-change-the-service-state)
- [IMS access point, proxy address and the route to registration](#ims-access-point-proxy-address-and-the-route-to-registration)
- [The voice over packet indication](#the-voice-over-packet-indication)
- [Voice falling back to the older access](#voice-falling-back-to-the-older-access)
- [A circuit switched call](#a-circuit-switched-call)
- [Bearers for conversational voice and video](#bearers-for-conversational-voice-and-video)
- [Emergency call codes on the card](#emergency-call-codes-on-the-card)
- [Emergency numbers sent by the network](#emergency-numbers-sent-by-the-network)
- [The card cannot veto an emergency call](#the-card-cannot-veto-an-emergency-call)
- [Setting up an emergency call in the circuit switched domain](#setting-up-an-emergency-call-in-the-circuit-switched-domain)
- [When an emergency attempt over IMS fails](#when-an-emergency-attempt-over-ims-fails)
- [A location request from the equipment](#a-location-request-from-the-equipment)
- [Positioning methods on the older radio access](#positioning-methods-on-the-older-radio-access)
- [The positioning protocol carried over radio resource signalling](#the-positioning-protocol-carried-over-radio-resource-signalling)
- [Assistance data delivered in positioning system information](#assistance-data-delivered-in-positioning-system-information)

### SMS-SUBMIT and the mobile originated message

`sms.submit` · mandatory

Builds an SMS-SUBMIT TPDU: the message type, a message reference from a counter that wraps at 256, the destination address, the protocol identifier, the data coding scheme, the validity period and the user data, then hands it to the relay layer for the service centre.

**Specification**

- 3GPP TS 23.040 vk00, clause 9.2.2.2

**Decided by**

- Default validity period, and whether it is coded relative or absolute
- Whether the equipment asks for a status report by default
- Whether a repeated submission is rejected, through TP-Reject-Duplicates

**Visible as**

- First octet 0x01 followed by a message reference that increments for each new message
- The same message reference used twice, which a network honouring TP-Reject-Duplicates discards

See also `sms.rp-cp-layers`.

> The message reference is a counter in the equipment, not in the network. It restarts at zero after a power cycle, and a service centre that has seen the old values treats the reuse as a duplicate when the reject bit is set.

### SMS-DELIVER and storing a received message

`sms.deliver` · mandatory

Receives an SMS-DELIVER, decodes the originating address, the service centre time stamp, the protocol identifier, the data coding scheme and the user data, applies the time zone in the time stamp before showing a local time, and acknowledges the message once it has taken responsibility for it.

**Specification**

- 3GPP TS 23.040 vk00, clause 9.2.2.1

**Decided by**

- Storage in the equipment or on the card, chosen by the user or by the preferred storage setting
- Whether a message of the class that is displayed and not stored is shown at all when the screen is busy

**Visible as**

- First octet 0x04 on the wire
- A relay acknowledgement returning to the network after the message is stored

See also `sms.storage-ef-sms`.

> A message that is acknowledged and then lost is a storage fault, not a network fault. The acknowledgement is the moment the equipment takes ownership of it.

### Status reports and the delivery receipt

`sms.status-report` · standardised

Asks for a report by setting the status report request bit on a submitted message, then matches the SMS-STATUS-REPORT that comes back by its message reference and reads the status, the discharge time and the recipient address from it.

**Specification**

- 3GPP TS 23.040 vk00, clause 9.2.2.3
- 3GPP TS 23.040 vk00, clause 9.2.3.5

**Decided by**

- Whether a report is requested per message or for every message the user sends
- How long a submitted message is remembered while its report is outstanding

**Visible as**

- A status report whose first octet carries message type 0x02 and whose reference matches the submission
- A report for a reference the equipment no longer holds, which is dropped without an error

### Concatenated short messages

`sms.concatenation` · standardised

Splits text that will not fit one short message into segments, sets the user data header indicator, and writes a reference number, the segment count and the position of each segment. On receipt it buffers segments by reference, originator and service centre until the set is complete, then presents one message.

**Specification**

- 3GPP TS 23.040 vk00, clause 9.2.3.24.1
- 3GPP TS 23.040 vk00, clause 9.2.3.24.8 (The sixteen bit reference form of the same element.)

**Decided by**

- Eight bit or sixteen bit reference, which decides how many concatenated messages can be in flight at once
- How long an incomplete set is kept before it is discarded

**Visible as**

- A user data header 00 03 xx nn ii in the first octets of the user data
- 153 characters per segment in the default alphabet, 67 in UCS2, and 134 octets for binary data

> The ceiling is 255 segments, so a very long message fails at the splitter rather than on the air. A segment arriving twice is normal on some networks and must not duplicate the text.

### Data coding scheme and the alphabet of a message

`sms.data-coding` · mandatory

Chooses the alphabet for the message and writes the data coding scheme that tells the receiver how to read it: the default alphabet, eight bit data or UCS2, together with the message class that decides whether the message goes to the display, the equipment, the card or a terminal.

**Specification**

- 3GPP TS 23.040 vk00, clause 9.2.3.10
- 3GPP TS 23.038 vk00, clause 4

**Decided by**

- Whether the user may force UCS2 for characters the default alphabet cannot carry
- The national language tables the equipment offers for single shift and locking shift

**Visible as**

- A coding scheme of 0x00 for the default alphabet, 0x08 for UCS2, and the class bits set in the high range
- A message arriving as question marks because the sender claimed an alphabet the text was not written in

See also `sms.septet-packing`.

### Septet packing of the default alphabet

`sms.septet-packing` · mandatory

Packs the default alphabet into septets across octet boundaries and leaves the padding bits at the end of the last octet, so that 160 characters occupy 140 octets. On receipt it unpacks the same way and stops at the length the relay layer gave it.

**Specification**

- 3GPP TS 23.038 vk00, clause 6.1.2.1.1

**Visible as**

- 140 octets carrying 160 characters, with the seventh bit of each character carried into the next octet
- An escape pair and its following character surviving the round trip as one character

> A packer that splits an escape pair produces a character from the extension table where a plain one was meant. The padding bits at the end are not part of the message and a strict decoder drops them.

### The relay and connection layers under a short message

`sms.rp-cp-layers` · mandatory

Wraps the TPDU in an RP-DATA message, wraps that in CP-DATA, waits for the connection acknowledgement that says the relay layer took it, and retransmits on the relay timer when no acknowledgement arrives.

**Specification**

- 3GPP TS 24.011 vk00, clause 5.3.2.1
- 3GPP TS 24.011 vk00, clause 7.2.1

**Decided by**

- The relay retransmission timer and the number of attempts before the message is failed
- Whether the message goes over the circuit switched control channel or over packet signalling

**Visible as**

- CP-DATA, then CP-ACK, then RP-ACK, in that order
- A second CP-DATA with the same message reference after the timer expires

### A short message carried inside mobility management signalling

`sms.over-nas` · standardised

On packet access the same CP-DATA travels inside the mobility management signalling instead of a circuit switched connection: the relay entity asks the session layer for a signalling connection, or piggybacks the first CP-DATA on the service request when control plane optimisation is in use.

**Specification**

- 3GPP TS 24.011 vk00, clause 5.3.2.2

**Visible as**

- CP-DATA inside a NAS message rather than on a dedicated channel
- A service request carrying the short message in the same message

See also `sms.rp-cp-layers`.

> The two upper layers are identical in both cases. A capture that shows no CP-DATA on the radio is not a missing message; it is the same protocol in a different envelope.

### Short message storage on the card

`sms.storage-ef-sms` · optional

Reads and writes the short message file on the card, one record per message: a status byte that says free, received, sent or unsent, and 175 bytes holding the TPDU with its length as it went over the air.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.25

**Decided by**

- The record count, and the order in which records are chosen for a new message
- Whether the equipment prefers card storage or its own memory

**Visible as**

- Record reads from the short message file, with the status byte changing as a message moves from new to read
- End of file past the last record, which is not a fault

### Service centre parameters on the card

`sms.parameters-ef-smsp` · optional

Takes the defaults for an outgoing message from the selected record of the service centre parameter file: destination address, service centre address, protocol identifier and data coding scheme, and uses each of them when the user has not supplied a value.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.27

**Decided by**

- Which record is the default when the file holds several
- Whether the user may edit the parameters from the handset

**Visible as**

- A read of the parameter file showing the service centre address used in the next submission
- A message sent to the wrong service centre after a record was changed on the card

### Refusing a message when storage is full

`sms.memory-full` · standardised

Refuses a message it cannot store with an RP-ERROR carrying the memory capacity cause, and later tells the network that space is available again so the service centre can retry the delivery.

**Specification**

- 3GPP TS 24.011 vk00, clause 3.3.1.3
- 3GPP TS 23.040 vk00, clause 9.2.3.22

**Visible as**

- An RP-ERROR with the memory capacity cause, then an RP-SMMA when a record is freed
- A message that arrives twice because the first acknowledgement was lost, not because the store was full

See also `sms.storage-ef-sms`.

### Sending a message from a terminal

`sms.at-send` · standardised

Accepts a message from a terminal over the command interface, either as text with the destination given separately or as a complete PDU, prompts for the body, and returns the message reference the equipment used. The write command stores the same message without sending it.

**Specification**

- 3GPP TS 27.005 vj00, clause 3.5.1
- 3GPP TS 27.005 vj00, clause 3.5.3

**Decided by**

- Text mode or PDU mode, which decides whether the equipment or the terminal does the encoding
- The default destination and service centre address used when the command omits them

**Visible as**

- A prompt character, the body, Ctrl-Z, then a result carrying the message reference
- A message service error with a code instead of a reference

### Routing a new message to the terminal

`sms.at-routing` · standardised

Decides where a new message goes: straight to the terminal in a result code, into storage with an index the terminal reads later, or nowhere at all. It also decides whether the equipment acknowledges the message itself or waits for the terminal to do it.

**Specification**

- 3GPP TS 27.005 vj00, clause 3.4.1

**Decided by**

- The route chosen for each kind of result: delivery, status report, cell broadcast, and their indications
- Whether acknowledgement is the equipment's responsibility or the terminal's

**Visible as**

- An indication naming the storage and the record index instead of the message itself
- A message delivered twice because both the equipment and the terminal acknowledged it

### A multimedia message notification arriving as a port addressed message

`sms.port-addressing-mms` · standardised

Reads the application port addressing element in the user data header and hands the payload to the application that owns the port instead of the message inbox, which is how a multimedia message notification reaches the messaging client without appearing as a text message.

**Specification**

- 3GPP TS 23.040 vk00, clause 9.2.3.24.3
- 3GPP TS 23.040 vk00, clause 9.2.3.24.4
- 3GPP TS 31.111 vj40, clause 7.8

**Decided by**

- The port to application mapping the equipment holds
- Whether notifications are also passed to the card when it registers for them

**Visible as**

- A user data header with the eight bit or the sixteen bit port element, and no visible message
- A notification in the client with no corresponding entry in the inbox

See also `sms.concatenation`.

> The multimedia messaging service itself is defined in TS 23.140, which is not in this corpus. What is claimed here is the transport the equipment handles: a binary short message addressed to a port. The service centre address is not the destination, which is why a filter on the sender alone loses notifications.

### A message sent over the packet voice connection

`sms.over-ims` · standardised

Follows the home operator's preference for how a message leaves the equipment: over the packet connection when the preference says so and the registration is usable, and over NAS signalling when it does not.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.16.3.8.1

**Visible as**

- A message sent over the IMS connection with no NAS transport message for it
- A fallback to NAS after the first attempt fails

> The layer that carries the message over IMS (TS 24.229) is not in this corpus. The preference and the fallback rule are what the equipment acts on, and they are defined here.

### Cell broadcast message structure

`cbs.message-structure` · standardised

Reassembles cell broadcast pages into a message, keyed by message identifier and serial number, and discards blocks that did not arrive consecutively rather than presenting a message with a hole in it.

**Specification**

- 3GPP TS 23.041 vk00, clause 9.4.1.2
- 3GPP TS 23.041 vk00, clause 9.4.1.2.1

**Decided by**

- The channel and the search list the equipment listens to
- Whether the equipment enters the scheduled reception mode offered by the broadcast schedule

**Visible as**

- Pages on the broadcast channel carrying the same serial number
- A message discarded because one page was missed, with no partial text shown

### The search list of message identifiers

`cbs.search-list` · standardised

Builds the list of identifiers it will accept from the card's selection file, the data download file, the range file and its own list, and gives the card's entries priority when it can only hold a limited number.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.14
- 3GPP TS 23.041 vk00, clause 9.4.1.2.2

**Decided by**

- How many identifiers the equipment can hold beyond those on the card
- Whether the user may add an identifier from the handset, and for which range

**Visible as**

- Only the listed identifiers being presented, everything else discarded
- A message ignored after the card's list was rewritten

### Broadcast messages addressed to the card

`cbs.data-download` · optional

Passes a broadcast message to the card instead of the display when its identifier falls in the data download ranges, which is how an operator updates the card over the broadcast channel.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.20
- 3GPP TS 23.041 vk00, clause 9.4.1.2.2

**Visible as**

- An envelope carrying the broadcast page to the card
- No message on screen for an identifier in the data download range

### Public warning identifiers

`pws.message-identifiers` · regional

Recognises the public warning block of identifiers, separates earthquake and tsunami warnings from commercial alerts, silently discards the test identifier unless the equipment is a test unit, and refuses the reserved block from any network other than the home one.

**Specification**

- 3GPP TS 23.041 vk00, clause 9.4.1.2.2

**Decided by**

- Whether the user may disable warnings, and which categories remain enabled when they do

**Visible as**

- A warning identifier inside 4352 to 6399, which is the block reserved for public warning
- No display for the test identifier, which is discarded silently

### Duplicate detection for broadcast messages

`cbs.duplicate-detection` · mandatory

Compares the serial number of each new message with those already shown for the same identifier in the same network, within a window of a day, or an hour where the network is in Japan, and ignores a repeat. Primary and secondary warning notifications are compared separately.

**Specification**

- 3GPP TS 23.041 vk00, clause 8.2

**Decided by**

- Whether the equipment also compares the message content, which lets it show more than 1024 distinct messages in the window

**Visible as**

- A message broadcast repeatedly that appears once
- The same message shown again after a change of network, which is expected

### Primary notification of an earthquake or tsunami warning

`pws.etws-primary` · mandatory

Wakes on the paging indication, acquires the first warning system block, and forwards the warning type, the message identifier, the serial number and any area coordinates to the alerting function without waiting for the user to open anything.

**Specification**

- 3GPP TS 23.041 vk00, clause 9.4.1.3
- 3GPP TS 36.331 vj40, clause 5.2.2.17

**Decided by**

- The alert tone and vibration pattern for each warning type
- Whether the alert overrides the silent mode the user set

**Visible as**

- Warning type bits naming earthquake, tsunami or both, with the area coordinates when present
- An alert that appears with the screen locked and no application running

### Secondary notification and segment reassembly

`pws.etws-secondary` · mandatory

Collects the segments of a secondary notification keyed by message identifier and serial number, discards the buffer when either changes, assembles the text and the area coordinates when the last segment arrives, and forwards the complete message upwards once.

**Specification**

- 3GPP TS 36.331 vj40, clause 5.2.2.18

**Visible as**

- Segments arriving over several modification periods before the message appears
- A partial set discarded three hours after the first segment

See also `pws.etws-primary`.

> The three hour discard is the equipment's own rule. Without it a stale half message stays in memory and can be joined to a later warning that reuses a serial number.

### Commercial mobile alerts

`pws.cmas` · regional

Receives commercial mobile alert messages in the second warning block, presents the text with the severity the identifier carries, and honours the message code bits that suppress the alert tone or the vibration for a given alert.

**Specification**

- 3GPP TS 36.331 vj40, clause 5.2.2.19
- 3GPP TS 23.041 vk00, clause 9.4.1.2.1

**Decided by**

- Which alert categories the user has left enabled
- Whether the equipment follows the suppression bits or always alerts

**Visible as**

- An identifier in the presidential or extreme alert range rather than the earthquake range
- A message shown without a tone because the message code suppressed it

### Public warning on the new radio access

`pws.ngran` · standardised

Acquires the warning blocks named in the paging indication, assembles their segments, and forwards the message with its identifier, serial number and coding scheme. It never keeps a stored copy of those blocks across a cell change.

**Specification**

- 3GPP TS 38.331 vj40, clause 5.2.2.4.7
- 3GPP TS 23.041 vk00, clause 9.1.3.5.2

**Visible as**

- Acquisition immediately after the indication, even where a measurement gap overlaps the occasion
- The same warning acquired again after reselection rather than reused from memory

### An unstructured supplementary service session

`ussd.mo-operation` · standardised

Opens a session with a process request carrying the dialled string and its coding, then keeps the transaction open for the network's request or notification and for the user's reply.

**Specification**

- 3GPP TS 24.080 vj40, clause 4.2.2.10
- 3GPP TS 24.080 vj40, clause 4.2.2.11

**Visible as**

- A facility message carrying the process request with the string that was dialled
- A session that stays open until the user or the network ends it

> A session is neither a call nor a short message. It holds a transaction identifier, and a second string sent on the same transaction continues the same session.

### Unstructured data from a terminal

`ussd.at-cusd` · standardised

Sends a string, cancels an open session, and reports a network initiated string to the terminal, passing the coding scheme so that the terminal can render the text.

**Specification**

- 3GPP TS 27.007 vk00, clause 7.15

**Decided by**

- Whether unsolicited results are presented to the terminal at all
- Whether the terminal or the equipment owns the session

**Visible as**

- An unsolicited result carrying the string and its coding scheme
- A cancel request that closes a session the user abandoned

### A string addressed to the card

`ussd.card-download` · optional

When the coding of an incoming string says the card is the destination, passes it to the card in an envelope, waits for the status word, and returns the card's data, or the status word alone, in the facility message it sends back to the network.

**Specification**

- 3GPP TS 31.111 vj40, clause 7.6.1

**Visible as**

- An envelope carrying the string, then a facility message carrying the card's answer
- Status word 6D 00 returned when the card does not support the download

> The alphabet and language of the reply must match the original message. A card that answers in a different alphabet produces mojibake that looks like a network fault.

### Supplementary service control messages

`ss.facility-messages` · mandatory

Controls supplementary services with three message types: a facility message carrying the operation, a register message for password and version handling, and a release complete that ends the transaction with a cause.

**Specification**

- 3GPP TS 24.080 vj40, clause 2.2
- 3GPP TS 24.080 vj40, clause 3.6

**Visible as**

- A facility message with one component, an invoke or a return result
- Release complete with a cause after a rejected operation

See also `ss.activate-interrogate`.

### Activating, registering and interrogating a service

`ss.activate-interrogate` · mandatory

Invokes the operation the user asked for, activation, deactivation, registration, erasure or interrogation, with the service code and the basic service it applies to, and reads the return result or the error that comes back.

**Specification**

- 3GPP TS 24.080 vj40, clause 4.2.2.3
- 3GPP TS 24.080 vj40, clause 4.2.2.5

**Decided by**

- The service codes the handset offers in its menus
- Whether the handset keeps a local copy of each service state and how it refreshes it

**Visible as**

- An interrogation returning a list of services with their state and their basic service
- An error component for a service the subscription does not include

### Notifications that change the service state

`ss.notify` · standardised

Accepts network initiated notifications that change the state the user sees, and the indication that the network's view of the services may be out of step after a restart, then refreshes its display from an interrogation.

**Specification**

- 3GPP TS 24.080 vj40, clause 4.2.2.6
- 3GPP TS 24.080 vj40, clause 4.2.2.13

**Visible as**

- An unsolicited facility message in idle mode
- An interrogation sent after the check indication rather than before it

### IMS access point, proxy address and the route to registration

`ims.apn-pcscf` · standardised

Establishes a packet session to the IMS access point, takes the proxy address or addresses the network returns in the session response, and uses them as the route for registration and for later sessions.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.16.3.4
- 3GPP TS 23.501 vk30, clause 5.16.3.11

**Decided by**

- The access point name the subscription uses for IMS, which is what marks the session as an IMS session
- Whether the session is kept when the equipment changes access

**Visible as**

- A session establishment response carrying one or more proxy addresses
- A registration attempt to a proxy address different from the one the previous session returned

See also `ims.voice-over-ps`.

> The IMS architecture (TS 23.228) and the registration protocol (TS 24.229) are not in this corpus. What is defined here, and what the equipment acts on, is the session, the access point name and the delivery of the proxy address. A session that comes up without a proxy address leaves the client with nothing to register against, which reads as a voice fault and is a session fault.

### The voice over packet indication

`ims.voice-over-ps` · standardised

Reads the voice over packet indication that arrives with registration, combines it with its own capability and with the voice or data preference the subscription set, and decides whether an originating call can be placed over IMS on this access.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.16.3.2

**Decided by**

- Whether the equipment is configured voice centric or data centric
- Whether packet voice capability is enabled at all

**Visible as**

- An indication, per registration area, that voice is supported or not
- A different access selected after the indication changed

### Voice falling back to the older access

`ims.eps-fallback` · standardised

When the radio refuses the voice flow and redirects or hands the equipment to the older access, it continues the call there without dropping the session in progress, and ignores a change of the voice indication while the call is up.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.16.3.10

**Visible as**

- A rejected voice flow followed by redirection or handover
- A call that continues while the indication for new calls becomes unsupported

See also `ims.voice-over-ps`.

> The indication applies to new sessions only. Equipment that tears down a live call when the indication flips turns a network policy change into a dropped call.

### A circuit switched call

`voice.cs-setup` · mandatory

Builds a setup message with the bearer capability and the called number, handles a call proceeding that means the network has the request, and waits for alerting and connect while accepting in band progress information.

**Specification**

- 3GPP TS 24.008 vk00, clause 5.2.1.1
- 3GPP TS 24.008 vk00, clause 5.2.1.3

**Decided by**

- The bearer capability offered for speech, and the fallback when the network rejects it
- Whether the user may suppress the calling line identity for this call

**Visible as**

- Setup, call proceeding, alerting and connect, in that order
- A call that fails after setup with a cause in the disconnect message

### Bearers for conversational voice and video

`voice.conversational-qos` · standardised

Carries the negotiated media on flows with the standardised characteristics: conversational voice on the voice flow and conversational video on the video flow, each with the delay budget and error rate the table fixes, and it maps each media stream to the flow whose packet filter matches it.

**Specification**

- 3GPP TS 23.501 vk30, clause 5.7.4

**Visible as**

- Two flows for a video call, one for each media, each with its own characteristics
- A voice flow established while the video flow is refused, which is a voice only call

See also `ims.voice-over-ps`.

> Video telephony is negotiated above the access stratum, and the IMS profile (TS 23.228) is not in this corpus. What is claimed here is the bearer the equipment must provide once the media is agreed: a hundred milliseconds of budget for voice, a hundred and fifty for live video, and no video flow without one for the audio.

### Emergency call codes on the card

`emergency.ecc-file` · mandatory

Reads the emergency call code file, three bytes of digits per record with an optional name and a category byte, treats the numbers as emergency numbers for dialling, and falls back on the numbers it holds itself when the file has no valid record.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.21

**Decided by**

- Whether the user may add an emergency number from the handset
- Whether a number from the file is dialled as emergency even when the network has sent a list that omits it

**Visible as**

- Records read from the emergency file with digits packed four bits each and unused nibbles set to F
- A call set up as an emergency call with the category the record names

See also `emergency.network-list`.

> The file is written by the operator under administrative rights, so a handset that offers to edit it is editing something the card will not accept. A card carrying no valid record does not leave the user without an emergency number, because the equipment keeps its own. The category byte is coded as the emergency category element of the call control protocol.

### Emergency numbers sent by the network

`emergency.network-list` · mandatory

Stores the emergency number lists the network sends with attach and with tracking area update, ten numbers in the local list and twenty in the extended one, and treats them as additional to the numbers on the card and in the equipment, never as a replacement.

**Specification**

- 3GPP TS 24.301 vk10, clause 5.3.7

**Decided by**

- The country rules that decide when a stored list survives a change of network
- Whether the equipment offers the numbers to the user as dialling aids or only uses them internally

**Visible as**

- A list received in an accept message and used for the next number dialled
- A stored list deleted after registering in a different country, or kept when the country did not change

See also `emergency.ecc-file`.

> This is where the card and the network can disagree and the equipment still behaves: the sources are unioned, and a number matching any of them is an emergency number. The card's list is the floor, not the ceiling. The list is deleted at switch off and when the card is removed, so it cannot outlive the network that sent it, and it is replaced whole on each receipt rather than merged.

### The card cannot veto an emergency call

`emergency.ecc-bypass` · mandatory

For 112 and for the codes in the card's emergency file, sets up the emergency call without asking the card, and for a call over IMS skips the call control envelope when the call is an emergency one. A number the card returns from its emergency file is not treated as an emergency number.

**Specification**

- 3GPP TS 31.111 vj40, clause 7.3.1.1
- 3GPP TS 31.111 vj40, clause 7.3.1.9

**Visible as**

- No call control envelope before an emergency setup
- An emergency call that completes while the card bars every other call

See also `emergency.ecc-file`, `emergency.network-list`.

> Two rules, in opposite directions. The card cannot veto an emergency call, and it cannot promote a number to emergency status by putting it in its own file. Both exist so that a faulty or hostile card cannot separate a person from the emergency services, and so that it cannot redirect a call the user believes is going somewhere else.

### Setting up an emergency call in the circuit switched domain

`emergency.cs-setup` · mandatory

Requests a connection for an emergency call with the service type that says so, includes the emergency category from the card or the equipment when it has one, and handles a rejection, since some causes are worth another attempt and some mean the identity was not accepted.

**Specification**

- 3GPP TS 24.008 vk00, clause 4.5.1.5
- 3GPP TS 24.008 vk00, clause 9.3.8.4

**Visible as**

- A service request naming emergency call establishment
- A rejection with the cause for an identity the network will not take, after which the attempt stops

See also `emergency.ecc-bypass`.

> The category element is optional. Without it the network assumes a non specific emergency call, which is why a category read from a stale card record is worse than none. Establishment is attempted in every state that allows a normal call, plus the states where a cell is selected but the equipment is not registered.

### When an emergency attempt over IMS fails

`emergency.ims-failure` · standardised

After a failed emergency attempt over IMS on a given network and access, records that combination, avoids cells that only offer it while the emergency lasts, and clears the record when the call ends or when nothing else is available.

**Specification**

- 3GPP TS 23.122 vk10, clause 4.4.4.2

**Visible as**

- Selection of another access after the first attempt failed
- The record cleared within a minute of the call ending

See also `emergency.cs-setup`, `ims.eps-fallback`.

> The exclusion applies to cells that offer only the failed combination. If every available cell is on the list, the equipment clears the list and tries anyway, which is the right failure mode: a known bad route beats no route at all.

### A location request from the equipment

`lcs.mo-lr` · standardised

Invokes a mobile originated location request with the method and accuracy the application asked for, answers a network notification about a location request, and handles the report of a deferred request when it arrives.

**Specification**

- 3GPP TS 24.080 vj40, clause 4.2.2.25
- 3GPP TS 24.080 vj40, clause 4.2.2.24

**Decided by**

- Whether the user is asked before an application may request a position
- Which method and accuracy the equipment prefers when the request does not name one

**Visible as**

- A facility message carrying the location request operation
- A privacy notification the user answers before any position is returned

> The same operations appear in the newer access specifications under different numbers; the operations and their meanings here are the ones the equipment implements.

### Positioning methods on the older radio access

`lcs.geran-methods` · standardised

Makes the measurements each method needs: observed time differences between base stations for the enhanced observed time difference method, and satellite measurements with the assistance data the network supplies for the satellite method.

**Specification**

- 3GPP TS 43.059 vj00, clause 4.2.2
- 3GPP TS 43.059 vj00, clause 4.2.3

**Visible as**

- Measurement reports that name the base stations heard and their observed time differences
- A position computed with assistance data that arrived over the air

See also `lcs.rrlp`.

### The positioning protocol carried over radio resource signalling

`lcs.rrlp` · standardised

Receives the positioning protocol message inside a radio resource application information message, returns its measurements the same way, segments a long assistance message, and marks the last segment so the network knows the response is complete.

**Specification**

- 3GPP TS 43.059 vj00, clause 8.1
- 3GPP TS 43.059 vj00, clause 6.1.2.3

**Decided by**

- Whether the equipment uses protocol level segmentation or leaves it to the radio layer

**Visible as**

- Application information messages carrying the positioning protocol in both directions
- Several segments for one assistance message, with only the last marked final

> The message can carry either a positioning command or assistance data, and the network says which in the first message. Equipment that treats assistance data as a command answers a request nobody made.

### Assistance data delivered in positioning system information

`lcs.pos-sib` · standardised

Acquires the positioning system information blocks that carry satellite assistance data when an upper layer asks for a position, keeps them with their area scope, value tag and expiry, and fetches them again when the stored copy is no longer valid.

**Specification**

- 3GPP TS 38.331 vj40, clause 5.2.2.3.5

**Visible as**

- Acquisition of positioning blocks on a positioning request
- A stored block set rejected after its expiry time passed

See also `lcs.mo-lr`.

> The protocol that defines the assistance data itself (TS 37.355) is not in this corpus, so the message level content is not claimed here. What is defined, and what the equipment implements, is when the blocks are acquired, how they are stored, and when they expire.
