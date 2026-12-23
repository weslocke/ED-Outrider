"""EDDB2 (eddb2.io, by Denoik): its plugin API, pure. Opt-in like the other uploads (Settings -> Uploads; the guide's
Uploads page), the fourth uploads service: no I/O here, the server (ed_outrider.py, State.eddb2_*) sends.

The contract is EDDB2's own (https://eddb2.io/docs/api, OpenAPI 1.2.0, its /api/v1/plugin/* paths marked stable):

- User-Agent `ED-Outrider/<version>` on every call (no space in the name: EDDB2 refuses one). The uploads' session
  already sends it.
- GET plugin/check (no key): whether this version is still taken; `supported` false stops everything (rechecked at
  most hourly), as does a 426 anywhere.
- POST plugin/events {cmdr_id, cmdr?, events}: the journal's own lines, unmodified (but ShipName and ShipIdent while
  the name is not shared), only the kinds the player allows: where you are (Location, FSDJump, CarrierJump, Docked,
  Undocked), the ship (Loadout), the route plotted (NavRoute with NavRoute.json's Route, NavRouteClear), and with
  X-Eddb2-EDDN: 1 a mark (event, time, place) of each message Outrider itself sent to EDDN, so EDDB2 can find your own
  EDDN messages (EDDN changes the uploader's id every few minutes). Never a mark of a position or a route: EDDB2 reads
  those as reports (NO_MARK), and the full line serves as its own mark. The header is left out while the matching is
  off; 0 goes once, after it was switched off (it deletes the commander's waiting matches, any program's). Up to 500 a request, oldest first. A 5xx, a 429
  or no answer: kept and tried again; any other refusal drops them (duplicates are harmless to EDDB2).
- cmdr_id: 16 random hex digits per commander, never made from the name; the player may type the one EDDB2's EDMC
  plugin uses, so both report one commander.
- GET plugin/status: the programs on the account, and `source`, the one the player chose there. With a choice made
  Outrider keeps reporting, whoever was chosen (EDDB2 ignores the others: `accepted`, `used` false). With none, while EDDB2's own plugin for EDMC or EDDiscovery is connected,
  Outrider steps back (sends nothing, closes its live link): YIELD_APPS only, never "anyone else", or two programs
  could each stop for the other.
- GET plugin/live: server-sent events (hello, ping every 15 s, copy, flight-plan). An open link shows Outrider as
  connected on the site; copy puts a system or station name from the site's copy buttons on this PC's clipboard (only
  when the player allows it, the text checked first: copy_ok); flight-plan says the active plan changed.
- GET plugin/flight-plans/active (an ETag): the trade route planned on the site, loaded into the survey slot as a
  trade route (plan_rows), which Outrider then follows with its own tracker (the tonnes, the market), never the
  site's next stop.
"""
import json
import re
import secrets

from .core import not_a_ship

BASE_URL = "https://eddb2.io"   # verify.sh points it at a closed port: a scratch server never reaches EDDB2
APP = "ED-Outrider"             # the User-Agent's name (EDDB2's /check names programs by it)
CHECK_PATH = "/api/v1/plugin/check"
EVENTS_PATH = "/api/v1/plugin/events"
LIVE_PATH = "/api/v1/plugin/live"
COPIED_PATH = "/api/v1/plugin/copied"
STATUS_PATH = "/api/v1/plugin/status"
PLAN_PATH = "/api/v1/plugin/flight-plans/{id}"
ACCOUNT_URL = "https://eddb2.io/account"   # where the player makes a key (the page links it)

