"""Unit tests: EDDB2's plugin API (outrider/eddb2.py) and the server's side of it (State.eddb2_*): what journal lines
become, the batches and EDDB2's answers, the EDDN marks, stepping back for EDDB2's own plugins, the live link, the
copies from the site, and the flight plans loaded as the trade route. Nothing is sent anywhere: a fake session, or a
local aiohttp server for the live link.

Run all: python3 -m unittest discover tests (or scripts/verify.sh).
"""
import asyncio
import json
import os
import shutil
import tempfile
import time
import types
import unittest
import unittest.mock

from support import ed_outrider  # also puts the repository root on sys.path
import outrider.eddb2 as E  # noqa: E402
import outrider.uploads as U  # noqa: E402
from outrider.core import iso_ts  # noqa: E402

KEY = "eddb2_k3y_0123456789abcdef"


def login(stamp, cmdr="Briadin"):
    return [{"timestamp": stamp, "event": "Fileheader", "part": 1, "gameversion": "4.5.0.0", "build": "r1/r0 "},
            {"timestamp": stamp, "event": "Commander", "FID": "F123", "Name": cmdr},
            {"timestamp": stamp, "event": "LoadGame", "FID": "F123", "Commander": cmdr, "Odyssey": True,
             "Ship": "python", "ShipID": 7, "ShipName": "Wanderer", "ShipIdent": "WS-01"}]


def jump(stamp, name="Sys A", addr=77):
    return {"timestamp": stamp, "event": "FSDJump", "StarSystem": name, "SystemAddress": addr, "StarPos": [1.0, 2.0, 3.0],
            "JumpDist": 12.5}


def loadout(stamp):
    return {"timestamp": stamp, "event": "Loadout", "Ship": "python", "ShipID": 7, "ShipName": "Wanderer",
            "ShipIdent": "WS-01", "CargoCapacity": 256, "MaxJumpRange": 22.1, "Modules": []}


def stop(name, id64, station=None, market=None, sell=None, buy=None, **kw):
    return dict({"system_name": name, "system_id64": id64, "station_name": station, "market_id": market, "pad": "L",
                 "distance_to_arrival": 812.4, "distance_ly": 14.25, "jumps": 1, "sell": sell, "buy": buy,
                 "reached_at": None, "skipped": False}, **kw)


def good(name, units, price):
    return {"commodity_id": 1, "name": name, "symbol": name.lower(), "units": units, "price": price}


def plan(pid="p-1", **kw):
    return dict({"id": pid, "status": "active", "created_at": "2026-12-22T10:00:00Z", "next_stop": 0, "docked_at_stop": None,
                 "profit": 3_000_000,
                 "stops": [stop("Sys A", 77, "Alpha Port", 1001, buy=good("Gold", 100, 40_000)),
                           stop("Sys B", 88, "Beta Hub", 1002, sell=good("Gold", 100, 55_000), buy=good("Silver", 100, 4_000)),
                           stop("Sys C", 99, "Gamma Dock", 1003, sell=good("Silver", 100, 19_000))]}, **kw)


