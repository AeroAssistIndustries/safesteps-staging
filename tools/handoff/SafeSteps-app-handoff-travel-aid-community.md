# SafeSteps app handoff: Travel aid, Community and the metallic logo

For the agent building the SafeSteps app. Date: December 13, 2026.

This covers three additions that are already designed and shown on the staging site. Build them to match.

- Staging site: https://aeroassistindustries.github.io/safesteps-staging/
- Pages to read first: `/travel-aid/`, `/community/`, `/community-guidelines/`, `/app/` (all twenty screens)
- Screen designs (520×1079 WebP, in the repo under `img/`): `p-guide`, `p-tips`, `p-helpcard`, `p-community`
- Screen source (HTML generators): `tools/screens/gen6.py`, shared styles in `tools/screens/gen.py`
- Logo source: `tools/logo_metal.py`

## Rules that do not change

1. The app is free. No premium tier, no paywalled feature, no ads, no selling data.
2. Location is shared only when the user starts something that shares it (SOS, Walk With Me, a check-in).
3. Nothing here replaces emergency services. SOS and the local emergency number stay one tap away on every new screen.
4. The site describes these features to the public. If the build has to differ, tell Sarvesh so the site can be corrected.

## 1. Travel aid

A "city pack" attached to a trip. It opens from Trip mode and must work with no connection.

### Screens

| Screen | File | What it holds |
|---|---|---|
| Travel aid (hub) | `p-guide` | City and "Saved for offline use"; emergency number tile (tap to call); embassy tile (call, directions); rows for Scams to know, Tips and tricks, Help card, Documents, Lost something? |
| Tips and tricks | `p-tips` | Category chips (Your room, Transit, Money, Out late); a checklist with tick state saved per trip; one reviewed traveler tip; "Start the room check" button |
| Help card | `p-helpcard` | Dark, full screen, very large type in the local language; the user's own language underneath; Play aloud; Other language; more cards (Hospital, Pharmacy, Taxi to my hotel, I am lost); Call the local emergency number |

### Behavior

- A pack is downloaded when a trip is added and refreshed on Wi-Fi. Show the date it was last checked.
- Emergency numbers: one primary number per country, plus police, ambulance and fire where they differ.
- Embassy: chosen from the user's citizenship (ask once, store on the device). Show address, phone, hours and the after-hours line.
- Scams to know: three to six per city. Each has a title, how it starts, what it looks like, the way out.
- Tips: short checklists. Ticks are stored on the device only.
- Help card: text is bundled with the pack. Play aloud uses on-device text to speech so it works offline. Keep the screen awake and at full brightness while a card is open.
- Documents: photos or PDFs of passport, insurance and bookings. Encrypted, stored on the device only, opened with Face ID, fingerprint or the device passcode. Never uploaded, never in backups that SafeSteps can read.
- Lost something?: static step-by-step flows for passport, phone and wallet. Passport flow links to the embassy tile.

### Data needed

| Data | Source | Notes |
|---|---|---|
| Emergency numbers by country | Official government and telecom sources | Needs a named owner and a re-check schedule. Not yet sourced. |
| Embassy and consulate details | Each government's official listings | Start with U.S. citizens. Not yet sourced. |
| Scam warnings and tips | Travelers and local partners, reviewed by SafeSteps | Same review queue as Community tips. |
| Help card translations | Professional or native-speaker translation | Each card checked by a native speaker before release. Do not ship machine translation unreviewed. |

### Not in scope

- Rebooking flights, insurance claims or any concierge service.
- Legal or medical advice.
- Replacing official government travel advisories. Link to them.

## 2. Community

Reviewed local knowledge, groups and group walks. Off by default. Adults only.

### Screen

`p-community`: city chips (visited city, home city, My groups); a list of reviewed tips with author first name and initial, a Local or Traveler label and a Helpful count; a group card with Join; a group walk card; "Ask the community"; the line "Every tip is reviewed before it is published."