POSITION = ("Location", "FSDJump", "CarrierJump", "Docked", "Undocked")
SHIP = ("Loadout",)
ROUTE = ("NavRoute", "NavRouteClear")
SHIP_NAMES = ("ShipName", "ShipIdent")   # left out unless the player shares names (EDDB2 discards them otherwise)
# the player's switches ([eddb2] in the config, written by Settings -> Uploads): what is sent, and what comes back.
# The defaults are EDDB2's own plugin's: names and the EDDN matching off, the rest on; copies from the site off
OPTIONS = {"location": True, "ship": True, "route": True, "name": False, "eddn": False, "copy": False, "plans": True}
OPTION_WORDS = {
    "location": "your location: the game's whole journal line of each jump and docking (wanted, fines, fuel, reputation too)",
    "ship": "your ship's outfit (Loadout): cargo, jump range and landing pad for its trade tools",
    "route": "the route you plot in the galaxy map (the systems): for flight plans",
    "name": "your commander's and ships' names (otherwise EDDB2 gets only a random ID)",
    "eddn": "find my EDDN messages: the event, time and place of what Outrider sends to EDDN, so EDDB2 can show you yours (jumps and dockings only with your location on)",
    "copy": "let EDDB2's copy buttons put names on this PC's clipboard (switch that on in your EDDB2 account too)",
    "plans": "load the flight plan you make on EDDB2 as Outrider's trade route",
}
YIELD_APPS = ("eddb2-edmc", "eddb2-edd")   # EDDB2's own plugins: Outrider steps back while one is connected
YIELD_NAMES = {"eddb2-edmc": "EDDB2's EDMC plugin", "eddb2-edd": "EDDB2's EDDiscovery plugin"}
BATCH = 500             # events per request (EDDB2's limit), and under MAX_BYTES
MAX_BYTES = 900_000     # ...its limit is 1 MB a request
HOLD_S = 3              # a ship or route line waits this long for company; a position goes at once (a flight plan moves)
CATCHUP_MAX_S = 3600    # what was played while Outrider was off: the last hour only (old positions are no use to it)
STATUS_EVERY_S = 60     # plugin/status: at start, then once a minute (EDDB2's rule)
CHECK_EVERY_S = 3600    # plugin/check again after `supported` false: at most hourly
PLAN_POLL_S = 60        # the active plan without the live link (EDDB2 allows every 15 s or slower)
PLAN_RETRY_S = 30       # a look at the plan that failed: again after this
COORDS_S = 8            # a plan's systems looked up at Spansh: at most this, then it loads without the rest's places
FIRST_STATUS_S = 60     # at start (or switched on, a new key): reports and the live link wait at most this for the first
                        # plugin/status, which says whether EDDB2's own plugin reports (Fable round 14)
MARK_LATE_S = 60        # an EDDN message sent later than this after its event is not marked: EDDB2 looks for it up to 30 s
                        # after (the rest is room for a game PC's clock that is off)
LIVE_SILENT_S = 45      # no line (a ping every 15 s) this long: reconnect
LIVE_BACKOFF_S = (5, 10, 20, 40, 80, 160, 300)   # after a failed link, up to 5 minutes
CMDR_MAX_BYTES = 64     # plugin/events' cmdr: at most 64 bytes (UTF-8)
LINE_MAX = 4096         # a live line longer than this is skipped
COPY_MAX = 100          # copy: one line, at most this many characters
COPY_RATE = (10, 10)    # at most 10 copies in 10 s
ROUTE_WAIT_S = 30       # NavRoute.json for a NavRoute line: given up after this long (then sent with what it has)
ROUTE_LATE_S = 300      # ...but the file is still looked for this long, and its route then replaces the empty one
ROUTE_LOOK_S = 5        # ...every so often
ROUTE_WINDOW_S = 10     # the file's time within this of the line's
CMDR_ID_RE = re.compile(r"^[0-9a-f]{16}$")
KEY_RE = re.compile(r"^[\x21-\x7e]{8,200}$")


def user_agent(version):
    return f"{APP}/{version}"


def options(cfg):
    """The player's switches from upload_cfg["eddb2"] (bools; anything else the default)."""
    cfg = cfg if isinstance(cfg, dict) else {}
    return {k: cfg[k] if isinstance(cfg.get(k), bool) else v for k, v in OPTIONS.items()}


def new_cmdr_id():
    """A commander's id for EDDB2: random, never made from the name (EDDB2's rule)."""
    return secrets.token_hex(8)


