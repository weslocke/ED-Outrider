[ED Outrider](../../README.md) · [What's new](whats-new.md) · [Install and run](install.md) · [The views](views.md) · [Now](now.md) · [Exploring](exploration.md) · [Plot Route](plot-route.md) · [Cargo and trading](cargo-and-trading.md) · **Voice and alerts** · [Automation](automation.md) · [On a tablet](tablet.md) · [In-game overlay](overlay.md) · [Uploads](uploads.md) · [Settings](settings.md) · [For the curious](for-developers.md)

# Voice and alerts

## 🔔 Alerts

Alerts fire only for something out of the ordinary. Each can play a sound (🔔), show a desktop notification and be
spoken (🗣), chosen per alert in **⚙ Settings → Alerts**. A few also put a card at the top of the page.

Two buttons in the header switch them off as a whole: **🔔** the sounds (🔕 when off) and **🗣** the voice. Each leaves
the other alone, so with 🔕 the voice still speaks.

The table in ⚙ Settings → Alerts is in groups, and the sections below follow them in the same order. Each row gives
the alert's name and when it fires, and a dotted line has more in its hover. Mining's alerts are switched in
⚙ Settings → Mining instead (see [Ring mining](#ring-mining)). On the game PC the [in-game overlay](overlay.md)'s
Alerts panel can show alerts over the game too, for a few seconds each.

### What is on to start

- **Spoken but not notified unless you tick it:** the arrival briefing, the FSS debrief, leaving a body with sampling
  unfinished, each species completed, tank full, a high-gravity approach with a lot aboard, the Neutron Highway's next
  stop, auto-target's result, the jump line, auto honk's result, your carrier's jump stages (locked in, lockdown,
  cooldown over), and the Rhino's rigs (the co-pilot button's
  confirmations, what a rig collected, rigs still marked out when you dock the Rhino). Also surface
  pins and the mining alerts (rings to mine, limpets and the hold, the prospector call-out and the stint's best rock;
  their switches are in Settings → Mining).
- **Notified:** discovery streaks (ten known systems in a row, or five undiscovered) are part of the arrival alert,
  which is notified.
- **Not spoken until ticked:** scooping stopped early, supercharge and the body brief on approach. They repeat what the
  game or another alert already said.
- **Off until ticked:** **jumponium** (see [What it says](#-what-it-says)), **Upload on hold** and **Carrier upkeep
  low** (their cards come either way), and a **planet mapped** (Settings → Voice → What the voice says → **Say when a
  planet is mapped**).

### Jumps and arrivals

- **Targeting a system:** a new discovery targeted. Targeting a system plays its sound; arriving is announced by the
  voice.
- **Arriving somewhere new:** arriving somewhere nobody has been.
- **The arrival briefing and the jump line:** what they say is under [What it says](#-what-it-says). Auto honk's
  result is under [Auto honk](automation.md#-auto-honk); a supercharge is said only once ticked.

### Exploring a system

- **A valuable body**, the moment the FSS resolves it, with what it pays you scanned and mapped, your
  first-discovery and first-mapped bonuses in. A body someone else has already mapped is never pointed out (nor
  warned about when you leave). The first one in a system gets one line instead: "Already mapped, but there are still
  valuable bodies to map if you want to jump on the train".
- **Biology over your highlight level** as the FSS finds it, with what it could pay you: the first-footfall ×5 is in where
  nobody had set foot. The level itself goes by the value without it, unless you tick **Count first footfall**.
- **Leaving work behind:** leaving with mapping or bio over your levels undone, a first-discovered Earth-like, water,
  ammonia or terraformable world unmapped, or first-discovery scans lost with a ship still to redo.
- **The FSS debrief, a planet mapped and jumponium:** what they say is under [What it says](#-what-it-says).

### Discoveries

Discoveries are their own group in Settings → Alerts, each with its own switches. The phenomena, rare stars, green gas
giants, surface sites, signals and curiosities below are said with delight in every personality, the sarcastic and
profane ones included: the co-pilot likes new things.

- **Notable stellar phenomena** in a system with sites you have not visited, once a visit. Outrider says the first of these it
  has:
  - as you arrive, what other commanders reported there, from Canonn, leaving out what you logged there: "I have reports of Albulum
    Gourd Mollusc in this system... One is new to your codex". `[server] canonn_reports = false` stops the ask.
  - else, as you arrive, your own record of sites you have not dropped at ("... Two still to visit.");
  - else, once the FSS lists them, that listing ("three notable stellar phenomena, all in rings").

  Canonn's line is quiet once you have logged every entry it reports there, even with every site dropped at (an entry
  you missed is still named); the other two once you have dropped at every site. A system Canonn knows nothing of is
  no proof there is nothing there.
- **A rare star** resolved by the arrival's own scan or the FSS ("a black hole, the main star", "a Wolf-Rayet star at
  B"). Rare means black holes, Wolf-Rayet, carbon, MS- and S-type, O-type and Herbig Ae/Be stars, supergiants, the rarer
  white dwarfs and exotic stars. Neutron stars and ordinary giants are too common to count.
- **A potential green gas giant:** one of your own scans fits the community's ladder model, a guess to check in the
  system map (see [Potential green gas giants](exploration.md#-potential-green-gas-giants)).
- **Surface sites on a body:** Guardian or Thargoid sites, said once the DSS has mapped the body (the journal names them
  only then), or an unknown planetary anomaly, said when the FSS finds it.
- **An FSS signal worth a detour**, new to the system: a Titan, a Guardian beacon, a generation ship, a listening post.
  Tourist beacons, number stations and memorials are shown on the page, not said.
- **Curiosities** in the system you are in, once per system: the 🔭 marks (rare planet classes, odd orbits, ringed
  landables, shepherd moons, tiny worlds and stars, extreme orbits, close binary stars...; planets sharing a centre are
  not one). It is one line to check your panels ("You might be interested in some curious things I found here"), not
  the list.
- **A new codex entry.**

### Exobiology and the surface

- **Sampling:** leaving a body with sampling unfinished and each species completed are spoken (see
  [What it says](#-what-it-says)). When the species you just finished was the last one worth sampling and only small
  ones are left, it says so and that there is nothing worth staying for. Small means under your per-species minimum,
  or that everything left on the body together is under the bio minimum;
  with that off, each is under the bio minimum and together they still are (with Count first footfall ticked, judged
  with the body's ×5). While codex finds count, a species new to
  your codex is never small: "Stratum Tectonicas complete, 19.2M credits. Only 2 small ones left here. Nothing worth staying for."
- **The wrong suit** (under **Exobiology unfinished**): stepping out on a body you scanned that still has biology to
  sample, in a suit other than the Artemis (the only one with a Genetic Sampler). "Maverick suit on A 3: no Genetic
  Sampler. Two genera left to sample." Once a visit to the body.
  - Quiet where you approached a settlement on that body (settlement business wants another suit), while you hold an
    on-foot mission, in a taxi or multicrew, and on a body with nothing left or never scanned.
  - On foot, the strip under the header shows "⚠ Maverick suit: no Genetic Sampler" while there is sampling left.
- **Surface pins** (its own row, **Surface pins**, said by the Navigator): a pin set, then the one you fly to at 10 km,
  1 km and 100 m and on arrival. No notification by default (see [Pins](now.md#-pins)).
- **A codex picture filed** (two rows of its own, **Codex picture: plant** and **Codex picture: geology**): with
  Settings → Screenshots → **Also save tagged screenshots into your codex folders** ticked, each shot taken live and
  filed in your codex folders is a notification and a line ("Picture filed in your codex: Bacterium Volu."). A plant's
  is said by the Exobiologist, a formation's by the Science Officer. Shots converted later are filed quietly (see
  [Screenshots](automation.md#-screenshots)).

### Fuel

- **Low fuel** where you cannot scoop, and a top-up worth taking before a dry stretch.
- **Fuel short of the refuel stop** (its own row): on a Neutron Highway route from the exact plotter, fuel that won't
  reach the next refuel stop (see [The Neutron Highway](plot-route.md#-the-neutron-highway)).
- **Last scoopable star** (its own row): on any route Outrider follows, the last scoopable star before stars you can't
  scoop that the fuel won't cover.

### Routes and targeting

- **Not the next stop targeted** (its own row): on a route you follow in Outrider, a system targeted in game that is not
  the next stop. Spoken once per target, no notification by default (see
  [Following a route](plot-route.md#-following-a-route)).
- **The Neutron Highway's next stop and auto-target's result** are spoken (see [Plot Route](plot-route.md)).

### Docking and selling

Walking about a station counts as docked.

- **Docking pad and refusals** (its own row, spoken by Comms, no notification by default):
  - **The pad** the station gave you is said every time, even while hushed ("Pad 34."). It also shows large on Now and
    in the overlay (where the Surface radar goes).
  - **When:** 5 seconds after the grant, so it doesn't talk over the station's own voice. **Settings → Voice → Say your
    landing pad … s after docking is granted** sets it, 0 to 20 (`[speech] pad_delay`), for a chattier station.
  - **Where the pad is:** at a starport or carrier the pad's place follows: "Pad 34. At the back, up on your right." The
    words assume you come through the slot with the **green lights on your right**. The first docking of each game
    session (then every fourth) says so: "With the green lights on your right, it's at the back, up on your right."
  - **With a docking computer fitted** the pad is shown at once but said only if the computer hasn't taken over within
    12 seconds. It flies you in; if you switched it off, the pad is said then.
  - **Refusals:** why it refused when that isn't obvious: no pad free, ship too big, access restricted, hostile (with the
    nearest Interstellar Factors while you have a bounty on you in this system), your offences (with the nearest
    Interstellar Factors, as for **Wanted** below), a fighter still out. Too far away is not said.
  - **To try a pad without docking**, type the LandingPad plugin's commands in the game's chat: `!sppad 34` (a
    starport), `!fcpad 7` (a fleet carrier), `!scpad 23` (a squadron carrier), `!cspad 3` (a colonisation ship). Local
    chat reaches other players: use Solo or a private group.
- **Selling:** docking where the station buys your data, and what you banked when you sold.
- **Data left after a sale:** a sale that left data aboard, said 90 seconds after the last page. Universal Cartographics
  sells 50 systems a page; at Vista Genomics, it is the species you kept back.
- **Unsold data** past a threshold (see [Levels and thresholds](#-levels-and-thresholds)).
- **Your firsts scanned by others:** someone else's scans of a system holding your unsold first discoveries reached
  Spansh (the firsts watch, see [My firsts](views.md#-my-firsts)).
  - A card and a notification each time: "👁 Someone else scanned your unsold Drojau LL-O b26-3: 3 bodies reached
    Spansh 12 days after you (your scan 15 days ago) · 14.2M cr at stake". A first look through many systems adds
    "3 systems so far today".
  - Spoken at most once in 30 minutes: "Heads up, someone else is scanning your unsold systems. Time to head back to
    sell before they poach your discoveries!"

### Danger and risk

- **Hull damage, overheating and interdiction.**
- **A module left off** (its own row, **Module left off**): the AFMU switches a module off to repair it and leaves it
  off.
  - **Life support** is a danger line, said 20 seconds after its repair and again every 45 seconds until the game's
    danger warning clears, a few seconds after you switch it back on ("Life support is off. Switch it back on.").
  - **Any other module** is said once, about 20 seconds after the last repair of a run ("Switch FSD, fuel scoop and
    thrusters back on."), because the game does not report switching one back on.
  - **A login, respawn or docking** that finds life support, the FSD, thrusters, power distributor, sensors, fuel scoop
    or shields off says so too, once a login.
  - Switching life support off by hand, with no repair, says nothing: the game writes nothing for it. The tablet's Ship
    page shows them as lights (see [On a tablet](tablet.md)).
- **Your suit running low:** on foot on a planet, your suit's oxygen or health running low while data is aboard. It
  says what a death would lose and how far your ship is ("Suit oxygen low. 412M aboard; the ship is 640 metres away."),
  once each time it runs low. Quiet in a station or with nothing aboard. Read from Status.json as Frontier documents
  it: not yet tried in a live game.
- **Wanted** (its own row, **Wanted**): a bounty put on you in this system, said as a danger line with where to pay it
  off: "Brewer Corporation has put a 500 credit bounty on you. Nearest Interstellar Factors: Hamilton Port in Wolf 359,
  12 light-years."
  - With the crew on, it is said by Tactical while **Danger lines always in Tactical's voice** is on, else by Comms.
  - The Interstellar Factors named is the nearest in another system when Spansh knows one (the station here may be the
    one shooting at you), else one here. The line waits a few seconds at most for Spansh and is said without it
    otherwise.
  - Bounties only, never fines; once per faction each time you are in a system.
- **A high-gravity approach with a lot aboard, and a ship lost:** what they say is under [What it says](#-what-it-says).

### Your carrier, the game, comms

- **Your carrier** arriving somewhere new or leaving without you. A carrier jump booked just before you quit shows as
  "not yet confirmed" until your next login.
- **Carrier jump stages:** a booked jump locked in (10 minutes before its departure, too late to cancel), its
  lockdown (3 minutes 20 before, said only while you are docked aboard: away, the departure warning says it) and its
  cooldown over (5 minutes after the departure, when it can jump again). Each is said once, by the Quartermaster, for
  your carrier and, from an officer's journal, your squadron's. On a carrier trip the trip's own line says the
  cooldown is over. Spoken only; tick its notification column for a notification too.
- **Carrier upkeep low:** your carrier's upkeep under 4 weeks. Its balance is counted down a week at a time from its
  last stats; nothing while it is being decommissioned. The card at the top of the page comes always; the notification
  and a spoken line (the Quartermaster) only once you tick its row, **Carrier upkeep low**.
- **The game's start and exit:** see Greeting and goodbye under [What it says](#-what-it-says).
- **Players' chat:** other players' messages read aloud (see [Chat read aloud](#-chat-read-aloud)).
- **Uploads failing:** an upload (EDDN, EDSM, Inara, EDDB2) failing for 15 minutes with messages waiting, and sending again.
  A card at the top of the page and a notification, never spoken (see [Uploads](uploads.md#status)).
- **Upload on hold:** an upload going on hold until you act (a key refused or not saved, a kind of EDDN message
  refused, a version EDDB2 no longer takes). The card at the top of the page comes always; the notification and a spoken line (Comms) only once you tick
  its row, **Upload on hold**.

### Ring mining

Mining's alerts, ring and Rhino, have their sound, notification, voice and crew switches in Settings → Mining's own
table (grouped Ring mining and Rhino mining), not under Alerts.

- **Rings to mine:** a body you scan has a ring of a type you watch for, "A 3 has a pristine metallic ring". In
  Settings → Mining, tick Icy, Rocky, Metallic or Metal Rich, and **pristine only** if you laser-mine. Off until you
  tick a type.
  - Said as the FSS resolves the body, or with the arrival's own scan or a nav beacon. Once per body each time you come
    to the system; bodies scanned together in one line ("3 bodies with rings you're watching for: A 3, A 5 and B 1").
  - Hover a type (or tap it on a touch screen) for a table of what lasers and cores give in that ring (laser counting
    abrasion blasting and sub-surface deposits; from the Elite Dangerous Wiki).
- **Your record at a hotspot** (under **Rings to mine** in Settings → Mining): dropping out of supercruise at a hotspot
  you have mined before, in a mining ship, the Mining Officer says it: "⛏ Platinum hotspot · you, 3 stints · 38 t/h ·
  41 % hits · found 53 % · 15 % per rock · last here 1 h 20 min ago". That is your best ship's tons an hour, the hit rate
  against the call-out's minerals, how many rocks had platinum and its share over them all. Where you cracked cores it has
  "5.6 cores/h, 16 t each" too, and no hit rate if only cores give the mineral. Nothing at a hotspot new to you.
- **A mining recap** (under **Rings to mine** in Settings → Mining): when you jump away or dock after mining in a
  system, the ring you mined since arriving, 20 tons at least: "4 B Ring: 86 tons in an hour and ten, 74 an hour,
  3 motherlodes." With cores cracked it says what they gave: "144 tons in 2 hours, 72 an hour, 9 cores, 16 tons a core."
  - Never at each ring exit, so hopping between hotspots says nothing. None after a death, or in a ship with no mining
    kit.
  - Its card adds the best untouched rock prospected, in the mineral you refined most ("best rock: Platinum 38 %";
    never spoken).
  - Docked in that system, one more line: the best price within 100 ly for what you refined most, unless **hold full**
    already named where to sell there (nothing if Spansh is slow or can't be reached).
- **No limpets aboard** as you undock in a mining ship with none in the hold, while you can still turn back: **Remind me
  to take limpets** in Settings → Mining, off by default.
  - A mining ship here is one with a refinery, a prospector limpet controller, or a mining or universal multi-limpet
    controller. A collector alone, as explorers carry, is not one.
  - When your materials make some (Limpet Basic: iron and nickel, four per synthesis, as many as fit the hold) it says
    that instead: "No limpets aboard, but you can synthesise 12".
- **While mining in a ring** (a mining ship, in normal space): Now and the overlay's system strip show the mining line.
  It holds the ring and hotspot, tons an hour, the hold and what it holds, limpets and minutes to full. Under 10
  limpets, it adds how many more your materials could make: "limpets 4 (+12 by synthesis)". With minerals ticked for
  the call-out, it shows this stint's hits ("hits 3/8"), on Now only. Once you have found a core it has the cores too:
  "cores 3/25 (12 %) · 2 cracked · 31 t · last Alexandrite 18 t" (and no hits at a hotspot only cores
  give). The Mining Officer says, once a stint:
  - **limpets low**, at the number in Settings → Mining (5 to start), with "You can synthesise 12 more" when you can;
  - **hold nearly full** (about 5 minutes at your rate);
  - **hold full**, then where to sell the most you carry (the Sell lookup): the best price within 100 ly. Out in the
    black, with none that close, the nearest buyer within 500, 2,500 or 10,000 ly (fleet carriers reported in the last
    week among them). Your own carrier is never named as a place to sell (it pays you nothing), but when it is within
    your laden jump range it is named as somewhere to unload.
- **The prospector call-out:** as each prospector limpet reports, a rock with your threshold (30 % to start) of the
  minerals ticked in Settings → Mining is said ("Platinum, 34 percent").
  - A ticked mineral can have **its own threshold** in the small field beside it (Painite at 25 and Platinum at 35),
    empty for the shared one.
  - With **combined**, their sum is said, against the shared threshold alone ("Combined 52 percent: Platinum 31, Gold
    21"). Tick Platinum, Palladium, Gold, Silver and Osmium with 50 for a rock half precious metals.
  - A **motherlode** is said always (its own box). None ticked: only motherlodes.
  - Duds and rocks mined before stay silent, and "Material content: High" (engineering materials, not the commodity) is
    said only when ticked.
- **The stint's best rock** (its own row, **Best rock this stint**, under the call-out): a rock the call-out says that
  is richer in its mineral than every untouched rock prospected before it this stint is said as the best yet ("Platinum,
  38 percent, the best yet this stint"). With combined, it is the best yet when its total beats what any rock before
  it could have held.
  - A rock below your best keeps its plain line, and its card adds "your best this stint: 42 %" (never spoken).
  - The first rock of a stint says nothing extra, and rocks mined before never count. With the row's voice off, the best
    rock gets the plain call-out.

### Rhino mining

- **A rig too far:** a Rhino mining rig nearing the 5 km leash (see [Rigs in the Rhino](now.md#-rigs-in-the-rhino)).
- **The rigs:** the co-pilot button's confirmations, what a rig collected, and rigs still marked out when you dock the
  Rhino.

## 🎚 Levels and thresholds

⚙ Settings also holds the thresholds. Your browser remembers them; the [config file](settings.md#-the-config-file) sets
what a new browser starts with.

| Setting | Default | What it does |
|---|---|---|
| Exobiology | 10M | A body only counts as unfinished bio if one body could pay over this. |
| Skip a species worth under | off (0) | A species not started that is worth less is left out of what a body could pay, Now's next stop, the suggested order and the leaving warnings. Never one new to your codex while codex finds count. |
| Unsold data | 50M / 250M | When the header turns amber and red, or as a multiple of your rebuy (none for a ship bought with Arx: its hull has no credit value). |
| Body highlights | 500k / 10M | Here's row turns green (scan + map) or its bio violet (species) over these. Bonuses left out, but for the first-footfall ×5 with **Count first footfall** ticked. |
| Approach warning | 2 g | Gravity at which orbital cruise at a landable body warns you, with data over the amber level. |
| Count first footfall | off | Both Exobiology levels above judge a species with its ×5 on a body nobody had set foot on when you scanned it (👣×5): with a 10M minimum, a 7.8M species there counts as 39M. The call-out for biology found in the FSS and Here's violet highlight judge a body by it too. Only what counts changes, not the values shown. The PC's tick reaches the tablets, the overlay and the voice. |
| Max with bonuses | on | Whether Here's Max column counts first-discovery, mapping and footfall bonuses. |
| Codex finds count | on | A body whose likeliest species is new to your codex in this region (✦) is worth stopping for, whatever its value. Before the DSS, a body whose signals could be such a species (Here lists it beside the likeliest, marked ✦ or ✪) counts too, so a DSS settles it: in Now's next stops, the leaving warnings, Left behind, the overlay and the voice's "what did I leave behind" (which says "new to your codex"), and such a species is never skipped by the per-species minimum. The PC's tick reaches the tablets, the overlay and the voice. On an Exomastery route, the arrival line adds the species new to your codex there ("two would be new to your codex: the best, Frutexa Flammasis") and Next counts them ("3 species to sample there, 2 new ✦"). |
| Discovery streak | 10 / 5 | Known or undiscovered systems in a row for a spoken line (0 turns it off). |
| Suggested order | 100k/min | Credits per minute of the supercruise a stop adds to the order (its detour) under which Here marks "skip?". |
| Fuel alerts under N jumps | off | Warns once when jumps left at your pace fall under N; also sets the top-up level. |
| Core modules | 80% | A core module under this shows under hull and is said in the status report. |
| Surface map | 1,000 m / 500 m / 50 m / 3,500 m | Altitude it shows below, narrowest view, rig spacing ring (0 = none), rig leash warning. |
| Mining | none ticked, off; 30 %; 5 | The ring types said when a scanned body has one (Icy, Rocky, Metallic, Metal Rich), and pristine only; the limpet reminder on undocking; the prospector call-out's minerals, threshold (and each mineral's own), combined, motherlodes (on) and High material content (off); limpets low at (2 to 50). |

### Moving your settings to another browser

- **Export settings** and **Import settings** move them to another browser profile. Both are a browser's: the Android
  app opens no file picker and saves no file the page makes.
- **Use these for new browsers** keeps a copy on the server (`data/browser_defaults.json`, included in backups), so a
  tablet running Now starts with your voice, names and alert choices. The view and layouts stay per device.

## 🗣 The voice

Alerts are spoken when 🗣 in the header is on. Two voices can say them: **Piper**, a neural voice running on your CPU,
or the browser's own voice. Piper sounds far better.

### Piper

- **The voice** is Cori (`en_GB-cori-medium`) unless you pick another, and it downloads into `data/piper-voices/` the
  first time.
- **⚙ Settings → Voice's Piper box** holds what is Piper's own: **Main voice** (switches between installed voices),
  the [Voice lab](#-the-voice-lab), [Personality voices](#a-voice-per-personality) and
  [Voices kept loaded](#voices-kept-loaded). Everything below it (the personalities, what the voice says, space
  chatter, the crew, speed and volume) works with either voice.
- **Without Piper installed**, the browser's own voice speaks. With Piper, the browser's voice is never used: a line
  Piper can't say is not said (what you asked for is still shown as a caption).

### The browser's voice

**Speak with: Piper / this browser's voice** (⚙ Settings → Voice) chooses the browser's voice instead, and then which
of its voices. They are grouped by language, yours first; ▶ says a sample. The list shows only while it is chosen. It
is per browser, as each has voices of its own. Some browsers have good ones: Edge's natural voices, for one.

- **One voice says everything:** chosen, the browser says every line, the co-pilot's too, in that one voice, and the
  Piper box is hidden.
- **The personalities and the crew keep working** (their words, names and who says what). Only their own voices are
  Piper's, so the crew table drops its Voice and Speaker columns and its ▶ speaks in the browser's voice.
- **Space chatter's dialogues** need two voices, so with the browser's voice each station talks alone.
- **Play speech and sounds on this PC** then plays only the sounds.
- **Your Piper choices** are kept for when you switch back. The voice picked also speaks where Outrider has no Piper at
  all.
- **A click first:** Chrome and Edge let a page speak only after a click on it. Until then the red pill asks for one
  and the line waits for it (Firefox does not ask).

### "Click Here To Allow Audio"

A browser plays no sound on a page until you click on it, and Outrider reloads the page itself after an update. When
the window that speaks is held back like this:

- a red **🔇 Click Here To Allow Audio** pill appears on the menu bar (and 🔇 in the tab's title);
- the tablet's caption line says the PC's page needs a click;
- the lines wait: they play once you click, or are dropped if they are no longer news.

"Play speech and sounds on this PC" needs no click (see [How it behaves](#-how-it-behaves)). To never be asked, allow
sound for the page in the browser (Chrome: Site settings → Sound: Allow; Firefox: Autoplay: Allow Audio and Video).

## 🎙 The Voice lab

**🎙 Voice lab** (⚙ Settings → Voice) is where you try voices out first. It plays in the browser you are using,
wherever Outrider runs (a Docker server too).

- **Voice:** pick an installed voice and a speed, then **▶ Hear it**. **Use this voice** makes it Outrider's voice
  (with that speed).
- **Speakers:** some Piper voices are many people in one download (`en_GB-vctk-medium` has 109,
  `en_US-libritts_r-medium` about 900). The lab shows a speaker list for those: **‹ ›** step through them and **🎲**
  picks one at random, each played as you go. The speaker you use is kept for that voice, and Settings → Voice shows it
  beside the voice, where you can change it too.
- **Give to this personality** (beside Use this voice) makes the voice and speaker picked there one personality's own
  instead (see [A voice per personality](#a-voice-per-personality)). **Assign to a crew member** makes them one crew
  member's (see [The crew](#-the-crew)).
- **More voices** lists every Piper voice by language, sorted by name, quality or size.
  - **▶ sample** plays Piper's own recording of a voice (from its website) before you download anything.
  - **Download** fetches it without switching. When it is ready it is picked above, so you can ▶ Hear it (and its
    speakers) and press Use this voice if you like it.
  - **Select** picks one you already have.
- **Community voices** are in More voices too, marked **community**: voices made by others, not by Piper's project.
  - More voices shows one language at a time, starting with your own voice's: warmf, Mira and ManyVoice are under
    English (United States), LibriVox under English (Australia).
  - Hover the word for who made it, its licence and what it is; a click opens its page. Their ▶ sample is the maker's
    own recording, where there is one.
  - There are only a few, each checked before it was listed: free to use, its training stated, not a copy of a real
    person's or a character's voice, and tried in Outrider. Each downloads the exact files Outrider was tried with.

  | Voice | What it is | Licence |
  |---|---|---|
  | **warmf** (`en_US-warmf-medium`) | American English, a young woman's voice | CC BY 4.0, by sushanth9 |
  | **Mira** (`en_US-mira-medium`) | American English, a woman's voice (LJSpeech's timbre) | CC0 1.0, by BTimber |
  | **LibriVox** (`en_AU-librivox-medium`) | Ten Australian English speakers (Piper has no Australian voice of its own) | CC BY 4.0, by DataCraftsmanAustralia |
  | **ManyVoice** (`en_US-manyvoice-medium`) | Sixteen speakers, twelve American and four British | Public domain, by Bryce Beattie |

- **A voice of your own:** any Piper voice you find elsewhere works too.
  - Put its two files in `data/piper-voices/` where Outrider runs, named alike: `name.onnx` and `name.onnx.json` (for
    example `en_US-myvoice-medium.onnx` and `en_US-myvoice-medium.onnx.json`). Rename them if they come named
    otherwise, keeping the endings.
  - It is then an installed voice like any other: in Main voice, the lab, a personality or a crew member.
  - Outrider lists only the voices above, so what you add yourself is your choice (check its licence, and whose voice
    it copies). [PiperHub](https://piperhub.org/) is a community catalogue of Piper voices, with samples, if you want
    to look further.
- **Lines:** pick an alert and a personality for **▶ Random line** (filled with made-up values), or **▶ Audition** for
  eight key alerts in a row. A personality with a voice or speaker of its own speaks in it.
  - **▶ Audition: by crew** has each crew member say one of its own lines in its own voice and personality.
  - **▶ Audition: crew lines** plays one line where a crew member mentions another for each alert that has them, in
    each personality (or the one picked). It uses your crew's names, and made-up ones for a member without.
  - **✂ Cut this line** bans the line just played, like 👎.
- **Your own words:** type anything for **▶ Speak**, or **⬇ Save WAV** to keep it (in a browser: the Android app saves
  no file the page makes).
- **How is it said:** a word the voice says wrong, said your way. Pick or type the word, and write how it sounds as
  syllables joined by "-" with the stressed one in capitals (**fon-TIK-yoo-loo-uh**). "uh", "eh", "ih" are short
  sounds; the rest is spelled plainly as English says it: kew, few, NIGH.
  - **▶ this way** plays it, **Save** keeps it, **▶ as now** plays the word as it is said today, and **↺ mine out**
    takes yours back out.
  - **▶ as a sector** plays a word (or two) read as a sector's name. Below the box are the sectors you have visited
    most: ▶ plays one, and a click on one of its words puts it in the box with the rule's reading, ready to change.

## 🔤 How names are said

- **Body names are said letter by letter.** With an English Piper voice, "A 1" is "ay one" (not "uh one") and "ABC 3 a"
  is "ay, bee, see, three, ay", each letter clearly. Only a body's letters are spelled out: system, station and carrier
  names are read as they are written.
- **System names are said properly:** "Drojau LL-O b26-3" is said "Drojau L L O, b 26 3".
- **The exobiology names are said the usual way** (Piper voices in English only). espeak's English rules mangle their Latin ("Fonticulua", "Osseus",
  "Clypeus Lacrimam"). So Outrider ships how each genus and species word is said, a first pass in the community's usual
  (anglicised) reading: "fon-TIK-yoo-loo-uh", "OSS-ee-uss", "KLIP-ee-uss LAK-rim-am".
- **Yours go on top**, in `data/pronounce.json` (the voice lab's How is it said box writes it): a station, a carrier, a
  system name, your commander name, or a shipped word said differently. This is for Piper voices in English only; the
  browser's own speech reads as it always has.
- **Sector names are read by rule.** The game builds the names of procedural sectors (Smojooe, Flyeia Hypa, Synuefe)
  from a fixed set of pieces, so Outrider reads every one the same way instead of listing them.
  - It splits the word into syllables and says each as English would ("SMOH-joo", "fligh-AY-uh HIGH-puh",
    "sigh-NOO-fee"). The stress is on the first of two syllables, and on the second last of more.
  - Only a sector right before a system's code is read this way (Smojooe AR-E b25-8). Hand-named sectors (Col 285
    Sector, Hyades Sector) and the Dark Regions are read as written.
  - A sector word of yours in How is it said wins over the rule. There is no official way to say these: the rule aims
    to be consistent and natural, and yours can say any of them your way.

## 🎭 Personalities

Outrider ships these personalities:

- **Down to business, sarcastic and sweet**, up to fifty lines per alert each (fifty for most).
- **US Navy** and **Royal Navy** ("by the book"): professional alerts, crisp reports, a friendlier "Skipper" between
  watches. They call you Captain or Sir.
- **Vulcan:** dry, precise, never excited, never swears, a little disappointed in its human captain.
- **Ivanova (Station Cmdr):** temperamental, fatalistic, bored by routine exploration and eager for action, full of tall
  tales. It calls you Commander or Sir.
- **Good Ol' Boy** and **Southern Belle**, the southern pair: warm, playful, slow to anger, full of family sayings, the
  old days and food. Buddy and partner, or sugar and darlin'.
- **Klingon:** loud, honour-bound, exploration as the hunt. It calls you Captain, Sir, Commander or My Lord.
- **Scoundrel:** a cocky smuggler who cares about credits, calls you buddy and pal, and tells stories about the Hutton
  twins.

### Choosing and tuning

- **Main personality** (under the Piper box) picks one of them. With the crew off, the main voice and personality say
  every alert; with it on, they are the XO's (see [The crew](#-the-crew)).
- **A mix…**, its last entry, shows a box per personality: tick several and the lines come from all of them. **One
  personality per system** holds one character a system.
- **With profanity** uses the swearing versions the share of the time you set (50% by default). It names the
  personalities that never swear ("all but Down to business, Vulcan").
- **Danger alerts always down to business** (on by default): danger is said plainly, never sworn.
- **Your names.** Commander names are often unpronounceable, so the voice calls you by the names in **Call me** (default
  "Boss, Hefay, Sir"). A personality with forms of address of its own (a naval one's "Captain") uses those instead.
- **Speed.** 1× is the voice's own pace. Some Piper voices respond to it less than others.

<a id="your-own-personality"></a>
### Your own lines and personalities

- **Your own lines.** Edit `resources/speech.json` (or a copy named by `speech_file`) to change lines; no restart
  needed. To name a crew member in a line, see [Naming a crew member in your lines](#naming-a-crew-member-in-your-lines).
- **Your own personality** is a file of its own, in the same format as `speech.json` but holding one personality:
  - its entry under `"styles"`: a label, and optionally `"names"` (how it calls you, e.g. `["Captain", "Sir"]`), plus a
    voice of its own (see [A voice per personality](#a-voice-per-personality));
  - under `"lines"`, its lists for each alert: `"pirate"` and, if it swears, `"pirate_profane"`. Each alert's `"when"`
    in `speech.json` says when it is spoken and which `{placeholders}` it can fill.
- **Where it goes:** put the file in `data/personalities/` (beside a speech file of your own: `personalities/` next to
  it). It shows in Settings → Voice at once, with how many of the alerts it covers while it is incomplete (the other
  personalities ticked, else business, say the rest). It shows in the voice lab too, where you can hear its lines and
  cut the ones you don't like.
- **Changing one of Outrider's:** its own personality files are in `resources/personalities/`. A copy of one in
  `data/personalities/` under the same name replaces it, so an update never overwrites your changes.
- **A problem in a file** is shown in Settings, and the file's last good copy stays in use.
- **To share a personality**, share its file.
- **To start one,** `python3 -m outrider.speech --skeleton "Pirate" --profane` (`--names "Cap'n, Skipper"` for how it
  calls you) writes `data/personalities/pirate.json` with every alert in it. Each has its `"_when"` (when it is said,
  and its placeholders) and empty lists to fill. It never writes over a file that is there, and refuses the name of a
  personality Outrider ships (yours would be left out: copy that one's own file instead).

### A voice per personality

⚙ Settings → Voice → **Personality voices** gives each personality a voice of its own, or another person of a
several-person voice.

- **Pick the voice** (and the speaker, for a voice of many people), **▶** to hear one of its lines, **reset** for what
  the lines file says again.
- **Kept by Outrider,** so every browser and the tablet say each personality the same way.
- **In `speech.json`**, a personality can also name its own installed Piper voice, speaker and speed:
  `"sarcastic": {"label": "Sarcastic", "voice": "en_US-ryan-high", "speed": 1.1}`, or
  `"sweet": {"label": "Sweet", "speaker": 12}` for person 12 of the main voice. A pick in Settings wins over the file's
  voice and speaker.
- Each extra voice takes memory: see [Voices kept loaded](#voices-kept-loaded).

### Voices kept loaded

Every different voice besides the main one is loaded on its own: about 100 MB of memory for a medium voice, 170 MB for a
high one. The people of one many-speaker voice (vctk's 109, say) share a single load.

- **The cost:** whenever such a voice is in use (a personality's or a crew member's), ⚙ Settings → Voice says how many
  and what they cost on the machine that speaks (amber above 500 MB, red above 1 GB).
- **Keep loaded** picks how many stay loaded beside the main voice: 1 up to the voices in use, or all; by default the
  voices in use, up to 4. A voice set aside waits about a second when it speaks again.
- **Load them at start** (off by default) loads them when Outrider starts, so even the first line of each has no delay.
- Both are written into the config file (`[speech] voices_loaded` and `voices_preload`), since they are about that
  machine, and take effect at once.

## 👥 The crew

Off by default: one voice for everything. Tick **Split the alerts among a crew** in ⚙ Settings → Voice → Crew and each
alert is said by a crew member in its own personality and voice. You know who is talking (and what about) before the
sentence ends.

| Crew member | Speaks for |
|---|---|
| XO / Co-pilot | the main voice: voice answers, the status report, the co-pilot, the hush and speech on |
| Navigator | jumps and every route line (the Highway, survey and trade routes), fuel short of a refuel, last scoop, auto-target, wrong target, supercharges, surface pins |
| Science Officer | target verdicts, arrivals, the honk, briefings, the FSS, mapped planets, high-g approaches, bio bodies ahead, leaving with work left, codex, phenomena, green gas giants, rare stars, surface sites, signals, curiosities, geology codex pictures |
| Exobiologist | valuable bodies, sampling, Exomastery routes, plant codex pictures |
| Chief Engineer | fuel, tank full, scooping stopped, jumponium, hull and heat, modules left off after a repair (life support is Tactical's while Danger lines always in Tactical's voice is on), the suit running low |
| Quartermaster | sales, unsold data, your carrier, its jump stages, its upkeep and its trips, losses |
| Comms Officer | the game's start and exit, someone scanning your firsts, an upload on hold, docking pads and refusals, a bounty on you (Tactical's while Danger lines always in Tactical's voice is on), other players' chat (see [Chat read aloud](#-chat-read-aloud)) |
| Tactical | every danger line (while Danger lines always in Tactical's voice is on) |
| Mining Officer | the Rhino's rigs, rings to mine, limpets and the hold (nearly full, full, where to sell), the prospector call-out and motherlodes, the stint's best rock |

### Setting up the crew

- **The table.** A row per crew member:
  - an optional **Name**, shown in Settings and the voice lab, and said when another crew member mentions it (see
    [Crew lines](#crew-lines));
  - its **Personality** (whose lines it says) and **Voice** (and **Speaker**, for a voice of many people);
  - **Chatter**: whether it takes part in [Space chatter](#-space-chatter);
  - what it **speaks for**, **▶** to hear one of its lines and **↺** to put it back to "as the XO".

  The XO row is the main voice and the personalities you ticked: changing its voice changes the main voice.
- **The XO stands in.** A new crew starts with everyone "as the XO", so switching it on changes nothing you hear until
  you give a member a voice of its own. A member left "as the personality" speaks in that personality's voice
  (Personality voices).
- **No line is ever lost.** Whenever a member cannot speak (its voice not installed or failing to load), the XO says
  the line instead. The table says why under its name, and Show log says it once.
- **Danger lines always in Tactical's voice** (on by default): hull, heat, interdiction, life support left off, the suit
  running low, the fuel warnings, your carrier leaving without you, a ship lost, a rig too far, a bounty on you. So a
  danger line is never mistaken for chatter. Off, they stay with their alert's crew member. Danger still comes first
  either way.
- **Who says which alert:** ⚙ Settings → Alerts has a **Crew** column while the crew is on: move any alert to another
  member there.
  - Each drop-down marks the member the alert starts with (**· default**).
  - **(Revert to Crew Defaults)** in the column's heading puts every alert back to it at once, after asking, keeping the
    names, voices and personalities.
  - A danger alert says "spoken by Tactical (danger)" while that switch is on.
- **Kept by Outrider,** so every browser and the tablet (with Play alerts here) speak with the crew. The tablet's own
  Settings has none of this: the crew is set on the PC.

### Crew lines

With the crew on, some lines have one crew member mention another: "Fuel 18 percent. Ask the Navigator for the nearest
scoopable star."

- **How many:** about 3 per alert in Down to business, Sarcastic and Sweet and loving and their swearing versions, for
  27 alerts: arrivals, briefings, bodies, biology, the codex, rare stars, fuel, the hull, sales, your carrier, firsts
  scanned by others, the session's end and more. Sarcastic adds an upload on hold and the carrier's upkeep. The other
  personalities have one to three in all.
- **Names:** a member with a name is called by it ("Ask Mira"); without one, by its role.
- **Only with the crew on:** with it off you hear exactly the lines you heard before.
- **Never by the member they mention:** move the fuel alerts to the Navigator and the lines that mention the Navigator
  are left out for them. Nor by a member with the same name: one person covering two roles (the same name given to the
  Science Officer and the Exobiologist) never says their own name.
- **▶ Audition: crew lines** (here and in the voice lab) plays them.

### Naming a crew member in your lines

In `speech.json`, any line may name a crew member with these placeholders. Each says the member's name when it has one,
else its role, with a capital when it starts a sentence (the line's start, or after ". ", "! ", "? " or "... "):

| Placeholder | Says (mid-sentence) | At a sentence's start |
|---|---|---|
| `{navigator}` | the Navigator | The Navigator |
| `{science}` | the Science Officer | The Science Officer |
| `{exobiologist}` | the Exobiologist | The Exobiologist |
| `{engineer}` | the Engineer | The Engineer |
| `{quartermaster}` | the Quartermaster | The Quartermaster |
| `{comms}` | Comms | Comms |
| `{tactical}` | Tactical | Tactical |
| `{mining}` | the Mining Officer | The Mining Officer |
| `{xo}` | the XO (said "ex-OH") | The XO |

- **Talk about the member, never to it:** "ask {navigator}", not "{navigator}, plot a course" (that would be "the
  Navigator, plot a course").
- **Never the member who says the alert:** a line may not mention it (the Engineer never says `{engineer}`; danger
  lines, Tactical's, never `{tactical}`).
- **Keep lines that mention nobody:** every alert keeps some, for when the crew is off.
- Settings → Voice reports either mistake, and a 👎 that would leave an alert only crew lines is refused.

## 💬 What it says

- **Arrival briefing.** One sentence after the honk: "Known. 12 bodies. Scoopable M star. The Earth-like world at A 2
  is unmapped, 1.4 million."
  - Entering a new galactic region opens it ("Entering the Norma Arm.").
  - Back where first-discovery scans died with a ship, it names them ("You lost 12 scans here: rescan them, 4.1M."), and
    the FSS debrief puts them first.
- **Routine systems: sound only** (a tick, off by default) plays a soft two-note sound instead of the briefing where
  there is nothing to do.
  - A system with lost scans to redo is never routine.
  - Nor is one whose Spansh data predates Odyssey, until your own scans have every body. Its briefing ends "Spansh's
    data here is from February 2019, before Odyssey: worth a rescan" (and how many thin-atmosphere worlds may hold
    life), since "everything known" there means little.
- **FSS debrief:** what is worth doing once every body is found.
- **Signals** as the FSS finds them: in ⚙ Settings → Voice → What the voice says, biological, geological, and
  **possible new codex entries**, each its own tick.
  - **Possible new codex entries** says, once the body's scan is in, what its signals could log that your codex lacks,
    as Here's ✦ (this region) and ✪ (never logged) mark it: "Possible new codex entries on body A 3: Bacterium Acies -
    Teal, new in this region; Water Ice Geyser, never logged". Four names at most, then "and 2 more"; once per body
    each visit.
    - It is on by default and said whether or not the counts are.
    - Its geology is said at once (it depends on the body alone). Its biology is said at once only when every genus
      the body could have is new to you. While some are and some are not and bodies are still unscanned (a star yet to
      be scanned can rule a genus in or out), it waits until you have scanned every body of the system, and is said
      then if it still is.
- **The jump line** ("Jumping to Hwy Stop 38") is said once you are in the hyperspace tunnel, not over the game's own
  countdown call. It has its own varied lines in `speech.json` (`fsd_charge`).
  - It says whether the star ahead is scoopable, and any hazard ("Neutron star ahead: throttle down on arrival, mind the
    jet cone."). The scoop and hazard warnings are said after it.
  - **Say the hazard when the FSD charges for a neutron star, white dwarf or black hole** is in What the voice says, on
    by default.
- **Greeting and goodbye:** what is at stake after a long break (and any core module under your level), and a session
  recap when you quit.
- **Exobiology:** leaving a body mid-run warns; the third sample says what it paid and what is left. Within 100 m of a
  plant you tagged where the next sample would count, it says so ("Tagged Tussock, 80 metres").
- **Approach:** "2.6 g. 480 million aboard, 3.2 rebuys. Land gently." No rebuys for a ship bought with Arx, whose hull
  has no credit value.
- **Fuel:** low fuel where you can't scoop, and the **top-up warning** before a likely dry stretch.
  - On a Highway route: "Fuel won't reach Hwy Stop 42, 4 jumps out. Scoop to at least 25 tonnes." A danger line:
    business wording unless you untick that.
  - At the last scoopable star before a dry stretch: "The next 3 stars on your route are not scoopable. This is your last
    chance to top off before you need to call the Fuel Rats." A danger line too.
- **Jumponium** (off by default): the best landable body with a material your FSD injections are short of ("B 4 has
  polonium, 1.3 percent.").
- **Mapped** (off by default: **Say when a planet is mapped**, or `speak_mapped`): after each DSS mapping, "A 2 mapped
  efficiently, 3.4 million. Next: biology on C 2, up to 19 million."
  - It says so when you went over the probe target, and "Nothing else here over your levels" when the system is done.
  - A map to do next gives the body's value without and with your bonuses: "Next: map 7, 771 thousand, 2.2 million with
    bonuses".
- **Ship-loss debrief:** what went down with the ship and the nearest lost system to go back to.

## 🔈 How it behaves

- **Most urgent first.** Danger jumps the queue. Lines that waited over 20 seconds, or are about a system you've left,
  are dropped. Charging the frame shift drive clears the queue.
- **No repeats too soon.** Each alert goes through every line in your personalities before any comes round again. The
  browser remembers what you have heard across reloads.
- **Hush.** The **▾** beside 🗣 hushes for 10 minutes, 30 minutes or until the next jump, the alerts' sounds too (the
  targeting sound among them). Danger and anything you ask for still speak. The hush is kept by Outrider, so a hush from
  a tablet, the co-pilot button or a [question by voice](#-ask-outrider-by-voice) ("hush for ten minutes") quiets the PC
  too.
- **One window speaks.** With the page open in several windows, only one speaks and plays sounds, so nothing is said
  twice. **Speak from this window** takes over; **This screen speaks: auto / always / never** sets it per browser. A
  tablet with **Play alerts here** speaks as well, whatever the PC does (see [On a tablet](tablet.md)).
- **Play speech and sounds on this PC.** Ticked in the dialog, the PC running Outrider plays the voice and sounds
  itself: no click to allow audio, and the voice comes from the PC even with the page on a tablet (a page must still be
  open). Linux only: `pw-play`, `paplay`, `aplay` or `ffplay` (`[speech] server_player`). Not in Docker: a server has
  no speakers to play on.
- **Volume** (in the dialog, per device) sets Outrider's own voice and sounds, in the browser or on the PC.
- **Your own sounds:** `[speech] sound_dir` names a folder of `<name>.wav` files (fanfare, thud, chime, alert… the names
  in `static/sounds.json`), up to 3 seconds each. Each replaces that sound in the browser and on the PC. The dialog
  lists the ones it uses and why any file is not used.
- **The last line said** shows beside the header's icons, with ▶ to hear it again.
- **Lost contact.** If Outrider stops answering for 30 seconds, the speaking window says "Lost contact with Outrider. No
  alerts until it is back." in your Piper voice (made in advance while the link was up; without Piper, the alert
  sound). It says "Back in contact" when it returns.

## 🌌 Space chatter

Off by default. Tick **Talk in quiet moments** in ⚙ Settings → Voice → Space chatter and, after a while with no alert,
someone says something: in supercruise, or while you are on foot or in the SRV on a planet. **▶ Try chatter** says one
now.

- **What it says:** every personality has its own.
  - On its own, about 60 lines for supercruise (some knowing the system, how long you have been in supercruise, the
    session's jumps and first discoveries), and 30 each for a planet with the ship landed nearby or up in orbit.
  - Between stations, a question and an answer on 18 topics, about a dozen of each per personality. Mostly their own
    work (fuel, the route, the drive, the ship, biology, the stars, the money, mining, threats, traffic, the captain, a
    quiet watch), and sometimes something personal (family, home, food, the best day, a fortune, life before this
    ship).
  - Swearing versions for the personalities that swear.
- **When:** never while you are docked or on foot in a station, in a taxi or multicrew, in danger, overheating, low on
  fuel, charging the FSD, low on oxygen or health on foot, or with a map, the FSS, the DSS or the codex open.
  - The data you carry never stops it.
  - It waits a minute after you enter supercruise or step out on a planet.
  - It never talks over anything said or waiting to be said, and an alert always comes first.
- **How often**, five steps from quietest: Rare, Occasional, Normal, Chatty and Non-stop. Each sets the quiet before it
  talks: no alert for 15, 10, 7, 4 or 2 minutes, and 15 to 30, 10 to 20, 7 to 14, 4 to 8 or 2 to 4 minutes since the
  last chatter. Rare also stops at 3 an hour.
- **With the crew on,** the stations talk among themselves. Now and then one asks another about its work (fuel, the
  route, the stars, the money, the life you sample...) or, about a quarter of the time, something personal. It gets an
  answer, sometimes with a last word back.
  - Two stations of the same personality, or with the same voice, never talk to each other.
  - They call each other by name when you gave one, else by station.
  - The Crew table's **Chatter** column leaves any of them out.
- **Name the speaker in captions** (per browser) puts "Engineer (Mira):" before each line.
- **An alert mid-conversation** drops the rest of the conversation.
- Chatter lines can be banned in [Spoken lines](#-spoken-lines-what-was-said-and-banning-lines) like any other.

## 📻 Chat read aloud

Off by default. Tick **Read aloud** on the **Chat** line in ⚙ Settings → Voice and Comms reads other players' messages
to you: squadron, wing and direct messages by default, local and voice chat if you tick them, NPCs never.

- **How it starts:** `<CommanderName>: …` (the default), `Commander <CommanderName> on <Channel>: …` (say, "Commander
  Kurbo on Squadron: …"), or the message alone. The caption strip always shows `<CommanderName>: …`.
- **The pace:** several messages from one commander in a row are read as one, at most one every 15 seconds.
  - With more waiting, the first is read and the rest summed up ("And 3 more on Squadron").
  - Anything waiting over a minute is shown in the captions but not read.
  - A message that mentions your commander name is read at once, even from a channel you did not tick.
- **As written:** a link is said "a link", emoji are left out. Their words, swearing included, are read as they wrote
  them (your profanity setting is about Outrider's own lines). Up to about 300 characters, then "and more".
- **When:** after any alert, never while hushed; only what arrives while the page is open (never a backlog).
- **🔇 in Spoken lines** beside a chat line mutes that commander; the Chat line lists the muted ones with ✕ to undo.
- **Its alert row:** it is the **Players' chat** row of ⚙ Settings → Alerts (speak only, by default), and the overlay's
  Alerts panel shows it there.
- **Private:** other players' words are never written to Outrider's log or its database, and never kept in the voice's
  cache.

## 👎 Spoken lines: what was said, and banning lines

Open ⚙ Settings and its **Spoken lines** section. It lists this window's last 100 alerts and what became of each: said,
cut short, dropped or silent, and why. **copy** puts it on the clipboard.

- **This session**, above the list, counts each alert's lines, noisiest first ("Arrival brief 42 · FSD charge 40
  (3 dropped)"). **🔇** beside one stops speaking that alert (its 🗣 tick), with an undo.
- **👎** beside a line means you never hear that wording again, in any browser.
- **"3 lines banned · review / undo"** above the list lets you take a ban back.
- **Bans live in** `data/speech_banned.json` (beside your own copy when `speech_file` names one), so editing
  `speech.json` never loses them. If you edit `speech_banned.json` by hand and it can't be read, Settings says so, the bans read
  before stay, and 👎 is refused until it is mended.
- The last line of a list can't be banned, so no alert ever goes quiet.

## 🎙 Ask Outrider by voice

The Android app asks Outrider a question out loud, after its wake word or a tap on Ask. The answer is said in your Piper
voice by the window that speaks (a PC browser, or the tablet with Play alerts here) and shown as a caption on every open
page.

### What it knows without an AI

Outrider answers these without any AI. Their phrases are in `resources/ask.json`; edit them freely (Outrider reads them
at start).

- **where am I:** the system, its region and the body you are on or near.
- **status report.**
- **fuel**, with your jump range ("how far can I jump").
- **unsold.**
- **next stop** of whichever route you follow: the Highway, Road to Riches, Exomastery, a world, sweep or trade route,
  the one plotted last. Else your next stop, else the route plotted in the game. A route at its last stop says so, or
  gives way to the other one you follow.
- **what's left here**, by the same levels as Now's suggested order.
- **nearest unvisited.**
- **nearest scoopable star:** the nearest known one from you, and whether it is within one jump. The star you are at
  comes first, when it scoops; most unreported stars can be scooped too.
- **nearest station**, or carrier, Vista, cartographics, repair, refuel, shipyard, outfitting, material trader, raw,
  manufactured or encoded ("data") material trader, "where can I sell" (see
  [Nearest place to dock](plot-route.md#-nearest-place-to-dock)). A place further than 500 ly also gets a neutron route
  plotted there while you follow none.
- **nearest green gas giant:** a guess from what Outrider has cached (see
  [Potential green gas giants](exploration.md#-potential-green-gas-giants)).
- **FSD injections** ("can I still make an FSD injection?"): how many of each grade, and what runs out first when it is
  two or fewer.
- **how far today:** jumps, light years, first discoveries, maps and samples since midnight; "how far this session" for
  the latest session.
- **this body:** the body you are on, fly near or have targeted: its type, gravity, value, biology and geology.
- **left behind:** the nearest one or two systems within 100 ly with work over your `body_highlight_level` and your
  bio minimums (as the PC's page set them; species under the per-species minimum left out; with Count first footfall,
  judged with each body's ×5).
- **bookmark this system** (any words after it are its note: "bookmark this system ringed water world") and **remove
  the bookmark**.
- **say that again:** the last line, again, in the window that speaks.
- **show** a page on the tablet ("show Nearby", "open Bio", "open Plot Route", "back to Now").
- **hush** and **unhush.** A hush can take a time: "hush for ten minutes", "quiet until the next jump" (30 minutes when
  you say none; another time gets the nearer of 10 and 30 minutes).

### Voice commands

**Voice commands** (⚙ Settings → Voice, the fold at the end; on the tablet, Settings → **Voice commands…**) lists them
all, grouped, from that file. It shows what each one does, every phrase that asks it, and the words that narrow it
("vista", "repair", "carrier", "raw" beside "trader"; "for ten minutes", "until the next jump"; "session"). Find a
setting finds it by "voice commands" or "phrases", and by a phrase's own words ("nearest vista").

### Questions asked

**Questions asked** (⚙ Settings, the last section) shows what the voice heard, newest first:

- the words, which phrase they matched and what that asks for ("matched “status report” → a status report"), or "no
  phrase matched (AI off)", or what the AI did (its rounds and the tools it looked at, or why it failed);
- then the answer.

A misheard word or two phrases that clash show up there; **copy** puts it on the clipboard. Outrider keeps the last 50
questions from every device in its memory only (a restart clears them), behind the password like the rest of the page,
and never the AI's key.

### The AI layer

Anything else goes to an optional AI layer, off by default (`[assistant] enabled = false`, also in ⚙ Settings →
Server). It sends nothing anywhere until you set it up.

- **What it needs:** an OpenAI-compatible endpoint (`base_url`: Ollama on your PC, Venice.ai, OpenAI, OpenRouter...), a
  `model` that can call tools, and an `api_key` that never leaves Outrider.
- **What it can do:** the AI gets the same read-only tools as the MCP bridge (see
  [Ask an AI about your game](#-ask-an-ai-about-your-game)), so it can look things up but never act.
- **Privacy:** with a cloud provider, your question and what the tools answer go to that provider; a local model keeps
  everything at home.
- **Try your model** with real questions: tool calling varies, and a slow model runs into `timeout`.

## 🤖 Ask an AI about your game

An AI client you already use (Claude Code, the Claude desktop app, or any other MCP client) can ask Outrider questions
in plain language: "what's worth landing on here?", "how much am I carrying unsold?", "what's left within 50 ly?",
"how far to the next refuel on the highway?".

Your client starts `python3 -m outrider.mcp` when it needs it (nothing to run or switch on in Outrider). It reads your
running Outrider and answers through fourteen read-only tools: current status, this system, nearby systems, the nearest
unvisited system, the nearest scoopable star, the nearest place to dock, the nearest potential green gas giants, one
body, unsold data, work left behind, the Highway route, the next stop of whichever route you follow, travel history and
materials. It can only read: it never presses keys, plots, bookmarks or hushes anything. Nothing extra to install.

- **Claude Code**, from the Outrider folder: `claude mcp add --transport stdio outrider -- python3 -m outrider.mcp`
  (add `--scope user` to have it in every project). Use the venv's python if Outrider runs in one.
- **Claude desktop app:** add to `claude_desktop_config.json` under `mcpServers`:
  `"outrider": {"command": "python3", "args": ["/path/to/Outrider/outrider/mcp.py"]}` (the full path; use the venv's
  python as the command if Outrider runs in one).
- **An Outrider elsewhere** (a Docker server): the bridge runs on the computer with your AI client, from a checkout of
  this repository. Set `[mcp] url` (`"http://server:8025"`) and `[mcp] password` (its `[server] password`; or `--url`
  and `--password`), and it signs in.
- **When it can't reach Outrider:** if Outrider isn't running, the tools say so. If it refuses the host name in
  `[mcp] url` (one not in its `[server] allowed_hosts`), they say that, in Outrider's own words.
- **Rows and tools:** `[mcp] max_rows` caps how many rows a list answers with (25). `python3 -m outrider.mcp --list`
  shows the tools.
- **Privacy:** Outrider uploads nothing, but what the tools answer goes to your AI client's provider like anything else
  you type into it. A client running a local model keeps everything on your PC.

---

[ED Outrider](../../README.md) · [What's new](whats-new.md) · [Install and run](install.md) · [The views](views.md) · [Now](now.md) · [Exploring](exploration.md) · [Plot Route](plot-route.md) · [Cargo and trading](cargo-and-trading.md) · **Voice and alerts** · [Automation](automation.md) · [On a tablet](tablet.md) · [In-game overlay](overlay.md) · [Uploads](uploads.md) · [Settings](settings.md) · [For the curious](for-developers.md)