class Pure(unittest.TestCase):
    """outrider/eddb2.py on its own."""

    def session(self, folder=None):
        s = U.Session()
        s.dir, s.now, s.source = folder, 1000.0, "Journal.x.log:10"
        return s

    def test_what_a_line_sends(self):
        opts = E.options({})
        s = self.session()
        got = E.build(dict(jump("2026-12-22T10:00:00Z")), s, opts)
        self.assertEqual(got, [("FSDJump", jump("2026-12-22T10:00:00Z"))])   # the line itself
        lo = E.build(loadout("2026-12-22T10:00:00Z"), s, opts)[0][1]
        self.assertNotIn("ShipName", lo)                                       # names only when shared
        self.assertNotIn("ShipIdent", lo)
        self.assertEqual(lo["CargoCapacity"], 256)
        self.assertEqual(E.build(loadout("2026-12-22T10:00:00Z"), s, dict(opts, name=True))[0][1]["ShipName"], "Wanderer")
        self.assertEqual(E.build(jump("t"), s, dict(opts, location=False)), [])
        self.assertEqual(E.build(loadout("t"), s, dict(opts, ship=False)), [])
        self.assertEqual(E.build({"timestamp": "t", "event": "Scan"}, s, opts), [])       # never anything else
        self.assertEqual(E.build({"timestamp": "t", "event": "NavRouteClear"}, s, opts),
                         [("NavRouteClear", {"timestamp": "t", "event": "NavRouteClear"})])
        self.assertEqual(E.build({"timestamp": "t", "event": "NavRouteClear"}, s, dict(opts, route=False)), [])

    def test_navroute_waits_for_its_file(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        s, opts = self.session(d), E.options({})
        ev = {"timestamp": "2026-12-22T10:00:00Z", "event": "NavRoute"}
        self.assertEqual(E.build(ev, s, opts), [])                    # no file yet: it waits
        self.assertIn("eddb2_route", s.pending)
        self.assertEqual(E.idle(s), [])
        route = [{"StarSystem": "Sys A", "SystemAddress": 77, "StarPos": [1, 2, 3], "StarClass": "K"}]
        with open(os.path.join(d, "NavRoute.json"), "w", encoding="utf-8") as f:
            json.dump({"timestamp": "2026-12-22T10:00:01Z", "event": "NavRoute", "Route": route}, f)
        self.assertEqual(E.idle(s), [("NavRoute", dict(ev, Route=route), "Journal.x.log:10")])
        self.assertNotIn("eddb2_route", s.pending)
        # the file there already: sent at once, the Route as the file has it
        self.assertEqual(E.build(ev, s, opts), [("NavRoute", dict(ev, Route=route))])
        # a file from another plot (its time too far off): given up after ROUTE_WAIT_S, sent with an empty Route
        late = {"timestamp": "2026-12-22T11:00:00Z", "event": "NavRoute"}
        self.assertEqual(E.build(late, s, opts), [])
        s.now += E.ROUTE_WAIT_S + 1
        self.assertEqual(E.idle(s), [("NavRoute", dict(late, Route=[]), "Journal.x.log:10")])
        # the file later still: the same line again with its route, under a source of its own (the outbox has the first)
        self.assertEqual(E.idle(s), [])
        with open(os.path.join(d, "NavRoute.json"), "w", encoding="utf-8") as f:
            json.dump({"timestamp": "2026-12-22T11:00:00Z", "event": "NavRoute", "Route": route}, f)
        s.now += E.ROUTE_LOOK_S + 1
        self.assertEqual(E.idle(s), [("NavRoute", dict(late, Route=route), "Journal.x.log:10#late")])
        self.assertEqual(E.idle(s), [])
        self.assertEqual(E.build(dict(late, timestamp="2026-12-22T12:00:00Z"), s, opts), [])   # never comes: given up
        s.now += E.ROUTE_WAIT_S + 1
        self.assertEqual(len(E.idle(s)), 1)
        s.now += E.ROUTE_LATE_S
        self.assertEqual(E.idle(s), [])
        self.assertNotIn("eddb2_route", s.pending)

    def test_batches_and_answers(self):
        rows = [{"cmdr": "A", "message": "{}"}] * 3 + [{"cmdr": "B", "message": "{}"}]
        self.assertEqual(len(E.same_batch(rows)), 3)                  # one commander a request
        self.assertEqual(len(E.same_batch([{"cmdr": "A", "message": "{}"}] * 600)), E.BATCH)
        self.assertEqual(E.hold({"event": "FSDJump"}, None), 0)       # a position goes at once
        self.assertEqual(E.hold({"event": "Loadout"}, None), E.HOLD_S)
        self.assertEqual(E.outcome(200), ("sent", None, None))
        self.assertEqual(E.outcome(400)[0], "dropped")
        self.assertEqual(E.outcome(404)[0], "dropped")
        self.assertEqual(E.outcome(401)[0], "held")
        self.assertEqual(E.outcome(426)[0], "held")
        self.assertEqual(E.outcome(429)[0], "queued")
        self.assertEqual(E.outcome(503)[0], "queued")
        self.assertEqual((E.retry_after("30"), E.retry_after(None), E.retry_after("Wed, 21 Oct 2026"), E.retry_after("99999")),
                         (30, 60, 60, 3600))
        body = E.request([{"message": '{"event":"FSDJump"}'}], "0123456789abcdef")
        self.assertEqual(body, {"cmdr_id": "0123456789abcdef", "events": [{"event": "FSDJump"}]})   # no name unless shared
        self.assertEqual(E.request([{"message": "{}"}], "0123456789abcdef", "Briadin")["cmdr"], "Briadin")
        # EDDB2 takes a name of at most 64 bytes: a longer one is left out, never cut (64 characters of é is 128 bytes)
        self.assertNotIn("cmdr", E.request([{"message": "{}"}], "0123456789abcdef", "é" * 40))
        self.assertEqual(E.request([{"message": "{}"}], "0123456789abcdef", "é" * 32)["cmdr"], "é" * 32)
        # the live link: a 429 waits EDDB2's Retry-After, not the backoff; a refused key 10 min; else the backoff
        self.assertEqual(E.live_wait(429, 1, "120"), 120)
        self.assertEqual(E.live_wait(429, 2, None), E.LIVE_BACKOFF_S[1])
        self.assertEqual(E.live_wait(401, 1), 600)
        self.assertEqual((E.live_wait(None, 1), E.live_wait(503, 99)), (E.LIVE_BACKOFF_S[0], E.LIVE_BACKOFF_S[-1]))

    def test_commander_ids_and_keys(self):
        a, b = E.new_cmdr_id(), E.new_cmdr_id()
        self.assertTrue(E.cmdr_id_ok(a))
        self.assertNotEqual(a, b)                                     # random, never made from the name
        self.assertFalse(E.cmdr_id_ok("0123456789ABCDEF"))
        self.assertFalse(E.cmdr_id_ok("0123456789abcde"))
        self.assertTrue(E.key_ok(KEY))
        self.assertFalse(E.key_ok("has a space"))
        self.assertFalse(E.key_ok("short"))
        self.assertEqual(E.user_agent("2026.12.22"), "ED-Outrider/2026.12.22")
        self.assertRegex(E.user_agent("2026.12.22"), r"^[A-Za-z][0-9A-Za-z._-]{1,39}/[0-9A-Za-z.+_-]{1,32}( .*)?$")

    def test_eddn_marks(self):
        env = lambda msg: json.dumps({"$schemaRef": "x", "header": {}, "message": msg})
        scan = E.mark("journal/1", env({"timestamp": "t1", "event": "Scan", "StarSystem": "Sys A", "SystemAddress": 77,
                                         "BodyName": "Sys A 1", "Materials": []}))
        self.assertEqual(scan, {"event": "Scan", "timestamp": "t1", "StarSystem": "Sys A", "SystemAddress": 77})
        market = E.mark("commodity/3", env({"timestamp": "t2", "systemName": "Sys A", "stationName": "P", "marketId": 5,
                                             "commodities": []}))
        self.assertEqual(market, {"event": "Market", "timestamp": "t2", "StarSystem": "Sys A", "MarketID": 5})
        fss = E.mark("fssdiscoveryscan/1", env({"timestamp": "t3", "event": "FSSDiscoveryScan", "SystemName": "Sys A",
                                                 "SystemAddress": 77, "BodyCount": 9}))
        self.assertEqual(fss, {"event": "FSSDiscoveryScan", "timestamp": "t3", "SystemName": "Sys A", "SystemAddress": 77})
        self.assertIsNone(E.mark("journal/1", env({"event": "Scan"})))   # no time: nothing to match
        self.assertIsNone(E.mark("journal/1", "not json"))

    def test_the_clears_file_is_not_the_routes(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        s, ev = self.session(d), {"timestamp": "2026-12-22T10:00:05Z", "event": "NavRoute"}
        for event, route in (("NavRouteClear", []), ("NavRoute", [{"StarSystem": "Sys A"}])):
            with open(os.path.join(d, "NavRoute.json"), "w", encoding="utf-8") as f:
                json.dump({"timestamp": "2026-12-22T10:00:01Z", "event": event, "Route": route}, f)
            if event == "NavRouteClear":
                self.assertEqual(E.build(ev, s, E.options({})), [])   # it waits for its own
        self.assertEqual(E.idle(s)[0][1]["Route"], route)

    def test_a_stop_without_a_station(self):
        import outrider.cargo as C
        p = plan()
        p["stops"][2] = stop("Sys C", 99)
        rows = E.plan_rows(p, {})
        self.assertIn("Next stop: Sys C, 14 light years.", C.trade_done_text(rows, 1))
        self.assertEqual(C.trade_text(rows, 1, []), "Beta Hub: nothing left to trade here. Next stop: Sys C.")
        self.assertIn("for Sys C.", C.trade_text(rows, 1, [("buy", rows[1]["buy"][0])]))
        self.assertIn("Next stop: Beta Hub in Sys B", C.trade_done_text(rows, 0))

    def test_plan_progress(self):
        self.assertIsNone(E.plan_progress(plan()))                                    # none reached yet
        self.assertEqual(E.plan_progress(plan(next_stop=1)), 0)                       # the first one left
        self.assertEqual(E.plan_progress(plan(next_stop=2)), 1)                       # on the way to the last
        self.assertEqual(E.plan_progress(plan(next_stop=3, docked_at_stop=2)), 2)
        self.assertEqual(E.plan_progress(plan(next_stop=1, docked_at_stop=0)), 0)
        p = plan(next_stop=3, docked_at_stop=2)
        p["stops"][1] = dict(p["stops"][1], system_name=None)                         # left out of the rows
        self.assertEqual(E.plan_progress(p), 1)
        p["stops"][0] = dict(p["stops"][0], system_name=None)
        self.assertIsNone(E.plan_progress(dict(p, next_stop=1, docked_at_stop=None)))

    def test_no_mark_of_a_position_or_a_route(self):
        """EDDB2 reads those marks as reports (Denoik, 2026-12-22): a NavRoute without its Route cleared the route just
        sent, a Location without Docked undocked you, and with location off they said where you are."""
        env = lambda msg: json.dumps({"message": dict(msg, timestamp="t1", StarSystem="Sys A", SystemAddress=77)})
        for event in ("Location", "FSDJump", "CarrierJump", "Docked"):
            self.assertIsNone(E.mark("journal/1", env({"event": event})), event)
        self.assertIsNone(E.mark("navroute/1", env({"event": "NavRoute", "Route": []})))
        self.assertIsNone(E.mark("navroute/1", env({"Route": []})))

    def test_a_mark_always_names_the_system(self):
        env = lambda msg: json.dumps({"message": dict(msg, timestamp="t1")})
        self.assertEqual(E.mark("dockinggranted/1", env({"event": "DockingGranted", "MarketID": 5}), "Sys A"),
                         {"event": "DockingGranted", "timestamp": "t1", "MarketID": 5, "StarSystem": "Sys A"})
        fss = E.mark("fssdiscoveryscan/1", env({"event": "FSSDiscoveryScan", "SystemName": "Sys B"}), "Sys A")
        self.assertEqual(fss, {"event": "FSSDiscoveryScan", "timestamp": "t1", "SystemName": "Sys B"})   # its own stays

    def test_the_body_is_as_small_as_it_was_counted(self):
        """aiohttp's own JSON adds a space after each comma and colon: a batch near the limit grew by a tenth."""
        ev = dict(loadout("2026-12-22T10:00:00Z"), ShipName="Étoile", Modules=[{"Slot": "a", "On": True, "Health": 1.0}] * 20)
        rows = [{"cmdr": "A", "message": json.dumps(ev, separators=(",", ":"))}] * 30
        body = E.encode(E.request(rows, "0123456789abcdef"))
        self.assertLess(len(body), sum(len(r["message"]) + 1 for r in rows) + 60)
        self.assertEqual(json.loads(body)["events"][0], ev)

    def test_stepping_back(self):
        st = lambda *p: {"programs": list(p)}
        edmc = {"app": "eddb2-edmc", "name": "EDMC plugin", "connected": True}
        self.assertEqual(E.yield_to(st(edmc)), "EDDB2's EDMC plugin")
        self.assertEqual(E.yield_to(st(dict(edmc, app="eddb2-edd"))), "EDDB2's EDDiscovery plugin")
        # only reported in the last 30 days: closed long ago, maybe
        self.assertIsNone(E.yield_to(st(dict(edmc, connected=False, last_report_at="2026-12-21T00:00:00Z"))))
        # never "anyone else": another program (Outrider itself, a stranger) is not stepped back for
        self.assertIsNone(E.yield_to(st(dict(edmc, app="ED-Outrider"), dict(edmc, app="SomeTool"))))
        self.assertIsNone(E.yield_to(None))

    def test_the_program_chosen_on_eddb2(self):
        """API 1.2.0's `source`: with a choice made Outrider keeps reporting (stepping back for the EDMC plugin with
        Outrider chosen left nobody reporting)."""
        edmc = {"app": "eddb2-edmc", "name": "EDMC plugin", "connected": True, "accepted": False}
        mine = {"app": "ED-Outrider", "name": "ED-Outrider", "connected": True, "accepted": True}
        chose = lambda source, *p: {"programs": list(p), "source": source}
        self.assertEqual(E.yield_to(chose(None, edmc, mine)), "EDDB2's EDMC plugin")   # no choice: as before
        for source in ("ED-Outrider", "eddb2-edmc", "SomeTool"):
            self.assertIsNone(E.yield_to(chose(source, edmc, mine)), source)
        self.assertIsNone(E.used_instead(chose(None, edmc, mine)))
        self.assertIsNone(E.used_instead(chose("ED-Outrider", edmc)))
        no = dict(mine, accepted=False)
        self.assertEqual(E.used_instead(chose("eddb2-edmc", edmc, no)), "EDDB2's EDMC plugin")
        self.assertEqual(E.used_instead(chose("SomeTool", {"app": "SomeTool", "name": "Some Tool"}, no)), "Some Tool")
        self.assertEqual(E.used_instead(chose("eddb2-edmc", edmc)), "EDDB2's EDMC plugin")   # not reported yet
        self.assertIsNone(E.used_instead(chose("eddb2-edmc", edmc, mine)))   # not seen for 7 days: everyone's are used

    def test_live_events(self):
        sse, got = E.SSE(), []
        for line in [b": keep-alive\n", b"event: hello\n", b"data: {}\n", b"\n", b"event: copy\n",
                     b'data: {"id": "c1",\n', b'data: "text": "Shinrarta Dezhra"}\n', b"\n", b"\n",
                     b"event: ping\n", b"\n", b"event: flight-plan\n", b"data: not json\n", b"\n"]:
            ev = sse.feed(line)
            if ev:
                got.append(ev)
        self.assertEqual(got, [("hello", {}), ("copy", {"id": "c1", "text": "Shinrarta Dezhra"}), ("ping", {}),
                               ("flight-plan", {})])

    def test_what_may_be_copied(self):
        for ok in ("Shinrarta Dezhra", "Col 285 Sector AB-C d1-23", "Jameson Memorial", "HIP 12345", "Ohm's Law (FC)", "Città Port"):
            self.assertTrue(E.copy_ok(ok), ok)
        for bad in ("", " Sol", "a\nb", "https://evil.example/x", "www.example.com", "-rf", "+1", "x" * 101,
                    "rm -rf /; echo $HOME", "<script>", None, 5):
            self.assertFalse(E.copy_ok(bad), bad)

    def test_plan_as_trade_stops(self):
        rows = E.plan_rows(plan(), {77: (1, 2, 3), 88: (4, 5, 6)})
        self.assertEqual([r["system"] for r in rows], ["Sys A", "Sys B", "Sys C"])
        self.assertEqual([r["station"] for r in rows], ["Alpha Port", "Beta Hub", "Gamma Dock"])
        self.assertEqual((rows[0]["x"], rows[2]["x"]), (1, None))     # unknown coordinates stay unknown
        self.assertEqual(rows[0]["buy"], [{"name": "Gold", "amount": 100, "price": 40_000, "supply": None, "sell_price": 55_000}])
        self.assertEqual(rows[1]["sell"], [{"name": "Gold", "amount": 100, "price": 55_000, "demand": None}])
        self.assertEqual([r["profit"] for r in rows], [0, 1_500_000, 1_500_000])   # units x (sell - the buy before)
        self.assertEqual(rows[-1]["cumulative"], 3_000_000)
        self.assertEqual((rows[0]["distance"], rows[1]["distance"], rows[1]["ls"]), (None, 14.25, 812))
        self.assertEqual(set(rows[0]), {"system", "id64", "x", "y", "z", "jumps", "bodies", "station", "market_id", "ls",
                                        "updated", "distance", "sell", "buy", "profit", "cumulative"})   # trade_rows' shape
        self.assertEqual(E.plan_rows(dict(plan(), stops=plan()["stops"][:1]), {}), [])   # one stop is no route
        self.assertEqual(E.plan_words(plan()), "3 stops, about 3,000,000 cr")

    def test_plan_progress_is_not_a_new_plan(self):
        p = plan()
        moved = plan(next_stop=1, docked_at_stop=1)
        moved["stops"][0] = dict(moved["stops"][0], reached_at="2026-12-22T10:05:00Z")
        self.assertEqual(E.plan_fingerprint(p), E.plan_fingerprint(moved))
        other = plan()
        other["stops"][1] = dict(other["stops"][1], station_name="Elsewhere")
        self.assertNotEqual(E.plan_fingerprint(p), E.plan_fingerprint(other))
        # skipped is the site's progress ("Not visited; a later stop was reached"), not an edit: the rows stay
        flown = plan(next_stop=2)
        flown["stops"][1] = dict(flown["stops"][1], skipped=True)
        self.assertEqual(E.plan_fingerprint(p), E.plan_fingerprint(flown))
        self.assertEqual(len(E.plan_rows(flown, {})), 3)

    def test_what_a_plan_does_to_the_slot(self):
        p, fp = plan(), E.plan_fingerprint(plan())
        self.assertEqual(E.plan_decision(p, None), "load")                                         # nothing there
        self.assertEqual(E.plan_decision(p, {"kind": "trade", "source": "eddb2", "plan": "old"}), "load")   # an older one
        self.assertEqual(E.plan_decision(p, {"kind": "exo", "done": True}), "load")               # a finished route
        self.assertEqual(E.plan_decision(p, {"kind": "exo"}), "offer")                            # yours: you choose
        self.assertEqual(E.plan_decision(p, {"kind": None, "busy": True}), "offer")               # a plot under way
        self.assertEqual(E.plan_decision(p, {"kind": "trade", "source": "eddb2", "plan": "p-1", "fp": fp}), "same")
        self.assertEqual(E.plan_decision(p, {"kind": "trade", "source": "eddb2", "plan": "p-1", "fp": "x"}), "reload")
        self.assertEqual(E.plan_decision(dict(p, status="stopped"), None), "ignore")
        self.assertEqual(E.plan_decision(dict(p, stops=[]), None), "ignore")


class Resp:
    def __init__(self, status=200, body=None, headers=None):
        self.status, self.body, self.headers = status, body, headers or {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def json(self, content_type=None):
        if self.body is None:
            raise ValueError("no JSON")
        return self.body

    async def read(self):
        return b""


class Session:
    """A fake aiohttp session: answers by (method, path) from `answers` (a Resp, or a list taken in turn), records
    every call."""

    def __init__(self, answers):
        self.answers, self.calls = answers, []

    def _go(self, method, url, **kw):
        path = url[len(E.BASE_URL):]
        if isinstance(kw.get("data"), bytes):   # a body sent as text: read as the site would
            kw = dict(kw, json=json.loads(kw["data"]))
        self.calls.append((method, path, kw))
        a = self.answers.get((method, path))
        if isinstance(a, list):
            a = a.pop(0)
        return a or Resp(404)

    def post(self, url, **kw):
        return self._go("POST", url, **kw)

    def get(self, url, **kw):
        return self._go("GET", url, **kw)


class Server(unittest.TestCase):
    """The server's side: the switch, the key (never served), the sender, the marks, stepping back, the flight plans."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        p = unittest.mock.patch.object(ed_outrider, "LIVE_DIRS", [self.dir])
        p.start()
        self.addCleanup(p.stop)
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        self.state.game_pc = False
        self.state.config_path = os.path.join(self.dir, "ed_outrider.toml")
        self.path = os.path.join(self.dir, "Journal.2026-12-22T100000.01.log")
        quiet = unittest.mock.patch("sys.stdout")
        quiet.start()
        self.addCleanup(quiet.stop)

    def write(self, *events):
        with open(self.path, "a", encoding="utf-8") as f:
            for e in events:
                f.write(json.dumps(e, separators=(",", ":")) + "\n")   # as the game writes them (line_wanted)

    def rows(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM upload_queue WHERE service='eddb2' ORDER BY id")]

    def stamp(self, ago):
        return iso_ts(time.time() - ago)

    def live_login(self):
        self.write(*login(self.stamp(120)))
        self.j.scan_dir(self.dir, commit_each=True, upload="catchup")

    def play(self, *events):
        self.write(*events)
        self.j.scan_dir(self.dir, upload="live")
        self.db.commit()

    def test_live_lines_are_queued(self):
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.play(jump(self.stamp(60)), loadout(self.stamp(59)), {"timestamp": self.stamp(58), "event": "Scan"})
        rows = self.rows()
        self.assertEqual([r["schema"] for r in rows], ["FSDJump", "Loadout"])
        self.assertEqual(json.loads(rows[0]["message"])["StarSystem"], "Sys A")
        self.assertEqual(rows[0]["next_try"], 0)                     # a position goes at once
        self.assertGreater(rows[1]["next_try"], 0)                   # the ship waits a moment for company
        self.assertNotIn("ShipName", json.loads(rows[1]["message"]))
        self.assertEqual(rows[0]["cmdr"], "Briadin")
        # a switch off: its kind is not queued
        self.state.set_eddb2({"options": {"location": False}})
        self.play(jump(self.stamp(30), "Sys B", 88))
        self.assertEqual(len(self.rows()), 2)
        with open(self.state.config_path, encoding="utf-8") as f:
            self.assertRegex(f.read(), r"\[eddb2\][^\[]*\nlocation = false")   # written into the config file

    def test_off_queues_nothing(self):
        self.live_login()
        self.play(jump(self.stamp(60)))
        self.assertEqual(self.rows(), [])

    def test_key_never_served_and_the_sender(self):
        out, status = self.state.set_eddb2({"api_key": "short"})
        self.assertEqual(status, 400)
        out, status = self.state.set_eddb2({"api_key": KEY})
        self.assertEqual((status, out["hint"]), (200, "eddb…cdef (26 characters)"))
        self.assertNotIn(KEY, json.dumps(self.state.uploads_summary()))   # the page never gets the key
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.play(jump(self.stamp(60)))
        rows = U.due(self.db, "eddb2", time.time())
        self.state.upload_session = s = Session({("POST", E.EVENTS_PATH): Resp(200, {"ok": True, "stored": 1})})
        got = asyncio.run(self.state.eddb2_send(rows))
        self.assertEqual([x[1] for x in got], ["sent"])
        method, path, kw = s.calls[0]
        self.assertEqual(kw["headers"]["Authorization"], f"Bearer {KEY}")
        self.assertNotIn("X-Eddb2-EDDN", kw["headers"])               # never switched on: not a word of it
        self.assertEqual((kw["headers"]["X-Eddb2-Copy"], kw["headers"]["Content-Type"]), ("0", "application/json"))
        cid = kw["json"]["cmdr_id"]
        self.assertTrue(E.cmdr_id_ok(cid))
        self.assertNotIn("cmdr", kw["json"])                          # the name only when shared
        self.assertEqual(kw["json"]["events"][0]["event"], "FSDJump")
        self.assertEqual(self.state.eddb2_account()["ids"], {"Briadin": cid})   # kept: the same id next time
        self.assertEqual(asyncio.run(self.state.eddb2_send(rows)) and s.calls[1][2]["json"]["cmdr_id"], cid)
        # EDDB2's refusals
        for status, state in ((400, "dropped"), (401, "held"), (429, "queued")):
            self.state.upload_session = Session({("POST", E.EVENTS_PATH): Resp(status, {"error": "no"}, {"Retry-After": "7"})})
            got = asyncio.run(self.state.eddb2_send(rows))[0]
            self.assertEqual(got[1], state, status)
            if status == 429:
                self.assertEqual(got[3], 7)                           # its Retry-After
        self.state.upload_session = Session({("POST", E.EVENTS_PATH): Resp(503)})
        with self.assertRaises(ed_outrider.outrider.health.HttpError):   # the loop's backoff
            asyncio.run(self.state.eddb2_send(rows))
        self.state.upload_session = Session({("POST", E.EVENTS_PATH): Resp(426, {"error": "update"})})
        got = asyncio.run(self.state.eddb2_send(rows))[0]
        self.assertEqual(got[1], "held")
        self.assertIs(self.state.eddb2["supported"], False)          # everything stops until the check says otherwise
        self.assertIn("update Outrider", self.state.uploads_summary()["eddb2"]["held"])

    def test_no_key_holds_the_commander_playing(self):
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.play(jump(self.stamp(60)))
        rows = U.due(self.db, "eddb2", time.time())
        self.j.commander = {"name": "Briadin"}
        self.assertEqual(asyncio.run(self.state.eddb2_send(rows))[0][1], "held")
        self.j.commander = {"name": "Alt"}
        self.assertEqual(asyncio.run(self.state.eddb2_send(rows))[0][1], "dropped")

    def test_shared_name(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.set_eddb2({"options": {"name": True, "eddn": True}})
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.play(loadout(self.stamp(60)))
        rows = U.due(self.db, "eddb2", time.time() + 10)
        self.state.upload_session = s = Session({("POST", E.EVENTS_PATH): Resp(200, {"ok": True})})
        asyncio.run(self.state.eddb2_send(rows))
        kw = s.calls[0][2]
        self.assertEqual(kw["json"]["cmdr"], "Briadin")
        self.assertEqual(kw["json"]["events"][0]["ShipName"], "Wanderer")
        self.assertEqual(kw["headers"]["X-Eddb2-EDDN"], "1")

    def test_commander_ids(self):
        out, status = self.state.set_eddb2({"commander": "Briadin", "cmdr_id": "0123456789ABCDEF"})
        self.assertEqual(status, 200)                                 # typed in capitals: taken as EDDB2 writes it
        self.assertEqual(self.state.eddb2_account()["ids"]["Briadin"], "0123456789abcdef")
        self.assertEqual(self.state.set_eddb2({"commander": "Briadin", "cmdr_id": "nope"})[1], 400)
        self.assertEqual(self.state.set_eddb2({"options": {"bogus": True}})[1], 400)
        self.assertEqual(self.state.set_eddb2({"options": {"copy": "yes"}})[1], 400)
        self.assertNotIn("eddb2_account", ed_outrider.RESET_JOURNAL_DATA)   # live-only: a re-read keeps them

    def test_eddn_marks(self):
        """What Outrider really sent to EDDN goes to EDDB2 as a mark (the switch on), nothing that was refused."""
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.state.set_eddb2({"options": {"eddn": True}})
        sess = types.SimpleNamespace(cmdr="Briadin", gameversion="4.5.0.0", gamebuild="r1")
        msg = {"$schemaRef": "https://eddn.edcd.io/schemas/journal/1", "header": {},
               "message": {"timestamp": self.stamp(10), "event": "Scan", "StarSystem": "Sys A", "SystemAddress": 77}}
        U.enqueue(self.db, "eddn", "journal", "Journal.x.log:5", msg["message"]["timestamp"], sess, msg)
        row = U.due(self.db, "eddn", time.time())

        class R(Resp):
            async def text(self):
                return "OK"
        for status in (400, 200):
            self.state.upload_session = types.SimpleNamespace(post=lambda *a, status=status, **k: R(status))
            asyncio.run(self.state.eddn_send(row))
        marks = self.rows()
        self.assertEqual(len(marks), 1)                               # the refused send made none
        self.assertEqual(json.loads(marks[0]["message"]), {"event": "Scan", "timestamp": msg["message"]["timestamp"],
                                                           "StarSystem": "Sys A", "SystemAddress": 77})
        self.assertEqual(marks[0]["cmdr"], "Briadin")
        self.state.set_eddb2({"options": {"eddn": False}})            # off: none
        asyncio.run(self.state.eddn_send(row))
        self.assertEqual(len(self.rows()), 1)

    def send_eddn(self, n, ago, schema="journal", cmdr="Briadin", **msg):
        """An EDDN message for an event `ago` seconds old, sent to a fake EDDN now."""
        sess = types.SimpleNamespace(cmdr=cmdr, gameversion="4.5.0.0", gamebuild="r1")
        m = dict({"timestamp": self.stamp(ago), "event": "Scan", "StarSystem": "Sys A"}, **msg)
        U.enqueue(self.db, "eddn", schema, f"Journal.x.log:{n}", m["timestamp"], sess, {"message": m})

        class R(Resp):
            async def text(self):
                return "OK"
        self.state.upload_session = types.SimpleNamespace(post=lambda *a, **k: R(200))
        row = dict(self.db.execute("SELECT * FROM upload_queue WHERE service='eddn' ORDER BY id DESC LIMIT 1").fetchone())
        asyncio.run(self.state.eddn_send([row]))

    def test_which_marks_are_queued(self):
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.state.set_eddb2({"options": {"eddn": True, "location": False}})
        self.play(jump(self.stamp(60)))
        self.send_eddn(1, 5, event="FSDJump")                         # where you are: never by a mark
        self.assertEqual(self.rows(), [])
        self.send_eddn(2, 600)                                        # sent long after its event: EDDB2 won't find it
        self.assertEqual(self.rows(), [])
        self.send_eddn(3, 5)
        self.send_eddn(4, 4)
        rows = self.rows()
        self.assertEqual(len(rows), 2)
        self.assertGreater(rows[0]["next_try"], time.time())          # they wait a moment and go together
        self.assertEqual(rows[0]["next_try"], rows[1]["next_try"])
        dock = {"event": "DockingGranted", "MarketID": 5}
        self.send_eddn(5, 5, schema="dockinggranted", StarSystem=None, **dock)
        self.assertEqual(json.loads(self.rows()[-1]["message"])["StarSystem"], "Sys A")   # the message names none
        self.send_eddn(6, 5, schema="dockinggranted", cmdr="Alt", StarSystem=None, **dock)
        self.assertNotIn("StarSystem", json.loads(self.rows()[-1]["message"]))            # not another commander's

    def send_now(self, *answers):
        rows = U.due(self.db, "eddb2", time.time() + 60)
        self.state.upload_session = s = Session({("POST", E.EVENTS_PATH): list(answers) or [Resp(200, {"ok": True, "used": True})]})
        got = asyncio.run(self.state.eddb2_send(rows))
        for rid, state, text, retry in got:
            U.settle(self.db, rid, state, text, time.time(), retry)
        self.db.execute("UPDATE upload_queue SET next_try = 0, attempts = 0")
        return got, [c[2] for c in s.calls]

    def test_matching_off_is_said_once(self):
        """X-Eddb2-EDDN: 0 deletes the commander's waiting matches, another program's too: it went with every request
        while the matching was off. Now once, after the switch, and a restart in between does not lose it."""
        self.state.set_eddb2({"api_key": KEY})
        self.live_login()
        self.state.set_upload("eddb2", True)
        head = lambda calls: [c["headers"].get("X-Eddb2-EDDN") for c in calls]
        self.play(jump(self.stamp(60)))
        self.assertEqual(head(self.send_now()[1]), [None])            # never on: nothing to say
        self.state.set_eddb2({"options": {"eddn": True}})
        self.state.set_eddb2({"options": {"eddn": False}})
        self.play(jump(self.stamp(58)))
        self.assertEqual(head(self.send_now()[1]), [None])            # on, but nothing went meanwhile: no match waits
        self.state.set_eddb2({"options": {"eddn": True}})
        self.play(jump(self.stamp(56)))
        self.assertEqual(head(self.send_now()[1]), ["1"])
        self.state.set_eddb2({"options": {"eddn": False}})
        cid = self.state.eddb2_account()["ids"]["Briadin"]
        self.assertEqual(ed_outrider.meta_get(self.db, "eddb2_matching"), {cid: "off"})   # in the database: kept
        self.play(jump(self.stamp(54)))
        self.assertEqual(head(self.send_now(Resp(429, {}))[1]), ["0"])   # not taken: still owed
        self.assertEqual(head(self.send_now()[1]), ["0"])
        self.play(jump(self.stamp(52)))
        self.assertEqual(head(self.send_now()[1]), [None])

    def test_matching_off_in_the_file_is_said_once_too(self):
        self.state.set_eddb2({"api_key": KEY})
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.state.set_eddb2({"options": {"eddn": True}})
        self.play(jump(self.stamp(60)))
        self.send_now()
        self.state.upload_cfg["eddb2"]["eddn"] = False                # a restart with the file saying off
        got = []
        for ago in (50, 40):
            self.play(jump(self.stamp(ago)))
            got += [c["headers"].get("X-Eddb2-EDDN") for c in self.send_now()[1]]
        self.assertEqual(got, ["0", None])

    def test_where_you_are_at_a_start(self):
        """The catch-up goes an hour back: a last jump older than that, still where you are, was never told."""
        for ago, queued in ((7200, 0), (600, 1)):
            self.db.execute("DELETE FROM upload_queue")
            self.state.set_eddb2({"api_key": KEY})
            self.write(*login(self.stamp(ago + 60)), jump(self.stamp(ago)))
            self.j.scan_dir(self.dir, commit_each=True, upload="catchup")
            self.state.upload_cfg["eddb2"]["enabled"] = True
            self.state.uploads_hub.marks["eddb2"] = ["Journal.2026-12-01T100000.01.log", 0, None]
            self.state.uploads_hub.catch_up("eddb2", [self.dir], dict(self.j.offsets))
            self.assertEqual(len(self.rows()), queued)
            self.j.status_json = {"live": True}
            self.state.eddb2.update(resync_due=True, yield_to=None)
            self.state.upload_session = Session({("GET", E.STATUS_PATH): [Resp(200, {"programs": []})] * 2})
            asyncio.run(self.state.eddb2_status(KEY))
            self.assertEqual([r["schema"] for r in self.rows()], ["FSDJump"])   # once, whichever queued it
            asyncio.run(self.state.eddb2_status(KEY))
            self.assertEqual(len(self.rows()), 1)
            os.remove(self.path)
            self.path = self.path.replace("T100000", "T110000")

    def test_a_kind_switched_on_is_told_now(self):
        self.live_login()
        self.j.status_json = {"live": True}
        self.state.set_eddb2({"options": {"location": False, "ship": False}})
        self.state.set_upload("eddb2", True)
        self.play(jump(self.stamp(60)), loadout(self.stamp(59)))
        self.assertEqual(self.rows(), [])
        self.state.set_eddb2({"options": {"ship": True}})
        self.assertEqual([r["schema"] for r in self.rows()], ["Loadout"])
        self.state.set_eddb2({"options": {"location": True}})
        self.assertEqual([r["schema"] for r in self.rows()], ["Loadout", "FSDJump"])

    def test_a_refused_key_is_not_asked_with_again(self):
        """EDDB2's rule for a 401: don't retry. Outrider asked the status and the plan every minute, and, stepped back
        when the key was revoked, stayed so for good without a word."""
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        self.state.eddb2.update(supported=True, yield_to="EDDB2's EDMC plugin")
        self.state.upload_session = s = Session({("GET", E.STATUS_PATH): Resp(401)})
        self.watch()
        self.watch()
        self.assertEqual([c[1] for c in s.calls], [E.STATUS_PATH])
        self.assertIn("did not accept the API key", self.state.uploads_summary()["eddb2"]["held"])
        self.assertFalse(self.state.eddb2_live_wanted())
        self.assertEqual(len([m for m in self.j.moments if m["kind"] == "upload_held"]), 1)
        self.state.retry_upload("eddb2")                              # Try again: asked anew
        self.assertFalse(self.state.eddb2["asked"])
        self.watch()
        self.assertEqual(len(s.calls), 2)
        self.state.set_eddb2({"api_key": KEY + "x"})                  # a new key: its own chance
        self.watch()
        self.assertEqual(len(s.calls), 3)

    def test_the_status_without_an_answered_check(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        edmc = {"programs": [{"app": "eddb2-edmc", "connected": True}]}
        self.state.upload_session = Session({("GET", E.CHECK_PATH): Resp(503), ("GET", E.STATUS_PATH): Resp(200, edmc)})
        self.watch()
        self.assertEqual(self.state.eddb2["yield_to"], "EDDB2's EDMC plugin")

    def watch(self, secs=0.1):
        async def go():
            self.state.eddb2_wake = asyncio.Event()
            t = asyncio.get_running_loop().create_task(self.state.watch_eddb2())
            await asyncio.sleep(secs)
            t.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await t
        with unittest.mock.patch("sys.stderr"):
            asyncio.run(go())

    def test_a_failed_look_at_the_plan_is_taken_again(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        self.state.eddb2.update(supported=True, live={"state": "connected", "since": 0, "error": None}, plan_due=True)
        active = ("GET", E.PLAN_PATH.format(id="active"))
        self.state.upload_session = s = Session({("GET", E.STATUS_PATH): Resp(200, {"programs": []}),
                                                 active: [Resp(503), Resp(200, {"plan": plan()})]})
        self.watch()
        self.assertTrue(self.state.eddb2["plan_due"])
        self.watch()                                                  # not at once
        self.assertEqual(len([c for c in s.calls if c[1] == active[1]]), 1)
        self.state.eddb2["plan_wait"] = 0
        self.watch()
        self.assertEqual(self.slot()[0]["eddb2"]["plan"], "p-1")
        self.assertFalse(self.state.eddb2.get("plan_due"))

    def test_a_loop_loaded_part_way(self):
        """A plan back to its start, loaded while docked there at the end, was placed at stop 0: its last sale never
        counted and the route never finished."""
        loop = plan(next_stop=3, docked_at_stop=2)
        loop["stops"][2] = stop("Sys A", 77, "Alpha Port", 1001, sell=good("Silver", 100, 19_000))
        self.j.pos = {"id64": 77, "name": "Sys A", "x": 0, "y": 0, "z": 0}
        asyncio.run(self.state.eddb2_take_plan(loop, KEY))
        rc = ed_outrider.meta_get(self.db, "riches")
        self.assertEqual((rc["at"], rc["furthest"]), (2, 2))
        self.j.trade_progress({"event": "MarketSell", "MarketID": 1001, "Type": "silver", "Type_Localised": "Silver",
                               "Count": 100}, "2999-01-01T00:00:00Z")
        self.assertTrue(ed_outrider.meta_get(self.db, "riches")["done_ts"])
        self.j.pos = {"id64": 5, "name": "Elsewhere", "x": 0, "y": 0, "z": 0}   # between stops: the progress stays
        self.state.eddb2_load_plan(dict(loop, next_stop=2, docked_at_stop=None), {})
        rc = ed_outrider.meta_get(self.db, "riches")
        self.assertEqual((rc["at"], rc["furthest"]), (None, 1))

    def test_a_plan_deleted_on_the_site(self):
        asyncio.run(self.state.eddb2_take_plan(plan(), KEY))
        self.state.upload_session = Session({})                       # its own id: 404
        self.assertEqual(asyncio.run(self.state.eddb2_take_plan(None, KEY)), "cleared")
        self.assertEqual(self.slot(), ({}, []))

    def test_a_cleared_plan_is_not_a_304(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        active = ("GET", E.PLAN_PATH.format(id="active"))
        self.state.upload_session = s = Session({active: Resp(200, {"plan": plan()}, {"ETag": '"v1"'})})
        asyncio.run(self.state.eddb2_plan_sync(KEY))
        self.state.riches_clear()
        self.assertTrue(self.state.eddb2["plan_due"])                 # asked now, not at the next change there
        self.assertEqual(asyncio.run(self.state.eddb2_plan_sync(KEY)), "offer")
        self.assertFalse((s.calls[1][2]["headers"] or {}).get("If-None-Match"))
        asyncio.run(self.state.eddb2_plan_sync(KEY))
        self.assertEqual(s.calls[2][2]["headers"]["If-None-Match"], '"v1"')

    def test_a_link_that_worked_starts_the_backoff_anew(self):
        waits = []
        clock = [1000.0]

        async def once(gen):
            clock[0] += 7200
            raise ConnectionError("cut")

        def live_wait(status, fails, retry=None):
            waits.append(fails)
            if len(waits) == 3:
                raise asyncio.CancelledError
            return 0
        st = self.state
        with unittest.mock.patch.object(st, "eddb2_live_wanted", lambda: True), unittest.mock.patch.object(st, "eddb2_live_once", once), \
                unittest.mock.patch.object(E, "live_wait", live_wait), unittest.mock.patch.object(ed_outrider.time, "time", lambda: clock[0]):
            with self.assertRaises(asyncio.CancelledError):
                asyncio.run(st.watch_eddb2_live())
        self.assertEqual(waits, [1, 1, 1])

    def test_a_switch_turned_off_holds_for_what_waits(self):
        """Rows waiting out a hold went out by the switches of when they were queued: location switched off meanwhile,
        where you were was still sent."""
        self.state.set_eddb2({"api_key": KEY})
        self.state.set_eddb2({"options": {"name": True, "eddn": True}})
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.play(jump(self.stamp(60)), loadout(self.stamp(59)))
        self.send_eddn(1, 5)
        self.state.set_eddb2({"options": {"location": False, "name": False, "eddn": False}})
        got, calls = self.send_now()
        self.assertEqual([x[1] for x in got], ["dropped", "dropped", "sent"])
        self.assertIn("switched off", got[0][2])
        self.assertEqual([e["event"] for e in calls[0]["json"]["events"]], ["Loadout"])
        self.assertNotIn("ShipName", calls[0]["json"]["events"][0])
        self.play(loadout(self.stamp(20)))
        self.state.set_eddb2({"options": {"ship": False}})
        got, calls = self.send_now()
        self.assertEqual(([x[1] for x in got], calls), (["dropped"], []))   # nothing left: no request

    def test_a_mark_queued_by_an_earlier_build(self):
        who = types.SimpleNamespace(cmdr="Briadin", gameversion="4", gamebuild="r")
        self.state.set_eddb2({"api_key": KEY})
        self.state.set_eddb2({"options": {"eddn": True}})
        U.enqueue(self.db, "eddb2", "EDDNMark", "eddn#1", self.stamp(5), who, {"event": "NavRoute", "timestamp": self.stamp(5)})
        got, calls = self.send_now()
        self.assertEqual(([x[1] for x in got], calls), (["dropped"], []))

    def test_another_program_chosen_on_eddb2(self):
        self.state.set_eddb2({"api_key": KEY})
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.j.status_json = {"live": True}
        self.state.eddb2.update(supported=True)
        edmc = {"app": "eddb2-edmc", "name": "EDMC", "connected": True, "accepted": True}
        mine = {"app": "ED-Outrider", "name": "ED-Outrider", "connected": True, "accepted": False}

        def status(source, *programs):
            self.state.upload_session = Session({("GET", E.STATUS_PATH): Resp(200, {"programs": list(programs), "source": source})})
            asyncio.run(self.state.eddb2_status(KEY))
        status("eddb2-edmc", edmc, mine)
        self.assertTrue(self.state.upload_on("eddb2"))                # goes on: the choice can change
        self.assertTrue(self.state.eddb2_live_wanted())
        self.assertEqual(self.state.uploads_summary()["eddb2"]["other"], "EDDB2's EDMC plugin")
        self.play(jump(self.stamp(60)))
        self.state.eddb2["next_plan"] = "p-1"
        self.send_now(Resp(200, {"ok": True, "stored": 0, "used": False}))
        self.assertEqual(self.state.eddb2["next_plan"], "p-1")        # no `next` there says nothing of the plan
        self.assertTrue(self.state.eddb2.pop("status_due"))           # the answer changed: who, is asked now
        self.play(jump(self.stamp(50)))
        self.send_now(Resp(200, {"ok": True, "stored": 0, "used": False}))
        self.assertNotIn("status_due", self.state.eddb2)              # the same answer: not again
        n = len(self.rows())
        status("ED-Outrider", dict(edmc, accepted=False), dict(mine, accepted=True))   # Outrider chosen, EDMC running
        self.assertTrue(self.state.upload_on("eddb2"))
        self.assertIsNone(self.state.uploads_summary()["eddb2"]["other"])
        self.assertEqual([r["schema"] for r in self.rows()[n:]], ["FSDJump"])   # what it threw away meanwhile
        n = len(self.rows())
        status("ED-Outrider", dict(edmc, accepted=False), dict(mine, accepted=True))
        self.assertEqual(len(self.rows()), n)
        status(None, edmc, dict(mine, accepted=True))                 # the choice taken back: Outrider steps back
        self.assertFalse(self.state.upload_on("eddb2"))

    def test_the_ids_hint(self):
        """EDDB2's own plugin on the account and an id made here: Settings says to type the plugin's, until you save one."""
        self.state.set_eddb2({"api_key": KEY})
        self.j.commander = {"name": "Briadin"}
        twin = lambda: self.state.uploads_summary()["eddb2"]["twin"]
        self.assertIsNone(twin())
        self.state.eddb2["programs"] = [{"app": "eddb2-edmc", "connected": False}]
        self.assertEqual(twin(), "EDDB2's EDMC plugin")
        self.state.set_eddb2({"commander": "Briadin", "cmdr_id": "0123456789abcdef"})
        self.assertIsNone(twin())
        self.state.set_eddb2({"remove": True})
        self.assertEqual(self.state.eddb2_account()["typed"], ["Briadin"])

    def test_where_you_are_in_the_games_own_lines(self):
        """EDDB2 knows a commander under another id by an event it already has: a Location made up here, with the time of
        now, never was one, and listed them twice. The game's last lines go unchanged, the docking after them too."""
        self.state.set_eddb2({"api_key": KEY})
        self.live_login()
        self.j.status_json = {"live": True}
        docked = {"timestamp": self.stamp(40), "event": "Docked", "StationName": "Alpha Port", "StarSystem": "Sys B",
                  "SystemAddress": 88, "MarketID": 1001}
        last = jump(self.stamp(50), "Sys B", 88)
        self.play(jump(self.stamp(60)), loadout(self.stamp(55)), last, docked)
        self.state.set_upload("eddb2", True)
        sent = [json.loads(r["message"]) for r in self.rows()]
        self.assertEqual([e["event"] for e in sent], ["Loadout", "FSDJump", "Docked"])   # oldest first
        self.assertEqual(sent[1:], [last, docked])
        # a new session forgets them; a continued file does not
        s = U.Session()
        for ev in login("t")[1:] + [last, {"event": "Fileheader", "part": 2}]:
            s.feed(ev, "Journal.x.log")
        self.assertEqual(E.where_lines(s, E.options({})), [last])
        self.assertEqual(E.where_lines(s, E.options({"location": False})), [])
        s.feed(login("t")[2], "Journal.y.log")
        self.assertEqual(E.where_lines(s, E.options({})), [])

    def test_stepping_back_for_its_own_plugin(self):
        self.state.set_eddb2({"api_key": KEY})
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.j.status_json = {"live": True}
        edmc = {"programs": [{"app": "eddb2-edmc", "name": "EDMC", "connected": True}]}
        self.state.upload_session = Session({("GET", E.STATUS_PATH): [Resp(200, edmc), Resp(200, {"programs": []})]})
        asyncio.run(self.state.eddb2_status(KEY))
        self.assertFalse(self.state.upload_on("eddb2"))
        self.assertIn("EDDB2's EDMC plugin is connected", self.state.uploads_summary()["eddb2"]["held"])
        self.play(jump(self.stamp(30)))
        self.assertEqual(self.rows(), [])                             # its stretch is the plugin's: nothing queued
        self.assertFalse(self.state.eddb2_live_wanted())              # and the live link closed
        asyncio.run(self.state.eddb2_status(KEY))                     # the plugin gone: Outrider reports again
        self.assertTrue(self.state.upload_on("eddb2"))
        self.assertEqual([r["schema"] for r in self.rows()], ["FSDJump"])   # where you are now, at once
        self.assertEqual(json.loads(self.rows()[0]["message"])["StarSystem"], "Sys A")

    def test_switched_on_alone_sends_where_you_are(self):
        """Fable round 14: with every other upload off the reader feeds the hub nothing, so EDDB2 switched on found an
        empty session and sent no position or ship until the next jump and Loadout."""
        self.state.set_eddb2({"api_key": KEY})
        self.live_login()
        self.play(jump(self.stamp(60)), loadout(self.stamp(59)))
        self.j.status_json = {"live": True}
        self.state.set_upload("eddb2", True)
        self.assertEqual([r["schema"] for r in self.rows()], ["FSDJump", "Loadout"])
        self.assertEqual(json.loads(self.rows()[0]["message"])["StarSystem"], "Sys A")
        self.play({"timestamp": self.stamp(5), "event": "Music", "MusicTrack": "NoTrack"})   # the session goes on
        self.assertEqual(self.state.uploads_hub.session.system, "Sys A")

    def test_reports_wait_for_the_first_status(self):
        """Fable round 14: at start Outrider sent the last hour and opened the live link ~5 s before its first
        plugin/status said EDDB2's own plugin reports. They wait for it now (at most FIRST_STATUS_S), and what was
        queued meanwhile is that plugin's."""
        self.state.set_eddb2({"api_key": KEY})
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.state.eddb2["supported"] = True
        self.state.upload_session = Session({})
        self.play(jump(self.stamp(60)))
        self.assertFalse(self.state.upload_on("eddb2"))
        self.assertFalse(self.state.eddb2_live_wanted())
        self.state.eddb2["wait_from"] = time.time() - E.FIRST_STATUS_S - 1   # no answer for a minute: it goes
        self.assertTrue(self.state.upload_on("eddb2"))
        self.state.eddb2["wait_from"] = time.time()
        edmc = {"programs": [{"app": "eddb2-edmc", "name": "EDMC", "connected": True}]}
        self.state.upload_session = Session({("GET", E.STATUS_PATH): Resp(200, edmc)})
        asyncio.run(self.state.eddb2_status(KEY))
        self.assertEqual([r["state"] for r in self.rows()], ["dropped"])   # the plugin reported it
        # its own plugin not there: the first answer lets them go
        self.state.eddb2.update(asked=False, yield_to=None, wait_from=time.time())
        self.state.upload_session = Session({("GET", E.STATUS_PATH): Resp(200, {"programs": []})})
        asyncio.run(self.state.eddb2_status(KEY))
        self.assertTrue(self.state.upload_on("eddb2"))
        self.assertTrue(self.state.eddb2_live_wanted())
        # an unreachable status does not hold them either
        self.state.eddb2.update(asked=False, wait_from=time.time())
        self.state.upload_session = types.SimpleNamespace(get=lambda url, **kw: (_ for _ in ()).throw(ConnectionError("down")))
        asyncio.run(self.state.eddb2_status(KEY))
        self.assertTrue(self.state.upload_on("eddb2"))

    def test_the_check_and_the_status_in_one_round(self):
        """Fable round 14: the first status waited a round (5 s) after the version check."""
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        self.state.upload_session = s = Session({("GET", E.CHECK_PATH): Resp(200, {"supported": True}),
                                                 ("GET", E.STATUS_PATH): Resp(200, {"programs": []})})

        async def go():
            self.state.eddb2_wake = asyncio.Event()
            t = asyncio.get_running_loop().create_task(self.state.watch_eddb2())
            await asyncio.sleep(0.2)
            t.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await t
        asyncio.run(go())
        self.assertEqual([c[1] for c in s.calls][:2], [E.CHECK_PATH, E.STATUS_PATH])
        self.assertTrue(self.state.eddb2["asked"])

    def test_a_version_hold_is_said_once(self):
        """Fable round 14: a 426, its rows' outcome and the hourly check said one hold three times, in three wordings."""
        self.state.set_eddb2({"api_key": KEY})
        self.live_login()
        self.state.set_upload("eddb2", True)
        self.play(jump(self.stamp(60)))
        rows = U.due(self.db, "eddb2", time.time())
        self.state.upload_session = Session({("POST", E.EVENTS_PATH): Resp(426, {"error": "update"}),
                                             ("GET", E.CHECK_PATH): Resp(200, {"supported": False, "latest": "3"})})
        got = asyncio.run(self.state.eddb2_send(rows))
        self.state.upload_report("eddb2", {"results": got, "error": None, "at": time.time()})
        asyncio.run(self.state.eddb2_check())
        said = [m["text"] for m in self.j.moments if m["kind"] == "upload_held"]
        self.assertEqual(len(said), 1, said)
        self.assertIn("update Outrider (to 3 or later)", self.state.uploads_summary()["eddb2"]["held"])
        card = [n for n in self.state.notices.active() if n["key"] == "upload_held:eddb2"]
        self.assertIn("(to 3 or later)", card[0]["text"])
        self.assertFalse(self.state.upload_on("eddb2"))

    def test_the_version_check(self):
        self.state.upload_cfg["eddb2"]["enabled"] = True
        self.state.upload_session = Session({("GET", E.CHECK_PATH): [
            Resp(200, {"supported": False, "app": "ED-Outrider", "version": "1", "minimum": "2", "latest": "3", "url": ""}),
            Resp(200, {"supported": True})]})
        self.assertIs(asyncio.run(self.state.eddb2_check()), False)
        self.assertFalse(self.state.upload_on("eddb2"))
        self.assertIn("update Outrider (to 3 or later)", self.state.uploads_summary()["eddb2"]["held"])
        self.assertFalse(self.state.eddb2_live_wanted())
        self.assertIs(asyncio.run(self.state.eddb2_check()), True)    # taken again: the hold goes
        self.assertTrue(self.state.upload_on("eddb2"))
        self.assertNotIn("Authorization", self.state.upload_session.calls[0][2].get("headers") or {})   # no key sent

    def slot(self):
        rc = ed_outrider.meta_get(self.db, "riches") or {}
        return rc, [r.get("station") for r in self.j.riches_route(rc)] if rc else []

    def test_flight_plans(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        active = ("GET", E.PLAN_PATH.format(id="active"))
        self.state.upload_session = Session({active: Resp(200, {"plan": plan()}, {"ETag": '"v1"'})})
        self.assertEqual(asyncio.run(self.state.eddb2_plan_sync(KEY)), "load")
        rc, stations = self.slot()
        self.assertEqual((rc["kind"], rc["eddb2"]["plan"], rc["options"]["source"]), ("trade", "p-1", "eddb2"))
        self.assertEqual(stations, ["Alpha Port", "Beta Hub", "Gamma Dock"])
        self.assertEqual(self.state.uploads_summary()["eddb2"]["plan"], "p-1")
        # the same plan again (its progress moved on the site): left as it is, Outrider's own progress kept
        self.state.upload_session = s = Session({active: Resp(200, {"plan": plan(next_stop=1)})})
        self.state.eddb2["etag"] = '"v1"'
        self.assertEqual(asyncio.run(self.state.eddb2_plan_sync(KEY)), "same")
        self.assertEqual(s.calls[0][2]["headers"]["If-None-Match"], '"v1"')
        self.assertEqual(self.slot()[0]["id"], rc["id"])
        # stopped on the site: the route goes
        self.state.upload_session = Session({active: Resp(200, {"plan": None}),
                                             ("GET", E.PLAN_PATH.format(id="p-1")): Resp(200, {"plan": plan(status="stopped")})})
        self.assertEqual(asyncio.run(self.state.eddb2_plan_sync(KEY)), "cleared")
        self.assertEqual(self.slot(), ({}, []))

    def test_a_plan_done_on_the_site_stays(self):
        self.state.set_eddb2({"api_key": KEY})
        asyncio.run(self.state.eddb2_take_plan(plan(), KEY))
        self.state.upload_session = Session({("GET", E.PLAN_PATH.format(id="p-1")): Resp(200, {"plan": plan(status="done")})})
        self.assertEqual(asyncio.run(self.state.eddb2_take_plan(None, KEY)), "none")
        self.assertEqual(self.slot()[0]["eddb2"]["plan"], "p-1")

    def test_a_plan_offered_while_your_route_is_there(self):
        self.state.riches_store([{"system": "Sys X", "id64": 5, "x": 0, "y": 0, "z": 0, "jumps": 1, "bodies": []}] * 2,
                                {"kind": "exo", "options": {}})
        got = asyncio.run(self.state.eddb2_take_plan(plan(), KEY))
        self.assertEqual(got, "offer")
        self.assertEqual(self.slot()[0]["kind"], "exo")                # yours stays until you choose
        notice = [n for n in self.state.notices.active() if n["key"] == "eddb2_plan"]
        self.assertEqual(notice[0]["action"], "eddb2:load")
        self.assertEqual(self.state.uploads_summary()["eddb2"]["offer"]["words"], "3 stops, about 3,000,000 cr")
        out, status = asyncio.run(self.state.eddb2_load_offer())
        self.assertEqual(status, 200)
        self.assertEqual(self.slot()[0]["kind"], "trade")
        self.assertFalse([n for n in self.state.notices.active() if n["key"] == "eddb2_plan"])
        self.assertEqual(asyncio.run(self.state.eddb2_load_offer())[1], 404)   # nothing waits now

    def test_an_offer_edited_on_the_site(self):
        """Fable round 14: the same plan changed on the site kept the first copy offered: its words, and Load it put
        the old stops in."""
        self.state.riches_store([{"system": "Sys X", "id64": 5, "x": 0, "y": 0, "z": 0, "jumps": 1, "bodies": []}] * 2,
                                {"kind": "exo", "options": {}})
        self.assertEqual(asyncio.run(self.state.eddb2_take_plan(plan(), KEY)), "offer")
        edited = plan(profit=9_000_000)
        edited["stops"][2] = dict(edited["stops"][2], station_name="Delta Yard")
        self.assertEqual(asyncio.run(self.state.eddb2_take_plan(edited, KEY)), "offer")
        self.assertEqual(self.state.uploads_summary()["eddb2"]["offer"]["words"], "3 stops, about 9,000,000 cr")
        notice = [n for n in self.state.notices.active() if n["key"] == "eddb2_plan"]
        self.assertIn("9,000,000", notice[0]["text"])
        self.assertEqual(asyncio.run(self.state.eddb2_load_offer())[1], 200)
        self.assertEqual(self.slot()[1], ["Alpha Port", "Beta Hub", "Delta Yard"])

    def test_a_plan_cleared_here_is_offered_not_loaded(self):
        """Fable round 14: a plan you cleared (or finished and left) came back by itself at the next restart or
        progress on the site. It is offered now; Load it takes it again."""
        self.assertEqual(asyncio.run(self.state.eddb2_take_plan(plan(), KEY)), "load")
        self.state.riches_clear()
        self.assertEqual(asyncio.run(self.state.eddb2_take_plan(plan(next_stop=1), KEY)), "offer")
        self.assertEqual(self.slot(), ({}, []))
        self.assertEqual(asyncio.run(self.state.eddb2_load_offer())[1], 200)
        self.assertEqual(self.slot()[0]["eddb2"]["plan"], "p-1")
        self.assertIsNone(ed_outrider.meta_get(self.db, "eddb2_dismissed"))
        # finished and left: the same
        rc = ed_outrider.meta_get(self.db, "riches")
        self.assertTrue(self.j.forget_finished_route("riches", dict(rc, done_ts="2026-12-22T11:00:00Z", done_id64=99),
                                                     5, "Sys X", "2026-12-22T11:10:00Z"))
        self.assertEqual(asyncio.run(self.state.eddb2_take_plan(plan(), KEY)), "offer")
        self.assertEqual(asyncio.run(self.state.eddb2_take_plan(plan("p-2"), KEY)), "load")   # a new plan loads

    def test_the_plan_is_judged_anew(self):
        """Fable round 14: the stored ETag answered 304 after Flight plans or EDDB2 off and on (the offer gone for
        good), and a failed look at an ended plan kept its route for good."""
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        self.state.eddb2["etag"] = '"v1"'
        self.state.set_eddb2({"options": {"plans": False}})
        self.assertIsNone(self.state.eddb2["etag"])
        self.state.eddb2["etag"] = '"v1"'
        self.state.set_upload("eddb2", True)
        self.assertIsNone(self.state.eddb2["etag"])
        asyncio.run(self.state.eddb2_take_plan(plan(), KEY))
        active = ("GET", E.PLAN_PATH.format(id="active"))
        self.state.upload_session = Session({active: Resp(200, {"plan": None}, {"ETag": '"v2"'}),
                                             ("GET", E.PLAN_PATH.format(id="p-1")): Resp(503)})
        self.assertEqual(asyncio.run(self.state.eddb2_plan_sync(KEY)), "unsure")
        self.assertIsNone(self.state.eddb2["etag"])                    # asked again, not answered 304
        self.assertEqual(self.slot()[0]["eddb2"]["plan"], "p-1")

    def test_a_trade_on_a_loaded_plan_counts(self):
        """Outrider's own tracker follows the plan: the market and the tonnes, as a Spansh trade route."""
        asyncio.run(self.state.eddb2_take_plan(plan(), KEY))
        rc = ed_outrider.meta_get(self.db, "riches")
        rc["at"] = 0
        ed_outrider.meta_set(self.db, "riches", rc)
        self.j.trade_progress({"event": "MarketBuy", "MarketID": 1001, "Type": "gold", "Type_Localised": "Gold", "Count": 100},
                              "2999-01-01T00:00:00Z")
        self.assertEqual(ed_outrider.meta_get(self.db, "riches")["trade"]["0"]["bought"], {"Gold": 100})

    def test_endpoints(self):
        from aiohttp.test_utils import TestClient, TestServer

        async def go():
            async with TestClient(TestServer(ed_outrider.make_app(self.state))) as c:
                out = [(await c.post("/api/uploads/eddb2", json={"api_key": KEY})).status,
                       (await c.post("/api/uploads/eddb2", json={"api_key": "x y"})).status,
                       (await c.post("/api/uploads/eddb2", json={"options": {"copy": True}})).status,
                       (await c.post("/api/uploads/eddb2", json={"what": 1})).status,
                       (await c.post("/api/uploads/eddb2/plan", json={})).status]
                j = await (await c.post("/api/uploads", json={"service": "eddb2", "on": True})).json()
                return out, j
        out, j = asyncio.run(go())
        self.assertEqual(out, [200, 400, 200, 400, 404])
        self.assertTrue(j["eddb2"]["wanted"])
        self.assertTrue(j["eddb2"]["options"]["copy"])
        self.assertNotIn(KEY, json.dumps(j))
        with open(self.state.config_path, encoding="utf-8") as f:
            text = f.read()
        self.assertRegex(text, r"\[eddb2\][^\[]*\nenabled = true")
        self.assertRegex(text, r"\[eddb2\][^\[]*\ncopy = true")

    def test_key_check_reads_only(self):
        self.state.upload_session = Session({("GET", E.STATUS_PATH): Resp(200, {"programs": [
            {"app": "eddb2-edmc", "name": "EDMC plugin", "connected": False}]})})
        out, status = asyncio.run(self.state.eddb2_key_check(KEY))
        self.assertEqual((status, out["ok"]), (200, True))
        self.assertIn("EDMC plugin", out["text"])
        self.assertEqual(asyncio.run(self.state.eddb2_key_check(KEY))[1], 429)   # one every KEY_CHECK_S
        self.assertEqual(self.state.upload_session.calls[0][0], "GET")

    # ---- review 2026-12-23 ----

    MINE = [{"system": "Sys X", "id64": 5, "x": 0, "y": 0, "z": 0, "jumps": 1, "bodies": []}] * 2

    def test_a_plan_on_its_first_hop(self):
        """An edit on the site between the first two stops: the route pointed back at the start."""
        self.j.pos = {"id64": 5, "name": "Between", "x": 0, "y": 0, "z": 0}
        asyncio.run(self.state.eddb2_take_plan(plan(next_stop=1), KEY))
        self.assertEqual(self.state.survey_summary()["next"]["name"], "Sys B")
        self.state.riches_clear()
        self.state.eddb2_load_plan(plan(), {})                         # none reached: the start
        self.assertEqual(self.state.survey_summary()["next"]["name"], "Sys A")

    def test_a_stopped_plan_leaves_your_plot(self):
        asyncio.run(self.state.eddb2_take_plan(plan(), KEY))
        self.state.upload_session = Session({})                       # deleted there: 404

        async def go():
            self.state.riches_task = t = asyncio.get_running_loop().create_task(asyncio.sleep(30))
            self.state.riches_plotting = {"state": "working"}
            got = await self.state.eddb2_take_plan(None, KEY)
            await asyncio.sleep(0)
            alive = not t.done()
            t.cancel()
            return got, alive
        self.assertEqual(asyncio.run(go()), ("cleared", True))
        self.assertEqual(self.state.riches_plotting["state"], "working")
        self.assertEqual(self.slot(), ({}, []))

    def test_your_route_landing_while_a_plan_loads(self):
        async def coords(p):
            self.state.riches_store(self.MINE, {"kind": "exo", "options": {}})
            return {}
        with unittest.mock.patch.object(self.state, "eddb2_coords", coords):
            self.assertEqual(asyncio.run(self.state.eddb2_take_plan(plan(), KEY)), "offer")
            self.assertEqual(self.slot()[0]["kind"], "exo")
            self.assertTrue(self.state.eddb2["offer"])
            self.assertEqual(asyncio.run(self.state.eddb2_load_offer())[1], 409)   # changed again under the button
            self.assertEqual(self.slot()[0]["kind"], "exo")

    def test_load_pressed_twice_or_on_an_edited_offer(self):
        self.state.riches_store(self.MINE, {"kind": "exo", "options": {}})
        asyncio.run(self.state.eddb2_take_plan(plan(), KEY))
        edited, asked = plan(), []
        edited["stops"][2] = dict(edited["stops"][2], system_name="Sys D", system_id64=111)

        async def coords(p):
            asked.append(p["stops"][2]["system_id64"])
            if len(asked) == 1:
                self.state.eddb2["offer"] = edited                     # edited on the site meanwhile
            await asyncio.sleep(0.01)
            return {s["system_id64"]: (1, 2, 3) for s in p["stops"]}

        async def go():
            return await asyncio.gather(self.state.eddb2_load_offer(), self.state.eddb2_load_offer())
        with unittest.mock.patch.object(self.state, "eddb2_coords", coords):
            self.assertEqual([s for _, s in asyncio.run(go())], [200, 200])
        self.assertIn(111, asked)
        self.assertEqual(self.db.execute("SELECT x FROM riches_route WHERE id64 = 111").fetchone()[0], 1)

    def test_switched_off_while_a_plan_loads(self):
        async def coords(p):
            self.state.upload_cfg["eddb2"]["plans"] = False
            return {}
        with unittest.mock.patch.object(self.state, "eddb2_coords", coords):
            self.assertEqual(asyncio.run(self.state.eddb2_take_plan(plan(), KEY)), "unsure")
        self.assertEqual(self.slot(), ({}, []))

    def test_switched_off_while_the_plan_is_asked_for(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        s = Session({("GET", E.PLAN_PATH.format(id="active")): Resp(200, {"plan": plan()})})
        real = s.get

        def get(url, **kw):
            self.state.upload_cfg["eddb2"]["plans"] = False
            return real(url, **kw)
        s.get = get
        self.state.upload_session = s
        self.assertEqual(asyncio.run(self.state.eddb2_plan_sync(KEY)), "unsure")
        self.assertEqual(self.slot(), ({}, []))

    def test_the_commander_playing_beside_the_journals_one(self):
        self.live_login()
        self.j.other_playing = "Alt"
        self.assertEqual([i["commander"] for i in self.state.uploads_summary()["eddb2"]["ids"]], ["Briadin", "Alt"])

    def test_a_shuttle_is_not_your_ship(self):
        opts = E.options({})
        s = types.SimpleNamespace(pending={}, now=0)
        self.assertEqual(E.build(dict(loadout("2026-12-23T10:00:00Z"), Ship="adder_taxi"), s, opts), [])
        self.assertEqual(len(E.build(loadout("2026-12-23T10:00:00Z"), s, opts)), 1)

    def test_a_round_under_way_does_not_end_the_version_hold(self):
        self.state.upload_cfg["eddb2"]["enabled"] = True
        self.state.eddb2_unsupported("EDDB2 no longer takes this version of Outrider: update Outrider")
        self.state.upload_report("eddb2", {"results": [], "error": None, "at": time.time()})
        self.state.upload_session = Session({("GET", E.CHECK_PATH): Resp(200, {"supported": True})})
        asyncio.run(self.state.eddb2_check())
        self.assertFalse([n for n in self.state.notices.active() if n["key"] == "upload_held:eddb2"])

    def test_a_slow_spansh_holds_no_plan_up(self):
        asked = []

        async def lookup(id64):
            asked.append(id64)
            await asyncio.sleep(0 if id64 == 88 else 30)
            return {"system": {"coords": {"x": 1, "y": 2, "z": 3}}}
        self.state.spansh.lookup = lookup
        t = time.monotonic()
        with unittest.mock.patch.object(E, "COORDS_S", 0.1), unittest.mock.patch.object(self.state, "locate", lambda i: None):
            self.assertEqual(asyncio.run(self.state.eddb2_coords(plan())), {88: (1, 2, 3)})
        self.assertLess(time.monotonic() - t, 5)
        self.assertEqual(sorted(asked), [77, 88, 99])

    def test_an_offers_progress_is_the_newest(self):
        self.state.riches_store(self.MINE, {"kind": "exo", "options": {}})
        loop = plan()
        loop["stops"][2] = stop("Sys A", 77, "Alpha Port", 1001, sell=good("Silver", 100, 19_000))
        asyncio.run(self.state.eddb2_take_plan(loop, KEY))
        asyncio.run(self.state.eddb2_take_plan(dict(loop, next_stop=3, docked_at_stop=2), KEY))
        self.j.pos = {"id64": 77, "name": "Sys A", "x": 0, "y": 0, "z": 0}
        self.assertEqual(asyncio.run(self.state.eddb2_load_offer())[1], 200)
        self.assertEqual((self.slot()[0]["at"], self.slot()[0]["furthest"]), (2, 2))

    def test_a_plan_look_that_fails_half_way(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        asyncio.run(self.state.eddb2_take_plan(plan(), KEY))
        active, one = ("GET", E.PLAN_PATH.format(id="active")), ("GET", E.PLAN_PATH.format(id="p-1"))
        s = Session({("GET", E.STATUS_PATH): Resp(200, {"programs": []}), active: Resp(200, {"plan": None}, {"ETag": '"v2"'}),
                     one: Resp(200, {"plan": plan(status="stopped")})})
        real, fail = s.get, [True]

        def get(url, **kw):
            if url.endswith("/p-1") and fail:
                fail.clear()
                raise asyncio.TimeoutError
            return real(url, **kw)
        s.get = get
        self.state.upload_session = s
        self.state.eddb2.update(supported=True, live={"state": "connected", "since": 0, "error": None}, plan_due=True)
        self.watch()
        self.assertTrue(self.state.eddb2["plan_due"])
        self.state.eddb2["plan_wait"] = 0
        self.watch()
        self.assertEqual(self.slot(), ({}, []))

    def test_the_version_hold_outlasts_a_key(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        self.state.eddb2["asked"] = True
        self.state.eddb2_unsupported("EDDB2 no longer takes this version of Outrider: update Outrider")
        out, status = self.state.retry_upload("eddb2")
        self.assertEqual((status, "once an hour" in out["error"]), (409, True))
        self.state.set_eddb2({"api_key": KEY + "x"})
        self.state.set_eddb2({"remove": True})
        self.assertTrue(self.state.uploads_summary()["eddb2"]["key_held"])
        self.assertTrue([n for n in self.state.notices.active() if n["key"] == "upload_held:eddb2"])
        self.state.eddb2["asked"] = True
        self.state.upload_status.clear()
        self.assertFalse(self.state.upload_on("eddb2"))                # whatever happened to the hold

    def test_a_removed_key_takes_its_hold_along(self):
        self.state.set_eddb2({"api_key": KEY})
        self.state.upload_cfg["eddb2"]["enabled"] = True
        self.state.eddb2_refused(KEY)
        self.assertTrue(self.state.uploads_summary()["eddb2"]["key_held"])
        self.state.set_eddb2({"remove": True})
        self.assertFalse(self.state.uploads_summary()["eddb2"]["key_held"])
        self.assertFalse([n for n in self.state.notices.active() if n["key"] == "upload_held:eddb2"])
        self.assertIsNone(self.state.eddb2["refused"])

    def test_a_batch_is_oldest_first(self):
        rows = [{"message": json.dumps(e)} for e in (dict(jump("2026-12-23T10:05:00Z"), event="Docked"), loadout("2026-12-23T09:00:00Z"),
                                                     jump("2026-12-23T08:00:00Z"))]
        self.assertEqual([e["event"] for e in E.request(rows, "0" * 16)["events"]], ["FSDJump", "Loadout", "Docked"])

    def live(self, once, rounds):
        """watch_eddb2_live's waits (the failures it counts) and the link's error, over `rounds` links."""
        waits, st, n = [], self.state, [0]

        async def link(gen):
            n[0] += 1
            if n[0] > rounds:
                raise asyncio.CancelledError
            return once()

        def live_wait(status, fails, retry=None):
            waits.append(fails)
            return 0
        with unittest.mock.patch.object(st, "eddb2_live_wanted", lambda: True), unittest.mock.patch.object(st, "eddb2_live_once", link), \
                unittest.mock.patch.object(E, "live_wait", live_wait), unittest.mock.patch.object(ed_outrider.random, "random", lambda: -1):
            with self.assertRaises(asyncio.CancelledError):
                asyncio.run(st.watch_eddb2_live())
        return waits, st.eddb2["live"]["error"]

    def test_a_link_closed_at_once_backs_off(self):
        self.assertEqual(self.live(lambda: 200, 4)[0], [1, 2, 3])      # the first closing is nothing

    def test_a_link_that_never_opened_was_not_silent(self):
        def silent(state):
            def once():
                self.state.eddb2_live_set(state)
                raise asyncio.TimeoutError
            return once
        self.assertEqual(self.live(silent("connecting"), 1)[1], "timeout")
        self.assertEqual(self.live(silent("connected"), 1)[1], "no ping for 45 s")


class Live(unittest.TestCase):
    """The live link against a local server speaking EDDB2's events: a copy lands on the (fake) clipboard and is
    answered, a flight-plan event asks for the plan, a refused copy is answered too."""

    def test_the_live_link(self):
        from aiohttp import ClientSession, web
        db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        j = ed_outrider.Journals(db)
        st = ed_outrider.State(db, j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        st.game_pc = True
        copied, heard = [], {}

        class Clip:
            tool = "fake"

            def copy(self, text, force=False):
                copied.append((text, force))
                return True
        st.clipboard = Clip()
        st.upload_cfg["eddb2"].update(enabled=True, copy=True)
        ed_outrider.meta_set(db, "eddb2_account", {"key": KEY, "ids": {}})
        st.eddb2.update(supported=True, asked=True)   # the version taken, the first status in
        answers = []

        async def live(request):
            heard.update(request.headers)
            r = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
            await r.prepare(request)
            for chunk in (b"event: hello\ndata: {}\n\n", b'event: copy\ndata: {"id": "c1", "text": "Shinrarta Dezhra"}\n\n',
                          b'event: copy\ndata: {"id": "c2", "text": "https://evil.example"}\n\n',
                          b'event: flight-plan\ndata: {"id": "p-1"}\n\n'):
                await r.write(chunk)
                await asyncio.sleep(0.05)
            return r

        async def copied_view(request):
            answers.append(await request.json())
            return web.json_response({"ok": True})

        async def go():
            app = web.Application()
            app.router.add_get(E.LIVE_PATH, live)
            app.router.add_post(E.COPIED_PATH, copied_view)
            runner = web.AppRunner(app)
            await runner.setup()
            site = web.TCPSite(runner, "127.0.0.1", 0)
            await site.start()
            port = site._server.sockets[0].getsockname()[1]
            st.eddb2_wake = asyncio.Event()
            with unittest.mock.patch.object(E, "BASE_URL", f"http://127.0.0.1:{port}"), unittest.mock.patch("sys.stdout"):
                async with ClientSession() as s:
                    st.upload_session = s
                    status = await st.eddb2_live_once(st.eddb2["live_gen"])
            await runner.cleanup()
            return status
        self.assertEqual(asyncio.run(go()), 200)
        self.assertEqual(heard.get("Authorization"), f"Bearer {KEY}")
        self.assertEqual((heard.get("X-Eddb2-Clipboard"), heard.get("Accept-Encoding")), ("1", "identity"))
        self.assertEqual(copied, [("Shinrarta Dezhra", True)])         # the link never reached the clipboard
        self.assertEqual(answers, [{"id": "c1", "ok": True}, {"id": "c2", "ok": False}])
        self.assertTrue(st.eddb2.get("plan_due"))                      # the plan is fetched next
        self.assertEqual(st.eddb2["last_copy"]["text"], "Shinrarta Dezhra")

    def test_the_plan_is_asked_for_when_the_link_opens(self):
        """Fable round 14: no event comes for a plan made or stopped while the link was closed (Outrider off, the
        hourly reconnect), and with the link up the minute poll does not run: the plan was never asked for."""
        from aiohttp import ClientSession, web
        db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        st = ed_outrider.State(db, ed_outrider.Journals(db), types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        st.upload_cfg["eddb2"].update(enabled=True)
        ed_outrider.meta_set(db, "eddb2_account", {"key": KEY, "ids": {}})
        st.eddb2.update(supported=True, asked=True)

        async def live(request):
            r = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
            await r.prepare(request)
            await r.write(b"event: hello\ndata: {}\n\n")
            return r

        async def go():
            app = web.Application()
            app.router.add_get(E.LIVE_PATH, live)
            runner = web.AppRunner(app)
            await runner.setup()
            site = web.TCPSite(runner, "127.0.0.1", 0)
            await site.start()
            port = site._server.sockets[0].getsockname()[1]
            st.eddb2_wake = asyncio.Event()
            with unittest.mock.patch.object(E, "BASE_URL", f"http://127.0.0.1:{port}"), unittest.mock.patch("sys.stdout"):
                async with ClientSession() as s:
                    st.upload_session = s
                    status = await st.eddb2_live_once(st.eddb2["live_gen"])
            await runner.cleanup()
            return status
        self.assertEqual(asyncio.run(go()), 200)
        self.assertTrue(st.eddb2.get("plan_due"))
        self.assertTrue(st.eddb2_wake.is_set())

    def test_too_many_links_keeps_its_retry_after(self):
        """EDDB2 refuses a sixth link on an account with a 429 and Retry-After: the link keeps the wait for its loop
        (outrider.eddb2.live_wait), and a later answer without one forgets it."""
        from aiohttp import ClientSession, web
        db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        st = ed_outrider.State(db, ed_outrider.Journals(db), types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        st.upload_cfg["eddb2"].update(enabled=True)
        ed_outrider.meta_set(db, "eddb2_account", {"key": KEY, "ids": {}})
        st.eddb2["supported"] = True
        answers = [web.json_response({"error": "too many"}, status=429, headers={"Retry-After": "120"}),
                   web.json_response({"error": "oops"}, status=500)]

        async def live(request):
            return answers.pop(0)

        async def go():
            app = web.Application()
            app.router.add_get(E.LIVE_PATH, live)
            runner = web.AppRunner(app)
            await runner.setup()
            site = web.TCPSite(runner, "127.0.0.1", 0)
            await site.start()
            port = site._server.sockets[0].getsockname()[1]
            out = []
            with unittest.mock.patch.object(E, "BASE_URL", f"http://127.0.0.1:{port}"), unittest.mock.patch("sys.stdout"):
                async with ClientSession() as s:
                    st.upload_session = s
                    for _ in range(2):
                        out.append((await st.eddb2_live_once(st.eddb2["live_gen"]), st.eddb2.get("live_retry")))
            await runner.cleanup()
            return out
        self.assertEqual(asyncio.run(go()), [(429, "120"), (500, None)])

    def test_copies_off_or_no_clipboard(self):
        db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        st = ed_outrider.State(db, ed_outrider.Journals(db), types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        st.game_pc = True
        st.clipboard = types.SimpleNamespace(tool="fake")
        self.assertFalse(st.eddb2_can_copy())                          # the switch is off by default
        st.upload_cfg["eddb2"]["copy"] = True
        self.assertTrue(st.eddb2_can_copy())
        st.game_pc = False                                             # a server away from the game PC: never
        self.assertFalse(st.eddb2_can_copy())


if __name__ == "__main__":
    unittest.main()
