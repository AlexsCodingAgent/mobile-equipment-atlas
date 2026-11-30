# Card Application Toolkit

What the card can ask the equipment to do, and what the equipment must do with the answer. The toolkit is the oldest part of the ecosystem that is still load bearing: menus, text, calls, timers, and above all the bearer independent protocol channels a card uses to reach a server with no help from the modem.

38 entries. Generated from `catalogue/15-cat-toolkit.yaml`; edit that file, not this page.

## Contents

- [TERMINAL PROFILE, the equipment's declaration of what it can do](#terminal-profile-the-equipments-declaration-of-what-it-can-do)
- [Status polling and POLL INTERVAL](#status-polling-and-poll-interval)
- [DISPLAY TEXT](#display-text)
- [GET INKEY](#get-inkey)
- [GET INPUT](#get-input)
- [MORE TIME](#more-time)
- [PLAY TONE](#play-tone)
- [SET UP MENU](#set-up-menu)
- [SELECT ITEM](#select-item)
- [SEND SHORT MESSAGE](#send-short-message)
- [SET UP CALL](#set-up-call)
- [REFRESH](#refresh)
- [PROVIDE LOCAL INFORMATION](#provide-local-information)
- [SET UP EVENT LIST](#set-up-event-list)
- [PERFORM CARD APDU](#perform-card-apdu)
- [POWER OFF CARD and POWER ON CARD](#power-off-card-and-power-on-card)
- [GET READER STATUS](#get-reader-status)
- [TIMER MANAGEMENT](#timer-management)
- [SET UP IDLE MODE TEXT](#set-up-idle-mode-text)
- [RUN AT COMMAND](#run-at-command)
- [SEND DTMF](#send-dtmf)
- [LANGUAGE NOTIFICATION](#language-notification)
- [LAUNCH BROWSER](#launch-browser)
- [OPEN CHANNEL, the bearer independent protocol](#open-channel-the-bearer-independent-protocol)
- [CLOSE CHANNEL](#close-channel)
- [RECEIVE DATA](#receive-data)
- [SEND DATA](#send-data)
- [GET CHANNEL STATUS](#get-channel-status)
- [SERVICE SEARCH and DECLARE SERVICE](#service-search-and-declare-service)
- [MT call event](#mt-call-event)
- [Call connected and call disconnected events](#call-connected-and-call-disconnected-events)
- [Location status event](#location-status-event)
- [Data available event](#data-available-event)
- [Channel status event](#channel-status-event)
- [Access technology change event](#access-technology-change-event)
- [Timer expiration event](#timer-expiration-event)
- [User activity event](#user-activity-event)
- [Browser termination event](#browser-termination-event)

### TERMINAL PROFILE, the equipment's declaration of what it can do

`cat.terminal-profile` · mandatory

Sends a bitmap to the card saying which toolkit facilities it supports: profile download, menu, display, input, tones, calls, short messages, USSD, bearer independent protocol, event driving and the rest. Sent once per card session, after TERMINAL CAPABILITY and before the card may raise anything.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 5.2

**Decided by**

- One bit per facility, so a device that does not support BIP says so rather than accepting a channel it will drop
- Service n 72 in the USIM can require a second profile after activation

**Visible as**

- 80 10 00 00 lgth <bitmap> answered 9000
- A card that offers no menus at all, which is the usual consequence of a profile that declares nothing

See also `card.terminal-capability`.

### Status polling and POLL INTERVAL

`cat.polling` · mandatory

Polls the card for pending commands, at an interval it proposes and the card accepts, modifies or rejects. Between polls the equipment must still honour a poll interval the card negotiated, and must not poll when the card has said POLLING OFF.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.6
- ETSI TS 102 223 v18.3.0, clause 6.6.14

**Decided by**

- Proposed interval in seconds, and whether polling is enabled at all
- Whether polling continues while a call or a data session is active

**Visible as**

- STATUS answered 91 xx when the card has something
- Long gaps in a capture that match the negotiated interval, not the device's own loop

### DISPLAY TEXT

`cat.display-text` · standardised

Shows the text the card asked for, in the priority and for the duration the command gives, and reports back whether the user cleared it, timed out, or went back. High priority text must interrupt what is on screen; normal priority may wait for a free moment.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.1

**Decided by**

- Which screen region the text uses, and whether the card may overwrite an active application

**Visible as**

- Text on the handset, and a TERMINAL RESPONSE with the "user cleared" or "timeout" result

### GET INKEY

`cat.get-inkey` · standardised

Asks for a single character, digits only or any character, with an optional help string, and returns the character or the reason there is none.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.2

**Visible as**

- A one character prompt, then a TERMINAL RESPONSE carrying one byte or a "back" result

See also `cat.get-input`.

### GET INPUT

`cat.get-input` · standardised

Asks for a string, with a minimum and maximum length, an echo policy for masked entry, and a default. The equipment must enforce the length itself rather than letting the card receive a string it cannot parse.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.3

**Decided by**

- Whether the entry is masked, and the alphabet offered to the user

**Visible as**

- A text entry field, then a TERMINAL RESPONSE with the string and its encoding

> A masked GET INPUT is how a card collects a PIN, and a device that logs the response has logged a secret.

### MORE TIME

`cat.more-time` · standardised

Extends the time a command may take when the card is slow, which keeps a long operation from being abandoned because the equipment's timer expired first.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.4

**Visible as**

- A command that stays on screen past its original duration

### PLAY TONE

`cat.play-tone` · standardised

Plays a tone, general or specific, for the duration asked, while the card waits. Silence is a valid implementation of the general tone on a device with no buzzer, but the terminal response still has to say what happened.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.5

**Visible as**

- An audible tone, or an immediate terminal response on a device with none

### SET UP MENU

`cat.set-up-menu` · standardised

Builds the card's menu, with item identifiers, labels and icons, and replaces or removes it when told. The equipment must keep the identifiers stable so that a later SELECT ITEM can name one.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.7

**Decided by**

- Where the menu lives in the device's own UI, and whether items may be nested

**Visible as**

- A menu entry in the handset that disappears when the card sends an empty menu

See also `cat.select-item`.

### SELECT ITEM

`cat.select-item` · standardised

Shows a list, collects the chosen identifier and returns it, along with a help indication when the user asked for one rather than making a choice.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.8

**Visible as**

- A list of items, then a TERMINAL RESPONSE carrying the item identifier or a help result

### SEND SHORT MESSAGE

`cat.send-short-message` · standardised

Sends a short message the card composed, to the destination the card named or to one the user chooses, and reports the network's answer. The card may also ask for a packing it prefers.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.9

**Decided by**

- Whether the equipment may add its own service centre address

**Visible as**

- An SMS on the network that the user never typed

See also `services.sms-submit`.

### SET UP CALL

`cat.set-up-call` · standardised

Places a call, with a confirmation phase the user can refuse, and reports whether the call connected, was rejected by the user, or failed. The card supplies the number; the equipment decides whether it is allowed to dial it.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.12

**Visible as**

- A dial dialogue the user did not start, then a call in progress
- A terminal response saying the user rejected it, which is the common outcome for unknown numbers

### REFRESH

`cat.refresh` · mandatory

Restarts the parts of the card the card asked to be restarted: the whole card, a file, an application, or a session. The equipment must re-initiate the card session afterwards, which means TERMINAL CAPABILITY and TERMINAL PROFILE again, and must reselect what it had selected.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.13

**Decided by**

- Which refresh qualifier the device supports, and whether it can refresh without a full modem restart

**Visible as**

- A REFRESH proative command, then a new ATR and a new profile download
- The USIM application identifier unchanged before and after

> The most common defect in a terminal implementation is treating REFRESH as a hint. It is an instruction, and the card will keep asking until the session is actually restarted.

### PROVIDE LOCAL INFORMATION

`cat.provide-local-information` · mandatory

Answers questions about where the equipment is and what it is: location information with a mobile country code, network measurement results, date and time with a time zone, language, access technology, battery state, and the international mobile equipment identity.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.15

**Decided by**

- Which location it reports when the modem has no registration, and whether it may answer with an unknown value
- Whether it reports measurement results at all when it has no radio

**Visible as**

- A terminal response with the location information object and the access technology
- An equipment that claims normal service with no network behind it, which is a lie a card can act on

See also `cat.location-status-event`.

### SET UP EVENT LIST

`cat.set-up-event-list` · standardised

Receives the list of events the card wants told about, and thereafter reports only those, as EVENT DOWNLOAD envelopes. An empty list means the card wants nothing.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.16

**Visible as**

- A SET UP EVENT LIST proactive command, then ENVELOPE commands carrying only the subscribed events

> The list is sent by the card, never by the equipment. A terminal that reports every event regardless is telling the card more than it asked for, which is usually harmless and occasionally a privacy problem.

### PERFORM CARD APDU

`cat.perform-card-apdu` · optional

Sends an application protocol data unit to a card other than the one that asked, through a reader the equipment controls, and returns the answer. This is how one application reaches another, and how a card reaches an identity module in a second slot.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.17

**Decided by**

- Which readers the device exposes, and whether it permits arbitrary APDUs across them

**Visible as**

- An APDU on a second card that the first card composed

### POWER OFF CARD and POWER ON CARD

`cat.power-off-card` · optional

Removes and restores power to a card the equipment is not otherwise using, so that the device can save the current a dormant second card would draw.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.18

**Visible as**

- The card's power state, and an ATR when it comes back

### GET READER STATUS

`cat.get-reader-status` · optional

Reports whether the readers the equipment has are idle, busy, or unavailable, so the card can choose a reader before sending an APDU to it.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.20

**Visible as**

- A terminal response listing readers and their states

### TIMER MANAGEMENT

`cat.timer-management` · standardised

Starts, stops and reads timers the card owns, with an identifier and a value in seconds or minutes. When a timer expires the equipment tells the card, if the card subscribed to the timer event.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.21

**Decided by**

- Timer resolution and the maximum duration the device supports

**Visible as**

- A timer expiry envelope after the interval the card asked for

See also `cat.timer-expiration-event`.

### SET UP IDLE MODE TEXT

`cat.idle-mode-text` · standardised

Puts the card's text on the idle screen, which is the operator name fallback on a device with no network.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.22

**Visible as**

- Text on the standby screen that comes from the card and not from the network

### RUN AT COMMAND

`cat.run-at-command` · optional

Runs an attention command the card supplies and returns its result, which lets a card inspect or change modem behaviour. A device that does not declare it in the terminal profile must refuse the command rather than execute it silently.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.23

**Decided by**

- Whether the modem's AT surface is exposed at all, and which commands are permitted

**Visible as**

- An AT command on the modem's own interface that the user did not send

> This is a privilege boundary disguised as a toolkit command. A card that can run AT commands can change radio state, and the terminal profile bit is the only thing that says whether it may.

### SEND DTMF

`cat.send-dtmf` · standardised

Sends dual tone digits on an established call, which is how a card drives an interactive voice response system.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.24

**Visible as**

- DTMF tones on the uplink of a live call

### LANGUAGE NOTIFICATION

`cat.language-notification` · standardised

Tells the card which language the user selected, so the card can send its own text in that language.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.25

**Visible as**

- A language selection event and a terminal response naming the language

### LAUNCH BROWSER

`cat.launch-browser` · standardised

Opens a uniform resource locator in the device's browser, with a bearer the card may choose, which is how a menu item becomes a web page without the card running a channel itself.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.26

**Visible as**

- A browser opening on a device the user did not touch, and a browser termination event afterwards

### OPEN CHANNEL, the bearer independent protocol

`cat.open-channel` · standardised

Opens a data channel for the card: the equipment provides the socket, the card provides the address, port and protocol. The device must resolve a name, choose the bearer, and report the buffer sizes the card may rely on.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.27

**Decided by**

- Which bearers are offered, and whether packet data over the modem's own context is one of them
- The buffer sizes advertised, which bound the card's own framing

**Visible as**

- A channel opened to an address, and a socket in the device's own connection table
- A card that names a host name instead of an address, which requires the device to resolve it

See also `cat.send-data`, `cat.receive-data`, `cat.close-channel`.

### CLOSE CHANNEL

`cat.close-channel` · standardised

Closes a channel the card names, and frees the socket the equipment was holding for it. A device must close the channel when the card asks even if the socket is still busy.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.28

**Visible as**

- A channel number that stops appearing in later commands

### RECEIVE DATA

`cat.receive-data` · standardised

Delivers bytes from the network to the card, up to the requested length, and tells the card how much remains. The card then knows whether to ask again.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.29

**Decided by**

- Whether the equipment buffers a whole response or streams it in the sizes the card asks for

**Visible as**

- Chunked terminal responses where each carries the remaining byte count

### SEND DATA

`cat.send-data` · standardised

Sends bytes the card supplies to the other end of an open channel, in order, and reports how many were accepted. A partial send is a real answer and the card will retry the remainder.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.30

**Visible as**

- Uplink bytes on the socket that exactly match the card's payload
- A terminal response with the number of bytes actually sent

### GET CHANNEL STATUS

`cat.get-channel-status` · standardised

Reports the state of a channel: open or closed, how many bytes are waiting, and whether the link is still there. This is how a card polls a channel without asking for data.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.31

**Visible as**

- A channel status object with the remaining byte count

### SERVICE SEARCH and DECLARE SERVICE

`cat.service-search` · optional

Lets the card find and declare services offered by other cards or by the device itself, which is how a toolkit takes advantage of an application that is not in its own card.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 6.6.32
- ETSI TS 102 223 v18.3.0, clause 6.6.34

**Visible as**

- A service table in the terminal response, and a declared service visible to another card

### MT call event

`cat.mt-call-event` · standardised

Tells the card that a call is arriving, before the equipment presents it, so the card can decide whether to accept, reject or replace it with its own handling.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.1

**Visible as**

- An envelope carrying the calling number before the phone rings

See also `cat.set-up-event-list`.

### Call connected and call disconnected events

`cat.call-connected-event` · standardised

Reports the transitions of a call the card asked about, including the cause when a call fails, so the card can log or react without polling the device.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.2
- ETSI TS 102 223 v18.3.0, clause 7.5.3

**Visible as**

- Two envelopes around a call, one at answer and one at release

### Location status event

`cat.location-status-event` · standardised

Tells the card where the device is and what the service state is, which is the event an applet waits for before it tries to reach a server. The equipment supplies the mobile country code, the location area or tracking area, the cell identity and the access technology.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.4

**Decided by**

- Whether the equipment reads the last known location from the card or reports only what the modem has
- What it says when there is no registration at all

**Visible as**

- An envelope with the location information object, a service state byte and the technology
- An applet that opens a channel moments later, which is the whole point of the event

See also `cat.provide-local-information`.

### Data available event

`cat.data-available-event` · standardised

Tells the card that bytes have arrived on a channel, with the channel number and the count, so the card can issue RECEIVE DATA. Sent when the card has not asked to be told about channel status instead.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.10

**Visible as**

- An envelope with the channel number and the byte count, followed by RECEIVE DATA

> A data available event for a channel that is not open, or for a channel with nothing waiting, is an event about nothing: the card is entitled to accept it and do nothing.

### Channel status event

`cat.channel-status-event` · standardised

Reports that a channel changed state: closed by the far end, or with data waiting. It is the alternative to the data available event and the card chooses which it wants.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.11

**Visible as**

- An envelope naming the channel and its new state

### Access technology change event

`cat.access-technology-event` · standardised

Reports that the radio access technology changed, which a card uses to decide whether a channel it wants is worth opening.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.12

**Visible as**

- An envelope with the new technology after a reselection

### Timer expiration event

`cat.timer-expiration-event` · standardised

Reports that a timer the card started has expired, naming the timer and its value, which is how a card runs something on a schedule without polling.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.5

**Visible as**

- An envelope roughly one timer duration after the TIMER MANAGEMENT that started it

See also `cat.timer-management`.

### User activity event

`cat.user-activity-event` · standardised

Reports that the user did something, so an idle screen application knows when to redraw or when to stop asking for attention.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.5

**Visible as**

- An envelope after a key press

> This clause number is shared with the timer event in the table of contents of the release read here, so the entry cites the clause the document contains and the reader should check which event the running text defines.

### Browser termination event

`cat.browser-termination-event` · standardised

Reports that the browser the card launched has closed, with a cause, so the card can return its user to where they were.

**Specification**

- ETSI TS 102 223 v18.3.0, clause 7.5.9

**Visible as**

- An envelope after the browser closes, with a cause code
