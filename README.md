<p align="center">
  <img src="docs/images/banner.png" alt="ED Outrider" width="800">
</p>

<p align="center">
  <b>Know what's around you, what you're standing on, and what you're carrying — while you fly.</b>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=white">
  <img alt="Runs locally" src="https://img.shields.io/badge/runs-on%20your%20PC-2ea44f">
  <img alt="No account" src="https://img.shields.io/badge/account-none%20needed-6aa8ff">
  <img alt="Uploads" src="https://img.shields.io/badge/uploads-opt--in-ff8c1a">
</p>

---

ED Outrider reads your Elite Dangerous journals as you play and keeps one browser tab up to date
with the things an explorer keeps alt-tabbing to find out: **whether anyone has been to the
systems near you, what's in the one you're in, what your unsold data is worth, and whether you're
about to jump away from something you'll regret leaving.**

It runs on your own machine. It asks [Spansh](https://spansh.co.uk) (and
[EDSM](https://www.edsm.net) as a backup) what the community already knows about the systems
around you, then layers your own scans on top. Nothing is uploaded unless you switch on sharing with
[EDDN, EDSM, Inara or EDDB2](docs/guide/uploads.md), as EDMC does. A tablet can sit beside you as a cockpit
display ([ED Outrider for Android](https://github.com/weslocke/ED-Outrider-Android), or any browser), and Outrider can
also run 24/7 on a home server in Docker.

<p align="center">
  <img src="docs/images/overview.png" alt="The Overview: the neighbourhood on the left, one system's bodies on the right (here a pinned one)" width="900">
</p>

<details>
<summary>On a 27-inch monitor (2560×1440)</summary>
<p align="center">
  <img src="docs/images/overview-27in.png" alt="The same Overview on a 2560x1440 screen: every column of the neighbourhood list in full" width="900">
  <br><sub>The same view on a 2560×1440 screen: every column in full (click for full size)</sub>
</p>
</details>

## ✨ At a glance

| | |
|---|---|
| 🔭 **Find the undiscovered** | Every known system within 25 ly is listed. If the galaxy map shows one that *isn't* on the page, nobody with an uploader has been there. |
| 🔊 **Hear it before you jump** | Target a system and get a fanfare if it's a brand-new discovery, a cheerful note if it's known but unscanned, a thud if it's been done. |
| 🪐 **See the whole system** | Every body: value, gravity, atmosphere, rings and hotspots, curiosities, how far a moon is from what it orbits, and which exobiology species it could hold — before you probe or land. A 3D system map draws each body where it is on its orbit now, with the suggested order to map and sample them and where you have been. 📋 copies a short summary of it in Markdown, ready to post. |
| 🌟 **Rare finds flagged** | Rare stars, stellar phenomena, Guardian and Thargoid sites, Titans and other signals worth a detour, potential green gas giants, EDAstro's catalogued sights near you, and star or planet types, species and geology new to your codex: marked in Nearby and Here, most of them said out loud when you find them. |
| ⚠️ **Don't leave money behind** | Target onward with mapping or exobiology worth your while still undone and the page says so, out loud if you like. Ordinary systems stay quiet. |
| 💰 **Know what's on board** | Unsold cartographics and exobiology in credits, bonuses included, and your unsold 🏁 first discoveries. Dock somewhere that buys it and it tells you to sell. Bounty vouchers and combat bonds too, with where to hand them in (Interstellar Factors included); a bounty put on you is said with the nearest Interstellar Factors. |
| 🌿 **On the ground** | What is left to sample on the body, a countdown to the next colony (on foot, in the SRV or flying low to the next spot), your trail on the surface map (the ground already looked over), pins to fly to (the Guardian sites and geology Canonn knows there one tap away, and a pin dropped wherever you pick up a Guardian or Thargoid item), and a warning when a run elsewhere would be discarded. |
| ⛽ **Fuel you can trust** | Jumps left at max range and at your pace, laden range, fuel per hop, how scoopable your recent stars have been, the seconds to a full tank while you scoop, and a nudge to top up before a dry stretch. |
| 🧭 **Decide where to go** | Unfinished systems nearby, the route you plotted in the game with what each system on it holds (🛣 Show route), the nearest buyers for your data, bookmarks and a next stop, stellar phenomena, and a search across Spansh. |
| 🌌 **Your whole path** | The Map's Galaxy mode draws every jump you have made over the galaxy's regions, in 3D at each system's real height. Colour it by age or discovery, and zoom from the whole galaxy down to single jumps. Your fleet carrier's own jumps are there too, with their tritium, and your carrier and your squadron's are marked where they are now. |
| 📦 **Boxel by boxel** | Work through the boxel you are in by number: what you and Spansh know of each system, the next one to try with 🎯, the nearest boxels of each kind with what that kind tends to hold (Earth-likes, biology, black holes...), and a map of the sector's boxels. |
| 🛣 **Neutron Highway** | Plot a neutron route with Spansh for any ship you have flown; Outrider follows it as you fly and says the next stop. |
| 💰 **Road to Riches, Exomastery** | Plot a [Spansh Road to Riches](https://spansh.co.uk/riches) or [Expressway to Exomastery](https://spansh.co.uk/exobiology) route in the Plot Route tab; Outrider follows it as you fly, shows what is left to scan and map in each system from your journal, and says it on arrival. |
| 📦 **Cargo and your carrier** | Your hold with what you paid, and your fleet carrier's cargo, tritium and jump stages (locked in, lockdown, cooldown) tracked from your journal, with no Frontier sign-in; where your squadron's carrier is, beside it. |
| 📍 **Nearest place to dock** | The nearest stations and fleet carriers you can land at and use (UC, Vista, repair, material traders...), your squadron's carrier among them, from Spansh and the Deep Space Support Array's carriers, with how old each report is; one click plots there, or ask "nearest Vista" out loud. |
| 💱 **Trading, kept small** | Where to sell or buy what you carry, from Spansh's markets, the stations that pay most for your whole hold, and Spansh's trade planner as a route Outrider follows and talks you through. |
| 📜 **Your logbook** | Every journal event in a searchable log, every exobiology sample and what became of it, and a schematic of the system. |
| 🧑‍🚀 **Your CMDR** | The CMDR tab: ranks with the way to the next, credits and assets, every ship (its build one click from EDSY or Coriolis) and stored module with where it is (the station, once you have docked there), engineering blueprints against your materials, the missions you hold (a massacre's kills counted), the Community Goals you joined, Powerplay merits this cycle, how your combat and mining sessions went, and what exploration, exobiology and mining earned you, month by month. |
| 📈 **The long view** | Each trip from sale to sale with what it actually paid, what each ship loss cost, your best finds, your records (the most extreme bodies among your own scans), ranks and career statistics. |
| 🗣 **A voice with personality** | A natural neural voice (or, per browser, the browser's own voice: Edge's natural voices, say) in eleven personalities, from down to business, sarcastic or sweet to Vulcan, Klingon or a smuggler, briefing you on arrival, warning before you leave something unfinished, and speaking up when a repair has left life support or another module switched off. |
| ⛏️ **Ring mining** | Rings worth mining called out, a limpet reminder on undocking, prospector call-outs for the minerals you pick (each at its own threshold if you like), the stint's best rock said as the best yet, a recap of the haul when you jump away or dock, what a ring's hotspot minerals sell for nearby, the hold's minutes to full on Now and the overlay, core mining followed core by core, and every hotspot's record, laser or core, in CMDR → Sessions and as you drop in. |
| ⛏️ **Rhino mining** | A heading-up surface map on Now with your rigs, sample points and ship, and every collection kept per body. |
| 📱 **A tablet in the cockpit** | Every page in a touch layout with eleven themes, a Ship page (hull, fuel, cargo and a board of lights for life support, modules left off, shields, heat and more), alerts as banners, game buttons on a control rail, and the voice on the tablet if you like. |
| 🎙️ **Ask out loud** | "Hey Vespa, status report": answered in the voice from what Outrider knows, with an optional AI for anything else; Settings lists every command it knows. |
| 📷 **Screenshots** | The game's F10 and Alt+F10 BMPs converted as you take them to PNG, JPG or WebP, named after where they were taken, in a folder per commander (and system), with medium, small and cropped copies to post, one of them on the clipboard if you like, and what a surface shot shows: the plant or formation beside you. Tagged shots can also go into codex folders of your own (by species and colour, formation, or stellar phenomenon), and the Bio/Geo checklists can show your pictures there in place of Canonn's; Here marks a species whose colour you have a picture of already. |
| 🎯 **Automation (game PC; Linux, Windows experimental)** | Auto honk fires the Discovery Scanner on arrival, auto-target targets the next route system after a supercharge and any system from a 🎯 (its galaxy-map keys yours to change, with a cheatsheet), and one HOTAS button (Linux) targets the next route system with a tap, gives a status report with a double tap and hushes with a hold. |

## 🚀 Getting started

Get Outrider:
- **Windows:** download **Source code (zip)** from the [latest release](https://github.com/weslocke/ED-Outrider/releases/latest)
  and extract it into a folder of its own. No Git needed.
- **Linux:** `git clone https://github.com/weslocke/ED-Outrider.git && cd ED-Outrider` (an update is then a `git pull`).

```bash
./launch_outrider.sh   # Linux, Python 3.11 or newer
```

On **Windows**, install [Python](https://www.python.org/downloads/) 3.11 or newer (3.14 at most for the natural
voice) and double-click
**`launch_outrider.bat`**. Then open **<http://127.0.0.1:8025/>** and go fly. The first run sets up a Python
environment; after that it starts at once. The window it opens **is** Outrider: leave it open (minimised) while you
play, as closing it stops the page. On a home server, a Docker image runs it around the clock (the game-PC
automation is off there).

Something went wrong on the first start? **[If the first start fails](docs/guide/install.md#if-the-first-start-fails)**
lists the launchers' messages and what to do about each. Everything about installing, the optional parts, Docker,
other devices and backups is in **[Install and run](docs/guide/install.md)**.

> [!WARNING]
> Keep Outrider on your home network: never expose it to the internet. Use a VPN to reach it away from home.

## 📖 The guide

| Page | What's in it |
|---|---|
| **[What's new](docs/guide/whats-new.md)** | What each release brings: new things to try, settings worth a look, anything to know before updating |
| <a id="-running-as-a-server-docker"></a><a id="-other-devices-on-your-network"></a><a id="-backups"></a>**[Install and run](docs/guide/install.md)** | Getting started in full (Linux, Windows, the optional parts), running as a server in Docker, other devices on your network, backups |
| <a id="-the-views"></a>**[The views](docs/guide/views.md)** | The page and its header tiles, the route lines and the Plotted route pane, and the tabs: Overview, Nearby (around you or another system), Here, Bookmarks, Search, Map (around you, or your whole path over the galaxy), History, Log, Materials, CMDR, My firsts; the desktop themes |
| <a id="-the-surface-map"></a>**[Now](docs/guide/now.md)** | The cockpit view for a second monitor or a tablet, part by part; the 3D system map with the suggested order; the surface map, pins and the Rhino's rigs |
| **[Exploring and exobiology](docs/guide/exploration.md)** | Bio/Geo: your sample runs and the Exo-Biology, Geology and Phenomena checklists with their pictures; how the exobiology guesses work; types and geology new to your codex; potential green gas giants; boxel exploration |
| <a id="-the-neutron-highway"></a>**[Plot Route](docs/guide/plot-route.md)** | The Neutron Highway (exact and neutron plotters), Road to Riches, Exomastery and trade routes, following a route, 🎯 and auto-target, the nearest place to dock |
| <a id="-cargo-and-your-carrier"></a><a id="-trading"></a>**[Cargo and trading](docs/guide/cargo-and-trading.md)** | Your hold and your fleet carrier's (tracked, no Frontier sign-in), the carrier's tritium, Sell / Buy from Spansh's markets, trade routes |
| <a id="-alerts"></a><a id="-the-voice"></a><a id="-ask-outrider-by-voice"></a><a id="-ask-an-ai-about-your-game"></a>**[Voice and alerts](docs/guide/voice-and-alerts.md)** | What Outrider tells you and when, the voice (Piper or this browser's) and its personalities, editing and banning lines, asking by voice (and the list of commands), asking an AI |
| <a id="-auto-honk"></a><a id="-the-co-pilot-button"></a>**[Automation](docs/guide/automation.md)** | Auto honk, the co-pilot button and screenshots (on the game PC) |
| <a id="-on-a-tablet"></a>**[On a tablet](docs/guide/tablet.md)** | The touch layout at /tablet, its eleven themes, the Ship page, the control rail, the Android app |
| **[In-game overlay](docs/guide/overlay.md)** | Panels drawn over the game: the system worth your time, the body you are heading to, a surface radar, the system strip, Now (To-Do & Info), bio signals, alerts; arranging them; on a stream, as an OBS Browser Source |
| **[Uploads](docs/guide/uploads.md)** | EDDN, EDSM, Inara and EDDB2 (opt-in, off by default): what is sent and never sent, one uploader at a time, the keys, EDDB2's flight plans |
| <a id="-settings"></a><a id="-good-to-know"></a>**[Settings](docs/guide/settings.md)** | The Settings panel and Find a setting, Server (Restart, Show log, Backups), notices, every config key, the command line |
| <a id="-for-the-curious"></a>**[For the curious](docs/guide/for-developers.md)** | What's in the box, the code's layout, the status API for overlays; contributors start with the agent guide |

The project's history is in the [changelog](docs/CHANGELOG.md). Contributors and their coding agents start with the
[agent guide](docs/AGENT_GUIDE.md).

---

## Credits and licence

| What | From | Licence | In Outrider |
|---|---|---|---|
| Systems, bodies, stations, routes | [Spansh](https://spansh.co.uk), [EDSM](https://www.edsm.net) | their terms | looked up as you play |
| Catalogued sights | CMDR Orvidius's [EDAstro](https://edastro.com/gec/), its Galactic Encyclopedia Catalog | [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) | fetched once a day at runtime, never shipped; each sight links to its page (`outrider/sights.py`) |
| Exobiology spawn conditions, nebulae | the community's work, gathered by the Canonn Research Group, maintained in [EDMC-BioScan](https://github.com/Silarn/EDMC-BioScan) | GPL v2 or later | `resources/bio_rules.json`; a refreshed copy downloaded beside your database when it changes |
| Colour variants | [EDMC-ExploData](https://github.com/Silarn/EDMC-ExploData) | GPL v2 | downloaded on the first start, not shipped |
| Colony distances | the game (the Genetic Sampler shows them) | | `outrider/bio.py` |
| Galactic region map | [klightspeed's EliteDangerousRegionMap](https://github.com/klightspeed/EliteDangerousRegionMap) | MIT | in `resources/bio_rules.json` |
| Planetary mining odds | CMDR Grumlop's survey, [Elite Dangerous Field Manual](https://edfieldmanual.com/index.php?title=Module:Data/SurfaceMiningProspecting) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | `resources/mining_odds.json`, unchanged |
| Geology and stellar phenomena sites; checklist pictures; known surface sites; phenomena reported in a system | [Canonn](https://canonn.science)'s codex records, screenshots and settlement reports | Canonn's | site counts in `resources/geo_codex.json`; pictures linked, never copied, credited to the commander who took each; a body's Guardian sites and geology asked when its panel opens, the phenomena reported in a system asked as you arrive (its name only; `[server] canonn_reports`) and an entry's sites for Phenomena's 🔍 nearby, never stored |
| What each ring type yields (laser and core) | the [Elite Dangerous Wiki](https://elite-dangerous.fandom.com/wiki/Miner)'s Miner page, "Resource availability" | CC BY-SA (the wiki's text; the facts retyped) | `static/page.js` RING_MINERALS: Settings → Mining's hover tables |
| Engineering blueprints | [coriolis-data](https://github.com/EDCD/coriolis-data) (EDCD), commit `0db9234` of 2026-04-24 | game data, Frontier Developments' (its LICENSE.md: Frontier's terms; only coriolis.io's code is MIT) | `resources/blueprints.json`, built by `scripts/build_blueprints.py`; the material names are Outrider's own table |
| EDDN, EDSM and Inara upload rules | [EDMarketConnector](https://github.com/EDCD/EDMarketConnector) (EDCD) | GPL v2 or later | followed, with EDCD's notice in `outrider/eddn.py` |
| Landing pad layouts (starports, carriers) | [LandingPad](https://github.com/bgol/LandingPad) by Bernd Gollesch | GPL v2 or later | its tables, with its notice: `outrider/pads.py` |
| Ship pictures (CMDR → Inventory) | Frontier's ship designs, rendered from [Elite Dangerous Almanac](https://github.com/Elite-Dangerous-Almanac/Almanac-Core)'s illustrations, commit `5da3bfc` | Frontier's media usage rules (non-commercial); Almanac's own work MIT | `static/ships/`, built by `scripts/build_ship_images.py`; its terms in `static/ships/CREDITS.txt`, not the GPL |
| Galaxy-map markers (the page's target, carrier, Titan, waypoint, engineer and mission icons) | Frontier's marker designs, redrawn as vectors by [Elite Dangerous Almanac](https://github.com/Elite-Dangerous-Almanac/Almanac-Core), commit `5da3bfc` | Frontier's media usage rules (non-commercial); Almanac's own work MIT | `static/icons/elite/`, copied unchanged; its terms in `static/icons/elite/CREDITS.txt`, not the GPL |
| Community voices (the voice lab's More voices) | warmf by sushanth9, Mira by BTimber, the LibriVox Australian voices by DataCraftsmanAustralia, ManyVoice by Bryce Beattie, on Hugging Face | CC BY 4.0, CC0 1.0, CC BY 4.0, public domain | listed in `resources/community_voices.json` (each pinned to a commit), downloaded from their makers' repositories when picked, never shipped |
| Line icons (the tablet's Dark theme, the Ship page's lights) | [Lucide](https://lucide.dev) | ISC | `static/icons/lucide/`, its notice in `static/icons/LICENSE-lucide.txt`; written into the CSS by `scripts/dark_icons.py` |
| Exploration value estimates; synthesis recipe names | [EDDiscovery](https://github.com/EDDiscovery/EliteDangerousCore)'s EstimatedValues.cs and RecipesSynthesis.cs | Apache 2.0 | the value model ported, with its notice: `outrider/unsold.py` (the licence: `outrider/LICENSE-apache-2.0.txt`); the recipes' journal names in `outrider/materials.py` |
| The overlay window's code | [EDMC Modern Overlay](https://github.com/SweetJonnySauce/EDMCModernOverlay) | GPL v3 | adapted, with its notice: `outrider/overlay_tracking.py`, `outrider/overlay_window.py` |

Ideas and cross-checks, no code taken: [Pioneer](https://github.com/Silarn/EDMC-Pioneer) (the per-system export,
star descriptions, its value rules compared), [SrvSurvey](https://github.com/njthomson/SrvSurvey) (where a rig
lands, the brightest star deciding a plant's colour), [EDEngineer](https://github.com/msarilar/EDEngineer) (synthesis recipes, checked against EDDiscovery's),
[GeoPredictor](https://github.com/mcmuttons/GeoPredictor) (which geology a body's volcanism can show, compared).

The tablet themes' emblems (`static/emblems/`, each under the terms in its `CREDITS.txt`, not the GPL): the Explorer
Elite badge under Frontier's media usage rules; the Babylon 5 emblems (© Warner Bros.), public-domain redrawings from
the Babylon 5 Wiki; the Sith emblem, Gameposo's, vectorised by Marnanel (Wikimedia Commons, CC BY-SA 4.0); the Rebel
Alliance emblem, a public-domain Wikimedia Commons file (both Lucasfilm trademarks). Unofficial, non-commercial fan use.

ED Outrider is free software under the [GNU GPL v3 or later](LICENSE).

<p align="center"><sub>
ED Outrider was created using assets and imagery from Elite Dangerous, with the permission of Frontier Developments
plc, for non-commercial purposes. It is not endorsed by nor reflects the views or opinions of Frontier Developments and
no employee of Frontier Developments was involved in the making of it.
</sub></p>
