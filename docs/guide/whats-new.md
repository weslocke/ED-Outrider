[ED Outrider](../../README.md) · **What's new** · [Install and run](install.md) · [The views](views.md) · [Now](now.md) · [Exploring](exploration.md) · [Plot Route](plot-route.md) · [Cargo and trading](cargo-and-trading.md) · [Voice and alerts](voice-and-alerts.md) · [Automation](automation.md) · [On a tablet](tablet.md) · [In-game overlay](overlay.md) · [Uploads](uploads.md) · [Settings](settings.md) · [For the curious](for-developers.md)

# What's new

What each release brings you, newest first: new things to try, settings worth a look, and anything that changes how
Outrider behaves. When a new release is out, a small **⬆ Update** pill appears in Outrider's header with how to get it.

> [!TIP]
> Updating from an older version? Read every section between yours and the newest: each one only lists what
> changed since the release before it.

---

## 2026.12.26 · 26 December 2026 · Boxing Day Release

**Every hotspot you mine rated by its own mineral, core mining followed core by core, EDDB2 with its flight plans, bio
levels that can count the first-footfall ×5, and about 200 fixes from three reviews of the code.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (for the hotspot record, your cores, and first footfall bonuses on
> bodies scanned long ago): a few seconds, or a few minutes for years of journals. Outrider **backs up your database
> first**, and the page shows how far it has got. Your bookmarks, pins, routes and settings are kept. To go back to
> 2026.12.20 afterwards, restore that backup: see [Install and run](install.md).

### ⛏ Mining

