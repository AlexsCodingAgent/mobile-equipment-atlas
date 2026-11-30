# Management and testing

How equipment is configured, watched and proved: the AT command surface a modem exposes and the mechanics of the interface underneath it, the transports and packets that manage a card from a distance, and the certification machinery that decides whether any of it counts. Management here is mostly someone else's protocol carried by the modem, and testing is mostly the modem being driven by a test set rather than by a user.

40 entries. Generated from `catalogue/80-management-and-testing.yaml`; edit that file, not this page.

## Contents

- [The AT command line](#the-at-command-line)
- [Final, intermediate and unsolicited result codes](#final-intermediate-and-unsolicited-result-codes)
- [The V.250 layer underneath the plus commands](#the-v250-layer-underneath-the-plus-commands)
- [CMEE and the error surface](#cmee-and-the-error-surface)
- [Discovering the surface with the command list](#discovering-the-surface-with-the-command-list)
- [Starting the multiplexer](#starting-the-multiplexer)
- [Multiplexer framing and the basic option](#multiplexer-framing-and-the-basic-option)
- [Dial up compatibility for packet data](#dial-up-compatibility-for-packet-data)
- [Manufacturer, model, revision and serial number](#manufacturer-model-revision-and-serial-number)
- [Functionality level and the radio state](#functionality-level-and-the-radio-state)
- [Registration state and location](#registration-state-and-location)
- [Fifth generation registration and the allowed slice list](#fifth-generation-registration-and-the-allowed-slice-list)
- [Signal strength and the extended measurements](#signal-strength-and-the-extended-measurements)
- [Network selection and the access technology](#network-selection-and-the-access-technology)
- [Card state and the retry counters](#card-state-and-the-retry-counters)
- [Reaching the card with restricted and generic access](#reaching-the-card-with-restricted-and-generic-access)
- [Defining a packet context](#defining-a-packet-context)
- [Activating the context](#activating-the-context)
- [Reading back what the network granted](#reading-back-what-the-network-granted)
- [Sending a short message in text mode](#sending-a-short-message-in-text-mode)
- [Sending a short message as a protocol description unit](#sending-a-short-message-as-a-protocol-description-unit)
- [Announcing an arriving message](#announcing-an-arriving-message)
- [Supplementary services from a device with no handset](#supplementary-services-from-a-device-with-no-handset)
- [Positioning over the command interface](#positioning-over-the-command-interface)
- [Taking over the toolkit session](#taking-over-the-toolkit-session)
- [Test mode for conformance](#test-mode-for-conformance)
- [The secured packet the card receives](#the-secured-packet-the-card-receives)
- [The transports a card can be managed over](#the-transports-a-card-can-be-managed-over)
- [Remote file management](#remote-file-management)
- [Remote application management](#remote-application-management)
- [Refresh and what the terminal does with it](#refresh-and-what-the-terminal-does-with-it)
- [The terminal profile as a declaration of capability](#the-terminal-profile-as-a-declaration-of-capability)
- [Replacing the embedded operating system in the field](#replacing-the-embedded-operating-system-in-the-field)
- [Association with a management server](#association-with-a-management-server)
- [Test profiles and device test mode](#test-profiles-and-device-test-mode)
- [Applicability rules for a certification campaign](#applicability-rules-for-a-certification-campaign)
- [Interface compliance tests for the card and the local agent](#interface-compliance-tests-for-the-card-and-the-local-agent)
- [Behaviour and procedure tests](#behaviour-and-procedure-tests)
- [Certification through industry schemes](#certification-through-industry-schemes)
- [Certification of the machine to machine chain](#certification-of-the-machine-to-machine-chain)

### The AT command line

`at.command-line` · mandatory

Parses each line the terminal equipment sends: a prefix that decides whether the command is basic, with no plus sign, or extended, with one, then a body, then the final character that marks it as an execution, a set, a read or a test. Answers in the framing it was given, and echoes the line back when echo is enabled.

**Specification**

- 3GPP TS 27.007 vk00, clause 4.1

**Decided by**

- S3 command line termination character, IRA 13 by default
- S4 response formatting character and S5 line editing character
- Echo, quiet mode and the verbose or numeric response format

**Visible as**

- AT+CSQ answered with +CSQ: 20,99 and then OK
- A read command ending in a question mark, a test command ending in =? and returning the supported values
- ERROR for a command the modem does not know, or for a parameter outside the accepted range

> The four command types are structural rather than per command. A modem that answers a test command with a measured value has implemented the test form as a read, so a tool that treats the test form as proof of support is trusting an implementation habit rather than the specification.

### Final, intermediate and unsolicited result codes

`at.result-codes` · mandatory

Ends every command with a final result code, OK, ERROR or CONNECT when it enters the online data state, and emits unsolicited result codes when an event happens with no command outstanding. Keeps the two kinds distinguishable only by their content and by where they fall in the stream.

**Specification**

- 3GPP TS 27.007 vk00, clause 4.2

**Decided by**

- Verbose or numeric result codes, set with V
- Result code suppression with Q, which silences the codes but not the data a command returns
- Echo, which decides whether the terminal equipment sees its own line again

**Visible as**

- +CMTI: "SM",3 arriving between a command and its OK
- RING, or a registration code, with no command outstanding
- A bare numeric code where a parser expected OK

> A parser that treats every line as the reply to the last command works until the first unsolicited code lands in the gap between a command and its answer. That is why the fault appears only on a busy device and never on the bench.

### The V.250 layer underneath the plus commands

`at.v250-basics` · mandatory

Implements the basic command set that the plus commands sit on: S registers, echo, quiet mode, response format, the data set ready and terminal ready circuits, the fixed terminal rate and the character framing. Applies only the subset that this specification re-specifies and leaves the rest of the recommendation out of scope.

**Specification**

- 3GPP TS 27.007 vk00, clause 4.3

**Decided by**

- Echo, quiet and response format, which decide what the terminal equipment sees at all
- Fixed terminal data rate and character framing, eight data bits, no parity, one stop bit by default
- Local flow control in each direction, which decides whether the modem can be paced at all

**Visible as**

- A port that goes silent and numeric after ATE0Q1V0
- A rate change that leaves the port unreadable until the terminal equipment follows
- A command split across two reads because no flow control was negotiated

> Basic commands such as dial, answer, hang up and repeat last are defined in the recommendation, not here. A modem that reimplements them differently is still conformant to this document, which is why the basic command behaviour is the least portable part of the surface.

### CMEE and the error surface

`at.error-reporting` · standardised

Chooses how a failure is reported: a bare ERROR, a numeric cause, or a verbose result code with text. Maps its internal failures onto the shared cause list so that a test tool can tell a missing card from a rejected access point name without knowing the vendor.

**Specification**

- 3GPP TS 27.007 vk00, clause 9.1
- 3GPP TS 27.007 vk00, clause 9.2

**Decided by**

- Numeric mode off, on for a cause number, or verbose for text
- Whether short message failures take the SMS error result code from 27.005 instead

**Visible as**

- ERROR in the default mode, and a numeric cause with the number enabled
- +CME ERROR: 11 for a network that refuses the subscriber
- An SMS error result code for a failure that never reached the network

> Vendors reuse the same numbers for different faults often enough that a management platform should record the code and the command that produced it. The verbose text is the least stable part of the surface and the most often asserted against in test scripts.

### Discovering the surface with the command list

`at.command-discovery` · standardised

Lists every AT command the modem implements, the vendor commands included. A provisioning or test tool reads that list at the start of a session instead of assuming a datasheet, and can tell a product with a GNSS command from one without.

**Specification**

- 3GPP TS 27.007 vk00, clause 8.37

**Decided by**

- Nothing to set; the answer is a property of the firmware build, not of the current session
- Whether the list is read before or after the card session, since some commands change with the card state

**Visible as**

- One command name per line, terminated by a final result code
- Vendor command names appearing beside the standard ones
- A command listed here that still answers ERROR when it is used

> The list proves that a command exists in the firmware, not that it works with this card and this subscription. Several commands accept a syntax and then refuse every parameter set the network or the card allows, which is a documented behaviour and not a fault.

### Starting the multiplexer

`at.mux-startup` · standardised

Converts the single command channel into a multiplexed one, opens the control channel as the first data link, then lets each consumer own a link of its own: a command session, a packet data link, a position trace. Accepts the command only as the last thing on the physical port, because after it that port no longer speaks the command syntax.

**Specification**

- 3GPP TS 27.010 vj00, clause 5.8.1
- 3GPP TS 27.007 vk00, clause 5.7

**Decided by**

- Basic or advanced option, which decides whether the framing is transparent
- Maximum frame size, acknowledgement timer, retransmission count and window size
- Which consumer sits on which data link, a choice the terminal equipment makes and the specification does not

**Visible as**

- A set asynchronous balanced mode frame answered with an unnumbered acknowledgement on the control link
- A data frame on the first link carrying the text of a command
- A disconnected mode answer when the modem does not support the option asked for

> Once the multiplexer is running, a plain terminal attached to the port sees frames and reports a dead modem. Every recovery procedure for a wedged multiplexer therefore starts with a power cycle, not with a command.

### Multiplexer framing and the basic option

`at.mux-frames` · standardised

Wraps every octet stream in frames carrying a flag, an address that holds the link identifier, a control field, a length and a frame check sequence, and escapes nothing in the basic option. Keeps one link's flow control from stalling another's by acknowledging each link separately.

**Specification**

- 3GPP TS 27.010 vj00, clause 5.2
- 3GPP TS 27.010 vj00, clause 5.2.6

**Decided by**

- Basic option, the default, or the advanced option with control octet transparency
- Information field size, which bounds both the latency of a large write and the memory needed to buffer it

**Visible as**

- Flag delimited frames in a serial capture
- Frame check failures and retransmissions at a marginal rate
- A frame abort in the middle of a long upload

> The basic option is what nearly every modem implements and what nearly every host assumes. The advanced option exists, is rarely negotiated, and changes the escaping, so a host written against one option silently corrupts data on a modem that negotiated the other.

### Dial up compatibility for packet data

`at.ppp-dial` · standardised

Accepts the dial commands of the basic command set in a dial compatibility mode, maps a dial string to a context activation, answers with the connect result code and then runs the link negotiation, and maps hang up to deactivation. Behaves like a modem answering a telephone call, which is what host stacks that predate packet data expect.

**Specification**

- 3GPP TS 27.060 vj00, clause 12.2.1

**Decided by**

- Which context the dial string addresses, by number, in the dial string itself
- Whether the negotiation is transparent or relayed between the two interfaces
- The default context parameters used when the dial string names no context

**Visible as**

- A dial string followed by the connect result code, then link negotiation
- No carrier in answer when the activation was rejected
- A hang up that deactivates the context and returns to command state

> The connect result code is sent when the activation succeeds, before the link negotiation begins. A host that reports a link failure on a missing connect code is reporting the wrong layer, and the packet data cause is invisible from there.

### Manufacturer, model, revision and serial number

`at.identity` · mandatory

Answers who made it, what it is, which firmware it runs and what its serial number is. These are the first commands a management platform issues, and the revision command is the only standard place a firmware version appears at all.

**Specification**

- 3GPP TS 27.007 vk00, clause 5.1
- 3GPP TS 27.007 vk00, clause 5.3
- 3GPP TS 27.007 vk00, clause 5.4

**Decided by**

- The serial number type asked for: international identity, identity and software version, or the software version alone
- None of these commands changes behaviour, which is why they are safe to poll

**Visible as**

- Free text for manufacturer and model, bounded only by a length limit
- A revision string in whatever shape the vendor chose
- Fifteen digits for the identity, or sixteen when the software version is included

> Because the revision is free text, an update check compares a vendor's string format rather than a version number. Two tools reading the same firmware can therefore disagree about whether it is current, and neither of them is reading the specification wrongly.

### Functionality level and the radio state

`at.functionality` · mandatory

Sets what the radio may do: minimum functionality with both directions off, full functionality, transmit only or receive only disabled, and in some products a level that defers to a separate radio access setting. Can reset itself as part of the change, and keeps the command interface alive while the radio is off.

**Specification**

- 3GPP TS 27.007 vk00, clause 8.2

**Decided by**

- The functionality level: minimum, full, transmit off, receive off, both off
- Whether the change also resets the modem, which restarts the card session
- Whether the level persists across a power cycle, which the specification leaves to the manufacturer

**Visible as**

- The read command returning the current level
- Registration codes stopping when the radio is turned off and resuming when it is restored
- A card session restart when the reset form is used

> A bench test uses minimum functionality to keep the modem off the network while still driving it over the interface. Forgetting to restore it is why a device comes back from test in a state where it registers nowhere and the fault looks like a radio failure.

### Registration state and location

`at.registration` · mandatory

Reports the registration state and the area the modem sits in, and with the right setting emits the state as an unsolicited code on every change rather than waiting to be asked. Carries a reject cause when the network refused, which is the difference between no coverage and a barred subscription.

**Specification**

- 3GPP TS 27.007 vk00, clause 7.2

**Decided by**

- The reporting level: off, state only, state with location, state with location and cause
- Whether the modem re-reads the state after a card session restart

**Visible as**

- An unsolicited code carrying state, area, cell and access technology
- A denied state with a cause type and cause value when the reporting level allows it
- A roaming state, which is a different status code from registered at home

> The location fields keep the names of the second generation network but carry a tracking area and a cell identity in later ones. A parser that labels them as location area and cell identifier mislabels every modern network it reads.

### Fifth generation registration and the allowed slice list

`at.registration-5gs` · standardised

Reports registration over the fifth generation core, the tracking area, the access technology and the allowed network slice selection assistance information the network granted. That list is the only standard view from the device side of which slices the subscription may use.

**Specification**

- 3GPP TS 27.007 vk00, clause 10.1.47

**Decided by**

- The reporting level, the same ladder as the circuit switched registration command
- Whether the modem reports the closed access group state alongside the slice list

**Visible as**

- An unsolicited code carrying state, tracking area, cell, technology and the slice list
- An empty allowed slice list after a registration that otherwise succeeded
- A registration that succeeds with no packet session established

> Registration and connectivity are separate facts. A device can be registered, report a slice, and hold no session at all, so a test that treats registration as proof of data service passes a device that has none.

### Signal strength and the extended measurements

`at.signal-quality` · mandatory

Reports the coarse received level on a scale of zero to thirty one, and in the extended form the reference signal received power and quality and the signal to noise ratio for the current technology. Both reserve a value to mean that no measurement is available, which is not the same as a poor one.

**Specification**

- 3GPP TS 27.007 vk00, clause 8.5
- 3GPP TS 27.007 vk00, clause 8.69

**Decided by**

- No parameters; the reported set follows the access technology and the firmware's own measurement policy
- Whether the modem reports measurements during a power saving or extended idle cycle

**Visible as**

- A coarse level with a bit error rate of ninety nine, which means unknown rather than perfect
- An extended report with two hundred and fifty five in the fields that do not apply
- Values that stop updating while the device is asleep

> The reserved values are the trap. Ninety nine and two hundred and fifty five mean absent, not worst, and a dashboard that plots them as measurements shows a device with no signal when what it has is no reading.

### Network selection and the access technology

`at.operator-selection` · mandatory

Selects the network automatically or by name, then reports which network is in use and with which access technology. The same command is how a test forces a device onto a network or a technology it would not choose by itself, which makes it the first thing a conformance harness touches.

**Specification**

- 3GPP TS 27.007 vk00, clause 7.3

**Decided by**

- The selection mode: automatic, manual, deregister, or the manual form that falls back to automatic
- The name format: long alphanumeric, short alphanumeric, or numeric
- The access technology asked for, seven for the fourth generation, eleven for the fifth, thirteen for dual connectivity

**Visible as**

- A read answer carrying mode, format, network name and technology
- A test answer listing the technologies the modem supports
- An error when the network named is not available to this subscription

> A manual selection is sticky. A device left pinned to a test network registers nowhere else afterwards, so every bench procedure needs the automatic or deregister form as its last step, and a device that fails in the field is often one that never got it.

### Card state and the retry counters

`at.pin-state` · mandatory

Reports whether the card wants a code before it will be used, enters that code, and reports how many attempts remain for each code type and application. A management agent should read the state and the counters rather than spend an attempt to discover them.

**Specification**

- 3GPP TS 27.007 vk00, clause 8.3
- 3GPP TS 27.007 vk00, clause 8.65

**Decided by**

- Which code is being presented, and whether a replacement code is supplied in the same command
- Which application the code belongs to, when the card holds more than one

**Visible as**

- A ready state, a code required state, or a blocking code required state
- A per type report of remaining attempts
- A card that reports blocked and will not accept any code the device holds

> A code required state is an answer, not a failure. An agent that reads it as an error and retries with a stored code spends the three attempts and blocks the card, which is unrecoverable without the blocking code that only the operator holds.

### Reaching the card with restricted and generic access

`at.sim-apdu` · standardised

Carries an application protocol data unit to the card and returns the two status bytes with the response body. One form uses a table of file identifiers that the modem maps to paths; the other passes any command the card will accept, including selection of an application by name.

**Specification**

- 3GPP TS 27.007 vk00, clause 8.18
- 3GPP TS 27.007 vk00, clause 8.17

**Decided by**

- Which form the tool uses, which decides what it can reach at all
- The path identifier in the restricted form, when the file is not under the current directory
- Whether the modem permits commands to an inactive application

**Visible as**

- A successful status pair with the response body in the same line
- A status pair of ninety and zero reported in decimal, which is the success case spelled numerically
- A file not found status for an identifier outside the modem's table

> The restricted form cannot reach every application, because the identifier table belongs to the modem and not to the card. Tooling for embedded subscriptions uses the generic form for exactly this reason, and the two forms are not interchangeable.

### Defining a packet context

`at.pdp-define` · mandatory

Writes the profile a connection will use: context identifier, packet type, access point name, address and a long tail of options. This is the write a provisioning server makes when it configures a device for an operator, and the one an installer types when a device will not connect.

**Specification**

- 3GPP TS 27.007 vk00, clause 10.1.1

**Decided by**

- The context identifier, from one upwards, with zero reserved for the initial context where supported
- The packet type: internet protocol version four, version six, both, or a non internet type
- The access point name exactly as the network expects it, including any operator suffix
- Options such as address allocation, protocol configuration options and the request type

**Visible as**

- An accepted write, then a read back of the same tuple
- The profile surviving a restart only when the modem stores it
- A read back that returns a different access point name from the one written, when the modem rewrites it

> A defined context is a profile, not a connection. Reading it back proves what was stored and nothing about what the network will accept, because the access point name is only checked when a session is established.

### Activating the context

`at.pdp-activate` · mandatory

Asks for the context to be activated or deactivated, which triggers the session establishment, and holds the command channel in command state while that runs. Reports the assigned address afterwards, and refuses when no network service is available.

**Specification**

- 3GPP TS 27.007 vk00, clause 10.1.10
- 3GPP TS 27.007 vk00, clause 10.1.14

**Decided by**

- The state asked for and the context identifiers it applies to
- Whether the modem attaches at start up on its own, a setting that decides whether the activation is the device's first

**Visible as**

- A success result followed by the assigned address
- A no network service cause when the device is not registered
- A delay of seconds before the result, bounded by the modem's own timers

> The command blocks for as long as establishment takes, and on a visited network that can exceed any short timeout a script chooses. A timeout is not proof of failure: the session may appear a second later, and the retry then deactivates and reactivates it.

### Reading back what the network granted

`at.pdp-dynamic` · standardised

Reports the parameters of an active connection: bearer identifier, access point name, local address and mask, gateway, domain name servers and maximum transmission unit, with the session identifier and service continuity mode where the fifth generation applies. It is the only standard view of what the network actually assigned rather than what was asked for.

**Specification**

- 3GPP TS 27.007 vk00, clause 10.1.23

**Decided by**

- One context identifier, or none to read every active context
- Whether internet protocol version six addresses are reported compressed or in full

**Visible as**

- A line carrying context, bearer, access point name, address and mask, gateway and servers
- An empty server field, which is a network decision rather than a modem fault
- A bearer identifier that changes between activations of the same context

> Comparing the defined context with the dynamic one is the fastest test of a policy mismatch. What was requested and what the subscription allowed sit in the same two lines, and they are different fields in different commands.

### Sending a short message in text mode

`at.sms-text-mode` · standardised

Sends a message whose body the terminal equipment writes as text, with the destination on the first line and the body ended by an escape character. Chooses the encoding, the service centre and the segmentation itself, which is convenient and hides three decisions at once.

**Specification**

- 3GPP TS 27.005 vj00, clause 3.2.3
- 3GPP TS 27.005 vj00, clause 3.5.1

**Decided by**

- The message format selection, text or protocol description unit
- The service centre address, when it is not the one on the card
- The first octet and the validity period applied to the submission

**Visible as**

- A continuation prompt, then the message reference after the escape character
- A failure result carrying a cause when the destination is not accepted
- A body that arrives truncated because the encoding changed under it

> Text mode hides the encoding decision, so a body with one character outside the default alphabet becomes two byte characters and halves the payload. A test that counts characters rather than octets gets this wrong on the one message that matters.

### Sending a short message as a protocol description unit

`at.sms-pdu-mode` · standardised

Sends a unit the terminal equipment has built, so that the terminal controls the service centre, the encoding, the concatenation header and the validity period. Reads arriving messages back as octets rather than as text, which is the only form in which the contents are known.

**Specification**

- 3GPP TS 27.005 vj00, clause 4
- 3GPP TS 27.005 vj00, clause 4.3

**Decided by**

- The message format selection set to the description unit mode
- The length of the unit in octets, given before the body
- Whether the read command returns the whole unit or only the body

**Visible as**

- A length, then the unit as hexadecimal, then the message reference
- A read answer with a length and a hexadecimal string
- A long message arriving as several units, each carrying a concatenation header

> This is the only mode in which a test knows what octets went on the air. Conformance and interoperability work therefore happens here, and text mode is used for convenience, which is why a fault found in one mode often does not reproduce in the other.

### Announcing an arriving message

`at.sms-indication` · standardised

Decides whether an arriving message is announced to the terminal equipment as an index, delivered whole, stored silently, or forwarded to another interface. The default stores silently, which is right for a handset with its own user interface and wrong for a modem with none.

**Specification**

- 3GPP TS 27.005 vj00, clause 3.4.1

**Decided by**

- The indication mode, which decides whether anything is announced at all
- Which announcements apply to delivered messages, cell broadcast and status reports
- What to do with messages already buffered when the setting changes

**Visible as**

- An index announcement followed by a read that returns the message
- No announcement at all, with the message readable only by listing the storage
- A status report announced in its own form rather than as a message

> A device that appears to lose messages is usually one whose terminal equipment never set this command. The messages sit in the card unannounced, and polling hides the fault until the storage fills and new ones are refused.

### Supplementary services from a device with no handset

`at.supplementary-services` · standardised

Provisions and interrogates call forwarding, line identification presentation and restriction, call waiting and the closed user group, using the same operations the network's own provisioning uses. On a modem with no handset these commands are the only way to set a rule the subscriber already owns.

**Specification**

- 3GPP TS 27.007 vk00, clause 7.11
- 3GPP TS 27.007 vk00, clause 7.6

**Decided by**

- The forwarding reason: unconditional, busy, no reply, not reachable, or all conditional reasons
- The operation: erase, set, interrogate, register or activate
- The bearer class the rule applies to, voice or data or both

**Visible as**

- An interrogation answer carrying the rule and the number it forwards to
- An error when the subscription has no such service
- A rule that survives the device being switched off, because the network holds it

> The rule lives in the network, so setting it and reading it back proves the subscription and not the device. The device only has to pass the request on unchanged, which is why this is one of the few surfaces where a modem can be correct and still useless.

### Positioning over the command interface

`at.positioning` · standardised

Starts and reports a positioning session, carrying the method the device may use, the assistance data allowed and the measurements or the fix itself. Uses a structured payload rather than a formatted line, which keeps the command stable as positioning methods are added.

**Specification**

- 3GPP TS 27.007 vk00, clause 8.55
- 3GPP TS 27.007 vk00, clause 8.56

**Decided by**

- The positioning method: unassisted or assisted satellite, or a terrestrial method
- Whether network assistance may be used, which needs a working data connection
- The report interval and the measurements requested

**Visible as**

- A continuation prompt, the payload, then a result code
- A reporting line carrying the payload in structured form
- An error rather than a position when no fix is possible indoors

> Few modems implement this command, and most embedded modules expose a vendor command that returns a plain fix instead. A positioning test written against the standard command may therefore be testing a vendor surface that the standard never described.

### Taking over the toolkit session

`at.usat-control` · standardised

Lets the terminal equipment drive the toolkit session itself: download a terminal profile, activate it, send a terminal response, send an envelope. A test harness uses this to exercise a card's proactive commands without a handset stack standing between them.

**Specification**

- 3GPP TS 27.007 vk00, clause 12.2.3
- 3GPP TS 27.007 vk00, clause 12.2.5
- 3GPP TS 31.111 vj40, clause 4.17

**Decided by**

- Whether a profile is downloaded at start up, and whether the terminal equipment is told about the session
- Whether the modem or the terminal equipment answers the card once a profile is active

**Visible as**

- A profile downloaded and confirmed, then the profile bytes
- A terminal response sent with its length, followed by the next command from the card
- A card that stops issuing commands because no response was sent

> Without this control the modem answers the card itself and the terminal equipment sees only the outcome. A test that needs to see the proactive command has to take the session over first, and taking it over changes what the rest of the device sees.

### Test mode for conformance

`at.test-mode` · standardised

Puts the device into the test mode a conformance test set drives, and closes the test loop that returns what the set transmitted instead of carrying user traffic. Without it a test set cannot measure a receiver or a transmitter at all, which makes this the entry point to every radio campaign.

**Specification**

- 3GPP TS 27.007 vk00, clause 15.2
- 3GPP TS 27.007 vk00, clause 15.3

**Decided by**

- The test mode state, and the loop mode, of which only one is reachable over this interface
- The direction and the format of the data the loop returns
- Whether packet counters are reported alongside the looped data

**Visible as**

- A read answer showing test mode active and the loop mode in force
- Looped data with a packet counter in the report
- A device left in test mode that registers and carries no data

> Only one loop mode is reachable over the command interface; the others are set by the signalling procedures the test set uses. The command alone therefore does not cover a radio campaign, and a bench that assumes it does will pass devices it has never actually measured.

### The secured packet the card receives

`dm.secured-packet` · standardised

Carries a command packet to the card without reading it. The security indicator, the ciphering and checksum keys and the counter all belong to a security domain on the card, and the only decision the modem makes is which transport the packet arrives on.

**Specification**

- ETSI TS 102 225 v19.0.0, clause 5.1.1
- ETSI TS 102 225 v19.0.0, clause 5.1.4
- 3GPP TS 31.115 vj00, clause 4.1

**Decided by**

- Nothing at the modem: the security indicator inside the packet decides ciphering, checksum and counter use
- Which key set the card holds for the sending entity, established when the application was installed
- The transport the packet arrives on: a short message, an unstructured session, or a data channel

**Visible as**

- A short message carrying a header for the card, routed to the card and not to the terminal equipment
- A counter refused as a replay, answered with an error status rather than a result
- A response packet sent back through the same transport

> The counter is the whole defence against replay: it only increases, and once it reaches its maximum the card blocks it. A management platform that resends an old packet gets a refusal that looks like a corrupt message and is actually a correctly rejected replay.

### The transports a card can be managed over

`dm.ota-bearer` · standardised

Provides whichever bearer the card asks for: a short message routed to the card, an unstructured session, a data channel the card opens itself, or a secure connection through the modem's own stack. The card's profile decides which of them it may use, so the modem's declaration is what makes remote management possible.

**Specification**

- ETSI TS 102 225 v19.0.0, clause 4.1
- ETSI TS 102 225 v19.0.0, clause 4.2
- ETSI TS 102 225 v19.0.0, clause 7

**Decided by**

- Which bearers the terminal profile declares, since the card will not ask for one the profile omitted
- The access point a data channel opens on, taken from the card's own provisioning rather than the device's
- Whether the modem permits a channel to open while the device is roaming

**Visible as**

- An open channel command followed by send data commands
- A secure request from the card carried as a data channel through the modem
- A bearer refused with a protocol error, which is a device fault reported in the card's vocabulary

> The card chooses a bearer from what the terminal profile said it supports. A modem that declares channels in its profile and then refuses to open one is a device fault that presents as a card fault, and the card gets the blame because it is the element that reported the error.

### Remote file management

`dm.remote-file-management` · standardised

Receives a command packet that edits the card's file system, which the card applies inside its security domain, and then acts on the refresh that follows. The modem never interprets the edits: its part is to carry the packet and to re-read what the card says has changed.

**Specification**

- ETSI TS 102 226 v19.0.0, clause 7.0
- ETSI TS 102 226 v19.0.0, clause 7.2

**Decided by**

- The application identifier that addresses the remote management application on the card
- The minimum security level the application requires, fixed when the application was installed
- Whether the card may chain several scripts into one command session

**Visible as**

- A file whose contents differ between two reads of the same identifier
- A refresh command arriving immediately after the update
- A response carrying an error status because the security level was not met

> The edit and the refresh are separate events. A card can be updated correctly and the device still behave as before, because the modem answered the refresh without re-reading the file, and from the network side that is indistinguishable from a failed update.

### Remote application management

`dm.remote-app-management` · standardised

Receives the commands that load, install, lock or delete an application on the card, which allocates card memory and registers the application in the card's own registry. As with file management the modem bears the traffic and honours the refresh that follows.

**Specification**

- ETSI TS 102 226 v19.0.0, clause 8.0
- ETSI TS 102 226 v19.0.0, clause 8.2.1.3
- ETSI TS 102 226 v19.0.0, clause 8.2.1.4

**Decided by**

- The card's free memory and its maximum package size, which decide whether an install can succeed at all
- The privileges the install requests, granted or refused by the security domain
- The key set installed with the application, which later management runs under

**Visible as**

- A menu entry appearing after a refresh, from an application that was not there before
- A new application identifier visible in the card's registry
- A load that succeeds and an install that fails, leaving the package on the card

> Load and install are two transactions. A failed install leaves the bytes on the card and the free memory smaller, so the retry can fail for a reason that has nothing to do with the application it is installing.

### Refresh and what the terminal does with it

`dm.refresh` · mandatory

On a refresh from the card, either reinitialises the application, re-reads the files whose contents changed, or resets the card entirely, then answers with a terminal response saying which. In the reset mode it sends no terminal response at all, because the reset is the answer.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.4.7

**Decided by**

- Which refresh modes the terminal profile declares: file change notification, application reset, card reset
- Whether the modem caches card files at all, which decides whether a notification changes anything
- Whether a named application is the one currently selected, since naming an inactive one changes the response

**Visible as**

- A proactive command carrying a refresh mode and a list of changed files
- A terminal response reporting that the named application was not active
- A card session restart with no terminal response, in the reset mode

> The mode matters more than the command. A file change notification tells the terminal what changed but licences it to do nothing if it keeps no cached copy, which is why a correct update can leave a device behaving exactly as it did before.

### The terminal profile as a declaration of capability

`dm.terminal-profile` · mandatory

Sends its terminal profile at the start of a card session, declaring what it can do: refresh modes, data channels, menu handling, call control, event downloads and the display parameters. The card then sends only the commands the profile claimed, which makes the profile the contract for everything that follows.

**Specification**

- 3GPP TS 31.111 vj40, clause 5.2
- ETSI TS 102 223 v18.3.0, clause 5.2

**Decided by**

- Which capability bits the modem sets, since a wrong bit either invites a command it cannot run or withholds one it can
- Display parameters: characters across and down, and whether text wraps or scrolls
- Whether the profile is sent by the modem or by the terminal equipment after a takeover

**Visible as**

- The profile octets on the wire before any other toolkit traffic
- A card that never offers a menu because the profile cleared the menu bit
- A card that sends text longer than the declared display width

> The profile is a promise in both directions. A card that sends an undeclared command is a card fault, and a terminal that declares a capability it has not implemented is the more common fault, because the declaration is cheap and the implementation is not.

### Replacing the embedded operating system in the field

`dm.euicc-os-update` · optional

Allows the operating system of an embedded card to be replaced while the device is deployed, under a secure mechanism the card manufacturer defines; the modem only powers the card and loses it for the duration. Afterwards the card must report a new version and must still be compliant.

**Specification**

- GSMA SGP.22 v3.1, clause 2.4.13
- GSMA SGP.02 v4.2, clause 2.2.6

**Decided by**

- Whether the manufacturer declares update support, which in the machine to machine case is a property in the card's own information
- Nothing at the device: both specifications leave the mechanism out of scope

**Visible as**

- A different firmware version in the card information after the update
- A card that the modem cannot see while the update runs
- A refreshed platform version recorded by the subscription manager, and a compliance record to match

> Both documents specify the outcome and refuse to specify the mechanism: a secure update, a new version, and unchanged compliance. That makes an operating system update a contractual matter between manufacturer and operator, and the only observable fact from the device is that the version changed.

### Association with a management server

`dm.eim-configuration` · standardised

Holds, on the embedded card, the configuration of the server that manages it: identity, public key or certificate and an anti replay counter. Accepts additions, deletions and updates only as signed packages once a server is associated, and before that accepts unsigned configuration from the local agent.

**Specification**

- GSMA SGP.32 v1.3, clause 2.10
- GSMA SGP.32 v1.3, clause 5.9.18

**Decided by**

- Whether the card already has an associated server, which decides whether unsigned configuration is still accepted
- The list of associated identities and the counter held for each
- Whether the last associated server was deleted, which reopens the initial association

**Visible as**

- A list of configured servers returned with a counter for each
- An unsigned configuration rejected once an association exists
- An initial association accepted again only after the last one is deleted

> The transition runs one way. Before the first association the card accepts unsigned configuration from the local agent, and after it only signed packages count, so a device that never receives that first association can afterwards be configured only from the device itself.

### Test profiles and device test mode

`dm.test-profile` · standardised

Accepts a profile whose class is test, recognises the low entropy keys or the test algorithm as the marker, and enters a device test mode in which test profiles are visible to the user. Restores the operational profile when the test profile is disabled.

**Specification**

- GSMA SGP.22 v3.1, clause 2.4.5.3

**Decided by**

- The profile class in the metadata, which is what makes a profile a test profile
- The key value or algorithm that marks it, chosen so that a live network would never authenticate it
- Whether a test profile was preloaded on the card, in which case it must satisfy the same conditions

**Visible as**

- A test profile listed in the interface while the device is in test mode
- The operational profile re-enabled when the test profile is disabled
- No notification generated for the enabling or disabling of a test profile

> This is the one place where the specification defines how a device is put into a test state from the subscription side. A refurbishment bench uses it to get a device onto a test network without swapping anything, and the absence of notifications is deliberate so that the switch leaves no trace upstream.

### Applicability rules for a certification campaign

`conf.rsp-test-rules` · standardised

Declares which optional features it supports, and the optional features table turns that declaration into the set of tests that apply to it. A product that claims less is tested on less, which is a legitimate outcome of the process and not a failure.

**Specification**

- GSMA SGP.23 v1.16, clause 2.1
- GSMA SGP.23 v1.16, clause 2.1.3

**Decided by**

- The optional features table for the product type, which differs between a card, a device and a server
- The applicability expressions, which decide per test whether it is mandatory, conditional or not applicable
- The conditional expressions themselves, which are what a reviewer disputes when a report is challenged

**Visible as**

- A report listing each test as run or skipped, with the expression behind the skip
- A feature claimed in the table that no test exercises
- A test marked not applicable on a product that implements the feature it covers

> This is where a compliance report can be true and useless at once: everything that ran passed, and the interesting half of the specification was never applicable. Reading the claim table matters more than reading the results.

### Interface compliance tests for the card and the local agent

`conf.rsp-interface` · standardised

Answers each interface function with the response and status word the specification defines, starting from the answer to reset and the selection of the issuer security domain, then the functions the local agent uses. The test drives one function at a time, so a failure names the function rather than the product.

**Specification**

- GSMA SGP.23 v1.16, clause 4
- GSMA SGP.23 v1.16, clause 4.2.1

**Decided by**

- Which interfaces the product implements, since a card is tested on the local interface and a server on the remote ones
- The certificate set the test uses, which decides whether authentication can start at all
- The card's own reported version, which selects the test revision

**Visible as**

- An answer to reset followed by a successful selection of the issuer security domain
- Test case names built from the interface and the function they exercise
- A status word the specification does not allow, which fails the case whatever the data says

> Because the cases are per function, they localise a fault precisely. A failing download preparation next to a passing information request says the card is alive and the session layer is not, which no end to end test would tell you.

### Behaviour and procedure tests

`conf.rsp-behaviour` · standardised

Runs a procedure end to end rather than one function: download and install, enable, disable, delete, and the notifications each step produces. Keeps state across the sequence, which is exactly what separates these cases from the interface ones.

**Specification**

- GSMA SGP.23 v1.16, clause 5

**Decided by**

- Which procedures apply to the product, since a device cannot run the server side of a download
- The test profile and the test network the procedure runs against
- The starting state of the card, which decides whether a case can be re-run without a reset

**Visible as**

- A notification reaching the server for each state change, in order
- A profile left installed when the enabling step failed
- A rollback after a failed install, visible as the profile absent from the list

> State is the subject, and most real failures are state failures: the profile installed, the enable timed out, and the card now holds a profile the server believes is active. The case passes on a fresh card and fails on the second run, which is why the test environment stipulates its starting state.

### Certification through industry schemes

`conf.compliance-scheme` · standardised

Earns a compliance reference from an industry scheme rather than from the specification itself. A consumer card or device is judged compliant when a valid, product specific certification from one of the partner schemes names it, and the tests behind that reference are the ones in the test specification.

**Specification**

- GSMA SGP.24 v3.2.1, clause 4.3.1

**Decided by**

- Which scheme certifies the product, and whether the certificate covers the subscription function alone or the whole device
- Whether the product type may instead use a vendor test plan, which the process allows only for the subscription servers
- The product identity the certificate names, since the reference is product specific and does not carry over

**Visible as**

- A certificate reference quoted in the compliance declaration
- A certificate that lapses when the product changes
- A re-test after an operating system update, because compliance must survive it

> This is the only place in this corpus where the two mobile certification schemes are described, and the description concerns subscription function rather than radio. Their radio campaigns are defined in test specifications this corpus does not hold, so any claim here about radio certification would be unsourced.

### Certification of the machine to machine chain

`conf.m2m-certification` · standardised

Submits the card, the subscription manager and the secure routing element to certification before deployment, because the machine to machine architecture has no local agent to fall back on. The device is certified as part of the chain and not on its own.

**Specification**

- GSMA SGP.02 v4.2, clause 2.9

**Decided by**

- Which role the product plays, since a certificate is issued per role and not per vendor
- The specification revision the certificate is against, which is what a procurement check reads
- Whether the deployment changes an element after certification, which invalidates the reference

**Visible as**

- A certificate per role, quoted in the deployment documentation
- A download that fails at the first remote command when one element is not the certified build
- An update path that requires recertification of the card alone rather than the whole chain

> The certification covers elements the operator never owns. The practical consequence is that an element running something other than the certified build is a different product, and the failure arrives at the first command rather than as a gradual degradation, which makes it easy to attribute and hard to work around in the field.
