[ED Outrider](../../README.md) · [What's new](whats-new.md) · [Install and run](install.md) · [The views](views.md) · [Now](now.md) · [Exploring](exploration.md) · [Plot Route](plot-route.md) · [Cargo and trading](cargo-and-trading.md) · [Voice and alerts](voice-and-alerts.md) · [Automation](automation.md) · [On a tablet](tablet.md) · [In-game overlay](overlay.md) · **Uploads** · [Settings](settings.md) · [For the curious](for-developers.md)

# Uploads: EDDN, EDSM, Inara and EDDB2

Outrider can send what your journals say to four community services, as EDMC does, so you need not run EDMC just to
upload. **All are off unless you switch them on**, in Settings → Uploads.

The switch applies at once and is kept in the config file (`[eddn] enabled`, `[edsm] enabled`, `[inara] enabled`,
`[eddb2] enabled`) for the next start. It is the only place to switch them (they are not among the Server settings).

- **EDDN**, the Elite Dangerous Data Network: systems, scans, signals, codex entries, biology samples, settlement
  approaches, docking answers, markets, outfitting, shipyards, carrier materials, plotted routes, sent as they happen.
  Spansh, EDSM, Inara and others read it.
  - EDDN gets your commander name and hashes it before anyone else sees it. Personal details (fines, fuel, wanted,
    where your ship is) are taken out first.
  - Codex entries and biology samples keep where on the planet they were found: that is the data. A sample's place is
    kept only when it was read live, at the moment of the scan.
  - Station data goes once per visit: each docking sends it again, changed or not, since the sites date a station's
    data by it.
- **EDSM**, the Elite Dangerous Star Map: your flight log, scans, materials, ship and cargo, to your own EDSM account.
  It goes in batches: each jump or docking sends what waited, and nothing waits more than five minutes. EDSM says
  which events it does not want, and those are not sent.
  - **The key:** it needs your EDSM commander name and API key
    ([edsm.net → Settings → API key](https://www.edsm.net/en/settings/api)), per in-game commander, set in Settings →
    Uploads. The key stays on this Outrider: the page shows only its first and last four characters, to compare with
    edsm.net.
  - **No key yet:** the commander you are playing, with no key saved yet, is held, not dropped. What you play waits in
    the outbox and goes once you save the key, so switching EDSM on before adding the key loses nothing. Once another
    commander plays, what was held is dropped. Another commander with no key sends nothing, and Settings says so.
  - **A refused key** stops the sending (not the recording) until you change that commander's key, press **Try
    again** in Settings → Uploads, or switch EDSM off and on. What you played meanwhile then goes. The hold names the
    commander whose key was refused: another commander's new key does not end it.
  - **Check** beside the key asks EDSM whether it takes that name and key (the one typed, else the one saved), without
    sending anything. It answers "✓ EDSM accepts CMDR … with this key" ("(no credits stored yet)" after it for an
    account EDSM has no credits for yet), or "✗ EDSM: 203 commander name or API key not found". A check that works
    with the saved key ends that commander's hold at once. One check every 10 seconds.
  - If EDSM keeps refusing a key you know is right, make a new key on edsm.net and paste that one.
- **Inara**: keeps your commander profile there current, as EDMC's Inara upload does, so a player who uses Outrider
  alone loses nothing on it:
  - your flight log and location (jumps, carrier jumps, dockings, landings), credits (once per session, the game's own
    figures at login), the game's statistics;
  - every rank and its progress (Combat, Trade, Exploration, CQC, Mercenary, Exobiologist, the two navies), Powerplay,
    the engineers;
  - reputation with the superpowers and the factions you meet;
  - materials, your ship's cargo and the ship locker; the ship you fly and its loadout, your fleet (bought, sold,
    swapped, sent elsewhere, renamed, where each one is) and your stored modules;
  - community goals you take part in, missions, the combat log, friends and suit loadouts.

  Never anything about your fleet carrier (Inara's API has no carrier hold) or the SRV's cargo.
  - **Pace:** it goes in batches (each jump or docking, the end of your login, at most five minutes' wait), at most
    one request every 35 seconds. Only what changed since your profile last got it goes: the game rewrites your ranks,
    cargo and loadout often, and Inara asks apps not to send the same thing twice.
  - **The key:** it needs your Inara API key
    ([inara.cz → Settings → API key](https://inara.cz/elite/cmdr-settings-api/)), per in-game commander, set in
    Settings → Uploads. The key stays on this Outrider: the page shows only its first and last four characters.
  - **No key yet:** the commander you are playing, with no key saved yet, is held until you save one (and dropped once
    another commander plays), as for EDSM. Another commander with no key sends nothing, and Settings says so. Once you
    enter a key (or another one), your ranks, ship, inventory and the rest go whole again the next time the game
    writes them, most of it at your next login.
  - **Switch Inara off in any other app first** (EDMC, EDDI, EDDiscovery, EDDLite): two apps sending can get your key
    revoked. Outrider sees EDMC's setting on this PC and holds its own while EDMC sends; it cannot see the others.
  - **A refused key or app** stops the sending (not the recording), with Inara's words in Settings, until you change
    the key, press **Try again** or switch Inara off and on. A refusal for sending too often waits an hour by itself.
  - **Check** beside the key asks Inara for that commander's profile with the key (the one typed, else the one saved),
    without sending anything. It answers "✓ Inara: CMDR …" with a link to the profile, "✗ Inara refused the key: …", or
    "Couldn't reach Inara: timeout". It keeps to the same 35-second pace as the sending, so it can take a moment.
- **EDDB2** ([eddb2.io](https://eddb2.io/)), a database of systems, stations, markets and trade routes fed by EDDN.
  Outrider reports to your own EDDB2 account, as EDDB2's plugin for EDMC does, and its flight plans become your trade
  route here. What it gets stays with your account: EDDB2 shows it to nobody else. Your scans and markets reach EDDB2
  through EDDN anyway; this is about your account.
  - **What it gets**, each with its own switch under EDDB2 in Settings → Uploads (EDDB2's own defaults):
    - **Location** (on): where you are (jumps, carrier jumps, docking and undocking), for its trade tools and so a flight
      plan moves on as you fly it. It goes as the game's whole journal line, as EDDB2 asks, so with what else the game
      writes there: whether you are wanted or have a fine, your fuel, your reputation with the system's factions and
      which one is your squadron's, and your coordinates when you log in on a surface.
    - **Ship** (on): your ship's outfit (the game's whole Loadout line: modules, engineering, values, rebuy), for the cargo, jump range and landing pad its trade tools use.
    - **Plotted route** (on): the systems of the route you plot in the galaxy map.
    - **Names** (off): your commander's and ships' names. Without it EDDB2 gets only a random ID for each commander, and
      your ships without their names. If you also use EDDB2's plugin in EDMC, set it the same there: a report without
      names removes them.
    - **Find my EDDN messages** (off): the event, time and place of each message Outrider sends to EDDN (never what is in
      it), so EDDB2 can show you your own EDDN messages. EDDN gives every uploader a new anonymous ID every few
      minutes, so EDDB2 matches on these instead. Only what Outrider itself sends to EDDN is marked: with EDDN sent by
      EDMC, it has nothing to mark. Your jumps and dockings are found by your Location reports, so not with Location off.
      If you also use EDDB2's plugin in EDMC, set its EDDN switch the same: switched off there, it deletes the matches
      still waiting.
  - **What comes back:**
    - **Flight plans** (on): the trade route you plan on EDDB2 becomes Outrider's trade route, in Plot Route, the line
      under the tiles, the overlay, 🎯 and the voice, as one Spansh plots. Outrider follows it with its own tracker
      (the tonnes you buy and sell at each stop's market, undocking to move on), not EDDB2's. A new plan on EDDB2
      replaces it, and a plan you stop or delete there clears it here. A plan you clear here (or finish) while it is still
      active on EDDB2 is not loaded again by itself: it waits on the card below. While you have another route of yours here (an exo
      route, a Spansh trade route not finished), a new plan waits for you to choose: a card ("EDDB2 flight plan ready
      (3 stops, about 3,000,000 cr): load it as your trade route?") with **Load it**, and the same button in Settings.
    - **Copies from EDDB2** (off): EDDB2's copy buttons put the name on this PC's clipboard, even while you browse
      EDDB2 on a phone (switch that on in your EDDB2 account too). Only a name of a system or station is taken: one
      line, at most 100 characters, never a link or anything else. The game PC only.
  - **The key:** one EDDB2 API key for the account ([eddb2.io → Account](https://eddb2.io/account)), set in Settings
    → Uploads. It stays on this Outrider: the page shows only its first and last four characters. **Check** asks EDDB2
    whether it accepts the key (the one typed, else the one saved), without sending anything, and lists the programs
    on the account. No key yet: the commander you are playing is held until you save one, as for EDSM.
  - **Commander IDs:** EDDB2 knows your commanders by a random ID (16 characters, 0-9 and a-f), never by name.
    Outrider makes one per commander when it first reports. If you also use EDDB2's plugin in EDMC, type the ID it
    shows into the commander's ID field here (or this one there; Save here either way), so EDDB2 sees one commander, not two; Settings says
    so when that plugin is on your account. Listed twice already: use one ID in both, then unlink the extra commander on
    your EDDB2 account page (which deletes that one's location history). The IDs are in your backups: a new PC or a
    restore keeps them.
  - **Its own plugin first:** while EDDB2's plugin for EDMC or EDDiscovery is connected to your account, Outrider
    steps back: it sends nothing and closes its live link, and the switch's line says so. Once that plugin closes,
    Outrider reports again (where you are and your ship first). Flight plans still load meanwhile. At start Outrider
    asks EDDB2 first, so it never sends what that plugin already reported (it waits a minute at most).
    On your EDDB2 account you can also choose the program it takes your reports from. With a choice made, Outrider no
    longer steps back: EDDB2 ignores the programs you did not choose, and Settings says so while Outrider is one of them.
  - **The live link:** while it reports, Outrider keeps a link open to EDDB2, so EDDB2 shows Outrider as connected and
    a new flight plan or a copy arrives at once. Settings shows it ("live link open since 12:04"). Without it, the
    plan is asked for once a minute.
  - **An old Outrider:** if EDDB2 stops taking this version, everything stops and a card says to update (once); EDDB2
    is asked again once an hour.
  - **Pace and catching up:** where you are goes at once (a flight plan moves on it), the rest within a few seconds.
    What was played while Outrider was off goes at the next start, for the last hour only.

## Catching up, and what is never sent

Each upload remembers how far through your journals it has got.

- **Played while Outrider was off:** if Outrider was not running while you played (or the server was down), the next
  start sends what you played meanwhile. To EDSM and Inara that goes up to a week back; to EDDN only the last hour,
  since EDDN's readers take what arrives as current.
- **EDDN unreachable:** for the same reason an EDDN message that could not go for an hour is dropped, not sent late.
- **Your history is never uploaded:** a journal re-read sends nothing twice, a restored backup starts from where your
  journals are now, and switching an upload on starts from that moment.
- **Files the game rewrites:** markets, outfitting, shipyards, carrier materials and plotted routes come from files the
  game rewrites each time. So a catch-up can send one only while the file is still the one that visit wrote (the last
  one, after a short gap).
  - Live, Outrider waits up to about half a minute for the game to write the file; it can write a fleet carrier's
    market well after the line.
  - If it never comes, that one is not sent, and Outrider's log says so with what the file held.
- **Late codex entries and samples:** a codex entry caught up late has no body name, and a biology sample caught up
  late no position: both come from the live Status.json.

Never sent:

- Anything older than a week (an hour for EDDN), or from a legacy folder (journals imported once). The one exception
  is a range you send to EDSM yourself ([Fill gaps in EDSM's flight log](#fill-gaps-in-edsms-flight-log)).
- Anything from the game's beta, or from the Legacy game (3.8): Settings says so ("unavailable: the Legacy game").
- Anything while you are crew in another commander's ship.
- Anything under `--simulate`.

## One uploader at a time

Two Outriders reading the same journals (the game PC's and a server's), or Outrider and EDMC, would send everything
twice: EDDN has no way to tell. So:

- **A note in the journal folder.** Each uploading Outrider leaves one (`.outrider/uploads-<id>.json`, rewritten every
  minute). Another Outrider that sees a fresh note will not start the same upload ("Already uploading from
  erangel").
  - If two are switched on for the same upload anyway (both started with it on), the one already sending keeps it and
    the other gives way and says so. Started together, they agree on one.
  - An Outrider older than 2026.10.19.1 is always given way to.
  - A note left by a crash goes stale after five minutes; one untouched for an hour is ignored at once.
  - When an Outrider stops, its note stays with how far it got. Switch the upload on in another one and it starts
    there, with nothing missed and nothing sent twice.
  - An Outrider that was giving way takes over from there too: it notices within a minute, then sends what was played
    since the stop. After a crash it takes over from the crashed one's last note, once that has gone stale.
- **While another uploader has it.** While EDMC or another Outrider sends a service, this one follows the journal
  without sending, and catches none of that up later.
- **Catching up cannot know everything.** If EDMC, or a read-only Outrider (which leaves no note), sent while this
  one was not running, it is sent again. Keep one uploader.
- **A read-only journal folder.** An Outrider that cannot write there (a read-only share) still reads the others'
  notes. If another one already uploads, it refuses ("Filesystem is read-only and another instance is set for
  upload"). Otherwise it asks first: "Is this the only Outrider uploading? Other instances can't see this one".
- **In Docker** the journals are mounted read-only.
  - To give the server its note folder, create it on the share (`mkdir -p "$JOURNALS/.outrider"`, as the share's
    owner) and uncomment the `.outrider` line in `docker-compose.yml`.
  - If the share itself is read-only on the server (an `ro` export or mount), leave that line commented: Docker
    cannot create the folder there and the container would not start. Outrider then works as a read-only instance.
    It sees the game PC's note, but the game PC cannot see its own, so if the server uploads, keep the game PC's
    uploads off yourself (that is what the "only Outrider" question is about).
  - Its note names it "outrider-docker"; set `OUTRIDER_HOST` in `.env` for another name.
- **EDMC on the same PC.** If it runs with its own EDDN, EDSM or Inara upload on, Outrider holds that upload and says
  so. A switch that is off is greyed out while EDMC sends that service, with the reason under it ("EDMC on this PC is
  sending to EDDN: switch its EDDN off first"); it can be ticked again within a minute of EDMC's being switched off or
  EDMC closing. Switch EDMC's off (its File → Settings → EDDN / EDSM / Inara tabs) before switching Outrider's on.
  Another Outrider sending a service greys the switch out the same way. EDMC on
  another computer cannot be seen: switch it off there yourself, as in EDDI or EDDiscovery for Inara.

## Status

The header's Data tile shows, live, each upload in use, two side by side: what it sent in the last day, what is
waiting (⏳) and what was refused. Settings → Uploads shows the same per service, with why nothing can be sent now (held by another uploader, a key
EDSM or Inara refused, the beta or Legacy game) and the last message (a refusal, "saved"). Under each service:

- **Recent**: its last sends, newest first. Sends in a row are one line ("12:04 sent 37 (11:58–12:04)"). A failure
  says what kind, the service's or the network's own words, and when it tries again ("11:58 ✗ no network: Cannot
  connect to host … · trying again at 12:00"). Kept until Outrider stops.
- **At start**: what it did when Outrider started: "12 messages from while Outrider was off", "nothing missed", "EDMC
  was sending EDSM" (then nothing of that stretch is sent), or "nothing from before" (no earlier mark: it starts from
  your journals' end).
- **On hold**, with **Try again**: a key EDSM, Inara or EDDB2 refused (Try again sends with the stored key now), or a kind of
  EDDN message (below).

**A kind of EDDN message refused.** If EDDN refuses one kind of message (markets, say) three times within an hour, or
once with 426 (a version it no longer takes), Outrider stops sending that kind until it restarts or you press Try
again. That is usually a game update EDDN does not take yet. The other kinds still go. The refused ones are gone; Try
again lets new ones go.

**When an upload goes on hold** (a key refused or not saved, a kind of EDDN message refused), a card says so at the
top of the page ("EDSM uploads on hold (CMDR …): …"), once per hold.

- It goes when the hold ends (Try again, a new key, the upload switched off and on). A version EDDB2 no longer takes has
  no Try again: its hold ends by itself once EDDB2 takes the version you run (asked once an hour).
- The **Upload on hold** row in Settings → Alerts adds a desktop notification and a spoken line (said by Comms). It is
  off until you tick it.

**When a service is down.** If an upload that is on has failed for 15 minutes with messages waiting, a card says so
at the top of the page. With notifications on, a desktop notification says so too. It is never spoken.

- **The card:** "EDDN unreachable for 15 min: 42 messages waiting, they drop after an hour (the oldest in 38 min)";
  for EDSM and Inara "kept until it answers". ✕ hides it.
- **When it is back:** the card goes by itself when the service takes messages again, with a notification ("EDDN
  sending again after 37 min: sending the 40 waiting (2 were over an hour old and dropped)").
- Its row in Settings → Alerts switches the notification.
- Inara asking Outrider to slow down (its hour's pause) is said that way.
- What waits keeps its order: while a batch waits to be tried again, nothing newer goes ahead of it.

**Developers' switches.** One shows next to the service in Settings → Uploads:

- "(test schemas only)" when `OUTRIDER_EDDN_TEST` is set;
- "(dry run: nothing sent)" when `OUTRIDER_EDSM_DRYRUN` or `OUTRIDER_INARA_DRYRUN` is. The requests go to
  `data/edsm-dryrun.jsonl` / `data/inara-dryrun.jsonl`, never the key;
- "(development mode)" when `OUTRIDER_INARA_DEV` is (Inara's `isBeingDeveloped`: for a test account).

## Upload marks in the Log

With an upload on, each line of the **Log** says what the uploads made of it, beside its summary:

- **✓ EDDN · ✓ EDSM**: sent.
- **⏳**: waiting, for the next jump or docking, or to try again.
- **⏸**: on hold: a key refused, a kind of message EDDN keeps refusing, the upload switched off.
- **✗**: not taken, or dropped.

Hover a mark for why, in the service's own words. A line with no mark had nothing to send; a line sent as several
messages shows the worst of them.

- Marks cover the last 7 days: Outrider forgets what it sent after a week.
- **not sent** (beside "show noise", while an upload is in use) shows only the lines with a message waiting, on hold or
  not taken, whatever the category boxes say: some "noise" (a signal source, a market) goes to EDDN too.

## Fill gaps in EDSM's flight log

EDSM's flight log has what was sent to it. If you played before you switched EDSM on in Outrider, or while it was off,
that stretch is missing there. Settings → Uploads → **Fill gaps in EDSM's flight log** sends it, once you have looked:

- **Check EDSM's log** asks EDSM (reading only) where its flight log ends before Outrider took over: "EDSM's flight log
  ends 2026-10-09 21:14 UTC at …; Outrider has sent since 2026-10-11 08:00 UTC; your journals have 412 jumps between".
  It fills **From** and **To** with that stretch.
  - If EDSM was switched on in Outrider before this version, when it started sending is not known ("unknown"). Then
    the range runs to now, and you set the end yourself.
  - With EDSM switched off in Outrider, it says "Outrider is not sending to EDSM" and the range runs to now too.
- **Preview** rebuilds, from your journals (the live folders, the legacy ones and the backups' journal archive), what
  Outrider would send EDSM for that range, sending nothing: "312 events (41 jumps) in 2 requests, about 1 min". Times
  are UTC.
  - A range that comes out empty says why when its lines were read but left out, as the live upload leaves them: "412
    lines left out, the Legacy game (3.8): nobody takes its data" (or the beta, or crew in another commander's ship).
- **Send** (only for the range just previewed, after you confirm) first asks EDSM for its flight log over the range.
  If EDSM has anything there, nothing is sent (never twice what EDSM has): pick a range around it.
  - Then it sends one request every 10 seconds. Its line counts what EDSM did with each event: stored, already there,
    older than its log (not taken).
  - If EDSM takes none of the first request because each event is older than what its log has, the backfill stops by
    itself: EDSM does not take back-dated events then.
- **Stop** ends it (what still waits is not sent). A key EDSM refuses holds it until you fix the key and press **Go
  on**. It waits ("paused") under `--simulate` and while another Outrider uploads to EDSM: only one talks to EDSM.
- **EDSM not answering:** if EDSM does not answer the Check or Send's first look at its log (a timeout, no connection,
  EDSM failing or asking to slow down), Outrider asks again after 30 seconds, 1, 2, 5 and 10 minutes. The line says
  when ("EDSM not answering: trying again at 21:30 (attempt 2 of 6)"); only then does it give up. **Stop** on that line
  ends the wait. A refused key stops it at once.
- **Go carefully:** what EDSM stores cannot be taken back from here. Try a small range first (a jump or two), and look
  at your flight log on edsm.net before sending a long one.

## Import your EDSM flight log from before your journals

If EDSM has your travels from before your oldest journal (sent by another app, or journals since deleted), Outrider can
bring them in once, reading only. In Settings → Uploads → **Import your EDSM flight log from before your journals**,
pick the commander (one with an EDSM key saved) and press **Import**.

- **How it reads:** EDSM's flight log one week at a time, back from your first journal to the game's launch, one read
  every 10 seconds: several years take an hour or more. Nothing is sent to EDSM. **Stop** keeps what was read; **Go
  on** carries on from there (also after Outrider was stopped).
- **EDSM not answering:** a week EDSM does not answer (a timeout, no connection, EDSM failing) is asked again after 30
  seconds, then 1, 2, 5 and 10 minutes: "EDSM not answering: trying week 203 again at 21:30 (attempt 2 of 6)".
  - Only when EDSM stays silent through all of that (about 20 minutes) does the import stop, saying why. **Go on**
    then carries on from that week.
  - The same goes for the lookups of places at the end (Spansh or EDSM).
  - A refused key (EDSM's "commander name or API key not found") or an answer Outrider cannot read stops it at once,
    with no retry.
- **Then:** "1,288 visits from EDSM, 2016-03-02 to 2019-11-30 · **Remove them**". Remove forgets them all (your
  journals' visits are not touched) and you can import again.
- **They count as visited:** Nearby's marks, Search's visited filter, the target's verdict, Find ("visited 3× by your
  EDSM flight log"), the boxel lists, the Map (its hover says so) and History, whose sessions show "from EDSM" with a
  From EDSM line beside All time.
- **Nothing else:** they never count as first discoveries, sales, scans or anything else you did there. EDSM's log says
  where you went, your journals say what you did.
- **Your journals always win:** an entry within a minute of a journal arrival, or from after your first journal, is
  left out. If you add an older journal folder later, what it covers becomes the journal's.
- **More commanders:** once one is done, pick the next one with a key and press **Import** again. Every commander whose log
  you import counts as you. **Remove them** forgets them all.

---

[ED Outrider](../../README.md) · [What's new](whats-new.md) · [Install and run](install.md) · [The views](views.md) · [Now](now.md) · [Exploring](exploration.md) · [Plot Route](plot-route.md) · [Cargo and trading](cargo-and-trading.md) · [Voice and alerts](voice-and-alerts.md) · [Automation](automation.md) · [On a tablet](tablet.md) · [In-game overlay](overlay.md) · **Uploads** · [Settings](settings.md) · [For the curious](for-developers.md)