def cmdr_id_ok(s):
    return isinstance(s, str) and bool(CMDR_ID_RE.match(s))


def key_ok(key):
    """An EDDB2 API key as typed: printable, no spaces (its own form is not documented: anything sane is tried)."""
    return isinstance(key, str) and bool(KEY_RE.match(key))


# ---- what a journal line sends ----

def track(session, ev):
    """Keep the lines that say where you are, as the game wrote them (outrider.uploads.TRACKERS): session.track["eddb2"] =
    {place: the last Location / FSDJump / CarrierJump, dock: the Docked / Undocked after it}. EDDB2 is sent these when it
    starts hearing from Outrider mid-session (State.eddb2_resync): it knows a commander under a new id only by an event
    it already has from another program, so a line made up here would list them twice."""
    name = ev.get("event")
    if name in ("Location", "FSDJump", "CarrierJump"):
        session.track["eddb2"] = {"place": ev, "dock": None}
    elif name in ("Docked", "Undocked"):
        session.track["eddb2"] = dict(session.track.get("eddb2") or {"place": None}, dock=ev)
    elif name in ("LoadGame", "JoinACrew", "QuitACrew"):
        session.track.pop("eddb2", None)
    elif name == "Fileheader":
        from outrider.uploads import continued
        if not continued(ev):
            session.track.pop("eddb2", None)


def where_lines(session, opts):
    """The lines track() kept, as they are sent (oldest first); [] when none are known or location is not shared."""
    t = session.track.get("eddb2") or {}
    return [strip(t[k], opts) for k in ("place", "dock") if t.get(k)] if opts.get("location") else []


def allowed(row, opts):
    """Whether an outbox row may still go: its kind switched on now (a switch turned off while it waited counts), and
    never a mark of a position or a route (NO_MARK; one queued by an earlier build)."""
    kind = row["schema"]
    if kind == "EDDNMark":
        try:
            return bool(opts.get("eddn")) and json.loads(row["message"]).get("event") not in NO_MARK
        except (ValueError, AttributeError):
            return False
    return bool(opts.get("location" if kind in POSITION else "ship" if kind in SHIP else "route" if kind in ROUTE else ""))


def strip(ev, opts):
    """The line as the game wrote it, less the ship's names unless the player shares names."""
    if opts.get("name"):
        return dict(ev)
    return {k: v for k, v in ev.items() if k not in SHIP_NAMES}


def build(ev, session, opts):
    """What a live journal line sends to EDDB2: [(event name, the line)] for the kinds the player allows, [] for the
    rest. A NavRoute waits for its NavRoute.json (session.pending, idle() sends it)."""
    name = ev.get("event")
    if name in POSITION:
        return [(name, strip(ev, opts))] if opts.get("location") else []
    if name in SHIP:
        # an Apex shuttle's or a suit's Loadout is not your ship's
        return [(name, strip(ev, opts))] if opts.get("ship") and not not_a_ship(ev.get("Ship")) else []
    if name in ROUTE and opts.get("route"):
        if name == "NavRouteClear":
            session.pending.pop("eddb2_route", None)
            return [(name, strip(ev, opts))]
        route = route_from_file(session.dir, ev.get("timestamp"))
        if route is not None:
            session.pending.pop("eddb2_route", None)
            return [(name, dict(strip(ev, opts), Route=route))]
        session.pending["eddb2_route"] = {"ev": strip(ev, opts), "since": session.now, "origin": session.source}
    return []