### Objects

| Object | Fields |
|---|---|
| Tip | city, category, text (280 characters), author display name, author label (Local or Traveler), status (pending, published, rejected), reviewed by, reviewed at, helpful count |
| Question | city, text, status, answers (each answer is reviewed like a tip) |
| Group | name, city, kind (solo travelers, night shift, campus, runners, other), member count, hosts |
| Group walk | group, start place (must be a verified safe place), end area, start time, host, walkers |

### Safety rules (these are requirements, not suggestions)

1. **Review before publish.** Every tip, question and answer goes to a human review queue. Nothing is visible to others while pending. The author is told the outcome and, if rejected, why.
2. **Behavior, not people.** Reject anything that describes a kind of person instead of what happens in a place. Reject names, photos, plates and descriptions that could identify someone.
3. **No live incident thread.** Community is not an incident feed. Incidents stay in Alerts, which are verified separately.
4. **No location of members.** Joining a group shows first name and initial only. No map of members. No "nearby" list.
5. **Group walks start in public.** The start must be a verified safe place that is staffed. Hosts are verified. Each walker's own trusted contacts can follow through Walk With Me as usual.
6. **Messages need a yes from both sides.** No direct messages by default. A user can turn messages off completely.
7. **Block and report in one tap** on every tip, answer, member and group. A report hides the item from the reporter immediately.
8. **Adults only.** Users under 18 do not see Community. They keep every safety tool.
9. **Labels are earned or stated.** "Traveler" is the default. "Local" needs the city to match the user's home city.

### Open decisions for Sarvesh

- Who staffs the review queue, and the target review time. The site says "trained SafeSteps staff and volunteers."
- How hosts and group-walk hosts are verified.
- Whether "Helpful" counts are public numbers or only used for ordering.
- The minimum age check method.

## 3. Navigation

- Travel aid lives inside Trip mode (a row on the Trip mode screen, and the first item when a trip is active).
- Community is reached from the Home screen shortcuts and from Travel aid ("Tips and tricks" shows reviewed tips from the same source).
- The bottom bar stays as it is: Home, Map, Walk, Alerts, Profile.

## 4. Metallic logo

The mark is now metallic everywhere: site, app screens, app icon, share images, spec sheet and console.

- Two versions. **Chrome** (polished steel shield, navy path, mint light) for dark backgrounds. **Enamel** (navy shield, steel rim, silver path, mint light) for light backgrounds.
- Vector source: `tools/logo_metal.py`, functions `mark()`, `svg()` and `lockup()` (mark with the SafeSteps name, outlined). Use the vector for anything under about 200 px.
- Refined December 13: finer double bevel, a path that glows mint where it meets the light, and a sparkle on the light. Use the current files, not earlier exports.
- Brand kit with every file, colors and rules: `img/press/safesteps-brand-kit.zip`.
- App icon: `img/icon.svg` (chrome mark on a navy tile), with PNGs at 180, 192 and 512.
- Large 3D renders with transparent backgrounds are on the press page for splash screens and store art.
- A 25-frame turning emblem (`img/emblem-rock.webp`, 480 px frames in one row) is available for a splash screen. The site blends between frames for smooth motion.
- In-app top bar uses the enamel mark at 18 to 22 px. Do not animate it in the app. The moving shine is for the website header only and stops for users who ask for reduced motion.

## 5. Ideas not built yet (for later rounds)

Listed so nothing is lost. None of these are on the site.

- Disaster mode: mark yourself safe, a family roll call, shelter finder.
- Car trouble mode: share location and a countdown while waiting for a tow.
- Arrival handshake: a trusted contact confirms pickup at the airport.
- Ride check: scan or type a plate to share it with contacts before getting in.
- Medical ID on the lock screen in the local language.
- Currency and tipping card inside the city pack.
- Offline phrase practice for the help card.
- Verified host stays: staffed hotel lobbies that agree to be safe places for travelers.