- **Which hotspot is worth going back to:** CMDR → Sessions → Hotspots rates each one by its own mineral: how many rocks
  had it, its share in those, and **per rock**, its share over all of them, the figure to compare by. Open one for a graph
  of every rock, a line per trip and a note of your own. See [The views](views.md#sessions-and-hotspots).
- **Two Platinum hotspots in one ring** have the same name in the game: click **1** or **2** on Now's mining line and
  each keeps its own record. Write its note there too ("far side").
- **Core mining:** each core is kept, with its mineral, whether you cracked it and what it gave. Hotspots are rated by
  cores an hour and tons a core, and Now, the overlay, the recap and Sessions all say how the run is going.
- **A mining session's line** says found, average and hit rate, hotspot by hotspot.
- **On the tablet,** Now's mining line stays while the system map is up.

### 🌐 EDDB2

- **EDDB2** ([eddb2.io](https://eddb2.io/)) is a fourth upload, off until you give it your key: your position, ship and
  route go to your own account there, seen by nobody else.
- **Its flight plans become your trade route** in Plot Route, followed and talked through like any other, and its copy
  buttons can reach your game PC's clipboard. See [Uploads](uploads.md).

### 🧬 Biology and what a world is worth

- **Count first footfall** (Zafford, #34) in Settings → Worth stopping for: the bio levels, the FSS call-out and Here's
  violet highlight judge a body with the ×5 it would pay you. Off until you tick it.
- **Call-outs say what you would be paid:** a valuable planet with its first-discovery and first-mapped bonuses, a
  body's biology with the ×5.
- **Leaving a body** no longer warns of species that together fall short of your bio minimum.

### 🧑‍🚀 Your CMDR and your carrier

- **Data aboard at a carrier:** the Unsold tile says what a fleet carrier would pay beside a station's price, and the
  Exploration rank says how far the data aboard would take you.
- **Credits to the next Explorer rank** are right straight after a promotion.
- **Your carrier's cargo** has a Category column, and sorts by any heading.

### 🖥 The page

- **Where I am** shows the system's security and your standing in a populated system (Kurbo26, #35).
- **A key for Nearby's icons** under the list, in Boxel mode too.
- **Cancel plot** under a route's list, so the plot form need not be opened to drop it.
- **Auto-target pastes the system name on a keyboard that isn't a US or UK one** (Nugman, #37): a German one typed "ß"
  for "-". This is the new **automatic**, in Settings → Auto-target; if you had chosen "pasted", it stays.
- **Auto-target says "already the target"** instead of seeming to do nothing.
- **The sound button is a bell** (🔔 / 🔕): it only ever switched the alert sounds; the voice is 🗣.
- **The Data tile** lays the uploads out in two columns.
- **An upload EDMC is already sending** is greyed out, with the reason under it.
- **The Copperhead** has its name (Kurbo26, #36). Its picture is still to come.

### 🔧 Fixes

- **The overlay in the wrong place on KDE Plasma under Wayland** (#33): the log now says which window it follows, and
  Outrider tells you when a missing `xwininfo` is why. A scaled second monitor is handled too.
- **First footfall bonuses** on bodies first scanned before the game recorded them.
- **Security:** a device allowed into Settings could have had a backup, keys and all, written where the page serves it;
  a new address for the AI or the MCP bridge now asks for its key again.
- **EDSM's Fill gaps** sends what it had left out, and the flight log import takes more than one commander.
- **The voice** reads system codes, callsigns and small gravities properly, and answers "nearest" and "what's left
  here" by the same rules as the page.
- **Plot Route** plots from another tab with the ship and cargo you have now, not the form as last filled.
- **History** no longer reads a sale at a fleet carrier as 25% under its estimate, and "everything" goes back past ten years.

## 2026.12.20 · 20 December 2026 · Bugfixes for Xmas

**Auto-target works in normal space again after Elite's 4.5 update, the overlay on your OBS stream, degrees on the
surface map's compass, cartographic estimates that match what stations pay, better geology predictions, and what each
boxel mass code holds.** Nothing is re-read at the
first start.

### 📺 The overlay on a stream

- **OBS Browser Source:** point a Browser source at `http://localhost:8025/obs` and the overlay's panels appear on
  your stream, transparent around them and where you arranged them, without capturing your desktop (Zafford, #32).
  See [On a stream (OBS)](overlay.md#obs).

### 🧭 The surface map

- **Degrees on the compass:** between N, E, S and W the rim now shows 30, 60, 120 and so on, turning with the map.
  They are the game's own figures, 0 north and clockwise as on the HUD's compass, so the figure at the top is your
  heading and a bearing reads straight off the rim. Only on a map wide enough for them; the small maps keep just the
  letters. See [Now](now.md).
- **Spokes to the compass points:** dim lines from you to N, E, S and W, dimmer to the 45° marks, turning with the map.
  They replace the crosshair that stayed fixed to the screen; your arrow still shows your heading.

### 🗺 What your cartographics pay

- **Body values are about a third higher:** the estimate left out what the game pays for the honk and the bonus for
  mapping within the probe target. Checked against 57 pages of past sales, it is now within 1% at stations and 4% at a
  carrier. It still runs low on sales of many cheap bodies.
- **Every fleet carrier pays 75% for cartographics, your own included.** The journal records the sale after the cut, so
  it does not show. The figure aboard is what a station pays; the sell lines mark "UC 75%" at any carrier, and
  "💰 sell here" counts it. Vista Genomics pays in full.
- **More bodies turn green on Here** and count in the leaving warnings, since the level (500,000 cr) has not changed:
  mostly ordinary water worlds, which now reach it. Raise it in ⚙ Settings → Worth stopping for if you want fewer.
- **Check it against your own sales:** `python3 -m outrider.unsold --calibrate` now compares page by page (50 systems),
  so one system your journals do not fully cover no longer drops the whole sale. It lists what it left out, and sums up
  by where you sold and by how many of the bodies were new (Hiner399, #28).

### 🪨 Geology

- **Better geology predictions:** the kinds a body's volcanism can show are now built from about 40,000 geology finds
  players logged on EDDN (the old list had 284). Metal-rich bodies no longer list lava spouts they never have, and
  rocky ice bodies and water magma on rocky bodies now list their kinds instead of nothing.
- **All in your codex:** a body's details now say "(all in your codex in this region)" after its possible geology
  when none of it would be new, so no ✪ / ✦ reads as checked rather than missing.

### 📦 Boxels

- **Which boxel to explore:** Boxels nearby now says what each mass code holds, measured from about 3 million systems
  players fully scanned: d for Earth-likes, water worlds, terraformables and high metal content worlds, c for the most
  systems with biology, e for metallic rings, f and g for black holes. A folded table, What each mass code holds,
  lays it all out (biology, geology, planet types, rings, remnants), with each code's best finds above it and your
  own figures on hover; it shows even when no boxel nearby is listed.

### 🔧 Fixes

- **Auto-target works in normal space again:** since Elite's 4.5 update, 🎯 and Target next could stop with "the galaxy
  map did not open" unless you were in supercruise. Outrider now holds the galaxy map's key a little longer, which the
  game picks up in both.
- **📷 beside a geology formation on Here:** a geyser or fumarole you have a picture of in your codex folders now gets
  the 📷 beside its name, as a species does.
- **A boxel row's 🎯 no longer stays on "targeting…"** once the system is targeted.
- **A possible codex find keeps a body worth a DSS:** a body whose one signal could be a species new to your codex
  (✦ or ✪ beside it on Here) no longer gets "nothing worth staying for" while Codex finds count is on.
- **Species, not just the genus, before the DSS:** a body's signals not yet DSS'd now read "Aleoida Coronamus ≤6.3M ✪"
  rather than "Aleoida ≤6.3M ✪", so a codex mark names the species that would be new, not one you just logged next door.

## 2026.12.12 · 12 December 2026 · The Galaxy Map Release

**Your whole path over the galaxy on the Map, your fleet carrier's jumps and jump stages, what each species on the
surface map pays, a per-species minimum that skips cheap species, a text size for every device, and DSSA carriers
as places to sell, and how much data you still have to sell for your next exploration or exobiology rank.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (your rank's percentage at each login, for the credits to your next
> rank): a few seconds, or a few minutes for years of journals. Outrider **backs up your database first**, and the page
> shows how far it has got. Your bookmarks, pins, routes and settings are kept.

### 🌌 The galaxy on the Map

- **The galaxy on the Map** (AivarasAK's idea, #30): Map → **Galaxy** shows your whole path over the galaxy's
  regions, in 3D, at each system's real height. Zoom from the whole galaxy down to single jumps (the wheel zooms
  where the pointer is), colour it by age or by discovery, and hover a jump for when you were there and how far above
  or below the plane. **you** takes you to where you are. Your fleet carrier's own jumps are there too, in purple,
  with the length and tritium of each; **Show** picks you + carrier, your path, or the carrier only. Your carrier
  and your squadron's are marked where they are now, with their names, as you are.

### 🚢 Your fleet carrier

- **A carrier jump's stages:** the Carrier tile now shows where a booked jump is: departs in 12:30 (it can still be
  cancelled), **locked in** (the last 10 minutes), **lockdown** (the last 3:20), jumping, then the 5-minute
  **cooldown** before it can jump again, a trip or not. The Quartermaster says when it is locked in, when lockdown
  starts while you are aboard, and when the cooldown is over (the new **Carrier jump stages** row in Settings →
  Alerts).

### 🧬 Exobiology

- **The surface map's species:** the legend's Samples and Tagged rows show what each species pays (with first
  footfall's ×5), while you sample it and once it is done. Each carries its codex mark: 📖 once your codex has it from
  this body (✦ a new entry, 💰 a voucher), ✦ / ✪ and the colour to look for while it is still new. With a per-species
  minimum set (Settings → Worth stopping for), a species worth less says **small**, its name dimmed and in italics. On
  a tablet each row puts its count, value and distances on a second line under the name instead of wrapping.
- **Here's Bio column, tidied:** each genus has a line of its own, A to Z, written as the map's legend writes it: the
  name, 📷, the codex mark, the samples (✓ when finished), the value. A guess: "Bacterium Aurasus? 0/3 5.0M"; a
  species your composition scan named: "Bacterium Aurasus - Teal 📖 0/3 5.0M" (it used to sit apart from "Bacterium
  0/3" and read as Bacterium twice); under way: "Stratum Paleas - Green 📖 2/3 6.8M"; finished: "Aleoida Arcus -
  Emerald 📷 📖✦ ✓ 36.3M". A species under your per-species minimum is marked **small** there too.
- **Skip cheap species** (Zafford's idea, #31): Settings → Worth stopping for → "skip a species worth under" leaves
  species below your level out of what a body is worth, out of Now's next stop and the suggested order, and a body is
  done once only those are left. Off by default. Species you have started or that are new to your codex still count.
- **The overlay and the voice follow your bio levels:** the bio minimums and **Codex finds count** set in Settings now
  reach the in-game overlay, the voice's "left behind" answer and the tablets. Before, those used the config file's
  value only.
- **Codex finds are never left behind:** Nearby's **Left behind** list and the voice's "what did I leave behind" now
  keep a body whose likeliest species is new to your codex, whatever it pays, as the leaving warnings always did: ✦
  new in that region, ✪ new anywhere, and the voice says "new to your codex". Before, a cheap codex find dropped out
  of both.
- **"Nothing worth staying for":** finishing the last species worth sampling on a body, with only small ones left, is
  now said in its own words in every voice and personality, so you know to head on.
- **Colour variants in systems with several stars:** a plant's colour comes from the star that shines brightest on its
  body, not always the one it orbits, so the ✦ "new to your codex" mark can now name the colour in multi-star systems
  once you've scanned them fully (it used to give up there). Thanks to SrvSurvey for the idea.

### 💰 Selling

- **DSSA carriers as places to sell** (Hiner399's idea): Now's "sell" line and the nearest places to sell now count
  the Deep Space Support Array's carriers, marked **DSSA**, as they do stations. Far out in the black they are often
  the nearest place by thousands of light years.
- **UC pays 75% at a carrier:** Universal Cartographics at another player's carrier keeps a quarter; the sell line
  marks it ("UC 75%") and its tooltip says what your cartographics would bring there. Vista Genomics pays in full.
- **Credits to your next rank:** the CMDR tab now says about how much exploration data you still have to sell for
  your next Explorer rank, as it did for exobiology, less what you sold since you logged in. It works this out from
  your own journals: what you sold between two logins, per % your rank's bar moved (two logins at least 5 % apart
  since your last promotion). Until then, past Elite it uses about 320M a rank, the figure fan sites give (Frontier
  has never published one), marked uncertain. Hover the figure to see where it comes from.

### 🖥 The page

- **Text size** (AivarasAK's question): Settings > Display has a Text size from 80 % to 150 %, for this device only;
  on the tablet it is in the ⚙ sheet. It makes the text bigger and keeps the layout, the maps' labels included.
  The tablet's frame (top strip, page list, game controls, bottom bar) grows to 110 % at most, so it stays on screen.
  To make everything bigger, the browser's own zoom (Ctrl + and Ctrl −) still works too.

### 🐛 Fixes

- **Law & Disorder's security levels:** the overlay's system strip names a lawless system's new levels (Low, Medium
  or High Criminal) as the game does, and an empty system's "Un-policed".
- **Plot a route works with a ship that has no cargo rack** (AivarasAK, #29): the Plot button did nothing, for every
  plotter, when the ship you fly carries no cargo rack. The trade form's hidden Hold field was filled with 0 t, and the
  browser refused the whole form over it.
- **Linux with a Python newer than Piper supports** (Fedora 45's Python 3.15, for one): when your system already has
  Piper from its own packages (Fedora: `sudo dnf install python3-piper-tts`), the launcher now uses it instead of
  saying Piper cannot be installed. Already set up without Piper? Delete the `.venv` folder and start again.

---

## 2026.11.15 · 15 November 2026 · The Ship Page Release

**A Ship page for the tablet with a board of lights, a voice that tells you when a repair has left life support off,
the phenomena found in space as a checklist of their own and told as you arrive, community voices in More voices, and
a clock beside the title.** Nothing is re-read at the first start.

### 📱 The tablet's Ship page

- **Ship**, at the top of the tablet's page list: your ship's hull, lowest module, fuel, cargo and power, and a board
  of lights that stays dark while all is well: Life support (counts down your oxygen), Modules (left off by the AFMU:
  tap it once they are back on), Danger, Shields, Heat, Interdiction, Under attack, Hull, Canopy, Fuel, Unsold data,
  Rebuy, Wanted, Mass lock, FSD and Silent running, each with its icon. See [On a tablet](tablet.md).
- **The PC's warning levels on every tablet:** the unsold data levels and the fuel jumps warning set on the PC now
  reach the tablet (they used to keep the defaults there).

### 🔧 Modules left off after a repair

- **A new alert, Module left off** (the Chief Engineer, under Danger and risk): the AFMU switches a module off to
  repair it and leaves it off. Life support is said 20 seconds after its repair and again every 45 seconds until it is
  back on; any other module once, after the last repair of a run ("Switch FSD, fuel scoop and thrusters back on."). A
  login or docking that finds a vital one off (life support, FSD, thrusters, distributor, sensors, scoop, shields)
  says so too. See [Voice and alerts](voice-and-alerts.md#-alerts).
- **The heat alert works again:** it listened for an event the game does not write; it now hears the game's own heat
  warning ("Overheating").

### 🌀 Phenomena

- **Bio/Geo's fourth checklist, Phenomena:** the codex entries found in space at notable stellar phenomena (Lagrange
  and storm clouds, crystals, mineral spheres, the space organisms, the lettered anomalies), by galactic region, with
  **🔍 nearby** for the closest systems where one has been reported. Geology is now the surface formations only.
- **Told as you arrive:** where other commanders reported phenomena in a system, the phenomena alert names them and
  says which is new to your codex, from Canonn's reports (only the system's name is sent; `[server] canonn_reports =
  false` stops it). It speaks again on a revisit while there are sites you have not dropped at.
- **Screenshots** taken at a phenomenon go into your codex folders too, under `Phenomena/<group>/<entry>/`.

### 🗣 Voices and the crew

- **Community voices in More voices** (thanks to Kurbo26, [issue #25](https://github.com/weslocke/ED-Outrider/issues/25)):
  warmf, Mira, LibriVox (ten Australian English speakers) and ManyVoice (sixteen speakers), marked **community**, each
  with its maker, licence and page in the hover. Any other Piper voice still works dropped into `data/piper-voices/`;
  the guide points to [PiperHub](https://piperhub.org/) for more.
- **One person in two roles:** a crew line naming another member is no longer said by someone with the same name.
- **(Revert to Crew Defaults)** in Settings → Alerts puts every alert back to its own crew member, after asking;
  each drop-down marks the default.

### 🖥 The page and the overlay

- **A clock beside the title** (thanks to Psilovybin, [issue #26](https://github.com/weslocke/ED-Outrider/issues/26)): UTC,
  the game's time, by default; Settings → Display → **Clock beside the title**: local time or off. Not on the tablet.
- **The overlay's system strip** (thanks to Hiner399, [issue #24](https://github.com/weslocke/ED-Outrider/issues/24))
  names whose reputation it is, on a line of its own ("Allied with Mother Gaia"), and can measure its distance from a
  system of your choice instead of Sol: Settings → In-game overlay → **Strip's distance to**.

### 📖 The guide

- **Reorganised:** Now with its system and surface maps, pins and rigs has a page of its own ([Now](now.md)), and so
  do Bio/Geo, the checklists, boxels and green gas giants ([Exploring and exobiology](exploration.md)); every page
  has a heading per part. A bookmarked link into an old section may land at the top of its page.

### 🐛 Fixes

- A mission done but not handed in no longer vanishes from CMDR → Missions at the next login; ☆ Bookmark works on Sell
  / Buy rows; long distances are spoken right in browsers that group thousands with a dot; old pre-3.3 scans no longer
  sit in the Unsold estimate for good; Sell / Buy for a medium ship finds the Odyssey settlements with large pads.
- A pin typed letter first (`N 12.34 W 45.67`) lands on the right side of the planet; a body skipped on the system map
  shows as "skipped:" on Here's to-do line; a Restart after `--rescan` on Windows no longer re-reads every journal.

## 2026.11.08 · 8 November 2026 · The System Map Release

**The system you are in drawn in 3D with the suggested order on it and where you have been, an order that follows
where the bodies really are, the route you plotted in the game listed system by system, Speak with this browser's
voice, a surface map that zooms out and keeps what you finished, and a few things for combat and mission players.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (each ship you fought or mined in, kills on foot, your sample runs'
> English names in any game language, massacre kills and bounty vouchers): a few seconds, or a few minutes for years of
> journals. Outrider **backs up your database first**, and the page shows how far it has got. Your bookmarks, pins,
> routes and settings are kept. From this release on a version is its release date.

### 🪐 The system map

<p align="center">
  <img src="../images/system-map.png" alt="Now with the system map: the trail through two done bodies, three stops numbered, a stop's drop-down open" width="900">
</p>

- **The system you are in, in 3D**, on Now (🪐 map beside the title on a PC, **Text | 🪐 Map** on a tablet or a narrow
  window, **Surface | 🪐 System** on a body) and in Here (🪐 3D): each body you have scanned where it is on its orbit
  now, drawn as in the schematic, with the suggested order on it, numbered, each leg with its distance. Drag to turn,
  the wheel to zoom; **Fit**, **Top** and **Whole system**. See [the system map](now.md#-the-system-map).
- **Where you have been this visit**: a grey broken line from the arrival star through each body you were at, each
  with a ✓; the list starts at the body you were last at.
- **The stops listed beside it**, one line each ("map 1.9M", "bio 3 · 19.3M", the leg). **Tap a stop** (its row, its
  number or its body) for why it is on the list: the body's class, its mapping value with and without your bonuses,
  each genus with its likely species and value, its gravity and air, its leg from the stop before. At its top **Skip**
  leaves it out everywhere until you leave the system (the **skipped:** line puts it back) and **Do first** makes it
  the first stop. With no stop yet the list says why: honk first, bodies to find in the FSS, or nothing worth the trip.

### 🧭 The suggested order

- **By where the bodies really are**: each body's place on its orbit right now, from your own scans, so the order
  goes body to body the short way, re-planned from the body you are at (flying to one, landing, or mapping it from
  supercruise moves the start). Its legs show **distances, not times** ("1.5k ls"): with the SCO drive no time would be
  right. Here, Now, the overlay and the status report follow it.
- **The whole mapped value** is said and shown everywhere: the FSS debrief, the leaving warning and the targeted
  body's line say "1.2M to map, 1.6M with bonuses", as the list and Next do.

### 🛣 The route you plotted

- **🛣 Show route** in Nearby's heading (and the Overview's bar) opens the **Plotted route** pane under the list: the
  route the game plotted (or the Highway's, or your carrier's trip), system by system, with Nearby's columns, how far
  along and how far from you (thanks to Psilovybin, [issue #22](https://github.com/weslocke/ED-Outrider/issues/22)).
  See [the views](views.md#-the-route-lines-and-the-plotted-route-pane).

### 🌿 On the surface

- **The surface map zooms**: a slider from close up to 50 km across, and **Auto**, whose widest view fits everything on
  the body.
- **A finished species stays** on the map as small × marks, ticked in the legend; the legend's species are named as
  Here names them, with a picture on hover.
- **Unscanned** at the top of the legend: each genus the DSS found that you have not tagged or sampled yet, with its
  likely species and value, gone as you tag or start it.
- **Pins at Guardian and Thargoid sites**: a pickup there drops a pin where you stand, one per site (⚙ Settings →
  Surface map).
- **A codex picture is said**: with your codex folders on, a screenshot filed as a plant's picture is said by the
  Exobiologist, a formation's by the Science Officer, each its own alert row.
- **Here: Hide orbital distance**, for shorter rows; the species there show their picture on a mouse over.

### 🎙 Voice

- **Speak with this browser's voice**: ⚙ Settings → Voice → **Speak with** picks Piper or the voices your browser
  has, with a picker of them; no download.
- **A moved Outrider folder** no longer leaves Piper "not installed": the launchers remake the Python environment
  where the folder now is, and Outrider says why Piper would not load when it cannot (thanks to docfallingapart,
  [issue #21](https://github.com/weslocke/ED-Outrider/issues/21)).

### ⛏ Mining

- **"The best yet"**: a prospected rock richer in its mineral than any untouched one before it this stint is said as
  the best yet (its own row in ⚙ Settings → Mining).
- **A recap as you leave or dock** after mining: what you refined, the best rock, and where it sells best.

### ⚔ Combat and missions

- **CMDR → Missions counts a massacre's kills** ("7/18 counted"); a Collect mission gets a 🔍 into Buy.
- **The vouchers you hold**: the Unsold tile lists bounty vouchers and combat bonds, with where to hand them in.
- **Merits this Powerplay cycle**, and the **Community Goals** you joined.
- **A bounty on you** is said with the nearest Interstellar Factors; a station hostile to you while wanted says so too.
- **The wrong suit**: stepping out on a body with sampling left in a suit other than the Artemis is said.
- **CMDR → Sessions' Ship** is the ship you fought or mined in, "On foot" for kills on foot, the first and the last
  when you flew three or more (thanks to Kurbo26, [issue #23](https://github.com/weslocke/ED-Outrider/issues/23)).

### 🧰 Running it

- **Now is easier to read at a glance**: the system, one headline card, then the rest, the captions fitted to the
  height left; on a body, the body is the title.
- **A smaller tablet** keeps the system's name in the top strip (its first 10 characters at least).
- **History's "Since your last sale"** has a 📋: the trip so far in Markdown.
- **Settings keeps you from leaving an edit unsaved**; a journal folder typed in Server is checked on Save; Settings →
  Server says how a tablet or phone reaches Outrider; the very first start opens the page in your browser.

### 🔧 Fixes

- Three review rounds' fixes, among them: games in other languages (sample runs and codex marks by the game's codes),
  a long carrier trip in the route pane no longer stalls the server, a species lost in a death no longer counts as
  finished, massacre kills in conflict zones and against Thargoids, docked at a planetary port no longer shows the
  surface layout, and an unnamed ship named by its type.

---

## 2026.10.30 · 31 October 2026 · The Misc Release

**Your squadron's carrier beside your own, the commander you follow picked from a list, the station your stored
modules and ships are at, Sell all for the whole hold, known Guardian and geology sites one tap from a pin, and about
150 fixes from a complete code review of the whole of Outrider.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (your squadron's carrier, the stations your stored modules and ships
> are at, deposits into your carrier's bank, each sample's colour in any game language): a few seconds, or a few
> minutes for years of journals. Outrider **backs up your database first**, and the page shows how far it has got.
> Your bookmarks, pins, routes and settings are kept.

### 🛸 Your squadron's carrier

(Thanks to Hiner399, [discussion #3](https://github.com/weslocke/ED-Outrider/discussions/3).)

- **On the Carrier tile**: with your own carrier as well, an **FC | SC** switch in its heading picks which one it
  shows; docking at either shows that one, and your pick is kept on this device. Its side has the squadron carrier
  marker and its name, where it is (or Spansh's newer report of it, marked "Spansh"), how far, 🎯 and 🛣, your jumps to
  it, and UC and Vista. An officer who opens its management or books a jump gets the tritium reading and the countdown
  too. See [the views](views.md#-the-header-and-its-tiles).
- **Somewhere to sell and dock**: the sell lists and Now's sell line offer it as your squadron's; Nearest place to
  dock lists it as **your squadron's**, with no "squadron only" warning; the voice says "your squadron's carrier".

### 🧑‍🚀 Your commanders and your fleet

- **Choose the commander from a list** (thanks to Hiner399,
  [discussion #18](https://github.com/weslocke/ED-Outrider/discussions/18)): with more than one commander in a journal
  folder, the card's **Choose a commander** lists every one (their journals, when each last played, "playing now") and
  "every commander"; a pick restarts Outrider and reads the journals again for that commander. The same list is behind
  **Choose…** beside ⚙ Settings → Server → `[journals] commander`, and on the "CMDR B is playing" card. The estimate of
  the data on board and the Log follow the commander you chose too. See
  [Two commanders on one PC](install.md#two-commanders-on-one-pc).
- **CMDR → Inventory names the station** a stored module is at, and a ship stored elsewhere (thanks to
  docfallingapart, [discussion #17](https://github.com/weslocke/ED-Outrider/discussions/17)); a carrier is marked
  "(carrier)", and a place you never docked at shows its system only. See [CMDR](views.md#-commander).

### 💱 ⛏ Selling and mining

- **Sell all** on the Cargo section's ship line (two lines or more you can sell): stations ranked by what they pay for
  the whole hold ("Takes 3/4 lines, 85 t of 98 t"), the profit over what you paid, and opened, each line and what a
  station doesn't buy. See [Trading](cargo-and-trading.md#-trading).
- **Now's at-risk line names where to sell**: "… · 6 d unsold · sell (UC + Vista): Far Sys 412 ly", the nearest
  station (or your carrier, or your squadron's) with a large pad when your ship needs one; 🎯 targets it and, from
  250 ly, 🛣 plots a route there at once.
- **Your record at a hotspot** as you drop out of supercruise at one you have mined before: "⛏ Alexandrite hotspot ·
  you, 3 stints · 38 t/h · 41 % hits · last here 1 h 20 min ago". Now's mining line adds this stint's hits ("hits
  3/8").
- **Limpets you can synthesise**: the mining line says "limpets 4 (+12 by synthesis)" under 10 limpets, limpets low adds
  "You can synthesise 12 more", and the undock reminder says "No limpets aboard, but you can synthesise 12". See
  [Alerts](voice-and-alerts.md#-alerts).

### 🔭 Exploring

- **Known sites from Canonn**: on a landable body with Guardian or geological signals, the body panel's 📍 Pins lists
  what other commanders reported with a position (Guardian ruins and structures, each geological formation), each with
  **📍 pin it**; one you have pinned shows ✓. See [the surface map](now.md#-the-surface-map).
- **The schematic gives the orbit's distance too** (thanks to Hiner399): under a moon or another star's planet,
  "2,026 ls / 2.6 ls", from arrival and from what it orbits.
- **Sweep ticks on the checklists' 🔍 nearby lists**: tick a body for each species you are missing, then **🧹 Plot a
  sweep** for one trip to them all. See [the exobiology checklist](exploration.md#-the-exobiology-checklist).

### 🎙 Voice

- **"Nearest scoopable star"** (or "where can I scoop", "fuel star"): the nearest known one, and whether it is within
  one jump. The AI's tools have it too. See [Ask Outrider by voice](voice-and-alerts.md#-ask-outrider-by-voice).
- **"show the highway"** and **"open plot route"** switch the tablet's page; "next stop" follows the other route when
  one is at its last stop.
- **Piper's voices use far less CPU**: each one now takes a few threads instead of every one the PC has, as fast for
  a medium voice and faster for a high one.

### 🧰 Running it

- **The tablet's rail presses only into Elite's window**: with another program in front it says "Elite is not the
  active window: click into the game" instead of typing into it, and while another commander plays it is greyed. See
  [On a tablet](tablet.md#-on-a-tablet).
- **Auto-target reads the galaxy map's controls from your General Controls preset** (where the game keeps them), so a
  General preset that differs from your Ship one no longer gives the wrong key or "no keyboard binding".
- **A proxy on the Outrider PC**: nginx adds no forwarding header by itself, so every device behind it skipped the
  password. If you use one, add the line the guide gives and check once from a phone that the page asks for the
  password. See [Other devices on your network](install.md#-other-devices-on-your-network).
- **No false "journal files are gone"** before a re-read when your journal folder is reached by another path now (a
  moved Steam library, or a database brought over from another PC) (thanks to Kurbo26,
  [issue #16](https://github.com/weslocke/ED-Outrider/issues/16)).
- **The docking pad** shows on Now (and the tablet switches to Now) at once with a pad delay set; only its voice waits
  (thanks to Kurbo26, [discussion #3](https://github.com/weslocke/ED-Outrider/discussions/3)).
- **`git pull` updates no longer stop on "local changes"**: refreshed exobiology rules are kept beside your database
  in `data/`, and the guide no longer says to edit `requirements.txt` (`git checkout -- requirements.txt` puts an
  edited one back). See [Getting started](install.md#-getting-started).
- **Docker**: the image holds only what runs Outrider, and a Windows clone builds an image that starts.

### 🔧 Fixes from a complete code review

- **Security:** in Docker, wrong passwords count against the connection, never a forwarding header; Server settings no
  longer puts a saved password back in its box.
- **Games in other languages:** Sell lookups and Sell all find Low Temperature Diamonds, Void Opal and the other
  commodities named differently; the Exo-Biology checklist finds colours; Bark Mounds reach the surface map; a ring
  hotspot is said by its name.
- **Exobiology values:** a genus your composition scan's codex entry names is counted before the DSS, in Here's value,
  the leaving line, Nearby and the approach briefing.
- **Your carrier:** a deposit into its bank counts at once; a jump made docked aboard keeps the dock.
- **Routes:** back at a loop route's start partway round is no longer "Sweep complete"; "another ship: type its
  range" plots with no ship; Re-plot from here uses the ship flown's neutron boost.
- **The Map:** a tapped system's card on a tablet or phone stays open, so its buttons can be pressed; the boosted
  range says ×6 for the SCO drive.
- **The overlay:** Linux's panels follow the game window's new size; on Windows the panels sit in the game's picture,
  not over its title bar; over the galaxy map the Docked and On foot boxes hold.
- **Surface pins:** flying over a pin high up no longer counts as arriving.
- **And many smaller ones:** clicks and typing kept while the page redraws, old moments not said after a journal share
  comes back, a huge coordinate in an import refused as a row, the voice's words ("in Ryker's Hope", "an M star", "1
  leg").

---

## 2026.10.29 · 26 October 2026 · Build Your Own Codex

**Build your own codex: your screenshots converted and named as you take them, filed by species, colour and
formation, and shown on the Bio/Geo checklists. Also the possible new codex entries spoken as the FSS finds them, Your
records, how far a moon is from what it orbits, a trail and a compass on the surface map, catalogued sights nearby, and
over 100 fixes from seven code reviews.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (geology positions, green gas giants told apart by your first FSS
> scan, mining places): a few seconds, or a few minutes for years of journals. Outrider **backs up your database
> first**, and the page shows how far it has got. Your bookmarks, pins, routes and settings are kept.

> [!NOTE]
> **Screenshots need the optional Pillow package** on the game PC. The launcher installs it by itself at the first
> start after updating (or the first one online). If it could not be installed, the launcher says so; once that is
> fixed, start once with `OUTRIDER_REINSTALL=1` (see [Install and run](install.md)).

### 📷 Screenshots

- **⚙ Settings → Screenshots** (new, game PC, off until ticked): each F10 and Alt+F10 (HighRes) shot is turned from
  the game's huge BMP into a PNG, JPG or WebP named after where it was taken (`Smojooe UW-E c11-22 2 a 2026-10-25
  20-33-35.png`), in a folder per commander (and per system, or your own pattern). 📁 beside each folder field browses
  the game PC's folders.
- **Smaller copies to post**: medium (1920 px) and small (1080 px), **a crop** of the same part of every shot (drawn
  on your latest shot as you set it), or the copies alone; JPG or WebP at their own quality.
- **After each shot, copy** the full size, a copy or the crop **to the clipboard**, ready to paste into Discord: a
  medium or small one is made for the clipboard even when you keep no such file, and nothing over 3,840 px goes there
  (a HighRes shot is shrunk). On Linux this needs `xclip` or `wl-copy`.
- **What a shot shows**: a shot on a surface within 50 m of a plant you sampled or tagged, or a geology formation you
  logged, knows it ("Bacterium Bullaris - Yellow", "Water Ice Geyser"), on foot too. It goes in the file name with
  `{subject}`, and with the system, body, position, commander and time into the picture itself (XMP, EXIF, PNG text:
  Windows' Properties and photo managers show it).
- **The game's BMP** is kept, deleted or moved once every picture is written and read back whole.
- **Finding them again**: 📷 beside a body you photographed in Here, the newest three on its hover card, all of them
  in its panel with 📍 to pin where each was taken. **Convert the screenshots already there** does the BMPs left in the
  Pictures folder.
- **Every rail** (ship, SRV, Nomad, fighter, on foot) gets **Hide UI**, **Screenshot** and **HighRes** buttons at its
  end (remove them like any other; a set you edited keeps its own buttons: add them with Edit); a set now holds up to
  11 buttons. On Linux, GNOME takes Alt+F10 (HighRes) until you free it in its keyboard settings.

### 🖼 Your own codex

- **Also save tagged screenshots into your codex folders**: a shot that knows its plant (and its colour) or
  formation is also saved to `Biology/<genus>/<species>/<colour>/` or `Geology/<group>/<formation>/` inside the export
  folder, as a copy of the exported picture or as its own full-size PNG, JPG or WebP (small everyday pictures, fine
  codex ones). The folders take the English names whatever the game's language.
- **Show your own pictures on the Bio/Geo checklists**: the Exo-Biology and Geology checklists show one of your own
  pictures of a species' colour or a formation, picked at random each time (and at each click on a colour), instead
  of Canonn's; Canonn's still shows where you have none. Crop or edit the copies, or add your own. Under it: "Your
  picture: 2026-10-26, Smojooe UW-E c11-34 6 b". A 📷 beside an entry, and beside each colour of an open species,
  says you have pictures of it, and in Here's bio column a 📷 beside a species says you already have that colour.

### 🔭 Exploring and exobiology

- **Possible new codex entries said as the FSS finds them** (⚙ Settings → Voice → What the voice says, beside
  biological and geological, on to start): "Possible new codex entries on body A 3: Bacterium Acies - Teal, new in this
  region; Water Ice Geyser, never logged". Its own tick, so you can turn the signal counts off and keep it. A guess
  that could still change waits until you have scanned every body.
- **Your records** at the end of My firsts: the most extreme bodies among your own scans (hottest, biggest, fastest
  spin, widest ring…) and the system farthest from Sol. A body that holds one has 🏆 in Here, and its hover card and
  panel say which; Nearby's and Boxel view's lists mark a system that holds one.
- **Five more curiosities** (🔭): shepherd moon, tiny world, tiny star, extreme orbit, close binary.
- **📋 A system summary in Markdown**, beside Here's ⬇ CSV: your firsts, notable worlds, curiosities, the life sampled
  and still to sample, ring hotspots and what it is worth, ready for Reddit or Discord.
- **A green gas giant your codex logged is confirmed** (✓): the codex entry names the main star, not the giant, so it
  is now matched by the giant's class.
- **Catalogued sights near you**, from EDAstro's Galactic Encyclopedia Catalog: Now names the nearest within 500 ly
  with 🎯, Here's heading names a system's, Nearby marks them 📜 (⚙ Settings → Server → Nearby's sights range, 500
  ly; 0 turns it off and nothing is fetched).
- **Who first reported a system to EDSM**, in the target's hover and Here's heading.
- **The codex marks before the DSS**: the possible genera in Here's table and hover carry their ✪ / ✦, and the to-do
  line's mark names what it counts.
- **Search**: "at least N" stars or planets of the kinds ticked (two Earth-likes in one system), and rings with **2+
  hotspots** of a mineral.
- **What a body orbits and how far** (thanks to Hiner399): under a moon's or a second star's planet's distance from
  arrival in Here, "↳ 15 ls · B"; its card and panel say "orbits B at 15 ls", with the closest and farthest points of
  an eccentric orbit.

### 🌍 On the surface

- **Your trail** on the surface map and the overlay's radar: where you have driven, walked or flown low on this body,
  so the ground already searched for the last species shows.
- **A compass grid** on both: ticks every 15°, N E S W, a crosshair along your heading and quarter rings.
- The overlay's radar now shows on a body or low over it even with nothing on it.

### ⛽ ⛏ 🗺 Elsewhere

- **While scooping**, Now's fuel line and the overlay say the seconds to a full tank.
- **Mining**: each mineral its own threshold in the prospector call-out; a body panel with hotspots names the best
  price nearby for each of its minerals; a mining mission's 🔍 in CMDR → Missions finds hotspots of its commodity.
- **Nearby's Boxel view**: a click on a system you visited or Spansh knows shows it in Here, and its bodies have the
  hover card, as in the Standard view; a boxel you have run out of numbers in is marked done by itself (dimmed on the
  sector map, a kept one let go), and Done is always offered.
- **Plot Route**: a Road to Riches or world route with nothing to visit (as from inside the bubble) says so and what
  to change, instead of storing a route already complete.

### 🛠 Install and fixes

- **The launchers pick a Python that Piper's voices work with** (3.11 to 3.14): with only Python 3.15 they say so and
  how to get Piper (thanks to Call-me-EnvY, issue #13). A `.venv` made by a Python older than 3.11 is made again.
- **Over 100 fixes** from seven code reviews of everything above: screenshots, the clipboard, records, green gas
  giants, the trail, mining, the launchers, the codex folders and the checklists' pictures.

---

## 2026.10.28 · 24 October 2026 · The Mining Release

**Ring mining from the first limpet to the sale, auto-target that copes with any search, Settings tidied, new voice
questions, carrier upkeep and a lost trip's rescans, and over 100 fixes from code reviews.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (your mining sessions, past deaths, samples and first scans put
> right): a few seconds, or a few minutes for years of journals. Outrider **backs up your database first**, and the
> page shows how far it has got. Your bookmarks, pins, routes and settings are kept. Spansh's records are fetched
> again as you go.

### ⛏ Ring mining

- **Settings → Mining** (new): tick the ring types you watch for (pristine only, if you like) and the Mining Officer
  says a body that has one as the FSS resolves it. Hover a ring type for what lasers and cores give there.
- **Remind me to take limpets** when you undock a mining ship with none aboard (off to start).
- **The prospector call-out**: the minerals you want and the percentage worth stopping for, motherlodes too.
- **The mining line** on Now and the overlay's system strip while you mine: the ring and hotspot, tons an hour, the
  hold, limpets left and minutes to full; spoken once a stint at limpets low, hold nearly full and hold full, with
  the best price nearby (out in the black: the nearest buyer within 10,000 ly, never your own carrier).
- **Your hotspot record**: CMDR → Sessions' **Hotspots** table (hit rate, best ship's tons an hour, credits an hour)
  and a **Where** column for each mining session; Here's ring hover and body card show your record under each ring,
  and "1🗺/5" for rings mapped and hotspots in them, with the body's reserves.
- The Rhino's alerts moved into Mining's own alerts table.

### 🎯 Auto-target

- **Settings → Auto-target** (new, game PC): the galaxy map's steps in boxes you can edit, each with **↺ default**,
  a **Macro cheatsheet ↗** with every control and key the steps take, **▶ test now** against a system you type, a
  dry run box and your own keys for a control. Every 🎯 uses these steps.
- **A name with several results works** (Sol, Solati…): the search now picks the first result. If you never changed
  the submit steps you have it already; if you did, **↺ default** puts it in. (Thanks to Kurbo26,
  [discussion #12](https://github.com/weslocke/ED-Outrider/discussions/12).)
- **A route's next stop is targeted, not plotted**, when the route makes it one jump: the game's planner ignores a
  supercharge with **Use Jet-Cone Boost** off and plotted six jumps for one.
- **A pause between keys** (0.25 s), a search wait that grows with the distance, control names in any case, its
  settings without a restart, and each step's keys in the log.
- **More reliable runs**: the galaxy map is judged by the journal as well as Status.json (which can lag by seconds),
  Target System closing the map by itself is expected, an empty paste is typed instead. **Linux:** the paste uses
  `xclip` wherever there is an X display (install it if you use paste).
- The box says whether typing or paste can work on this PC.

### ⚙ Settings

- **15 sections, related ones together**, and **Alerts in groups**, each alert named with one line of when it fires
  (the fine print in its hover). Alerts and Questions asked take the full width on a big screen.
- **Settings → Server** lists only what has no home elsewhere, in six groups. Auto honk has fields for its key, wait,
  hold and the co-pilot button; the overlay for its system panel and radar range.
- A number out of range is refused in words, not saved and quietly changed.

### 🎙 Voice questions

- **"say that again"**, **"where am I"**, **"bookmark this system"** (any words after it are its note) and **"remove
  the bookmark"**, and **"show the map"** (or Nearby, Bio, Bookmarks, …) to switch the tablet's page.
- "next stop" and the status report follow whichever route you follow; the fuel answer gives your jump range.
- `python3 -m outrider.speech --skeleton "Name"` writes a personality file for you to fill in.

### 🔭 Exploring and exobiology

- **Clear to sample while flying the ship** below 5 km, not only on foot or in an SRV (thanks to Offshorepred,
  [discussion #3](https://github.com/weslocke/ED-Outrider/discussions/3)).
- **A composition scan's codex entry names the species at once**, its colour and value.
- **Coming back for scans lost with a ship**: Now's Next line, the arrival briefing and the leaving warning name the
  scans to redo and what they are worth; lost sample runs join My firsts' Show lost list.
- **Low suit oxygen or health on foot**: a danger line with what a death would lose (a new alert, off until ticked).
- My Samples shows what Vista Genomics actually paid; the Geology checklist's 🔍 finds bodies nearby; Exomastery
  counts species new to your codex; Guardian, Thargoid and anomaly sites from Spansh's records.
- Left behind sorts by its headers; the Map can colour by **work left**.

### 🛣 Routes and the carrier

- **A finished route clears itself** at your next jump out of its last system.
- **↻ Re-plot from here** on the Highway when you left its route or changed ship; **about 1 h 40 at your pace**;
  a ship without a fuel scoop is warned; stops that need a permit get 🔒; **← destination** fills Plot Route's To
  with the game's target. Sweep ticks on Search; pins in Bookmarks' Export and Import.
- **The carrier's upkeep counted down to today**, with a card under 4 weeks (and an alert, off until ticked); a
  deposit into its bank counts. The depot follows the carrier's jumps between readings and says how old its reading
  is; "⚠ last jump it can pay"; the tritium in your ship counts toward a shortfall, with a buy button.
- Sell asks only for the tons you can sell; the lookup goes on with the journal's commodity name.

### 🧰 Running it

- **More than one commander in a journal folder**: a card offers to keep the one with the most journals
  (`[journals] commander`); while another commander plays, Outrider stands down.
- **An upload on hold** (a key refused or not saved yet) gets a card, and what you play waits until the key is saved.
- **The launchers start when a package will not install** (an optional one is named, with how to add it later).
- A database that cannot be opened says how to restore it; a `[server] host` that is no longer this PC's address
  falls back to this PC; Backups say what they take on the disk and refuse a backup the disk cannot hold; a card when
  the journal folder goes away; Windows finds a moved Saved Games folder.
- **Faster**: History's counts, Left behind, the unsold estimate and the Log's search do far less work.
- The browser's own scrollbars and fields follow the dark page; reduced motion stops the pulses and spinners.

### 🔧 Fixes from the code reviews

- **Security:** inside a container the password is never skipped (rootless Docker and Podman delivered every device
  as "this PC"); no other site can frame the page.
- **Spansh:** a failed ask about a boxel no longer loops while Spansh is down.
- **Uploads:** an error in one round no longer stops that service's sending for the session.
- **History's "Since your last sale"** no longer counts the last sale itself; a death on foot or in the SRV no
  longer clears the ore you mined.
- **The carrier:** "re-plot from here" takes the depot and hold as they are now; a depot never read is refused in
  words.
- **The light theme's** coloured marks read on white; the Data tile no longer turns amber in supercruise while
  Status.json moves; the carrier tile's buttons take their click during a trip.
- **And many smaller ones:** docked at a planetary port is not "flying low", a chat message that mentions you is
  always read, every long-running part of Outrider says when it stops.

---

## 2026.10.27 · 20 October 2026 · bug fix release

**Systems whose Spansh data predates Odyssey called out, the geology a body could show, the Anaconda Mk II, and 28
fixes from a full code review.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (mining income, your fleet's places): a few seconds, or a few
> minutes for years of journals. Outrider **backs up your database first**, and the page shows how far it has got.
> Your bookmarks, pins, routes and settings are kept.

### 🪦 Spansh data from before Odyssey

A system whose Spansh data was all reported before Odyssey's surface data (the legacy split of 29 November 2022) may
read "fully scanned" while its thin-atmosphere worlds were never landable then and their life never reported: bio and
first footfalls may be waiting. (Thanks to Kurbo26, [discussion #11](https://github.com/weslocke/ED-Outrider/discussions/11).)

- **Nearby:** 🪦 pre-Odyssey in the Status column, in the warning colour; hover it for when, and the worlds that may
  hold life with what the rules allow and about what they would pay.
- **Here:** the header says "Spansh: pre-Odyssey, 2019-02-14"; such bodies in a system with newer data too get a
  dashed *old data* mark.
- **Now:** "Spansh data pre-Odyssey (2019-02-14): Rescan for Bio" until your own scans have every body, and "Next:
  rescan in the FSS" instead of "nothing worth staying for". The arrival briefing says it too, and the overlay's
  system strip reads "Spansh ✓ (pre-Odyssey)".

### 🔭 And more

- **The geology a body could show:** its card and details name the kinds its volcanism allows, each new to your codex
  marked ✪ (anywhere) or ✦ (this region), and how one is logged.
- **🎯 on Search's results**, as on Bookmarks and Nearby.
- **The Anaconda Mk II** is known: its name, and a large pad for the nearest-place-to-dock filter (its picture in CMDR
  → Inventory comes later).
- **Limpets bought, sold and launched** now move your hold (the game does not always rewrite Cargo.json after
  buying them).
- 🎯 from Nearby says "Targeted X." ("neutron jump target" is for the Highway's targets only).
- A lines file newer than the running Outrider says so in one short line: restart after an update.

### 🔧 Fixes from a full code review

- **Windows:** with EDMC installed and not running, Outrider could fail to start on a non-English Windows.
- **Uploads** keep their order: saving or checking a key during a retry no longer sends newer data first, nor
  inside Inara's "slow down" hour.
- **The target's jump** on Now and the overlay is measured from you, not from the system Nearby is set around.
- **The "away 3 days" greeting** at login is back.
- **The voice lab** no longer freezes Outrider for a moment when you pick one of a voice's people.
- **Mining income:** cargo moved between the ship and the SRV, and tritium put in your carrier's depot, no longer
  count as mined ore.
- **Your fleet:** a ship stored at your carrier after it jumped is in its new system; a ship on its way no longer
  stays "in transit" after arriving.
- **The overlay** clears its panels when Outrider has a problem, instead of showing the last system; its panels
  follow Spansh's fuller record when it arrives.
- **Now** names the new target ("checking…") while it is looked up, never the previous one.
- **Pins:** one made from the map's legend lands on the right system; Here's 📍 marks and other windows follow
  changes at once.
- **And smaller ones:** "1 million credits" (not "1000 thousand"), a self-made voice for a personality, the spoken
  lines banner clears once the file is fixed, History's "Since your last sale" after jumps, the header's route line
  follows Plot Route's switch, a stop is never turned into a restart, beta-branch journals stay out of Unsold.

---

## 2026.10.26 · 18 October 2026 · The Release with Personality

**Eight new personalities and over 70,000 spoken lines, a crew that talks among itself in quiet moments, other
players' chat read aloud, surface pins with fly-to guidance, carrier trips and a terraformable worlds route.**

No journal re-read: it starts as usual.

### 🎭 Eight new personalities

Down to business, sarcastic and sweet now have company. Each new one is a whole character, with its own lines for
every alert, its own way of addressing you and (all but Vulcan) a swearing version:

- **US Navy** and **Royal Navy**: by the book, crisp reports, a friendlier "Skipper" between watches. Captain or Sir.
- **Vulcan**: dry, precise, never excited, never swears, a little disappointed in its human captain.
- **Ivanova (Station Cmdr)**: temperamental, fatalistic, bored by routine exploration, eager for action, full of tall
  tales. Commander or Sir.
- **Good Ol' Boy** and **Southern Belle**: warm, playful, slow to anger, full of family sayings, the old days and
  food. Buddy and partner, or sugar and darlin'.
- **Klingon**: loud, honour-bound, exploration as the hunt. Captain, Sir, Commander or My Lord.
- **Scoundrel**: a cocky smuggler who cares about credits, calls you buddy and pal, and tells stories about the Hutton
  twins.

**Over 70,000 lines** between the eleven personalities (the last release had about 14,000): about 59,000 for the
alerts and 11,000 for the crew's chatter, clean and swearing versions. Every line was reviewed before release, and 464
that were wrong for their alert, badly worded or out of character were rewritten.

- **Main personality** sits beside **Main voice** in ⚙ Settings → Voice: one personality, or **A mix…** to tick
  several. Under it, a line says what it means: with the crew off, the main voice and personality say every alert.
- **With profanity** names the personalities that never swear ("all but Down to business, Vulcan").
- **Personalities are files** now: Outrider's own in `resources/personalities/`, yours in `data/personalities/` (a
  copy there under the same name replaces the shipped one, so an update never overwrites your changes). Settings shows
  a new file at once, with how much of the alerts it covers. See
  [Your own personality](voice-and-alerts.md#your-own-personality).

### 🎙 The crew: give each station a character

With **Split the alerts among a crew** on (⚙ Settings → Voice → Crew), each of the nine stations, the XO, Navigator,
Science Officer, Exobiologist, Chief Engineer, Quartermaster, Comms Officer, Tactical and the Mining Officer, can now
be a different personality as well as a different voice: a Klingon at Tactical, a Vulcan in Science, a Scoundrel as
Quartermaster. You know who is talking, and what about, before the sentence ends.

- The crew table is tidier: narrower Personality and Voice columns, and a **Chatter** column to leave a station out of
  the conversation (below).
- The Voice section is full width, with Main voice and personality on one line, beside the other wide sections.

### 💬 Space chatter

Off by default. Tick **Talk in quiet moments** in ⚙ Settings → Voice → Space chatter, and after a while with no
alert someone says something: in supercruise, or while you are on foot or in the SRV on a planet. See
[Space chatter](voice-and-alerts.md#-the-voice).

- **Alone:** about 60 lines per personality for supercruise (some knowing the system, your time in supercruise, the
  session's jumps and first discoveries) and 30 each for a planet, with the ship landed nearby or up in orbit.
- **With the crew on, the stations talk among themselves:** a question about another's work (fuel, the route, the
  drive, the stars, the money, mining, threats...) or, now and then, something personal (family, home, food, the best
  day, life before this ship), an answer, and sometimes a last word. Two stations that sound alike never talk to each
  other.
- **How often:** five steps, Rare, Occasional, Normal, Chatty and Non-stop, each with a few words on what it means.
- **Never at a bad moment:** not while docked, in danger, overheating, low on fuel, charging the FSD, low on oxygen or
  health on foot, with a map, the FSS or the DSS open, nor with the game closed. An alert always comes first, and
  cuts a conversation short.

### 📻 Other players' chat, read aloud

Off by default. Tick **Read aloud** on the **Chat** line in ⚙ Settings → Voice, and the **Comms Officer** reads other
players' messages to you: squadron, wing and direct messages to start, local and voice chat if you tick them, NPCs
never. See [Chat read aloud](voice-and-alerts.md#-the-voice).

- Start each with the commander's name, the name and channel ("Commander Kurbo on Squadron: …"), or nothing.
- **Paced:** one commander's messages in a row are read as one, at most one every 15 seconds, and a crowd is summed
  up ("And 3 more on Squadron"). A message that mentions you is read at once.
- **Private:** chat is never stored, cached or written to the log. 🔇 in Spoken lines mutes a commander.

### 📍 Surface pins

Named points on a body, kept until you delete them: the Anaconda wreck, Guardian ruins, a good spot to come back to.
See [Pins](views.md).

- **Add one** from the body's **📍 Pins** section in Here, by pasting or typing its coordinates (`-12.34, 45.67`,
  `Lat -12.34 Lon 45.67`...), with **📍 Pin here** where you stand, or with 📍 beside a site, a mining location or the
  ship in the surface map's legend.
- **Fly to it:** the **Navigator** guides you from orbit down: the way to turn and the distance when it is set, at
  10 km, 1 km and 100 m, and on arrival, then the next pin takes over. It shows on the surface map, the overlay's
  radar and Now.
- **Find them again:** 📍 beside a body with pins in Here and the Overview, and every pin in **Bookmarks**.

### 🚀 Carrier trips

**Plot Route → Carrier** plans your fleet carrier's trip with Spansh's carrier router: the legs, the tritium each one
burns, and where the hold has to top up the depot. It is planning only (the game still books one jump at a time), so
each leg's system is one 📋 away from the carrier's galaxy map. See [Carrier](plot-route.md).

- **The Carrier tile follows the trip:** "Leg 2/6 → the next system 📋", the cooldown counting down, then **ready**,
  and a note when the carrier is off the plan. The **Quartermaster** says when the carrier should be ready for its next
  leg.
- **A tighter Carrier tile:** tritium on one line, "Tritium: 668t/14,199t", beside UC/Vista; the meeting line reads
  "To it 1 jump · to you 1, ≈21 t".

### 🪨 A terraformable worlds route

Beside the Earth-like and ammonia routes, **Plot Route → Terraformable** chains systems with terraformable rocky and
high metal content worlds nobody has mapped yet, worth about 460 thousand credits or more mapped.

### 🛠 And more

- **The terminal's log** starts each line with the time, lines the subjects up, and words the start-up more clearly.
- **Fixes:**
  - space chatter (and the pins' guidance) could keep talking after the game was closed;
  - a species scanned twice with the composition scanner showed twice in Here's bio list;
  - a plant you tagged vanished from the surface map once you were 3 km away (thanks, Kurbo26);
  - the tablet's Map pill was hard to read in some themes (thanks, Kurbo26).

---

## 2026.10.25 · 16 October 2026 · bug fix release

**The overlay no longer breaks the game's mouse lock, fixes from a code review, and a few small improvements.**

### 🖥 The overlay

- **The mouse stays captured on foot and in the DSS** (Linux). The overlay window used to lie over the whole game, and
  then Elite could not lock the mouse: the cursor ran off onto the next monitor. Now each panel has a small window of
  its own, and there is none at all while nothing is drawn, so the middle of the screen stays Elite's. (A panel you
  drag to the middle of the screen would still be in the way.)
- **Hide the overlay on foot and in the DSS** (Settings → In-game overlay), if the mouse lock still breaks for you.
- **A Foot box for each panel** under Hide in mode: hidden on foot, in a station or on a planet's surface (say, Now).

### 🛬 Docking

- **How long before your pad is said:** Settings → Voice → **Say your landing pad … s after docking is granted**
  (0 to 20 s, 5 to start), for stations whose controllers talk longer.
- The fleet carrier diagram: pads 7 and 8 no longer poke out of the bow.

### 🔭 And more

- **Nearby in a narrow pane** (the Overview's half): it drops Jumps and Known first, and keeps the status and notable
  tags in their columns until there is really no room.
- **Settings** uses more of a big screen: 80 % of its width, in two columns (three on a 4K screen).
- **Updating a plain install** without losing your keys: the [install guide](install.md#updating) has the steps for a
  `git clone` and for a downloaded ZIP (keep `data` and `ed_outrider.toml`).
- **Fixes from a code review:**
  - after the 2026.10.24 journal re-read, ships and modules you stored could show at the wrong station until your
    next shipyard visit;
  - Nearby's Focus/Lock on your carrier kept saying "doesn't know where" after it found out;
  - CMDR → Engineering's material link now filters an open Materials tab;
  - Focus/Lock no longer shows on the Overview in Boxel mode;
  - the Nearest dialog's "shipyard" and "material trader" labels are spaced.
- The screenshots in the guide are back at 1600×1000, with the Overview also shown on a 27-inch monitor.

---

## 2026.10.24 · 15 October 2026

**Every credit you earned exploring, sampling and mining, the CMDR tab, your landing pad big and spoken (and where it
is), the game's own icons, and a smaller overlay for big screens.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (each sale's station and ship, and the ore you mined, for the new
> Earnings): a few seconds, or a few minutes for years of journals. Outrider **backs up your database first**, and the
> page shows how far it has got. Your bookmarks, sample points, routes and settings are kept.

Thanks to **weidercs** for the Commander tab (pull request #5), **Rainmangames** for the ideas behind Focus/Lock
(pull request #8), **Kurbo26** for docking help, the route strip and paste (discussion #3), **javeliuswt** for the
earnings idea (discussion #7), and the report of a too-large overlay on a 4K TV.

### 💰 The CMDR tab and your earnings

- A new **CMDR** tab: who you are (credits, ranks with their progress, reputation, your ships and career), your
  **Inventory** (ships with their builds in EDSY and Coriolis, stored modules, the ship locker, suits), **Engineering**
  (blueprints against the materials you hold), **Missions** and **Sessions** (fighting and mining by login). Rest the
  mouse on a ship in Inventory for 2 seconds to see a **picture of it** (tap its name on the tablet).
- **Earnings**: what exploration, exobiology and mining paid you, all time, by year or by month, with a monthly chart.
  Every sale with where you sold it and the ship you flew, the species that paid most, your best stations, each
  ship's jumps, scans, samples and earnings, and the star classes, planet types and species you met most. **⬇ CSV**
  saves every sale.
- **Mining counts the ore you mined**, from the refinery to the sale, also when you store it on your carrier first;
  bought tons are trade and left out, and so are sales to your own carrier (your own money). A hired crew member's cut
  of your cartography is shown. Estimates (top systems by value, data lost to deaths) say they are estimates.

<p align="center">
  <img src="../images/earnings.png" alt="CMDR, Earnings: total, cartography, exobiology, mining and the data lost, a monthly bar chart, the latest sales with where and which ship" width="900">
</p>

### 🛬 Docking

- **Your pad, said and shown**: "Pad 34." every time a station or carrier gives you one (by Comms, even while
  hushed, 5 seconds after the grant so it doesn't talk over the station), in very large letters on **Now** and in the overlay (in the Surface radar's place, which is free in space).
- **Where it is**, at a starport or a carrier: "at the back, up on your right", "port side, toward the bow", and a
  diagram with your pad filled in. Now and then the voice reminds you the words assume **the green lights on your
  right** as you come through the slot.
- **The tablet switches to Now** when you are given a pad, and back to your page once you have docked.
- **Quiet on auto-dock**: with a docking computer fitted, the pad is shown at once but only said if the computer has
  not taken over within 12 seconds.
- **Why a station refused**, when it isn't obvious: no pad free, ship too big, access restricted, hostile, your
  offences, a fighter still out.
- Try a pad without docking: type `!sppad 34` (a starport), `!fcpad 7` (a fleet carrier) in the game's chat, best in
  Solo. Pad layouts come from bgol's LandingPad plugin. More in [Voice and alerts](voice-and-alerts.md).

<p align="center">
  <img src="../images/overlay-pad.png" alt="The overlay while docking: PAD 34 under the station's name with where it is and a diagram of the starport seen from the slot; a carrier's pad seen from above" width="900">
</p>

### 🛣 Routes

- **🛣 on the Carrier tile**: an exact route to your carrier at once, from 250 ly away; it asks before replacing a
  route you follow.
- **The In-Game Route strip**: click a chip to copy its system; **⛽** marks how far your tank goes without scooping,
  keeping 5 % of the tank in reserve (⛽✓ when it makes the whole route, ⛽ ? while Outrider learns a ship's fuel use),
  and moves as you scoop. A system targeted one jump away no longer gets a line.
- **The route line** ("🛣 Next:") now shows on **every tab**, as the target line does.
- **📋 paste**: beside Plot Route's From, To and Station, Search's Find, and the "a system…" boxes, it fills the field
  from the game PC's clipboard (for a touchscreen window that never takes focus, and the Android app).
- The route's ✦ "not reported" is only claimed where Outrider actually asked, and nothing is asked inside the bubble
  or around Colonia.

### 🔭 Nearby

- **Focus/Lock**, beside Standard / Boxel: list the systems around your destination, your carrier, your next stop,
  **this system** (locked while you fly about) or one you name; a **From you** column keeps your own distance.
- One row of filters: **Mass** (a to h), visited, fully explored, 1 jump, **no scan data**, and **⧉ Copy visible**.
- The Overview's ▾ This system fold is gone: the system pane always shows.

### 🖥 The overlay

- **Smaller for big screens**: **All Panels: Theme · Text Size · Scale** in Settings → In-game overlay, panels down to
  20 %, a **Text** column per panel, and text never drawn under 9 px; Settings shows each panel's text height. **Ctrl
  + wheel** in Arrange mode sizes them all.
- **The system strip** shows a populated system's **security** and your **reputation** with its controlling faction
  (Hostile in red).
- **Show the pad diagram while docking** turns the diagram off; the number and its words stay.

<p align="center">
  <img src="../images/overlay-settings.png" alt="Settings, In-game overlay: the All Panels row with theme, text size and scale, the panel table with Size and Text columns" width="900">
</p>

### 🎨 And more

- **The game's own icons**: the target button, carriers, Titans, the next stop, engineers and missions use the galaxy
  map's markers, in your theme's colours.
- Choose **which header tiles** show (Settings → Display); the Carrier tile says how many **weeks of upkeep** the
  balance covers.
- Settings → Voice → **Voice commands** lists what you can say without the AI.
- **HTTPS that works on more machines**: the system's certificates plus certifi's (kept current by the launchers once a
  week), and a plain "couldn't verify …'s certificate: check this PC's date and time" when it still fails.
- The Android app no longer offers file pickers or saves it cannot do; it says so instead.
- `launch_outrider.sh` opens each start with a header naming the version.

---

## 2026.10.23 · 14 October 2026

**The Massive Tweak Update: a crew of voices, 🎯 on every system, a Target and an Alerts panel over the game, fuel
warnings that look ahead, and a lot of small things you asked for.**

> [!IMPORTANT]
> **The first start re-reads your journals once** (to pick up your carrier's jumps and your synthesis recipes): a
> few seconds, or a few minutes for years of journals. Outrider **backs up your database first**, and the page now
> shows how far it has got. Your bookmarks, sample points, routes and settings are kept.
>
> **Without a server password, any device on your network can do whatever the page does**: change the settings (the
> password and journal folders too), restart Outrider, use your stored EDSM and Inara keys and, on the game PC, press
> keys. If other people share your network, set `[server] password` ([Other devices on your
> network](install.md#-other-devices-on-your-network)).

### 🎙 A crew of voices

Tick **Split the alerts among a crew** in ⚙ Settings → Voice → Crew and the alerts are shared among nine crew
members, so you know who is talking before the words land: the **XO** (your main voice: answers, status reports, the
co-pilot), the Navigator, Science Officer, Exobiologist, Chief Engineer, Quartermaster, Comms Officer, Tactical (every
danger line, while that switch is on) and the Mining Officer. More in [The voice](voice-and-alerts.md#-the-voice).

- Give each one a **name**, a **personality** and a **voice** (and a speaker for a several-person voice). Everyone
  starts "as the XO", so switching the crew on changes nothing until you change a row; a member whose voice is missing
  never drops a line: the XO says it.
- ⚙ Settings → Alerts gains a **Crew** column to move any alert to another member.
- **Crew lines**: with the crew on, some lines mention another member ("Fuel 18 percent. Ask the Navigator for the
  nearest scoopable star."), by name when you gave one. With the crew off you hear exactly the lines you did.
- **▶ Audition: by crew** and **▶ Audition: crew lines**, in Settings and the voice lab, which can also **Assign to a
  crew member**. "XO" is said "ex-OH" now.
- **Voices kept loaded**: Settings says how much memory your extra voices take, lets you choose how many stay loaded
  and whether to **load them at start**. Applied at once, no restart.
- **A voice per personality**: Settings → Voice → **Personality voices** gives each personality its own voice and
  speaker, for every browser and the tablet.

### 🎯 Target anything

- 🎯 now **brings the game to the front itself** and targets at once: no more 5 s countdown to click back into Elite.
  No key is pressed unless Elite's window is the active one; click away and the run stops. Where Outrider cannot see
  the game's window (no `wmctrl`, a native Wayland window) it counts down as before.
- 🎯 beside **Nearby's rows** (left of the name), **bookmarks**, the header's **next stop**, the **Nearest finder**'s
  rows and the Exo-Biology checklist's finds. A **click on the Map** targets that system. **Plot route** sits beside a
  bookmark and the next stop.
- A 🎯 shows only where it can work: on the game PC, with auto-target's keyboard and bindings in place.
- The **co-pilot button** also targets a boxel's Next, then the header's next stop. Its order is in
  [The co-pilot button](automation.md#-the-co-pilot-button).
- Ask "nearest station" (or carrier, Vista…) by voice and a place further than 500 ly gets a neutron route plotted
  (`[highway] voice_plot_ly`), unless you are following a route you have not finished.

### 🖥 The overlay

- **One Target panel** (the old body panel): the body you are near, else the body or system you target, with the
  verdict, the star's ⛽ / ✕ / ⚠ and the jump's cost. It also shows over the galaxy map.
- **An Alerts panel** (off by default): the alerts the page shows, three at most, danger ones framed in red.
- **Hide when** columns in ⚙ Settings → In-game overlay: per panel, hide it in **combat** mode and/or while
  **docked** (by default System, Target, Now and Bio hide while docked). The panel table is narrower too.
- **Keep showing when Elite is not the active window** (off by default), for a second monitor; it still hides when
  the game is minimised, on another desktop or mostly covered ([details](overlay.md#keep-showing)).
- An **overlay pill** beside the link pill: "overlay ✓", "…" or "✗" with the reason on hover.
- Here's schematic and the overlay's system panel **number the stops** ①②③ in the suggested order; tap a number on
  the schematic to make that body the first stop, "↺ order" to undo. More in the [In-game overlay](overlay.md) page.

### ⛽ Routes and fuel

- **Fuel won't reach the refuel stop**: on an exact-plotter Highway route one line says how much to scoop, "scoop to
  ≥ A t, at most B t", too little and too much from one sum.
- **Last scoopable star**: when the stars ahead on any route don't scoop and your fuel won't carry you over them,
  "⛽ last scoop before 3 dry" with how much to take, and the voice says it (its own alerts row).
- **Wrong target**: the route line says "✓ targeted", "⚠ targeted X, not the next stop Y" or "↷ 2 stops ahead"; the
  voice says a new wrong target once (its own alerts row, spoken but not notified).
- **Survey routes skip finished systems**: "Next: … · skipping 2 done", everywhere a next stop shows.
- **Earth-like** and **ammonia world** routes, and **🧹 a sweep**: tick systems in Left behind, My firsts or
  Bookmarks and plot one route through them.
- Search and the Nearest finder search **Around** another system (your destination, carrier, next stop, a name);
  **the Map draws your route** (the game's and Outrider's, dashed, ◎ on the next stop).
- Now shows the targeted jump's cost ("56.7 ly · 0.9 t · leaves 20 max jumps") and how many of your last jumps had a
  scoopable star. Find by name asks Spansh when EDSM doesn't know it.
- **"In-Game Route:"** names the game's own route line. When the game skips writing the route file (it happens), the
  line says "2 jumps left to … · the game didn't write the route's stars" instead of showing an older route; if it
  stays so, clear the route and plot a different destination. More in [Plot Route](plot-route.md).

### 🧬 Exobiology

- A sample run says what it pays **from sample 1**: "1.0M (×5: 5.0M) · sample 1/3".
- **✦ on geology** new to your codex, on Here's bodies.
- **👥 Species other commanders reported** to Spansh on a body, beside the guess.
- The guess's hover adds **your own runs** on bodies like this ("Informem 11 of 14").
- The [Exo-Biology checklist](exploration.md#-the-exobiology-checklist)'s **🔍 nearby** lists the nearest bodies with a
  species or colour you still need, with 🎯.
- Search → Planets: **Potential green gas giant**; or ask by voice "nearest green gas giant".
- Missing colour tables say so, with **Retry**, instead of quietly guessing without them.
- **Someone else scanned your unsold firsts**: a card, a notification and a line once in a while, "see My firsts".

### 📦 Carrier, cargo and materials

- The Carrier tile: **balance and weeks of upkeep** (amber under 4; from the community's published rates), a
  **suspended service** as its name with a red ✗, and **the trip to you** ("≈ 3 carrier jumps · ≈ 340 t tritium ·
  depot 200 t: 140 t short"). The tritium sum is checked against your carrier's own past jumps.
- **Your carrier as a place to sell**: in the nearest Universal Cartographics / Vista list while that service is on.
- **One shipload or all of it** in Sell / Buy lookups bigger than your hold; a sell order's count says how old it is.
- **Recount refuses typos** ("Did you mean: Titanium, Tritium").
- History gains a **sold** column and ✗ for a death.
- Materials: the FSD injections stay open and the other recipes fold into groups, with the ones **you have made** ✓;
  **⇄ nearest raw trader** beside a short material. The Nearest finder's Must have gains **material traders** (any,
  raw, manufactured, encoded), and the voice answers "nearest raw material trader". More in [Cargo and
  trading](cargo-and-trading.md).

### 📡 Uploads

- ⚙ Settings → Uploads shows each service's **Recent** sends and failures, what was caught up at start, and **Try
  again** on anything on hold. A **Check** button beside the EDSM and Inara keys.
- A **card and a notification** when an upload has been down for 15 minutes, and again when it is back.
- The Data tile says just **"Spansh unavailable"** (or EDSM, or "No internet connection"), with a card if it lasts.
- **Upload marks in the Log** ("✓ EDDN · ⏳ EDSM") for the last 7 days, and a "not sent" filter.
- **Fill gaps in EDSM's flight log**, and **import your EDSM flight log from before your journals** (it now rides out
  EDSM not answering instead of stopping). More in the [Uploads](uploads.md) page.

### ⚙ Server and setup

- **Show log** and **Restart** in ⚙ Settings → Server's top row; start-up problems show on a **banner** under the
  header (✕ hides it).
- **Backups** in Settings → Server, with **Back up now** and the command to restore each one; a backup is taken before
  every journal re-read ([Backups](install.md#-backups)).
- **Start with this computer**: Settings → Server, or `./launch_outrider.sh --install-service`
  ([how](install.md#start-with-your-computer)).
- The page answers while Outrider starts ("Reading your journals: March 2024, 41%").
- A first run with no journals says how to set the journal folder.
- ⚙ Settings → Auto honk says whether it **can work here** and what to fix.
- Journals on a network share cost much less work every second.

### 🗣 Voice and Settings

- **Sector names said naturally** ("SMOH-joo", "sigh-NOO-fee") for every procedural sector; the voice lab's How is it
  said box has **▶ as a sector** and your most-visited sectors.
- **Hush for a set time** by voice: "hush for ten minutes", "quiet for half an hour", "hush until the next jump".
- **New questions without AI**: "can I still make an FSD injection", "how far today", "this body", "what did I leave
  behind".
- ⚙ Settings → **Questions asked**: what the voice heard, what it matched and the answer.
- **Find a setting**: a box at the top of Settings; type a word and only the matching rows (or whole blocks and
  tables) stay.
- **Any view in its own window**: the small ↗ on a tab's corner.
- **Bookmarks → Import…**: adds a file's bookmarks to yours, keeping your own names and notes.

### 🛠 Also

- Header tiles: the jump range sits under your ship; "from X (Y ly)" beside the system's name.
- A click anywhere on a Nearby row shows that system beside the list.
- Planets sharing a centre no longer count as a 🔭 curiosity.
- The link pill says only "linked", "linked · no game" or "unlinked · retrying".
- The **Babylon 5 - Shadows** theme, for the desktop page, the tablet and the overlay.
- Many fixes from code reviews (the overlay on a workspace per monitor, the first stop, routes, uploads, the hush
  answer, the voice handed back by a view window).

### Before you update

- The first start re-reads your journals once and takes a backup first (see the note at the top).
- Nothing else to do, Docker included.

---

## 2026.10.22 · 12 October 2026

**Boxel by boxel, rare finds called out, Inara uploads, and a voice lab in the page.**

### 📦 Boxel exploration

Nearby (and the Overview's Nearby pane) has a **Standard / Boxel** switch. In Boxel mode it lists the boxel you are in
by number: the systems you visited with your scans, the ones Spansh knows with how much of each anyone reported
("known · 3 of 14 bodies", "known · honked only"), and the rest "to try". **Next** is the lowest number you have not
visited, with 🎯 to target it on the game PC (even a system nobody has visited: Outrider works out its address).

<p align="center">
  <img src="../images/boxel.png" alt="Nearby in Boxel mode: a finished boxel, its systems by number with your scans, and the nearest boxels of each kind with what they tend to hold" width="900">
</p>

- Outrider cannot know how many systems a boxel holds: explore until a name the galaxy map cannot find ("probably the
  end", with a retry). **✓ complete** shows by itself; **✓ Done with this boxel** is your call.
- **📌 Keep this boxel** stays on it when you jump out; **auto-target the next on arrival** and **skip systems already
  fully scanned** are opt-in.
- **Boxels nearby** recommends the nearest boxels of each kind, with what each tends to hold and your own figures for
  it; the **Sector map** draws your sector's boxels one layer at a time. A tap explores one.
- Now and the overlay's Now panel say where the next jump goes: the route's next stop and a kept boxel's Next.

### 🌟 Rare finds, called out

- **Rare stars** (black holes, Wolf-Rayets, carbon stars, Herbig Ae/Be, supergiants, the rarer white dwarfs…),
  **notable stellar phenomena** (how many, and which you have visited), **surface sites** (Guardian, Thargoid, the new
  planetary anomaly) and **signals worth a detour** (Titans, Guardian beacons, generation ships, listening posts):
  marked on Nearby and Here, a line on Now, and each announced once, with its own switch under Discoveries.
- **Potential green gas giants**, from the community's seven-layer ladder model: a green planet with "?" on the body,
  a Now line and an alert. A guess about where to look; the system map tells.
- **✦ on star and planet types new to your codex** in this region (✪: new anywhere), on Here's bodies and Nearby's
  rows, Spansh's bodies included: a regional codex first before you scan it. Types you have scanned count as logged,
  even when your codex is older than your journals.
- Rarer planet classes (water giants, helium giants, class V) join the 🔭 curiosities, with one "you might be
  interested" line per system.

### 📡 Inara uploads

With your Inara API key in Settings → Uploads, Outrider sends what EDMC's Inara plugin sends: travel, ranks, credits,
statistics, the ship you fly and your fleet, stored modules, reputation, inventory, community goals, missions,
combat, friends and suits. Off until you switch it on; never your carrier. More in the [Uploads](uploads.md) page.

### 🎙 The voice lab, in the page

⚙ Settings → Voice → **🎙 Voice lab** replaces the separate voice_lab.py window: try any installed voice and speed,
**several-person voices** with a speaker picker (‹ › 🎲), random lines by alert and personality, an audition of key
alerts, ✂ to cut a line, your own words with **Save WAV**. **More voices** lists every Piper voice by language, sorted
by name, quality or size, with Piper's own **▶ sample** before you download.

- **How is it said**: the exobiology names are now said the usual way ("fon-TIK-yoo-loo-uh"), from a shipped table of
  120 genus and species words. A first pass: change any word your way in the box (kept in `data/pronounce.json`).
- Piper spells four star letters too ("ABCD 3").

### 🛠 Also

- 🎯 beside your carrier's system in the Carrier tile (game PC) targets it in the galaxy map.
- Here: a finished species is one line, its codex entry with what it paid, the colour's word in its colour (Settings
  → Display turns the colour off); Rings sit before ⛏; bodies not DSS'd list their possible genera more tidily.
- The Overview's surface map brings the body you are on into view; the Here heading steps aside for it.
- The Exo-Biology checklist's "aboard" counts what you carry.
- The overlay stays hidden while the game loads.
- A carrier's market that the game writes late still goes to EDDN.
- The carrier's tritium jumps no longer count a buy order's reserved space as cargo.
- The **Babylon 5 - Vorlon** theme, for the desktop page and the tablet.
- Many fixes from code reviews (auto honk waits at the menu, the launchers' paths, uploads, routes, the overlay).
- The guide is up to date, with new screenshots in the Elite theme.

### Before you update

- **The first start re-reads your journals once** (the start-up log says why): a few seconds, or a few minutes for
  years of journals. Your bookmarks, sample points, routes and settings are kept.
- Nothing else to do, Docker included. Inara stays off until you add a key.

---

## 2026.10.21 · 11 October 2026

**Panels over the game, your biology samples on EDDN, and a ✓ for every genus you finish.**

### 🖥 The in-game overlay

Outrider can now draw panels right over Elite's window, on the PC the game runs on: the bodies worth your time in the
system, the body you are heading to, a radar on a body's surface, and, when you tick them, a strip across the top
(where you are, the star, bodies found, mapped, values), **Now (To-Do & Info)** (fuel, data at risk, what to do next,
this session; hidden while docked) and **Bio signals** (every bio signal in the system, the ones worth it highlighted).
Clicks go straight through to the game.

<p align="center">
  <img src="../images/overlay.png" alt="Five panels over a starfield: the system strip, the system panel, the targeted body, Now and Bio signals" width="900">
</p>

- Switch it on in ⚙ Settings → **In-game overlay**, where each panel has its own row: tick it, place it from a corner
  or the middle of the top or bottom edge, size it, set its background's and its own transparency. **Arrange panels**
  lets you do the same right over the game with the mouse; **Show test panels** shows all of them for a minute.
- It needs **PyQt6** (about 100 MB): Outrider installs it into its own venv the first time, with a note at the top of
  the page while it does (the launcher does it at start when the overlay is on). On Linux it also needs `wmctrl` and
  `x11-utils` (`sudo apt install wmctrl x11-utils`); play **borderless or windowed** (not exclusive fullscreen).
- It is a game-PC feature: an Outrider in Docker or on another computer has no overlay. Windows has the code but has
  not been tried yet. More in the [In-game overlay](overlay.md) page.

<p align="center">
  <img src="../images/overlay-settings.png" alt="Settings, In-game overlay: each panel's row with its tick box, corner, offsets, size and opacities" width="740">
</p>

### 🧬 A ✓ for a finished genus

In Bio/Geo → Exo-Biology, a genus gets a green **✓** once you have found every colour of every species that can grow
in that region.

<p align="center">
  <img src="../images/checklist.png" alt="The Exo-Biology checklist with several genera complete, each with a check beside its name" width="900">
</p>

### 📡 Uploads

- With EDDN on, your **biology samples** go to it too (the Log and Sample scans, with where on the planet you took
  each, when Outrider read it live).
- A docking at a station on a planet's surface now names that body, as EDMC does; what Outrider sends matches EDMC,
  EDDiscovery and EDDLite field for field.

### 🛠 Also

- A ship bought with **Arx** (its hull has no credit value, so its rebuy covers only the modules) no longer shows a
  "× rebuy" multiple anywhere, and the rebuy-multiple warning levels do not apply to it.
- Days since you last sold count whole days (6.7 days is "6 d", not 7).
- On Linux, `launch_outrider.sh` tells you at start which clipboard program to install for Plot Route's copy
  (wl-copy for Wayland, xclip for X11), with the command for your system.
- The exobiology colour tables are downloaded on Outrider's first start instead of shipped: a fresh install (or a new
  Docker container) needs to be online once for the colour check, as it does for everything else.
- The log's first line names the version.
- **ED Outrider is now GPL v3 or later** (it was GPL v2 or later): the overlay window adapts EDMC Modern Overlay's
  GPL v3 code.

### Before you update

Nothing to do: no journal re-read, nothing changes for Docker. To use the overlay, update on the PC the game runs on.

---

## 2026.10.20 · 10 October 2026

**Checklists for your codex, an auto-target that waits for the game, and a legend for Here's icons.**

### 🧬 Bio/Geo: what you have found, region by region

The **Samples** tab is now **Bio/Geo**, with three parts: **My Samples** (your runs, as before), and two new
checklists.

- **Exo-Biology** shows every species, one box per genus, for a galactic region (where you are, any other, or all of
  them): sold, aboard, lost or only logged, and how many of its colours you have. Click a species to drop its colours
  down; beside the boxes are its picture (Canonn's, credited to the commander who took it) and a galaxy map of where it
  can grow and where you sampled it. The region picker shows how complete each region is for you.
- **Geology** does the same for the codex's geology and anomalies (fumaroles, geysers, Lagrange clouds, the lettered
  anomalies), with how many sites other commanders have reported in the region.
- Both work on the tablet, the list and the details scrolling on their own.

<p align="center">
  <img src="../images/checklist.png" alt="The Exo-Biology checklist: genus boxes with each species' state and colours found, and a species' colours, picture and galaxy map beside them" width="900">
</p>

### 🎯 Auto-target waits for the game's "danger"

The game marks you "in danger" for 16 to 26 seconds after every jump, and after entering supercruise, with nothing
around. **Target next** pressed then used to refuse again and again. Now it says *"Not targeting due to danger. I will
keep trying until you are out of danger, for up to 50 seconds"* and targets as soon as it clears. Being interdicted
still stops it.

- Charging your FSD as soon as the route is plotted no longer reports "targeting failed".
- A second press of the co-pilot button cancels a Target next that is still waiting.

### 🛣 Plot Route

- **No neutron boosts** (the exact plotter): a route of regular jumps only.
- **A system Spansh doesn't know yet** (one you just discovered) can be a route's start or end: Outrider plots from
  the nearest system Spansh knows and puts yours back in as the first or last stop. Road to Riches and Exomastery too.

### 🔣 Here

- A **legend** under the list says what each icon means, for the icons in that system only.
- The codex marks now name the colour that would be new: **✪ Cobalt**, **✦ Grey**. A Bacterium's colour comes from a
  rare element in each body's own materials, so bodies in one system can each give a different entry.
- Bodies someone else has already mapped are no longer pointed out for mapping; one line per system says so instead.

### 🛠 Also fixed

- Terraformable bodies in Spansh's data are priced as terraformable (some were priced as plain bodies). Outrider
  fetches each system's Spansh data again as you go: nothing to do.
- On the tablet's rail, hardpoints, landing gear and cargo scoop show N/A in supercruise.
- Two Outriders sharing an upload: when the sending one stops, the other carries on from exactly where it stopped.
- Bark Mounds count on the checklist; the checklist's counts and region picker; the checklist works with the keyboard.

---

## 2026.10.19.1 · 9 October 2026

**Fixes, and body names said clearly.**

### 🗣 Body names, letter by letter

With a Piper voice, a body's name is now said one letter at a time: "A 1" is *"ay one"* (it was *"uh one"*), and
"ABC 3 a" is *"ay, bee, see, three, ay"*, each letter clear. System, station and carrier names are read as before.

### 💱 Trade routes count what you trade

A commodity is ticked off once you have traded **all** of it: Plot Route shows **60 of 100 t** until then (one tonne
used to tick off the lot). If a station has less than planned, just undock: Outrider moves on to the next stop and
says what fell short, instead of the planned profit.

### 📡 Two Outriders, one upload

If the Outrider on your PC and one on a server are both switched on for EDDN or EDSM, one now sends and the other
says it is giving way (before, both stopped and nothing was sent until you switched one off).

### 🛠 Also fixed

- A Guardian FSD booster switched off no longer counts towards your jump range and fuel figures.
- The map shows your latest jumps and scans when you open it again.
- A slow, failed map request no longer replaces a newer map with "map failed".
- A market or route opened just as Outrider started still reaches EDDN when its file arrives late.
- The AI assistant stops looking things up at its round limit, and answers.

---

## 2026.10.19 · 9 October 2026

**Share what you find, and find somewhere to dock.**

> [!IMPORTANT]
> - The first start after updating **reads your journals again** (a minute or two for years of them). Nothing is lost.
> - **Docker:** Outrider now always listens on port 8025 inside the container. To use another port, set `PORT` in
>   your `.env` file, not in Settings.

### 📡 Share with EDDN and EDSM (optional, off until you switch it on)

You no longer need EDMC just to upload. In **⚙ Settings → Uploads**:

- **EDDN** sends what you discover (systems, scans, signals, codex entries, markets) to the network that Spansh,
  EDSM and Inara read, as it happens. Personal details are removed first.
- **EDSM** sends your flight log, scans and materials to your own EDSM account, in batches at each jump or docking.
  Enter your EDSM commander name and API key there (from edsm.net → Settings → API key).

<p align="center">
  <img src="../images/uploads.png" alt="Settings, Uploads: EDDN and EDSM switched on, what each sent today, and an EDSM account with its stored key's first and last characters" width="760">
</p>

The header's **Data** tile then shows what each sent today, and anything waiting:

<p align="center">
  <img src="../images/datatile.png" alt="The Data tile with a line for EDDN (269 sent) and one for EDSM (18 sent, 3 waiting)" width="300">
</p>

> [!WARNING]
> **Use only one uploader.** If EDMC also uploads, or Outrider runs on both your PC and a server, everything is sent
> twice. Turn EDMC's EDDN and EDSM off first. Outrider notices EDMC on the same PC and another Outrider sharing your
> journal folder, but not EDMC on another computer. The [Uploads](uploads.md) page has the details.

If Outrider wasn't running while you played, it catches up when it starts (EDSM up to a week back, EDDN the last
hour). Nothing is ever sent from the beta, the Legacy game, or while you crew in someone else's ship.

### 📍 The nearest place to dock

**Plot Route → 📍 Nearest…** lists the closest stations and fleet carriers that have what you need: Universal
Cartographics, Vista Genomics, repair, refuel, a shipyard. It checks your pad size and how recent each report is, and
**Plot here** plots the route. Deep Space Support Array carriers are marked **🛰 DSSA**. You can also ask by voice:
*"nearest vista"*, *"nearest station with fuel"*.

<p align="center">
  <img src="../images/nearest.png" alt="Nearest place to dock: stations and carriers with UC and Vista, nearest first, with their docking access and how old each report is" width="820">
</p>

### 🧬 For explorers

- **Tagged plants** become waypoints for your next sample.
- **✪** marks a species new to your codex anywhere in the galaxy (✦ is new in this region only).
- **"Bio possible: check the FSS"** when a body could have life nobody has reported.
- Flying low over a body shows a **bio card** with what is likely there; each genus that's ruled out says why.
- The unsold estimate counts the **full-scan bonus**, and leaves out the ×5 first-footfall bonus in populated systems,
  which never pay it.
- Star kinds, **Canonn Bioforge** links for species, and a system's bodies as a spreadsheet (**⬇ CSV** on Here).

### 🛠 Fixed, among many

- Stopping Outrider lets go of Primary Fire straight away (auto honk could hold it for up to 20 seconds).
- Auto-target closes the galaxy map it opened when it's stopped part way.
- An Apex shuttle ride no longer replaces your ship's details or its fuel figures.
- Decimal values (speech speed 1.3, say) can be saved in Server settings again.
- A password written without quotes in the config file no longer leaves the server without one.
- `launch_outrider.sh` now works on macOS.

---

## 2026.10.16 · 7 October 2026

**Cargo, your fleet carrier, and trading.**

> [!NOTE]
> The first start reads your journals again to pick up your cargo and carrier history.

### 📦 Cargo and your carrier (the Materials tab)

- Your ship's hold, with what you paid for each line.
- Your **fleet carrier's cargo**: confirmed by a sell order (✓), followed from your journal (◷) or entered by you
  (✎, **Recount…**), checked against the carrier's own total. To have a commodity counted exactly, put a sell order on
  it at a price nobody will pay. This works without signing in to Frontier, which Outrider never does.
- The **Carrier** tile shows your tritium and how many jumps it's worth.

### 💱 Trading, kept small

- **Sell / Buy** on any cargo line: where to sell all of it (or buy that much), best price or closest, with your
  profit over what you paid. Then **Plot route here**.
- **Trade routes** in Plot Route: station-to-station hops from where you're docked. Outrider tells you what to trade
  at each stop and ticks the goods off as you go.

<p align="center">
  <img src="../images/cargo.png" alt="The Materials tab: your hold and your carrier's cargo, with a Sell lookup open" width="820">
</p>

### 🧭 Plot Route

- **Expressway to Exomastery**: systems with valuable life already reported, each species ticked off as you sample
  it, spoken on arrival.
- A line under the header tiles shows your route's next stop, with a **🎯** to target it in the galaxy map (on the
  game PC).

---

## 2026.10.15 · 6 October 2026

**Road to Riches.**

- **Road to Riches** (contributed by [thshurka](https://github.com/thshurka)): a chain of systems whose planets are
  worth scanning and mapping. Outrider follows it as you fly, shows what's left to do in each system, says the best
  body on arrival, and copies the next system for the galaxy map.
- The **Highway tab is now Plot Route**, with three plotters: Exact, Neutron and Road to Riches.
- Road to Riches is never auto-targeted: it's a route for stopping, not hurrying past.

<p align="center">
  <img src="../images/highway.png" alt="Plot Route: a route to Colonia, its systems and the galaxy map" width="820">
</p>

---

## 2026.10.14 · 5 October 2026

**Know when there's an update, and a second tablet.**

- An **⬆ Update** pill appears in the header when a newer release is out, with what's new and how to update. **Skip
  this version** hides it until the next one. To turn the check off: `[server] update_check = false`.
- **A second tablet:** turn off **Show the game controls** in a tablet's Settings, and its pages take the whole width.
  One tablet can carry the controls, another just the information.
- Smaller tablets get a compact layout that fits all eight control buttons.
- **Linux:** the Highway's clipboard copy needs `wl-copy` (Wayland) or `xclip` (X11). The launcher tells you if
  neither is installed.

---

## 2026.10.13 · 5 October 2026

**Windows.**

- **`launch_outrider.bat`** sets Outrider up and starts it on Windows. Double-click it.
- Auto honk, auto-target and the tablet's control rail now work on Windows too. They are **experimental** until
  someone has tried them in game, so reports are welcome.
- A Windows path written in double quotes in the config file (`"C:\Users\..."`) can't be read. Outrider now says so
  and how to write it: `C:/Users/...`, or in single quotes.

---

## 2026.10.12 · 5 October 2026

**Themes for the browser page.**

**⚙ Settings → Display → Theme on this browser** brings the tablet's nine themes to the desktop page: LCARS, Elite,
four from Babylon 5, the Sith and the Rebel Alliance, and Dark. Or keep **Default - Outrider**. Each browser chooses
its own.

<p align="center">
  <img src="../images/themes.png" alt="The desktop page in four of the themes" width="820">
</p>

---

## 2026.10.11 · 4 October 2026

**The tablet speaks, and many more voices.**

- **Play alerts here:** the tablet can speak and play the alert sounds itself, with its own choice of alerts.
- The voice is **Cori** by default, and **⚙ Settings → Voice → More voices** downloads others. If the browser holds
  sound back, a **Click Here To Allow Audio** pill tells you.
- Here's schematic draws each scanned body from its scan.
- Two more tablet themes (Babylon 5's Minbari and Centauri) and emblems for several themes.
- **Settings → Server** edits the whole config file from the page. Outrider can run as a **Docker server**, you can
  **ask it questions by voice**, and an AI assistant can be added if you want one.

<p align="center">
  <img src="../images/tablet.png" alt="The tablet in its LCARS theme, with the ship controls down the right" width="820">
</p>

---

Every change, small ones included, is in the [changelog](../CHANGELOG.md).

[ED Outrider](../../README.md) · **What's new** · [Install and run](install.md) · [The views](views.md) · [Now](now.md) · [Exploring](exploration.md) · [Plot Route](plot-route.md) · [Cargo and trading](cargo-and-trading.md) · [Voice and alerts](voice-and-alerts.md) · [Automation](automation.md) · [On a tablet](tablet.md) · [In-game overlay](overlay.md) · [Uploads](uploads.md) · [Settings](settings.md) · [For the curious](for-developers.md)