def route_from_file(folder, ts):
    """NavRoute.json's Route when the file is the one written for the line stamped `ts` (within ROUTE_WINDOW_S), else
    None. The game writes it just before the line, sometimes a moment after."""
    import os
    from outrider.uploads import _seconds
    if not folder:
        return None
    try:
        with open(os.path.join(folder, "NavRoute.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    a, b = _seconds((data or {}).get("timestamp")) if isinstance(data, dict) else None, _seconds(ts)
    if isinstance(data, dict) and data.get("event") == "NavRouteClear":   # the clear just before this plot: its own comes
        return None
    if a is None or b is None or abs(a - b) > ROUTE_WINDOW_S or not isinstance(data.get("Route"), list):
        return None
    return [h for h in data["Route"] if isinstance(h, dict)]


def idle(session):
    """The tick with no new line: a NavRoute whose file came late, or after ROUTE_WAIT_S without it (sent with an empty
    Route, as EDDB2's own plugin does; a file later still, up to ROUTE_LATE_S, sends the line again with its Route,
    which replaces the empty one): [(event name, line, origin)]."""
    w = session.pending.get("eddb2_route")
    if not isinstance(w, dict):
        return []
    timed = w.get("since") is not None and session.now is not None
    if w.get("empty"):   # sent without its route already
        if not timed or session.now - w["since"] > ROUTE_LATE_S:
            session.pending.pop("eddb2_route", None)
            return []
        if session.now < w.get("look", 0):
            return []
        w["look"] = session.now + ROUTE_LOOK_S
    route = route_from_file(session.dir, w["ev"].get("timestamp"))
    if route is None:
        if w.get("empty") or not timed or session.now - w["since"] < ROUTE_WAIT_S:
            return []
        w["empty"] = True
    else:
        session.pending.pop("eddb2_route", None)
        if w.get("empty") and w.get("origin"):   # its own source: the outbox has the empty one under the line's
            return [("NavRoute", dict(w["ev"], Route=route), f"{w['origin']}#late")]
    return [("NavRoute", dict(w["ev"], Route=route or []), w.get("origin"))] if w.get("origin") else []


def quiet(ev, session):
    """A live line while EDDB2 does not build (off, or stepped back): a NavRoute waiting is dropped."""
    session.pending.pop("eddb2_route", None)


def hold(ev, session):
    """A position goes at once (a flight plan moves on it), with whatever waits; the rest waits HOLD_S for company."""
    return 0 if ev.get("event") in POSITION or ev.get("event") == "NavRouteClear" else HOLD_S


def same_batch(rows):
    """The leading rows of one commander, up to BATCH and MAX_BYTES: one request."""
    out, size = [], 0
    for r in rows:
        if out and (r["cmdr"] != out[0]["cmdr"] or len(out) >= BATCH or size + len(r["message"]) > MAX_BYTES):
            break
        out.append(r)
        size += len(r["message"]) + 1
    return out


def request(rows, cmdr_id, cmdr=None):
    """POST plugin/events' body for a batch: its messages are the lines, oldest first (EDDB2's rule) by their own times:
    eddb2_resync can queue a jump after the docking that followed it (review 2026-12-23)."""
    events = sorted((json.loads(r["message"]) for r in rows), key=lambda ev: str(ev.get("timestamp") or ""))
    body = {"cmdr_id": cmdr_id, "events": events}
    if cmdr and len(str(cmdr).encode("utf-8")) <= CMDR_MAX_BYTES:   # longer: left out (a cut name is a wrong one)
        body["cmdr"] = str(cmdr)
    return body


def encode(body):
    """The body as sent: compact, as the outbox stores the lines, so its size is the one same_batch counted (aiohttp's
    own JSON adds a space after every comma and colon, about a tenth more)."""
    return json.dumps(body, separators=(",", ":")).encode("ascii")


def outcome(status):
    """What an answer's status means for the batch: (state, retry_in, hold words or None). EDDB2's rules: a 5xx or 429
    keeps them (tried again), 401 and 426 stop the sending until the player acts, anything else drops them."""
    if status == 200:
        return "sent", None, None
    if status == 401:
        return "held", None, "EDDB2 did not accept the API key: check it in Settings -> Uploads"
    if status == 426:
        return "held", None, "EDDB2 no longer takes this version of Outrider: update Outrider"
    if status == 429:
        return "queued", 60, None
    if status >= 500:
        return "queued", 60, None
    return "dropped", None, None


def retry_after(value, default=60):
    """A Retry-After header (seconds; a date is taken as the default), at least a second and at most an hour."""
    try:
        return max(1, min(3600, int(float(value))))
    except (TypeError, ValueError):
        return default


def live_wait(status, fails, retry=None):
    """Seconds before the live link is opened again after it failed (status: the answer's, None when unreachable or
    silent; fails: the failures in a row, 1 for the first): a refused key 10 min, a 429 (EDDB2's 5 links an account)
    its Retry-After, else LIVE_BACKOFF_S."""
    if status == 401:
        return 600
    if status == 429 and retry is not None:
        return retry_after(retry, LIVE_BACKOFF_S[min(fails - 1, len(LIVE_BACKOFF_S) - 1)])
    return LIVE_BACKOFF_S[min(max(fails, 1) - 1, len(LIVE_BACKOFF_S) - 1)]


# ---- the EDDN marks: what Outrider sent to EDDN, so EDDB2 can match its log to you ----

# EDDN schemas whose message carries no "event": the journal event it comes from
SCHEMA_EVENT = {"commodity": "Market", "outfitting": "Outfitting", "shipyard": "Shipyard", "fcmaterials_capi": "FCMaterials",
                "navroute": "NavRoute", "fcmaterials_journal": "FCMaterials"}
NO_MARK = POSITION + ROUTE   # EDDB2 reads these as reports: a mark's cut-down copy would undock you, clear the route
# just sent, or say where you are with location off. Their full lines (the switches on) are matched as they are
SYSTEM_KEYS = ("StarSystem", "SystemName", "System")
MARK_KEYS = ("StarSystem", "SystemName", "System", "SystemAddress", "MarketID")


def mark(schema, envelope, system=None):
    """A sent EDDN message (its schema name and the envelope Outrider sent, JSON) as EDDB2's mark: {event, timestamp,
    StarSystem/SystemName/System, SystemAddress, MarketID} as the message has them (the market schemas' systemName and
    marketId under the journal's names). system: where you are, for the messages that name no system (docking granted and
    denied, a carrier's bartender), as EDDB2 wants it always. None when the message has no time, or in NO_MARK."""
    try:
        msg = (json.loads(envelope) if isinstance(envelope, str) else envelope).get("message") or {}
    except (ValueError, AttributeError):
        return None
    if not isinstance(msg, dict) or not msg.get("timestamp"):
        return None
    base = str(schema or "").split("/")[0].split(":")[0]
    event = msg.get("event") or SCHEMA_EVENT.get(base)
    if not event or event in NO_MARK:
        return None
    out = {"event": event, "timestamp": msg["timestamp"]}
    for k in MARK_KEYS:
        if msg.get(k) is not None:
            out[k] = msg[k]
    if "StarSystem" not in out and msg.get("systemName"):
        out["StarSystem"] = msg["systemName"]
    if "MarketID" not in out and msg.get("marketId") is not None:
        out["MarketID"] = msg["marketId"]
    if system and not any(k in out for k in SYSTEM_KEYS):
        out["StarSystem"] = system
    return out


# ---- plugin/status: whether to step back ----

def _programs(status):
    return [p for p in status.get("programs") or [] if isinstance(p, dict)] if isinstance(status, dict) else []


def _source(status):
    s = status.get("source") if isinstance(status, dict) else None
    return s if isinstance(s, str) and s else None


def used_instead(status):
    """The program whose reports EDDB2 uses in place of Outrider's (its name), or None while Outrider's are used: the
    player's choice there (`source`). `accepted` says it for Outrider once it has reported (a choice not seen for 7
    days no longer counts); before that, any other choice."""
    src = _source(status)
    if not src:
        return None
    mine = next((p for p in _programs(status) if p.get("app") == APP), None)
    if src == APP or mine and mine.get("accepted") is not False:
        return None
    return YIELD_NAMES.get(src) or next((str(p["name"]) for p in _programs(status) if p.get("app") == src and p.get("name")), src)


def own_plugin(status_programs):
    """EDDB2's own plugin among the account's programs (its YIELD_NAMES words), connected or not, or None."""
    return next((YIELD_NAMES[p["app"]] for p in status_programs or [] if p.get("app") in YIELD_APPS), None)


def yield_to(status):
    """The program Outrider steps back for (its YIELD_NAMES words), or None: one of EDDB2's own plugins with its live
    link open now. A program that only reported in the last 30 days does not count (it may be long closed). Nobody once
    the player chose a program on EDDB2 (`source`): it ignores the others itself, and with Outrider chosen, stepping
    back would leave nobody reporting."""
    if _source(status):
        return None
    for p in _programs(status):
        if isinstance(p, dict) and p.get("app") in YIELD_APPS and p.get("connected") is True:
            return YIELD_NAMES[p["app"]]
    return None


# ---- the live link: server-sent events ----

class SSE:
    """A server-sent event stream read line by line: feed(line) -> (event, data) when a blank line ends one, else None.
    data is the JSON of its data lines ({} when it has none or is not JSON)."""

    def __init__(self):
        self.event, self.data = None, []

    def feed(self, line):
        if isinstance(line, bytes):
            line = line.decode("utf-8", "replace")
        line = line.rstrip("\r\n")
        if not line:
            if self.event is None and not self.data:
                return None
            event, raw = self.event or "message", "\n".join(self.data)
            self.event, self.data = None, []
            try:
                data = json.loads(raw) if raw else {}
            except ValueError:
                data = {}
            return event, data if isinstance(data, dict) else {}
        if line.startswith(":"):   # a comment (a keep-alive)
            return None
        field, _, value = line.partition(":")
        value = value[1:] if value.startswith(" ") else value
        if field == "event":
            self.event = value
        elif field == "data":
            self.data.append(value)
        return None


_COPY_RE = re.compile(r"^(?:[^\W_]|[ '\u2019().,+*/#:\[\]!?-])+$")   # letters of any alphabet, as its own plugin takes them


def copy_ok(text):
    """Whether a copy from the site may go on the clipboard: one line of at most COPY_MAX characters, only what system
    and station names are made of (EDDB2's rule; its own plugin's check): never a link, a command or anything long."""
    if not isinstance(text, str) or not 1 <= len(text) <= COPY_MAX or text != text.strip():
        return False
    if not _COPY_RE.match(text) or text[0] in "+-" or "//" in text or "www." in text.lower():
        return False
    return True


# ---- flight plans: the site's trade route as the survey slot's ----

def plan_stops(plan):
    """The plan's stops (dicts with a system), or []."""
    stops = (plan or {}).get("stops") if isinstance(plan, dict) else None
    return [s for s in stops or [] if isinstance(s, dict) and s.get("system_name")]


def plan_progress(plan):
    """The last stop of the plan reached, as an index in plan_stops: where you are docked, else the one before the next;
    None before the first (0 is the first one reached: the second is next).
    Only for placing a plan as it is loaded (a loop has its start's system twice); Outrider's tracker goes on from there."""
    docked, nxt = (plan or {}).get("docked_at_stop"), (plan or {}).get("next_stop")
    at = docked if type(docked) is int else nxt - 1 if type(nxt) is int else -1
    good = [isinstance(s, dict) and bool(s.get("system_name")) for s in (plan or {}).get("stops") or []]
    return sum(good[:at + 1]) - 1 if at >= 0 and any(good[:at + 1]) else None


def plan_fingerprint(plan):
    """What makes a plan the same route: its id and each stop's place and goods (not its progress: reached_at, skipped,
    next_stop change as you fly it). `skipped` is the site's progress too, not an edit (EDDB2's API: "Not visited; a
    later stop was reached"), so a skipped stop stays a row: Outrider's own tracker has moved on past it already."""
    def goods(c):
        return [c.get("name"), c.get("units")] if isinstance(c, dict) else None
    return json.dumps([(plan or {}).get("id")] + [[s.get("system_id64"), s.get("system_name"), s.get("market_id"),
                                                   s.get("station_name"), goods(s.get("sell")), goods(s.get("buy"))]
                                                  for s in plan_stops(plan)], separators=(",", ":"))


def _n(v):
    return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0


def plan_rows(plan, coords):
    """The plan as the survey slot's trade stops (cargo.trade_rows' shape: {system, id64, x, y, z, jumps (None), bodies
    ([]), station, market_id, ls, updated (None: the plan has no market age), distance, sell [{name, amount, price,
    demand}], buy [{name, amount, price, supply, sell_price}], profit (of the hop ending here: units x (sell - the buy
    at the stop before)), cumulative}). coords: {id64: (x, y, z)} (unknown ones None). [] when it is not a route of at
    least two stops."""
    stops = plan_stops(plan)
    rows, total = [], 0
    for i, s in enumerate(stops):
        id64 = s.get("system_id64") if isinstance(s.get("system_id64"), int) else None
        x, y, z = (coords or {}).get(id64) or (None, None, None)
        sell, buy = s.get("sell"), s.get("buy")
        sold = [{"name": sell["name"], "amount": _n(sell.get("units")), "price": sell.get("price"), "demand": None}] \
            if isinstance(sell, dict) and sell.get("name") else []
        prev_buy = {c["name"]: c for c in rows[-1]["buy"]} if rows else {}
        profit = sum(c["amount"] * ((c["price"] or 0) - ((prev_buy.get(c["name"]) or {}).get("price") or 0)) for c in sold)
        total += profit
        nxt = stops[i + 1].get("sell") if i + 1 < len(stops) else None
        bought = [{"name": buy["name"], "amount": _n(buy.get("units")), "price": buy.get("price"), "supply": None,
                   "sell_price": nxt.get("price") if isinstance(nxt, dict) and nxt.get("name") == buy["name"] else None}] \
            if isinstance(buy, dict) and buy.get("name") else []
        ls = s.get("distance_to_arrival")
        dist = s.get("distance_ly")
        rows.append({"system": s["system_name"], "id64": id64, "x": x, "y": y, "z": z, "jumps": None, "bodies": [],
                     "station": s.get("station_name") or None, "market_id": s.get("market_id") if isinstance(s.get("market_id"), int) else None,
                     "ls": round(ls) if isinstance(ls, (int, float)) else None, "updated": None,
                     "distance": round(dist, 2) if isinstance(dist, (int, float)) and i else None,
                     "sell": sold, "buy": bought, "profit": profit, "cumulative": total})
    return rows if len(rows) > 1 else []


def plan_words(plan, unit="cr"):
    """A plan in a few words: "4 stops, about 12,345,678 cr" (unit "credits" for the voice)."""
    n = len(plan_stops(plan))
    p = (plan or {}).get("profit")
    return f"{n} stop{'' if n == 1 else 's'}" + (f", about {int(p):,} {unit}" if isinstance(p, (int, float)) and p else "")


def plan_decision(plan, slot):
    """What a fetched active plan means for the survey slot: "load" (empty, or holding an EDDB2 plan or a finished
    route), "reload" (the same plan, changed), "same", "offer" (the slot holds a route of yours: the player chooses),
    "ignore" (not a route). slot: {source, plan, fp, done, busy (a plot under way), dismissed (the plan id last
    cleared or finished here)} or None for an empty slot. A plan you cleared or finished here is offered, never loaded
    by itself again (Fable round 14: it came back at the next restart or progress)."""
    if not isinstance(plan, dict) or not plan.get("id") or len(plan_stops(plan)) < 2 or plan.get("status") not in (None, "active"):
        return "ignore"
    slot = slot or {}
    if slot.get("source") == "eddb2" and slot.get("plan") == plan["id"]:
        return "same" if slot.get("fp") == plan_fingerprint(plan) else "reload"
    if slot.get("busy"):
        return "offer"
    if slot.get("dismissed") == plan["id"]:
        return "offer"
    if not slot.get("kind") or slot.get("source") == "eddb2" or slot.get("done"):
        return "load"
    return "offer"
