# USIM, ISIM and eUICC

What the equipment reads from and writes to the subscriber applications: the identity files, the service tables that gate every optional feature, the PLMN selector lists that decide where the device camps, the 5GS files that carry the concealed identifier and the steering policies, and the eUICC side where ISD-R, profiles and the eIM replace the single subscription on a plastic card.

48 entries. Generated from `catalogue/20-usim-euicc.yaml`; edit that file, not this page.

## Contents

- [ICCID](#iccid)
- [IMSI](#imsi)
- [Administrative data and MNC length](#administrative-data-and-mnc-length)
- [USIM service table](#usim-service-table)
- [Enabled services table](#enabled-services-table)
- [Service provider name](#service-provider-name)
- [User controlled PLMN selector with access technology](#user-controlled-plmn-selector-with-access-technology)
- [Operator controlled PLMN selector with access technology](#operator-controlled-plmn-selector-with-access-technology)
- [HPLMN selector with access technology](#hplmn-selector-with-access-technology)
- [Forbidden PLMN list](#forbidden-plmn-list)
- [Equivalent HPLMN list](#equivalent-hplmn-list)
- [PLMN network name](#plmn-network-name)
- [Operator PLMN list](#operator-plmn-list)
- [Service provider display information](#service-provider-display-information)
- [Location information for circuit switched service](#location-information-for-circuit-switched-service)
- [Packet switched location information](#packet-switched-location-information)
- [EPS location information](#eps-location-information)
- [USIM initialisation order](#usim-initialisation-order)
- [AUTHENTICATE in a 3G, EPS or 5G context](#authenticate-in-a-3g-eps-or-5g-context)
- [5G key hierarchy from an authentication run](#5g-key-hierarchy-from-an-authentication-run)
- [GET IDENTITY and SUCI calculation on the card](#get-identity-and-suci-calculation-on-the-card)
- [PIN state at application selection](#pin-state-at-application-selection)
- [UNBLOCK PIN and the unblock counter](#unblock-pin-and-the-unblock-counter)
- [5GS location information for 3GPP access](#5gs-location-information-for-3gpp-access)
- [5GS NAS security context for 3GPP access](#5gs-nas-security-context-for-3gpp-access)
- [5G authentication keys](#5g-authentication-keys)
- [Unified access control access identities](#unified-access-control-access-identities)
- [SUCI calculation information](#suci-calculation-information)
- [5GS operator PLMN list](#5gs-operator-plmn-list)
- [SUPI as a network access identifier](#supi-as-a-network-access-identifier)
- [Routing indicator](#routing-indicator)
- [UE route selection policy](#ue-route-selection-policy)
- [ISIM private user identity](#isim-private-user-identity)
- [ISIM public user identity](#isim-public-user-identity)
- [ISD-R as the only entry point to the eUICC](#isd-r-as-the-only-entry-point-to-the-euicc)
- [Selecting the issuer security domain root](#selecting-the-issuer-security-domain-root)
- [The ES10 transport command](#the-es10-transport-command)
- [Declaring the local profile assistant to the card](#declaring-the-local-profile-assistant-to-the-card)
- [Listing installed profiles](#listing-installed-profiles)
- [Enabling a profile](#enabling-a-profile)
- [Disabling a profile](#disabling-a-profile)
- [Pending notifications and their sequence number](#pending-notifications-and-their-sequence-number)
- [Profile policy rules](#profile-policy-rules)
- [IPAd and IPAe, and which side runs the assistant](#ipad-and-ipae-and-which-side-runs-the-assistant)
- [IPA capabilities sent to the eIM](#ipa-capabilities-sent-to-the-eim)
- [eIM configuration data on the card](#eim-configuration-data-on-the-card)
- [Fetching and executing an eUICC package](#fetching-and-executing-an-euicc-package)
- [Delivering notifications to the eIM](#delivering-notifications-to-the-eim)

### ICCID

`usim.iccid` · mandatory

Reads EF_ICCID under the master file and treats the ten byte identification number as the identity of the card. It matches the number against the subscription it expects, shows it to the user, and on an eUICC uses it to address the profile it wants to enable. The file is readable without a PIN and the equipment never writes it.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 13.2

**Decided by**

- Whether the ICCID is read at activation or only when a menu asks for it
- The screen or AT interface that displays the card identity

**Visible as**

- 00 B0 00 00 0A answered with ten BCD octets after selecting 3F00
- An ICCID in a settings screen that matches the number printed on the card

> The number is BCD, left justified and padded with F, so an odd count of digits ends in a half filled byte. The ICCID identifies the card, and on an eUICC it identifies one profile, not the device and not the subscription on its own.

### IMSI

`usim.imsi` · mandatory

Reads EF_IMSI, takes the length from the first byte, and unpacks the remaining octets as nibble swapped BCD to rebuild the fifteen digit identity. The MCC and MNC go to PLMN selection and the MSIN goes to the registration request.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.2

**Decided by**

- The MNC length the equipment assumes when EF_AD is not read first

**Visible as**

- 00 B0 00 00 09 on 6F07 answered with 08 and eight octets of packed digits
- 6A82 on SELECT 6F07 when the card hides the file because service 130 is available

See also `usim.ad-mnc-length`, `usim.supi-nai`.

> The read needs the PIN. Unused nibbles are set to F, so a short IMSI and a long one differ only in how many trailing F digits the equipment strips.

### Administrative data and MNC length

`usim.ad-mnc-length` · mandatory

Reads the four mandatory bytes of EF_AD to learn the mode the card was issued in and how many digits the MNC occupies in the IMSI. It then splits the IMSI into MCC and MNC before it builds a PLMN identity, and it treats type approval, cell test and maintenance modes as a signal that this is not a subscriber card.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.18

**Decided by**

- Byte 1 operation mode, one of normal, type approval, maintenance or cell test
- Byte 4 MNC length in digits, normally two or three

**Visible as**

- 6FAD read of four bytes, for example 00 00 00 02
- A device that registers on the wrong PLMN because it read a two digit MNC as three

See also `usim.imsi`.

> The MNC length is one byte and no more. A card that declares two digits for a three digit network sends the equipment looking for a PLMN that does not exist, and the fault looks like a radio problem.

### USIM service table

`usim.ust` · mandatory

Reads EF_UST before it uses any optional service and treats a zero bit as a service the card does not have. The table decides which files the equipment reads during start up, whether it offers FDN, whether it reads the 5GS files, and which of the many optional behaviours it may use at all.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.8

**Decided by**

- The services the equipment itself supports, which it intersects with the table
- Whether the equipment re-reads the table after a REFRESH

**Visible as**

- 6F38 read answered with a run of bytes whose bits map to service numbers
- A device that reads a 5GS file on a card with service 122 clear

See also `usim.est`, `usim.initialisation`.

> Service n sits in byte ((n-1) div 8) plus one, at bit ((n-1) mod 8) plus one, so the bits are not byte aligned and a service number above 128 needs a byte that older cards never had.

### Enabled services table

`usim.est` · optional

Reads EF_EST after the service table to find which of the listed services the subscriber has actually activated. A service that is available in EF_UST and clear in EF_EST is disabled, and the equipment must not use it.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.47

**Decided by**

- Whether the equipment honours FDN, BDN and APN control list from this table or from its own settings

**Visible as**

- 6F56 read, one bit per service, set meaning activated
- A handset that refuses mobile originated calls because the BDN bit is set

See also `usim.ust`.

> The file is present only when one of the services that needs it is available, so its absence means no service is gated rather than that every service is off.

### Service provider name

`usim.spn` · optional

Reads EF_SPN and shows the text it contains in place of the name the equipment would otherwise derive from the PLMN. The first byte is a display condition against the registered PLMN, so a card can ask for its name to appear at home and stay quiet while roaming.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.12

**Decided by**

- Whether the name is shown, and whether a graphic from EF_SPNI replaces it

**Visible as**

- 6F46 read of seventeen bytes, one of display condition and sixteen of name
- An idle screen name that differs from the network name in the equipment's own table

See also `usim.spdi`, `usim.pnn`.

> The name is either the SMS default alphabet or one of the UCS2 options from TS 31.101, and the equipment has to decide which before it displays anything. A card that stores UCS2 without the escape byte shows mojibake and looks corrupt.

### User controlled PLMN selector with access technology

`usim.plmnwact` · optional

Reads EF_PLMNwAcT as the user's priority list and applies it in automatic and manual selection. Each entry is three bytes of PLMN followed by a two byte bit map of the access technologies the equipment may use for that PLMN.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.5

**Decided by**

- The position of the list in the selection order, above or below the operator list
- Whether the equipment still scans unlisted PLMNs after the list is exhausted

**Visible as**

- 6F60 read of five bytes per entry, at least eight entries
- A device that skips the first entry because its access technology bit is clear

See also `usim.oplmnwact`, `usim.hplmnwact`.

> The access technology field is a bit map, not an index. A PLMN listed for one technology only is not tried on another even when it is the highest priority entry in the file.

### Operator controlled PLMN selector with access technology

`usim.oplmnwact` · optional

Reads EF_OPLMNwAcT as the operator's priority list and uses it where the user list has no match. The format is the same five byte entry, and the operator decides how many entries exist rather than the eight entry minimum of the user list.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.53

**Decided by**

- The point in the selection order at which the operator list is consulted

**Visible as**

- 6F61 read with five byte entries in priority order
- A roaming device that camps on the operator's partner network instead of the strongest cell

See also `usim.plmnwact`.

> The file is written by the operator and the equipment only reads it. A test that rewrites it to force a network is testing the equipment's write path, which no production handset uses.

### HPLMN selector with access technology

`usim.hplmnwact` · optional

Reads EF_HPLMNwAcT to learn which access technologies belong to the home PLMN, and uses it to decide how to search for the home network when it is not the registered one.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.54

**Decided by**

- Whether the equipment treats the access technology as a preference or as a filter

**Visible as**

- 6F62 read with one or more five byte entries
- A device that searches for home on one technology only and reports no service where another would work

See also `usim.ehplmn`.

> No priority is defined between the access technologies in an entry, so two handsets with the same card can behave differently and both be conformant.

### Forbidden PLMN list

`usim.fplmn` · mandatory

Reads EF_FPLMN during start up and avoids every PLMN in it. It also owns the write path: when the network rejects a location update with the cause PLMN not allowed, the equipment writes that PLMN into the file and shifts the existing entries down so that the oldest is lost.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.16

**Decided by**

- How many entries the file holds, which is at least four
- Whether the equipment also keeps a copy in its own non volatile memory

**Visible as**

- 6F7B written after a rejection, with the new PLMN and the old list shifted
- FF FF FF in a middle entry, which the equipment must skip rather than treat as the end

> The F in a middle position is the trap. An equipment that stops reading at the first FF FF FF loses every later entry and re-offers networks the card has already rejected.

### Equivalent HPLMN list

`usim.ehplmn` · optional

Reads EF_EHPLMN and treats every PLMN in it as home for selection, for the network name and for the roaming indicator. The list may repeat the HPLMN derived from the IMSI, and it overrides that derivation where the two disagree.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.84

**Decided by**

- Whether the equipment prefers the list or the IMSI when both exist

**Visible as**

- 6FD9 read as a run of three byte PLMN entries
- A device that shows the home name and no roaming indicator on a visiting network

See also `usim.hplmnwact`, `usim.spn`.

> An equivalent HPLMN that is also in the forbidden list is a contradiction the equipment has to resolve, and different implementations resolve it differently.

### PLMN network name

`usim.pnn` · optional

Reads EF_PNN records and uses the full and short names they hold in place of its own names for the registered PLMN, and in place of the name the network sends. It also offers those names in manual network selection.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.58

**Decided by**

- Whether the recorded name outranks the name received from the network

**Visible as**

- 6FC5 read record by record with tag 43 for the full name and 45 for the short one
- A network name in the selection list that the network itself never sent

See also `usim.opl`, `usim.spn`.

> The first record is the default name in the home PLMN when no operator PLMN list is present, which is why a card can show the right name at home and the wrong one abroad.

### Operator PLMN list

`usim.opl` · optional

Reads EF_OPL to map a location area or tracking area to a record in EF_PNN, so that one operator name covers a group of areas and a different name covers another. The wildcard digit D in an MCC or MNC digit lets one record match a range of networks.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.59

**Decided by**

- Whether the equipment matches on the tracking area as well as the location area

**Visible as**

- 6FC6 read with seven bytes of identity and one record number
- A name that changes as the device moves between areas of the same PLMN

See also `usim.pnn`.

> This file exists to provide exceptions, and an operator that provisions hundreds of entries lengthens every start up. The card specification says so in as many words.

### Service provider display information

`usim.spdi` · optional

Reads EF_SPDI to learn in which PLMNs the service provider name should be shown. The file is a tagged list of three byte PLMN entries, and the equipment shows the name from EF_SPN only for a PLMN on that list.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.66

**Decided by**

- Whether a missing file means no PLMN or every PLMN

**Visible as**

- 6FCD read with tag A3 wrapping tag 80 and a list of PLMNs
- The provider name appearing at home and the network name appearing abroad

See also `usim.spn`.

> A card that provisions the provider name but no display list still shows the name at home on some handsets because the display condition in EF_SPN is read first. The two files disagree more often than the specification suggests.

### Location information for circuit switched service

`usim.loci` · mandatory

Reads and writes EF_LOCI to keep the TMSI, the location area identity and the update status across power cycles. The equipment writes it after a successful location update so that the next attach can use the stored identity instead of the IMSI.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.17

**Decided by**

- Whether the update status is set to updated before or after the network confirms

**Visible as**

- 6F7E read of eleven bytes, four of TMSI, five of location area and one of status
- A device that sends the IMSI on every attach because the status byte stays at not updated

See also `usim.psloci`, `usim.epsloci`.

> The file is written at high update activity, so a card pull during an attach can leave it half written and the next attach falls back to the IMSI, which is visible on the air interface.

### Packet switched location information

`usim.psloci` · mandatory

Keeps the packet temporary identity, its signature value, the routing area identity and the routing area update status, so that a GPRS attach can reuse the identity the network issued.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.23

**Decided by**

- Whether the equipment stores the signature value the network sent or clears it

**Visible as**

- 6F73 read of fourteen bytes
- A packet attach that uses the stored P-TMSI rather than the IMSI

See also `usim.loci`.

### EPS location information

`usim.epsloci` · optional

Keeps the GUTI, the last visited tracking area identity and the EPS update status for the packet core, and reads them at start up so that the first attach after a reboot can be a tracking area update instead of an attach carrying the IMSI.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.2.91

**Decided by**

- Whether the equipment keeps separate EPS and 5GS temporary identities or shares one

**Visible as**

- 6FE3 read of eighteen bytes, twelve of GUTI, five of tracking area and one of status
- An attach request carrying a GUTI after a clean power cycle

See also `usim.5gs3gpploci`.

> The file is present only when service 85 is available, so a device that reads it unconditionally logs an error on every card that follows the older profile.

### USIM initialisation order

`usim.initialisation` · mandatory

Runs a fixed sequence after activation: select the USIM application, ask for the emergency call codes and the language, run user verification, then read the administrative data, the service table and the enabled services table. Only after those succeed does it read the identity, the access control data, the PLMN lists, the location information and the security context files.

**Specification**

- 3GPP TS 31.102 vk00, clause 5.1.1

**Decided by**

- Whether the equipment retries the whole sequence after a failed card read
- Whether a failed PIN verification aborts the session or continues in a limited state

**Visible as**

- A burst of SELECT and READ BINARY on 6F07, 6FAD, 6F38 in that order after the ATR
- No network registration at all when the PIN step fails

See also `usim.ust`, `usim.pin-state`.

> User verification sits in the middle of the sequence and a failure stops it, which is why a blocked card produces a device that powers up, shows a prompt and never searches for a network.

### AUTHENTICATE in a 3G, EPS or 5G context

`usim.authenticate` · mandatory

Sends the random challenge and the authentication token to the card and receives the response and the cipher and integrity keys. The context is chosen in the reference control byte: the low three bits select GSM, 3G with EPS and 5G sharing one value, voice group call, or generic bootstrapping.

**Specification**

- 3GPP TS 31.102 vk00, clause 7.1.1

**Decided by**

- The P2 context value, 81 for the 3G, EPS and 5G context
- Whether the equipment uses the even instruction code 88 or the odd code 89 with tagged data

**Visible as**

- 00 88 00 81 with a length byte, RAND, a length byte and AUTN
- A response starting DB for success, or DC and an AUTS when the card rejects the sequence number

See also `usim.authenticate-5g-keys`, `usim.pin-state`.

> The card answers AUTS instead of RES when the sequence number is out of range, and the equipment must send that back to the network rather than retry. A retry with the same vector spends an authentication attempt on a failure the card has already explained.

### 5G key hierarchy from an authentication run

`usim.authenticate-5g-keys` · standardised

Takes the cipher and integrity keys from the authentication response and derives the anchor key for the 5G core, then derives the serving network key from it. The equipment stores the anchor key and the serving network key in EF_5GAUTHKEYS so that a re-registration can skip the card.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.6
- 3GPP TS 33.501 vk20, clause A.2

**Decided by**

- Whether the equipment supports service 133, which extends the file to non-3GPP access and the counters
- Which stored key it uses when both a 5G and an EPS context exist

**Visible as**

- 4F05 written as 110 bytes after a successful authentication
- A re-registration that does not touch the card at all

See also `usim.authenticate`, `usim.5gauthkeys`.

> The card returns RES, CK and IK. Everything above that is computed in the equipment, so a 5G authentication failure with a valid card response is a key derivation problem and not a card problem.

### GET IDENTITY and SUCI calculation on the card

`usim.get-identity` · standardised

Asks the card for a concealed subscription identifier when the card is the entity that hides it. The equipment sends the command with no data and receives the whole SUCI, which it then puts in the registration request in place of the SUPI.

**Specification**

- 3GPP TS 31.102 vk00, clause 7.5.1

**Decided by**

- Which of the two SUCI contexts is used, the registration one or the non-seamless WLAN offload one

**Visible as**

- A response carrying SUPI type, home network identifier, routing indicator and scheme output
- 6985 when the card is configured to let the equipment do the calculation
- 6D00 when the card does not implement the command

See also `usim.suci-calc-info`, `usim.routing-indicator`.

> The card returns a SUCI that is fresh only as far as its protection scheme allows, and the null scheme returns the SUPI in clear. A test that expects a different value on each call fails against a null scheme card that is behaving correctly.

### PIN state at application selection

`usim.pin-state` · standardised

Reads the PIN status from the file control parameters returned when it selects the application, so that it knows which PINs are enabled before it asks the user for one. It then spends an attempt only when the user supplies a value, and it never guesses.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 9.5.2
- 3GPP TS 31.102 vk00, clause 6.4

**Decided by**

- Whether the equipment uses the application PIN or the universal PIN for a given application
- Whether PIN2 is offered at all

**Visible as**

- A PIN status template in the select response, tag C6 wrapping tag 90 and one or more key references
- A prompt for a PIN that appears only when the status says the PIN is enabled

See also `usim.pin-unblock`, `usim.initialisation`.

> The status object says enabled or disabled. It does not say how many attempts are left, and that number only arrives in the 63 Cx answer to a failed verification, which is why a well behaved device reads the counter with an empty verify before it asks the user to try.

### UNBLOCK PIN and the unblock counter

`usim.pin-unblock` · standardised

Resets a blocked PIN by presenting the unblock key and a new PIN in one command. On success the card resets the PIN attempt counter to three, resets its own unblock counter to ten and enables the PIN with the new value.

**Specification**

- ETSI TS 102 221 v18.4.0, clause 11.1.13

**Decided by**

- Whether the equipment asks the user for the unblock key or takes it from a provisioning record
- How many failed unblock attempts the equipment allows before it stops prompting

**Visible as**

- 63 C9 down to 63 C1 for consecutive wrong unblock keys
- 63 C0 on the tenth failure, then 69 83 for every later attempt

See also `usim.pin-state`.

> The unblock key has ten attempts against the PIN's three, and a wrong unblock key does not touch the PIN itself. A support script that treats 63 C0 as a wrong key and retries destroys the last route back into the card.

### 5GS location information for 3GPP access

`usim.5gs3gpploci` · optional

Keeps the 5G temporary identity, the last registered tracking area and the update status for the 3GPP access, and reads them at start up so that the first registration can be a mobility update.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.2

**Decided by**

- Whether the equipment reuses the stored identity after a card reset or only after a clean shutdown

**Visible as**

- 4F01 read of twenty bytes, thirteen of 5G-GUTI, six of tracking area and one of status
- A registration request carrying a 5G-GUTI with no authentication run

See also `usim.5gs3gppnsc`.

> The file exists only when service 122 is available. The tracking area identity here is the one last registered, not the one the device is camped on, and the two differ after a failed registration.

### 5GS NAS security context for 3GPP access

`usim.5gs3gppnsc` · optional

Stores the anchor key with its key set identifier, the security capabilities of the equipment and the uplink and downlink NAS counters, so that a subsequent registration can resume the security context. It also holds the EPS algorithms to use if the device moves to EPS.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.4

**Decided by**

- Whether a second record is kept for a second registration, which needs service 136

**Visible as**

- 4F03 read as one or two records of at least 57 bytes
- A registration with a valid key set identifier and no authentication exchange

See also `usim.authenticate-5g-keys`, `usim.5gs3gpploci`.

> The counters in this file are the replay protection for the NAS. A device that restores the file from a backup taken before the last registration will reuse a count and the network will reject the message.

### 5G authentication keys

`usim.5gauthkeys` · optional

Writes the anchor key and the serving network keys for both accesses, together with the steering of roaming counter and the equipment parameter update counter, and reads them back to decide whether a stored context is still usable.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.6

**Decided by**

- Whether service 133 is available, which adds non-3GPP keys and both counters

**Visible as**

- 4F05 written as 110 bytes with tags 80 and 81 at the front
- A steering of roaming counter that increments only when a steering message arrives

See also `usim.authenticate-5g-keys`.

> When service 123 is available and service 133 is not, the equipment must treat the file as valid and use only the first 68 octets, keeping the rest of the state in its own memory. Reading a 110 byte file as if every field were present on such a card is a common error.

### Unified access control access identities

`usim.uac-aic` · optional

Reads the four byte configuration that lists which access identities apply to this subscriber, and uses them with the access category to decide whether an access attempt is allowed under barring.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.7

**Decided by**

- Whether the equipment derives an access identity from its own configuration as well as from the card

**Visible as**

- 4F06 read of four bytes before the first registration attempt
- An access attempt barred with category 1 while the card lists the identity for a priority service

See also `usim.ust`.

> The identity list and the category are separate inputs to the same decision. A fault where emergency calls are barred but data works points at this file, not at the radio.

### SUCI calculation information

`usim.suci-calc-info` · optional

Reads the protection scheme list and the home network public key list, then conceals the subscription identifier itself before it registers. It uses the first protection scheme entry that has a matching key and falls back to the null scheme when no key is provisioned.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.8

**Decided by**

- The order of the protection scheme list, which the equipment must respect rather than sort
- Whether a home network public key is provisioned at all

**Visible as**

- 4F07 read with a list of scheme identifiers and key indices
- A registration whose concealed identifier carries the null scheme when a key was expected

See also `usim.get-identity`, `usim.routing-indicator`.

> The file is hidden from the equipment when the card is to do the calculation, and the card may hide it by removing it, deactivating it or refusing to read it. An equipment that treats the read error as a fault will refuse to register on a perfectly good card.

### 5GS operator PLMN list

`usim.opl5g` · optional

Maps a tracking area identity for the new radio to a record in the network name file, so that the equipment shows the operator name for that area. It is the 5G counterpart of the operator PLMN list and takes precedence when the device is registered on the new radio.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.9

**Decided by**

- Whether the equipment applies the 5G list or the legacy list while registered on the new radio

**Visible as**

- 4F08 read with nine bytes of tracking area and one record number
- A name that changes between two tracking areas of the same network

See also `usim.pnn`, `usim.opl`.

> The entry is ten bytes rather than eight because a tracking area identity carries a three byte code. An equipment that reuses its legacy parser reads the record number from the wrong byte and shows the wrong name.

### SUPI as a network access identifier

`usim.supi-nai` · optional

Reads the subscription identifier in network access identifier form when the card holds no IMSI, and uses the domain part as the home network identifier for registration and for concealment.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.10

**Decided by**

- The identifier type in the file, one of network specific, global line or global cable

**Visible as**

- 4F09 read with tag 80 wrapping a UTF-8 string
- A registration request whose home network identifier is a domain name rather than digits

See also `usim.imsi`, `usim.suci-calc-info`.

> This file and EF_IMSI are alternatives, chosen by service 130. A device that reads only the IMSI registers with no identity at all on a card that provisions this file, and the failure looks like a network rejection.

### Routing indicator

`usim.routing-indicator` · optional

Reads the four byte routing indicator that tells the network which subscription lookup to use, and puts it into the concealed identifier it builds or into the request it makes to the card for one.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.11

**Decided by**

- Whether the equipment reads it from the card or takes it from provisioning data

**Visible as**

- 4F0A read of four bytes, two digits in BCD plus two filler octets
- A concealed identifier whose routing indicator differs from the one in a known good capture

See also `usim.suci-calc-info`, `usim.get-identity`.

> The file is required whenever service 124 is available, in both the card side and the equipment side calculation cases. A wrong routing indicator sends the registration to a lookup that cannot find the subscriber, and the network answers with a cause that says nothing about the card.

### UE route selection policy

`usim.ursp` · optional

Reads the route selection policy rules for each PLMN and applies them when it decides which protocol data unit session carries which application traffic, including the preferred slice and the non-seamless offload rules.

**Specification**

- 3GPP TS 31.102 vk00, clause 4.4.11.12

**Decided by**

- Whether the card policy or the network delivered policy takes precedence
- Whether the equipment reads the file at registration or when an application opens a socket

**Visible as**

- 4F0B read as BER-TLV, not as a flat record
- A new session established for one application while another stays on the default one

See also `usim.ust`.

> The file is a BER-TLV object, so the record oriented read path used for every other file returns something that parses as noise. Operators also deliver the same rules over the air, and the equipment has to know which copy it is using.

### ISIM private user identity

`isim.impi` · standardised

Selects the ISIM application and reads the private user identity, a network access identifier in UTF-8, which it uses as the user part of the IMS authentication exchange. It never shows the value to the user and never sends it outside the authentication.

**Specification**

- 3GPP TS 31.103 ve11, clause 4.2.2

**Decided by**

- Whether the equipment also holds a default identity to use when the file is absent

**Visible as**

- 6F02 read with tag 80 and a UTF-8 string inside the ISIM application
- An IMS registration whose username field matches the value on the card

See also `isim.impu`.

> The read is PIN protected and sits under the ISIM application, not under the USIM. An equipment that selects by USIM AID and then reads 6F02 gets a file not found and reports a missing IMS subscription.

### ISIM public user identity

`isim.impu` · standardised

Reads the public identities, one SIP URI per record, and uses the first record when it performs an emergency registration or when no record has been selected. It presents the chosen identity in the IMS registration and to the user.

**Specification**

- 3GPP TS 31.103 ve11, clause 4.2.4

**Decided by**

- Which record the equipment selects as the default identity
- Whether a temporary identity from the network displaces the stored one

**Visible as**

- 6F04 read record by record with tag 80 wrapping a SIP URI
- An emergency registration that uses the first record while the normal one uses the third

See also `isim.impi`.

> The file is linear fixed, so the order of the records is part of the meaning. Copying the records into a set and picking the first by string order changes which identity the subscriber presents.

### ISD-R as the only entry point to the eUICC

`euicc.isd-r` · standardised

Selects the issuer security domain root to reach profile management, and treats it as the single owner of profile lifecycle on the card. The equipment never addresses the profile containers directly and never tries to manage a profile by file access.

**Specification**

- GSMA SGP.22 v2.7, clause 2.4.3

**Decided by**

- The application identifier used for the issuer security domain root, from the card's directory

**Visible as**

- A select by application identifier that returns the SGP.22 proprietary template
- 6A82 when the card is a plain UICC with no issuer security domain root

See also `euicc.isd-r-selection`, `euicc.profiles-list`.

> There is one issuer security domain root per card and it cannot be deleted or disabled. A device that reports a missing profile but can still read the EID has reached the domain and failed later, which is a different fault from a card with no domain at all.

### Selecting the issuer security domain root

`euicc.isd-r-selection` · mandatory

Opens a logical channel with MANAGE CHANNEL and selects the issuer security domain root by application identifier before it sends any profile management command. It reads the proprietary template in the select response to learn the specification version the card supports and whether the card hosts its own local profile assistant.

**Specification**

- GSMA SGP.22 v2.7, clause 5.7.1

**Decided by**

- Which logical channel is used, and whether the platform hides the two commands behind its own card API
- Whether the equipment is allowed to select the domain at all, which the platform normally restricts

**Visible as**

- 00 70 00 00 01 followed by a select on the new channel
- A response containing tag E0 with a version field and a local assistant support bitmap

See also `euicc.isd-r`, `euicc.device-capabilities`.

> Cards built to the first version of the specification do not return the template at all, so absence is not an error. A trace that shows the select and then nothing is usually a platform policy that silently refused the channel rather than a card fault.

### The ES10 transport command

`euicc.es10-channel` · mandatory

Carries every profile management request as a STORE DATA command with a single DER encoded object in the data field, and collects the answer from the response, chaining with the more blocks bit and reading the rest with GET RESPONSE when the card has more than one block to give.

**Specification**

- GSMA SGP.22 v2.7, clause 5.7.2

**Decided by**

- The class byte, which follows the logical channel the request is sent on
- Whether the equipment sets the last block bit on the final command of a chain

**Visible as**

- 80 E2 91 00 with a DER object and a zero length expected response
- 61 XX and a GET RESPONSE for a long answer, or 91 XX when a proactive command is pending
- 6A80 for data that is not a DER object and 6A88 for an unknown function

See also `euicc.isd-r-selection`, `euicc.profiles-list`.

> A profile state change is not complete until the refresh has run. While that is outstanding the card may answer 69 85 to any further ES10 command, which a naive retry loop reads as a permanent failure and a careful one reads as wait.

### Declaring the local profile assistant to the card

`euicc.device-capabilities` · mandatory

Sends TERMINAL CAPABILITY before it selects the issuer security domain root, with the eUICC capability object that says which local profile assistant functions the device has. The card then enables only the function groups the device claimed.

**Specification**

- GSMA SGP.22 v2.7, clause 3.4.2

**Decided by**

- The three capability bits for the local user interface, the local profile download and the local discovery service, which must be all set or all clear
- Whether a smart card web server based local interface is claimed

**Visible as**

- A terminal capability command with tag 83 in the template and a bitmap in the first byte
- An ES10 function that answers with a not supported error on a device that cleared the matching bit

See also `euicc.isd-r-selection`, `euicc.profiles-list`.

> The three bits travel together. A device that sets the user interface bit but clears the download bit asks for a menu with nothing behind it, and the card is entitled to refuse every download function.

### Listing installed profiles

`euicc.profiles-list` · mandatory

Calls the profile information function and reads back the metadata and state of every installed profile, then shows the operational profiles with their enabled or disabled state. It does not show provisioning profiles to the user and shows test profiles only in test mode.

**Specification**

- GSMA SGP.22 v2.7, clause 3.2.4

**Decided by**

- Whether the list is refreshed at boot, on menu entry, or after every management command
- Which metadata fields the interface displays

**Visible as**

- An ES10 request with a profile information tag and a response carrying a sequence of profile records
- A list entry whose state says disabled while the device has no connectivity

See also `euicc.es10-channel`, `euicc.enable-profile`.

> The list is metadata held by the issuer security domain root, not the profile file systems. A card can list a profile that fails to enable, and the failure only appears when the enable is attempted.

### Enabling a profile

`euicc.enable-profile` · mandatory

Ends the application sessions of the current profile, closes the channels it used, and asks the card to enable the target profile with a flag saying whether a refresh is needed. It then tells the baseband which profile is live and drops every cached value it held about the old one.

**Specification**

- GSMA SGP.22 v2.7, clause 3.2.1

**Decided by**

- Whether the refresh flag is set, which decides if the card issues a refresh command first
- Whether the device allows enabling a profile whose policy forbids disabling the current one

**Visible as**

- 6A or a policy error in the response data when the rules forbid the change
- A refresh command followed by a terminal response or a card reset
- A new registration attempt on the newly enabled subscription

See also `euicc.disable-profile`, `euicc.profile-policy-rules`.

> After a successful enable the device must discard the cached card identity, the directory, the PIN state and any proactive session, then run the terminal profile again. A device that keeps the old cache shows the previous operator name and reports the wrong PIN state until it is rebooted.

### Disabling a profile

`euicc.disable-profile` · mandatory

Asks the card to disable the enabled profile, with the same session termination and refresh discipline as an enable, and accepts that the device is left with no subscription unless another profile is enabled as part of the same operation.

**Specification**

- GSMA SGP.22 v2.7, clause 3.2.2

**Decided by**

- Whether a test profile is in use, in which case the operational profile enabled before test mode returns
- Whether the refresh flag is set

**Visible as**

- A refresh command, then a card whose file system holds the default files only
- A device that loses its network registration and does not restore the previous profile

See also `euicc.enable-profile`, `euicc.profile-policy-rules`.

> There is no automatic fall back. A disable that leaves the device with no profile is a state the user asked for, and a device that quietly re-enables the old profile hides the outcome of the command.

### Pending notifications and their sequence number

`euicc.notifications` · mandatory

Retrieves the notifications the card has stored, sends them one at a time to the address each one names, and removes each from the card only after the receiver acknowledges it. It keeps the ordering by sequence number and never rewrites the profile operation field.

**Specification**

- GSMA SGP.22 v2.7, clause 3.5

**Decided by**

- How many notifications are collected per pass and how long a failed one is retried
- Whether the device sends notifications before or after the user interface is ready

**Visible as**

- A list notification response with a count, then one send per entry
- A remove command after each acknowledgement, and the same notification offered again after a crash

See also `euicc.es10-channel`, `euicc.notification-delivery`.

> The sequence number is one counter for the whole card, shared by every profile, and neither a card reset nor a memory reset clears it. A receiver that sees a repeated sequence number has met a card that lost its storage, not a replay.

### Profile policy rules

`euicc.profile-policy-rules` · standardised

Reads the policy rules from the profile metadata and passes them to the card with the enable or delete request, then reports the refusal to the user when a rule forbids the operation. It does not attempt the operation and then apologise.

**Specification**

- GSMA SGP.22 v2.7, clause 2.9.1

**Decided by**

- Whether the interface greys out an operation that a rule forbids, or offers it and shows the error

**Visible as**

- A profile entry whose metadata carries a rule and whose disable request returns an error
- A delete that fails with a policy error while the profile stays in the list

See also `euicc.enable-profile`, `euicc.disable-profile`.

> Two rules exist in this version, one forbidding disable and one forbidding delete. The rules live in the profile, so a card that is told to ignore them still enforces them, and the check exists twice on purpose.

### IPAd and IPAe, and which side runs the assistant

`euicc.ipad-ipa-split` · standardised

Declares in the terminal capability command whether the device hosts its own IPAd, and then either sends an activation request for a card hosted assistant or leaves the card to activate one. The card exposes the choice in a proprietary template when the domain is selected.

**Specification**

- GSMA SGP.32 v1.3, clause 3.8.4
- GSMA SGP.32 v1.3, clause 3.8.2

**Decided by**

- Bit 1 of the first byte under tag 84, set when the device supports the IPAd
- Whether the device sends the activation request for the card hosted assistant

**Visible as**

- A terminal capability command with tag 84 and bit 1 set or clear
- A select response carrying tag E1 with a bit for card hosted assistant support and a bit for an enabled profile
- The card running its own assistant because the device said it had none

See also `euicc.device-capabilities`, `euicc.ipa-capabilities`.

> The rule is asymmetric. If the device says it supports the IPAd and never asks for the card hosted assistant, the card must not activate it, and the device owns every connection. If the device says it has no IPAd, the card activates its own assistant if it has one, and the device supplies merely the trigger and the network.

### IPA capabilities sent to the eIM

`euicc.ipa-capabilities` · standardised

Sends the assistant's capability object to the eIM so that the server knows whether the device can talk to the subscription servers directly, whether the assistant can handle download data and build the session parameters, and which transfer protocols it supports.

**Specification**

- GSMA SGP.32 v1.3, clause 4.1

**Decided by**

- The feature bits for direct and indirect server communication and for compact objects
- The protocol bits for retrieval and injection over HTTPS or CoAP, or a proprietary protocol

**Visible as**

- A capability object in the first request the assistant makes to the eIM
- An eIM that sends a package the assistant then rejects, because a feature bit was wrong

See also `euicc.ipad-ipa-split`, `euicc.eim-package`.

> The compact object bit is a bandwidth decision, not a correctness one, but the eIM builds its package around it. A device that claims compression and then fails to parse the result fails at the first profile download.

### eIM configuration data on the card

`euicc.eim-config` · standardised

Reads and stores the configuration of each associated eIM: its identifier and address, the counter that protects against replay, the optional association token, the public key or certificate used to verify packages, and the trusted key for the transport. The device may add the initial configuration and may read it back, but it cannot rewrite a configuration the eIM owns.

**Specification**

- GSMA SGP.32 v1.3, clause 2.11.1.1.1

**Decided by**

- Whether the initial configuration comes from the device or from provisioning at manufacture
- The protocol the eIM supports, which decides how packages are fetched

**Visible as**

- A configuration list returned with an identifier, an address, a counter and a key or certificate
- A package rejected because its counter is not above the stored one

See also `euicc.eim-package`, `euicc.ipa-capabilities`.

> The association token protects a whole sequence of operations, not a single message, and it cannot be reset by a memory reset. A card restored from an old backup keeps the token counter and rejects the replayed sequence as designed.

### Fetching and executing an eUICC package

`euicc.eim-package` · standardised

Connects to the eIM, fetches a package, verifies the eIM signature over the package and the replay counter against the stored value, and passes the enclosed commands to the card. It returns a signed result so that the eIM can prove what the card executed.

**Specification**

- GSMA SGP.32 v1.3, clause 3.1.1

**Decided by**

- Whether the package is fetched over HTTPS or CoAP, or pushed to the device
- How long the device waits before it retries a fetch that returned nothing

**Visible as**

- A retrieval request carrying the eUICC identifier and the current counter, answered with a package or with none
- A result object signed by the card, containing a per command outcome

See also `euicc.eim-config`, `euicc.notification-delivery`.

> A package with several commands is not atomic. One enable can fail and the rest can succeed, and the per command result is the only record of which, so a device that reports a single pass or fail loses the state the eIM needs.

### Delivering notifications to the eIM

`euicc.notification-delivery` · standardised

Retrieves the pending notifications from the card, sends each one either straight to the subscription manager or through the eIM, and removes it from the card once it is acknowledged. It sends them in sequence order and does not batch them into one message.

**Specification**

- GSMA SGP.32 v1.3, clause 3.7

**Decided by**

- Whether a direct path to the subscription manager exists or every notification goes through the eIM
- Whether compact notification format is used

**Visible as**

- A retrieve call answered with a list, then a send per entry and a remove after each acknowledgement
- A card that offers the same notification again after the device loses connectivity mid delivery

See also `euicc.notifications`, `euicc.eim-config`.

> The remove call is what makes delivery at least once rather than at most once, and its position in the sequence is the whole design. A device that removes before the acknowledgement deletes the only copy of an installation result the operator will ever get.
