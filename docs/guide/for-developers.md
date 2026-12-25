[ED Outrider](../../README.md) · [What's new](whats-new.md) · [Install and run](install.md) · [The views](views.md) · [Now](now.md) · [Exploring](exploration.md) · [Plot Route](plot-route.md) · [Cargo and trading](cargo-and-trading.md) · [Voice and alerts](voice-and-alerts.md) · [Automation](automation.md) · [On a tablet](tablet.md) · [In-game overlay](overlay.md) · [Uploads](uploads.md) · [Settings](settings.md) · **For the curious**

# For the curious

<a id="-for-the-curious"></a>
Changing Outrider yourself, or with a coding agent? Start with [`docs/AGENT_GUIDE.md`](../AGENT_GUIDE.md).

## 📦 What's in the box

What each file and folder in the box does.

| File | What it does |
|---|---|
| `ed_outrider.py` | The server and the journal reader |
| `static/` | The page (HTML, CSS, JS) — edit and reload; `sounds.json` holds the alert sounds; `favicon.svg` the tab icon; `tablet.css`, `themes/`, `fonts/`, `icons/` and `emblems/` the tablet layout and the themes; `ships/` the CMDR tab's ship pictures; `starting.html` the page shown while Outrider starts; `obs.html` and `obs.js` the in-game overlay's panels for an OBS stream (`/obs`) |
| `outrider/` | The modules below; those with a command line run as `python3 -m outrider.<name>` from this folder |
| `outrider/unsold.py` | The unsold-data estimate (its value model ported from EDDiscovery, Apache-2.0: `outrider/LICENSE-apache-2.0.txt`); also works on its own (`python3 -m outrider.unsold --help`) |
| `outrider/log.py` | One-line summaries of journal events for the Log view |
| `outrider/materials.py` | Material names, grades and caps, synthesis recipes, and the running inventory |
| `outrider/dock.py` | The nearest place to dock: Spansh's stations and carriers, the DSSA list, your carrier and your squadron's, merged and filtered |
| `outrider/pads.py` | Where your landing pad is: the pad layouts of starports and carriers (after bgol's LandingPad plugin, GPL-2+), the pad's place in words, the pad diagrams |
| `outrider/cargo.py` | Cargo: the ship's hold and your carrier's (folded from the journal), the carrier's tritium, the Sell / Buy lookup, Sell all's stations for the whole hold and trade routes, your carrier's path for the Map's Galaxy mode |
| `outrider/tts.py`, `resources/community_voices.json` | Spoken alerts with Piper (optional), Piper's voices and the vetted community voices (pinned to a commit, sha256-checked) for More voices, and playing lines and sounds on the PC |
| `resources/speech.json` | The spoken lines, yours to edit (bans go in `data/speech_banned.json`) |
| `resources/personalities/` | The shipped personality files (naval, Vulcan, Klingon...), one each in `speech.json`'s format; yours go in `data/personalities/` |
| `outrider/speech.py` | Loads and checks `speech.json`; `--skeleton "Name"` writes a personality file to fill in |
| `outrider/chatter.py` | Space chatter: idle talk in quiet supercruise or on a planet, its line keys and topics, and where you are for it |
| `outrider/pronounce.py`, `resources/pronounce.json` | How Piper says the exobiology names: respellings turned into Piper's phonemes (English voices); yours go in `data/pronounce.json` |
| `outrider/button.py` | The co-pilot button (Linux, optional); `--listen` |
| `outrider/auth.py` | Sign-in for other devices: `[server] password`, session tokens, the sign-in rate limit |
| `outrider/rail.py` | The tablet's control rail: the contexts (ship, SRV, Nomad, fighter, on foot), the default buttons, their states |
| `outrider/panel.py` | The tablet's Ship page: its board of lights (life support, modules left off, danger, shields, heat, interdiction, under attack...) worked out from Status.json and the journal; a tap clears a latched one |
| `outrider/config_edit.py` | Settings' Server settings: every config key, changed in the file in place |
| `outrider/service.py` | Start with this computer: the systemd user unit (Linux) or the Startup folder entry (Windows); `--install-service`, `--uninstall-service` |
| `outrider/serverlog.py` | Outrider's own log (`data/outrider.log`, shown in Settings → Server), with the passwords and keys kept out |
| `outrider/notices.py` | The notices banner along the top of the page |
| `outrider/tls.py` | Every outgoing HTTPS connection's certificates (this computer's plus certifi's), and a certificate failure in plain words |
| `outrider/health.py` | What kind of failure a lookup or upload met, and which lookup services are down |
| `outrider/fsd.py`, `outrider/highway.py`, `outrider/core.py` | The frame shift drive's maths and fuel model; the Highway's route helpers; small shared helpers |
| `outrider/orbits.py` | Where a system's bodies are now, from the orbits in your own scans (Kepler, checked against the game's navigation panel): the suggested order's legs body to body, and the 3D system map's places and orbit ellipses (GET `/api/system_map`) |
| `outrider/tools.py` | The read-only questions an AI may ask (one registry, used by the MCP bridge and the voice) |
| `outrider/ask.py`, `resources/ask.json` | Questions by voice (`POST /api/ask`): the fixed phrases, then the optional AI layer |
| `outrider/mcp.py` | The MCP bridge for AI clients: `python3 -m outrider.mcp` (stdio); `--list` shows the tools |
| `outrider/honk.py` | Auto honk (Linux; Windows experimental; optional); `--show`, `--test` |
| `outrider/winkeys.py` | Key presses and the clipboard on Windows (`SendInput`), standing in for evdev |
| `outrider/target.py` | Auto-target: the galaxy-map steps every 🎯 and the Highway press (Linux; Windows experimental; optional); `--show` |
| `outrider/target_help.py` | The steps' Macro cheatsheet (Settings → Auto-target links it): every command, control, key name and alias, from the code |
| `outrider/game_window.py` | Elite's window for auto-target and the tablet's control rail: brought to the front before an auto-target run, checked to be in front before every key |
| `outrider/screenshots.py` | Screenshots (game PC; converting needs Pillow): the game's BMPs converted to PNG, JPG or WebP with their copies, crop and metadata, what a surface shot shows, your codex folders and their pictures on the Bio/Geo checklists, the folder picker |
| `outrider/bio.py` | The exobiology predictor; `--backtest` scores it against your journals, `--update-rules` fetches the rules by hand |
| `resources/bio_rules.json` | Spawn rules, nebulae and regions from BioScan and klightspeed's region map; the server never writes it: its refreshed copy and ExploData's colour variants (`bio_colours.json`, never shipped) are downloaded beside your database, in `data/`, on the first start (`outrider/bio.py`) |
| `outrider/checklist.py` | The Exo-Biology, Geology and Phenomena checklists: every species and site by galactic region, with what you have done with it there |
| `outrider/canonn_sites.py` | What Canonn has had reported: a body's known Guardian sites and geology for the body panel's Pins (📍 pin it), and a system's phenomena in space, said as you arrive (`[server] canonn_reports`) |
| `outrider/codex_images.py` | The checklists' pictures: links to Canonn's screenshots and their credits, refreshed from Canonn once a day |
| `resources/geo_codex.json` | The codex entries of the Geology (the surface) and Phenomena (in space) checklists, each with its `list`, and how many sites of each are reported per region |
| `outrider/ggg.py` | Potential green gas giants: the community's seven-layer ladder model, from a scan's temperature, mass and radius |
| `outrider/codex_bodies.py` | Which codex entry a star or planet type logs, for the ✦ / ✪ on types new to your codex |
| `outrider/codex_geo.py` | Which geology codex entries a body's volcanism could log, for the ✦ / ✪ on geology new to your codex |
| `outrider/sights.py` | Catalogued sights: EDAstro's Galactic Encyclopedia Catalog (fetched once a day at runtime, never shipped) cut to what the page shows, and the nearest within `[server] sights_range` |
| `outrider/boxel.py` | Boxels: a procedural name's boxel, its place and its systems' addresses, for Boxel mode and the sector map |
| `outrider/boxel_codes.py` | What each boxel mass code tends to hold, measured from about 3.15 million systems players fully scanned and reported on EDDN: the headings of Boxels nearby and its What each mass code holds table |
| `outrider/riches.py` | The survey routes (Road to Riches, Exomastery, Earth-like, ammonia and terraformable worlds, sweeps), one table of their kinds: Spansh's answer as route rows, what is still to do in a system, the arrival lines |
| `outrider/commander.py` | The CMDR tab: your ranks, money and fleet, inventory, engineering blueprints against your materials, missions, and combat and mining sessions, folded from the journals as they are read and kept in the database |
| `outrider/earnings.py` | The CMDR tab's Earnings: what exploration, exobiology and mining paid you, when, where and with which ship |
| `outrider/mining.py` | The hotspot record: each mining trip's rocks and cores, the hotspot it was at, and which core a ton came from |
| `outrider/records.py` | My firsts → Your records (and Here's 🏆): the most extreme bodies among your own scans and the system farthest from Sol, from the Scan lines Outrider keeps (nav beacon reads left out) |
| `outrider/shipyard_links.py` | A ship's build as an EDSY or Coriolis link (the format EDMC uses), from its latest Loadout |
| `resources/blueprints.json` | Ship-module engineering blueprints by kind of module (materials per grade, that kind's engineers), built from EDCD's coriolis-data at a pinned commit by `scripts/build_blueprints.py` (it fetches the files itself) |
| `outrider/uploads.py` | Uploads (opt-in, off by default): the session each journal line belongs to, the outbox, what may be sent |
| `outrider/eddn.py` | EDDN: the messages a journal event becomes, and what EDDN's answer means |
| `outrider/edsm.py` | EDSM's journal upload: what a line sends to your own EDSM account, and what EDSM's answer means |
| `outrider/inara.py` | Inara: what a line sends to your own Inara profile (only what changed), and what Inara's answer means |
| `outrider/eddb2.py` | EDDB2: the reports to your own EDDB2 account, its live link and its flight plans |
| `outrider/readclient.py` | Reading your own EDSM and Inara accounts (the key Checks, EDSM's flight log), never an upload |
| `outrider/backfill.py` | Filling a gap in your EDSM flight log from your journals |
| `outrider/edsmlog.py` | Your EDSM flight log from before your journals, imported and counted as visits |
| `outrider/overlay.py` | The in-game overlay, Outrider's side: what each panel draws, as draw lists the overlay window paints (GET `/api/overlay`) |
| `outrider/overlay_runner.py` | Runs the overlay window as Outrider's child process on the game PC (restarted after a crash), installs PyQt6 when the overlay is on; `--setup` is the launchers' PyQt6 step |
| `outrider/overlay_window.py` | The overlay window itself (PyQt6), over Elite's window; `--render <file.png>` draws one frame into a picture instead |
| `outrider/overlay_tracking.py` | Finding Elite's window and following it, adapted from EDMC Modern Overlay (GPL-3) |
| `requirements-overlay.txt` | PyQt6, for the overlay window only (installed when the overlay is on; never in the Docker image) |
| `resources/mining_odds.json` | Planetary mining odds per ground type, from the Elite Dangerous Field Manual's survey by CMDR Grumlop (CC BY-SA 4.0); read only |
| `tests/` | `python3 -m unittest discover tests`; `node tests/page_unit.js <search options JSON> [node_modules]` for page.js's own functions (no server; `scripts/verify.sh` writes the options file); `node tests/page_smoke.js <port> [path to node_modules with jsdom]` for the page, against a scratch server only (it refuses 8025 and a missing port) |
| `tests/fixtures/` | Synthetic sample journals (a made-up commander and systems) for tests and scratch servers |
| `Dockerfile`, `docker-compose.yml`, `docker/` | Running Outrider as a server in Docker (see [Running as a server](install.md#-running-as-a-server-docker)); `docker/entrypoint.sh` writes the first config and checks the folders can be written |
| `launch_outrider.sh`, `launch_outrider.bat` | Start Outrider (Linux and macOS; Windows), making `.venv` and installing `requirements.txt` first when needed (`OUTRIDER_REINSTALL=1` installs again), checking for a newer certifi once a week, and PyQt6 when the in-game overlay is on; they pick a Python that Piper's voices can be installed into, or (Linux) one whose system already has Piper |
| `scripts/install_requirements.py` | The launchers' install step: all of `requirements.txt` at once, else one line at a time, so an optional package that will not build (evdev, piper-tts, pillow) or no network does not stop Outrider starting. Exit 0 all installed, 2 only optional ones missing, 3 a required one failed but the installed packages still run Outrider (offline), 1 Outrider cannot run |
| `scripts/python_check.py` | Whether a Python can install Piper's voices (64-bit 3.11 to 3.14; onnxruntime has no other builds): the launchers use it to pick a Python and to say so before the setup; `--ok` exits 0 when this Python suits, silently; a newer Python whose system already has Piper (Fedora's `python3-piper-tts`) suits too, and `--system` tells the Linux launcher to make `.venv` with the system's packages |
| `scripts/verify.sh` | Every check in one go: unit tests, lint, `node --check` on static/page.js and static/obs.js (the pages' JavaScript syntax), `tests/page_unit.js`, the page smoke test on a throwaway server (and a clean stop); `--smoke here,bio` runs only those smoke blocks (`node tests/page_smoke.js --list` names them), never a full PASS |
| `scripts/docker_bundle.sh` | A Docker release bundle in `dist/` (git-ignored): the built image saved with a compose file that runs it (no checkout or build on the server) |
| `scripts/build_codex_images.py`, `scripts/build_geo_codex.py` | Rebuild `resources/codex_images.json` and `resources/geo_codex.json` from Canonn's codex reference (read only) |
| `scripts/build_ship_images.py` | Builds `static/ships/` from Elite Dangerous Almanac's ship illustrations at a pinned commit (needs PyQt6) |
| `scripts/riches_probe.py` | A one-off probe of Spansh's Road to Riches API that saves a real answer; not part of the tests |
| `scripts/route_probe.py` | A one-off probe of Spansh's Earth-like / ammonia world routes and its tourist router (a sweep's), as Spansh's own pages ask them; saves the answers; not part of the tests |
| `scripts/landmarks_probe.py` | A one-off probe of what Spansh reports about the life on a body (dumps, body search, its filters); saves the answers; not part of the tests |
| `scripts/trader_probe.py`, `scripts/exact_probe.py` | One-off probes of Spansh's material-trader fields and of its exact plotter's jumps; save the answers; not part of the tests |
| `scripts/build_blueprints.py` | Rebuilds `resources/blueprints.json` from EDCD's coriolis-data at its pinned commit |
| `scripts/dark_icons.py` | Writes the tablet's Dark theme icons into `static/themes/dark.css` and the Ship page's light icons (every theme) into `static/tablet.css` (Lucide, ISC) |
| `data/` | Your own files, git-ignored: the database, `browser_defaults.json`, `speech_banned.json`, `pronounce.json`, `personalities/`, `backups/`, `piper-voices/`, `fonts/` |
| `docs/` | Notes for contributors and their coding agents (code map, rules, journal traps, design notes, changelog); `guide/` is this user guide, `images/` its screenshots |

## 📡 The status API for overlays

For overlays, two read-only addresses give your status:

- **`GET /api/status`** returns a compact JSON status.
- **`GET /api/status.txt?fields=system,region,fuel,target,unsold,body,sampling`** returns one line for an OBS text
  source.

For the in-game overlay's own panels on a stream, point an OBS Browser source at `/obs` instead: see
[On a stream (OBS)](overlay.md#obs).

Those two addresses are the only parts of `/api/` another web site's page may read. Every other request a browser
labels as coming from another site is refused (curl and scripts send no such label and pass). No other site may show
the page in a frame.

---

[ED Outrider](../../README.md) · [What's new](whats-new.md) · [Install and run](install.md) · [The views](views.md) · [Now](now.md) · [Exploring](exploration.md) · [Plot Route](plot-route.md) · [Cargo and trading](cargo-and-trading.md) · [Voice and alerts](voice-and-alerts.md) · [Automation](automation.md) · [On a tablet](tablet.md) · [In-game overlay](overlay.md) · [Uploads](uploads.md) · [Settings](settings.md) · **For the curious**
