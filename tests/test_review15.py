"""The fixes from the whole-codebase review of 2026-12-23 (round 15), one class per batch; #N is the review's number."""
import argparse
import asyncio
import contextlib
import io
import json
import logging
import math
import os
import shutil
import socket
import sqlite3
import ssl
import sys
import tempfile
import threading
import time
import types
import unittest
import unittest.mock

from support import ed_outrider  # also puts the repository root on sys.path

import outrider.ask  # noqa: E402
import outrider.auth  # noqa: E402
import outrider.cargo  # noqa: E402
import outrider.checklist  # noqa: E402
import outrider.health  # noqa: E402
import outrider.honk  # noqa: E402
import outrider.inara  # noqa: E402
import outrider.log  # noqa: E402
import outrider.materials  # noqa: E402
import outrider.orbits  # noqa: E402
import outrider.overlay_runner  # noqa: E402
import outrider.overlay_tracking  # noqa: E402
import outrider.pronounce  # noqa: E402
import outrider.rail  # noqa: E402
import outrider.readclient  # noqa: E402
import outrider.screenshots  # noqa: E402
import outrider.serverlog  # noqa: E402
import outrider.service  # noqa: E402
import outrider.speech  # noqa: E402
import outrider.target  # noqa: E402
import outrider.tts  # noqa: E402
import outrider.unsold  # noqa: E402
import test_backfill  # noqa: E402
import test_devices  # noqa: E402
import test_edsm_import  # noqa: E402
import test_inara  # noqa: E402
import test_mining  # noqa: E402
import test_nearby_around  # noqa: E402
import test_pins  # noqa: E402
import test_screenshots  # noqa: E402
from test_cargo import trade_answer  # noqa: E402
from test_settings import TempConfig  # noqa: E402

LOG = logging.getLogger("review15")


def only_own(cls):
    """A class on another module's setUp: that module's tests are not run again here."""
    for n in dir(cls):
        if n.startswith("test_") and n not in vars(cls):
            setattr(cls, n, None)
    return cls


class Config(TempConfig):
    """Batch 1: security, config and startup."""

    def read(self):
        with open(self.path, encoding="utf-8") as f:
            return f.read()

    def test_no_backup_where_the_page_serves_it(self):
        """#4: a backup zip in static/ could be downloaded, with every key in it."""
        before = self.read()
        static = ed_outrider.STATIC_DIR
        link = os.path.join(self.tmp, "link")
        os.symlink(static, link)
        for key in ("backup_dir", "db"):
            for v in ("static", "static/x", "./static/../static", static, link, os.path.join(ed_outrider.FONT_DIR, "b")):
                out, status = self.state.config_save({"server": {key: v}})
                self.assertEqual((status, "folder the page serves" in out["error"]), (400, True), (key, v))
        self.assertEqual(self.read(), before)
        self.assertEqual(self.state.config_save({"server": {"backup_dir": os.path.join(self.tmp, "static")}})[1], 200)
        # the same folder by a spelling the text does not show (a long-path name on Windows, a disk that ignores case)
        other = os.path.join(self.tmp, "Static")
        os.makedirs(os.path.join(other, "x"))
        real = os.path.samefile
        with unittest.mock.patch("os.path.samefile", lambda a, b: True if (a, b) == (other, static) else real(a, b)):
            self.assertTrue(ed_outrider.served_folder(os.path.join(other, "x", "not yet")))
        self.assertFalse(ed_outrider.served_folder(os.path.join(other, "x")))
        # written by hand: the default folder is used, and a line says so
        args = argparse.Namespace(journals=None, legacy=None, host=None, port=None, radius=None, db=None)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            st = ed_outrider.settings_from({"server": {"backup_dir": "static"}}, args)
        self.assertEqual(st["backup_dir"], os.path.join(ed_outrider.SCRIPT_DIR, ed_outrider.BACKUP_DIR))
        self.assertIn("[server] backup_dir", err.getvalue())

    def test_a_new_address_needs_its_secret_again(self):
        """#5: the stored key went to whatever address Settings was given."""
        save = self.state.config_save
        self.assertEqual(save({"assistant": {"base_url": "https://ai.example/v1", "api_key": "sk-1"},
                               "mcp": {"url": "http://pc.lan:8025", "password": "pw"}})[1], 200)
        before = self.read()
        for sec, key, v in (("assistant", "base_url", "http://evil.example/v1"), ("assistant", "base_url", "https://ai.example:99/v1"),
                            ("mcp", "url", "http://evil.example:8025")):
            out, status = save({sec: {key: v}})
            self.assertEqual((status, "again" in out["error"]), (400, True), v)
        self.assertEqual(self.read(), before)
        self.assertEqual(save({"assistant": {"base_url": "https://AI.example:443/v2"}})[1], 200)   # the same place
        self.assertEqual(save({"assistant": {"base_url": "http://other.example/v1", "api_key": "sk-2"}})[1], 200)
        self.assertEqual(save({"assistant": {"base_url": "", "api_key": "sk-3"}})[1], 200)
        for v in ("https://evil.example:+443/v1", "https://evil.example: 443/v1"):   # aiohttp reads these
            self.assertEqual(save({"assistant": {"base_url": v}})[1], 400, v)
        self.assertEqual(save({"mcp": {"password": ""}})[1], 200)
        self.assertEqual(save({"mcp": {"url": "http://new.example:8025"}})[1], 200)   # no secret to send

    def test_a_saved_radius_beats_the_older_pick(self):
        """#13: the Where tile's pick won over [server] radius for ever."""
        ed_outrider.meta_set(self.db, "radius_choice", 30.0)
        self.state.config_save({"server": {"sights_range": 400}})
        self.assertEqual(ed_outrider.meta_get(self.db, "radius_choice"), 30.0)
        self.assertEqual(self.state.config_save({"server": {"radius": 20}})[1], 200)
        self.assertIsNone(ed_outrider.meta_get(self.db, "radius_choice"))

    def test_unsold_export_without_journals(self):
        """#61: 500 where every other export answers an empty table."""
        with unittest.mock.patch.object(ed_outrider, "LIVE_DIRS", []), unittest.mock.patch.object(ed_outrider, "LEGACY_DIRS", []):
            cols, rows = self.state.export_rows("unsold")
        self.assertEqual((bool(cols), rows), (True, []))


    def test_static_never_gives_a_backup(self):
        """#4: a zip an older setting wrote into static/ is not served either."""
        async def go(c):
            return [(await c.get("/static/" + n)).status for n in ("page.css", "x.zip", "x.SQLITE", "x.toml.bak", "x%2Ezip")]
        with unittest.mock.patch.object(ed_outrider, "STATIC_DIR", os.path.join(self.tmp, "s")):
            os.makedirs(os.path.join(self.tmp, "s"))
            for n in ("page.css", "x.zip", "x.SQLITE", "x.toml.bak"):
                with open(os.path.join(self.tmp, "s", n), "w") as f:
                    f.write("x")
            self.assertEqual(self.client(go), [200, 404, 404, 404, 404])


class Startup(unittest.TestCase):
    """Batch 1: security, config and startup."""

    def test_a_password_no_text_can_hold(self):
        """#160: a lone surrogate raised, so the attempt was a 500 and not counted."""
        self.assertFalse(outrider.auth.password_ok("\ud800", "secret"))
        self.assertTrue(outrider.auth.password_ok("sécret", "sécret"))

    def test_a_broken_header_line_is_a_file_problem(self):
        """#26: csv.Error on the header was a 500."""
        for text in ("x" * 200000 + "\nfoo", 'id64,name,x,y,z,"note\n' + "a,b,c\n" * 40000):
            with self.assertRaisesRegex(ValueError, "not a CSV file Outrider can read"):
                ed_outrider.parse_bookmarks(text)

    def test_loopback_beside_one_address(self):
        """#149: the MCP bridge asks 127.0.0.1; without the overlay nothing listened there."""
        async def go():
            runner = ed_outrider.web.AppRunner(ed_outrider.web.Application())
            await runner.setup()
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            try:
                await ed_outrider.listen_loopback(runner, "127.0.0.1", port, False)
                none = len(runner.sites)
                await ed_outrider.listen_loopback(runner, "192.168.1.20", port, False)
                one = len(runner.sites)
                other = ed_outrider.web.AppRunner(ed_outrider.web.Application())
                await other.setup()
                with contextlib.redirect_stderr(io.StringIO()) as err:   # taken: said, never a failed start
                    await ed_outrider.listen_loopback(other, "192.168.1.20", port, False)
                await other.cleanup()
                return none, one, err.getvalue()
            finally:
                await runner.cleanup()
        none, one, said = asyncio.run(go())
        self.assertEqual((none, one), (0, 1))
        self.assertIn("cannot listen on 127.0.0.1", said)

    def test_home_in_the_services_database(self):
        """#67: --db=~/x named <cwd>/~/x in the service."""
        args = argparse.Namespace(config=ed_outrider.CONFIG_PATH, db="~/od/x.sqlite", host=None, port=None, radius=None,
                                  journals=None, legacy=None)
        self.assertEqual(ed_outrider.service_args(args), ["--db", os.path.expanduser("~/od/x.sqlite")])

    def test_a_database_you_may_not_open_is_not_damaged(self):
        """#66: a folder without the right to write was "damaged", with a restore command."""
        def words(code, text="x"):
            e = sqlite3.OperationalError(text)
            e.sqlite_errorcode = code
            return ed_outrider.db_open_words("/d/x.sqlite", e, "RESTORE")
        for code in (sqlite3.SQLITE_CANTOPEN, sqlite3.SQLITE_READONLY, sqlite3.SQLITE_FULL, sqlite3.SQLITE_BUSY,
                     sqlite3.SQLITE_READONLY | (4 << 8)):
            self.assertNotIn("RESTORE", words(code), code)
        self.assertIn("RESTORE", words(sqlite3.SQLITE_NOTADB))
        self.assertIn("RESTORE", ed_outrider.db_open_words("x", sqlite3.DatabaseError("file is not a database"), "RESTORE"))
        with self.assertRaises(sqlite3.OperationalError) as e:
            sqlite3.connect("/nonexistent-folder/x.sqlite").execute("SELECT 1")
        self.assertNotIn("RESTORE", ed_outrider.db_open_words("x", e.exception, "RESTORE"))

    def test_no_console(self):
        """#10: pythonw has no stdout; main()'s first line raised."""
        ran = []
        with unittest.mock.patch.object(sys, "stdout", None), unittest.mock.patch.object(sys, "stderr", None), \
                unittest.mock.patch.object(ed_outrider, "main_with", lambda args, serving: ran.append(serving)):
            ed_outrider.main([])
        self.assertEqual(ran, [True])

    def test_journal_stream_is_compared(self):
        """#64: a desktop terminal inherits JOURNAL_STREAM and lost its times."""
        st = os.fstat(0)
        f = types.SimpleNamespace(fileno=lambda: 0)
        self.assertTrue(ed_outrider.to_systemd_journal(f, {"JOURNAL_STREAM": f"{st.st_dev}:{st.st_ino}"}))
        self.assertFalse(ed_outrider.to_systemd_journal(f, {"JOURNAL_STREAM": "10:306781144"}))
        self.assertFalse(ed_outrider.to_systemd_journal(f, {}))
        self.assertFalse(ed_outrider.to_systemd_journal(None, {"JOURNAL_STREAM": "1:1"}))
        self.assertFalse(ed_outrider.to_systemd_journal(io.StringIO(), {"JOURNAL_STREAM": "1:1"}))


def ev(ts, name, **kw):
    return dict({"timestamp": ts, "event": name}, **kw)


class Reading(unittest.TestCase):
    """Batch 2: reading the journals."""

    def setUp(self):
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def go(self, *events):
        for e in events:
            self.j.handle(e)

    def write(self, name, *events):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8", newline="") as f:
            f.writelines(json.dumps(e, separators=(",", ":"), ensure_ascii=False) + "\r\n" for e in events)

    def test_was_footfalled_from_the_first_scan_that_says(self):
        """#27: a body scanned before the game wrote WasFootfalled stayed unknown for ever: no x5."""
        def scan(ts, **kw):
            return ev(ts, "Scan", ScanType="Detailed", StarSystem="S", SystemAddress=9, BodyID=4, BodyName="S 4", Landable=True,
                      PlanetClass="Icy body", DistanceFromArrivalLS=900.0, WasDiscovered=False, WasMapped=False, **kw)
        row = lambda: tuple(self.db.execute("SELECT was_footfalled, bio_x5, first_ts FROM own_firsts WHERE system=9 AND body_id=4").fetchone())
        self.go(scan("2023-01-01T00:00:00Z"))
        self.assertEqual(row(), (None, None, "2023-01-01T00:00:00Z"))
        self.go(scan("2024-01-01T00:00:00Z", WasFootfalled=True))    # it may be you who walked there: still not known
        self.assertEqual(row()[:2], (None, None))
        self.go(scan("2026-01-01T00:00:00Z", WasFootfalled=False))
        self.assertEqual(row(), (0, 1, "2023-01-01T00:00:00Z"))
        self.go(scan("2026-02-01T00:00:00Z", WasFootfalled=True))    # after your own landing
        self.assertEqual(row()[:2], (0, 1))
        self.go(scan("2022-01-01T00:00:00Z"))                        # an older line without the field takes nothing away
        self.assertEqual(row(), (0, 1, "2022-01-01T00:00:00Z"))
        self.db.execute("DELETE FROM own_firsts")
        self.go(scan("2025-01-01T00:00:00Z", WasFootfalled=True))
        self.assertEqual(row()[:2], (1, 0))
        self.go(scan("2023-01-01T00:00:00Z"))                        # your first scan, read late: that True may be you
        self.assertEqual(row()[:2], (None, None))

    def test_a_plain_flight_suit_is_no_ship(self):
        """#14: a login on foot in a flight suit was a ship named Flight Suit."""
        for k in ("FlightSuit", "flightsuit", "ExplorationSuit_Class1", "UtilitySuit_Class5"):
            self.assertTrue(ed_outrider.not_a_ship(k), k)
        self.assertFalse(ed_outrider.not_a_ship("explorer_nx"))

    def test_an_older_mining_stint_is_kept(self):
        """#22: with a stint open, a legacy folder's stints were thrown away."""
        def drop(ts, ring):
            return ev(ts, "SupercruiseExit", StarSystem="S", SystemAddress=9, Body=ring, BodyID=5, BodyType="PlanetaryRing")
        refined = lambda ts: ev(ts, "MiningRefined", Type="$platinum_name;", Type_Localised="Platinum")
        self.go(drop("2026-01-01T00:00:00Z", "S 1 A Ring"), refined("2026-01-01T00:05:00Z"))
        self.go(drop("2025-01-01T00:00:00Z", "S 2 A Ring"), refined("2025-01-01T00:05:00Z"), refined("2025-01-01T00:06:00Z"),
                ev("2025-01-01T00:10:00Z", "SupercruiseEntry", StarSystem="S", SystemAddress=9))
        self.go(drop("2025-02-01T00:00:00Z", "S 3 A Ring"), refined("2025-02-01T00:05:00Z"))   # the folder ends in the ring
        self.go(drop("2025-03-01T00:00:00Z", "S 4 A Ring"))                                      # nothing mined
        self.j.close_old_stints()                                                                 # what scan_dir ends with
        self.go(refined("2026-01-01T00:07:00Z"))                                                  # yours goes on
        out = {h["ring"]: (h["tons"], h["open"]) for h in self.state.mining_hotspots()["hotspots"]}
        self.assertEqual(out, {"1 A Ring": (2, True), "2 A Ring": (2, False), "3 A Ring": (1, False)})
        self.assertEqual([tuple(r) for r in self.db.execute("SELECT open, count(*) FROM mining_stints GROUP BY open")], [(0, 2), (1, 1)])
        self.write("Journal.2024-01-01T100000.01.log", drop("2024-01-01T10:00:00Z", "S 5 A Ring"), refined("2024-01-01T10:05:00Z"))
        self.j.scan_dir(self.dir)
        self.assertEqual(tuple(self.db.execute("SELECT open, end_ts FROM mining_stints ORDER BY start_ts").fetchone()), (0, "2024-01-01T10:05:00Z"))

    def test_one_system_sold_is_the_last_sale(self):
        """#17: SellExplorationData (one system sold on its own) was not the last sale."""
        self.go(ev("2026-01-01T00:00:00Z", "SellExplorationData", Systems=["A"], Discovered=[], BaseValue=900, Bonus=100, TotalEarnings=1000))
        self.assertEqual({k: self.j.last_sale[k] for k in ("ts", "carto", "systems")},
                         {"ts": "2026-01-01T00:00:00Z", "carto": 1000, "systems": 1})

    def test_the_green_lights_count_starports_only(self):
        """#20: a carrier's grant or a chat test used up the first "with the green lights"."""
        now = lambda k: ed_outrider.iso_ts(time.time() + k)
        self.go(ev(now(-9), "DockingGranted", LandingPad=7, StationName="G0X-85Z", StationType="FleetCarrier"),
                ev(now(-8), "SendText", To="local", Message="!sppad 34", Sent=True),
                ev(now(-7), "DockingGranted", LandingPad=34, StationName="Jameson Memorial", StationType="Orbis"))
        self.state.docking_release(time.time() + 60)
        said = [m["say_where"] for m in self.j.moments if m["kind"] == "docking" and m["what"] == "granted"]
        self.assertTrue(said[-1].startswith("With the green"), said)

    def test_a_shuttle_out_and_back_keeps_the_dock(self):
        """#24: back by Apex at the station your ship stands at, Outrider said you were not docked."""
        dock = lambda ts, m, **kw: ev(ts, "Docked", StationName=f"St {m}", StationType="Orbis", MarketID=m, StarSystem="S",
                                      SystemAddress=9, StationServices=["exploration"], **kw)
        leave = lambda ts, m, **kw: ev(ts, "Undocked", StationName=f"St {m}", MarketID=m, **kw)
        self.go(dock("2026-01-01T00:00:00Z", 1))
        first = dict(self.j.docked)
        self.go(leave("2026-01-01T00:10:00Z", 1, Taxi=True))
        self.assertIsNone(self.j.docked)
        self.go(dock("2026-01-01T00:20:00Z", 2, Taxi=True))
        self.assertIsNone(self.j.docked)
        self.assertEqual(ed_outrider.Journals(self.db).docked_ship, first)   # through a restart
        self.go(dock("2020-01-01T00:00:00Z", 9))                              # an old folder read meanwhile
        self.go(leave("2026-01-01T00:30:00Z", 2, Taxi=True), dock("2026-01-01T00:40:00Z", 1, Taxi=True))
        self.assertEqual((self.j.docked, self.j.cargo_dock), (first, 1))
        self.go(leave("2026-01-01T01:00:00Z", 1))                             # your own ship leaves: it stands there no more
        self.assertEqual((self.j.docked, self.j.docked_ship), (None, None))
        self.go(dock("2026-01-01T01:10:00Z", 1, Taxi=True))
        self.assertIsNone(self.j.docked)

    def test_the_srv_left_on_foot_is_still_yours(self):
        """#31: out of the SRV on foot, into the ship and back: the SRV's kind was forgotten."""
        now = time.time()
        at = lambda k: ed_outrider.iso_ts(now + k)
        self.go(ev(at(-600), "LaunchSRV", SRVType="mev_rhino", SRVType_Localised="SRV Rhino", ID=54, PlayerControlled=True))
        self.j.status_json = {"live": True, "flags": ed_outrider.FLAG_IN_MAIN_SHIP, "flags2": 0, "ts": at(-300)}
        self.state.watch_surface(now)
        self.assertIsNone(self.j.vehicle)
        self.go(ev(at(-200), "Embark", SRV=False, Taxi=False, Multicrew=False, ID=1))
        self.assertIsNone(self.j.vehicle)
        self.go(ev(at(-100), "Embark", SRV=True, Taxi=False, Multicrew=False, ID=54))
        self.assertEqual(self.j.vehicle["srv_type"], "mev_rhino")
        self.assertIsNone(self.j.vehicle_parked)
        self.go(ev(at(-50), "DockSRV", SRVType="mev_rhino", ID=54), ev(at(-40), "Embark", SRV=True, ID=54))
        self.assertIsNone(self.j.vehicle)

    def loadout(self, ts, r0, on=True, fsd="int_hyperdrive_overcharge_size5_class5", unladen=400.0):
        return ev(ts, "Loadout", Ship="mandalay", ShipID=32, UnladenMass=unladen, MaxJumpRange=r0, FuelCapacity={"Main": 32.0, "Reserve": 0.5},
                  Modules=[{"Slot": "FrameShiftDrive", "Item": fsd}, {"Slot": "Slot03_Size5", "Item": "int_guardianfsdbooster_size5", "On": on}])

    def test_an_outfitting_loadout_without_its_booster(self):
        """#177: the live jump range was the booster's 10.5 ly short after a visit to outfitting."""
        opt, max_fuel, mult = ed_outrider.outrider.fsd.FSD_DATA["int_hyperdrive_overcharge_size5_class5"][:3]
        power = ed_outrider.outrider.fsd.fsd_power({"fsd": "int_hyperdrive_overcharge_size5_class5", "fsd_size": 5})
        bare = round(opt / (400 + max_fuel) * (max_fuel / mult) ** (1 / power), 3)
        for n, (r0, on, want, ly) in enumerate(((bare, True, bare + 10.5, 10.5), (bare + 10.5, True, bare + 10.5, 10.5), (bare, False, bare, 0))):
            self.go(self.loadout(f"2026-01-0{n + 1}T00:00:00Z", r0, on))
            self.assertAlmostEqual(self.j.jump_range["ly"], want, 2)
            self.assertAlmostEqual(self.j.ship["max_range"], want, 2)
            self.assertEqual(self.j.ship["booster_ly"], ly)
        self.go(self.loadout("2026-01-05T00:00:00Z", 60.0, on=False, fsd="int_hyperdrive_new_size5_class5"))
        self.assertEqual((self.j.ship["max_range"], self.j.ship["booster_ly"]), (60.0, 0))   # a drive no table knows

    def test_a_shuttles_fuel_is_not_yours(self):
        """#25: Status.json's fuel in a shuttle or another commander's ship was taken for your ship's."""
        st = {"timestamp": "2026-01-01T00:00:00Z", "Flags": 1 << 24, "Flags2": 0, "Fuel": {"FuelMain": 30.0, "FuelReservoir": 0.6}, "Cargo": 12}
        mine = self.j.status_reading(st, None)
        for flags2, away in ((2, "shuttle"), (4, "another commander's ship")):
            r = self.j.status_reading(dict(st, Flags2=flags2, Fuel={"FuelMain": 2.0, "FuelReservoir": 0.1}, Cargo=0), mine)
            self.assertEqual((r["away"], r["fuel_main"], r["cargo"]), (away, 30.0, 12))

    def test_trades_of_an_earlier_visit_do_not_count(self):
        """#6: a re-read counted an earlier visit's trades towards the route plotted later, or a later stop's."""
        rows = outrider.cargo.trade_rows(trade_answer()["result"])[:2]
        rows += [dict(r) for r in rows]                              # a loop: the third stop is the first station again
        ts = lambda k: ed_outrider.iso_ts(time.time() + k)
        jump = lambda k, r: ev(ts(k), "FSDJump", StarSystem=r["system"], SystemAddress=r["id64"], StarPos=[0, 0, 0])
        def buy(k, r, n, line):
            self.j.line_source = f"Journal.x.log:{line}"
            self.go(ev(ts(k), "MarketBuy", MarketID=r["market_id"], Type="biowaste", Type_Localised="Biowaste", Count=n, BuyPrice=1))
        self.go(jump(-100, rows[0]))
        self.state.riches_store(rows, {"options": {}, "kind": "trade"})
        meta = lambda: ed_outrider.meta_get(self.db, "riches")
        buy(-90, rows[0], 400, 1)
        self.assertEqual(list(meta()["trade"]), ["0"])
        self.go(jump(-80, rows[1]), jump(-70, rows[2]))
        self.assertEqual(meta()["at"], 2)
        buy(-90, rows[0], 400, 1)                                     # the journals read again
        buy(-90, rows[0], 30, 0)
        self.assertEqual(list(meta()["trade"]), ["0"])
        buy(-60, rows[2], 30, 9)
        buy(-60, rows[2], 30, 9)
        self.assertEqual(list(meta()["trade"]), ["0", "2"])
        self.assertEqual(self.state.riches_view()["route"]["systems"][2]["buy"][0]["traded"], 30)

    def test_another_commanders_dock_goes_with_the_filter(self):
        """#16: after the filter changed, the commander followed was docked where the other one had been."""
        self.go(ev("2026-01-02T00:00:00Z", "Docked", StationName="Theirs", StationType="Orbis", MarketID=1, StarSystem="S", SystemAddress=9))
        ed_outrider.reset_journal_data(self.db)
        self.assertIsNotNone(ed_outrider.Journals(self.db).docked)      # the same commander's re-read keeps it
        ed_outrider.forget_last_played(self.db)
        j = ed_outrider.Journals(self.db)
        self.assertEqual((j.docked, j.last_play_ts), (None, None))
        with open(ed_outrider.__file__, encoding="utf-8") as f:
            self.assertRegex(f.read(), r"if filter_changed:\n +forget_last_played\(db\)")

    def test_a_game_just_started_is_still_the_other_commanders(self):
        """#18: with only a Fileheader written, the other commander's NavRoute and Cargo were taken as yours."""
        self.write("Journal.2026-10-01T100000.01.log", ev("2026-10-01T10:00:00Z", "Fileheader", part=1), ev("2026-10-01T10:00:01Z", "Commander", FID="F1", Name="Alpha"))
        self.write("Journal.2026-10-02T100000.01.log", ev("2026-10-02T10:00:00Z", "Fileheader", part=1), ev("2026-10-02T10:00:01Z", "Commander", FID="F2", Name="Beta"))
        self.write("Journal.2026-10-03T100000.01.log", ev("2026-10-03T10:00:00Z", "Fileheader", part=1))
        self.j.commander_filter = "Alpha"
        self.j.scan_dir(self.dir, upload="catchup")
        self.assertEqual(self.j.other_playing, "Beta")
        self.write("Journal.2026-10-03T100000.01.log", ev("2026-10-03T10:00:00Z", "Fileheader", part=1), ev("2026-10-03T10:00:01Z", "Commander", FID="F1", Name="Alpha"))
        self.j.scan_dir(self.dir, upload="catchup")
        self.assertIsNone(self.j.other_playing)

    def test_the_log(self):
        """#186, #188, #185: a recalled ship's landing with no place, a codex entry at a stellar phenomenon, a search in capitals."""
        self.assertEqual(outrider.log.LOG_FORMAT["Touchdown"](ev("t", "Touchdown", Body="S 1", StarSystem="S", PlayerControlled=False)), "Touched down on 1")
        self.assertIn("1.0000, 2.0000", outrider.log.LOG_FORMAT["Touchdown"](ev("t", "Touchdown", Body="S 1", StarSystem="S", Latitude=1.0, Longitude=2.0)))
        self.write("Journal.2026-10-01T100000.01.log",
                   ev("2026-10-01T10:00:00Z", "CodexEntry", Name="$Codex_Ent_L_Cry_Name;", Name_Localised="Crystals", System="S", SystemAddress=9,
                      NearestDestination="$Fixed_Event_Life_Cloud;", Category="$Codex_Category_Biology;"),
                   ev("2026-10-01T10:01:00Z", "ReceiveText", From="\u00c9ric", Message="ALL\u00d4", Channel="local"))
        read = lambda **kw: outrider.log.read_log([self.dir], days=3650, now=ed_outrider.ts_seconds("2026-10-04T00:00:00Z"), **kw)["rows"]
        [codex] = [r for r in read() if r["event"] == "CodexEntry"]
        self.assertNotEqual(codex["cat"], "phenomena")
        self.assertIn("Crystals", codex["summary"])
        self.assertEqual(len(read(q="all\u00f4", noise=True)), 1)

    def test_an_old_engineer_craft(self):
        """#183: the oldest journals write Ingredients as an object, and the line was thrown away."""
        state = outrider.materials.new_state()
        outrider.materials.apply(state, ev("2017-01-01T00:00:00Z", "Materials", Raw=[{"Name": "iron", "Count": 9}, {"Name": "nickel", "Count": 9}]))
        outrider.materials.apply(state, ev("2017-01-02T00:00:00Z", "EngineerCraft", Ingredients={"iron": 2, "painite": 1}))
        outrider.materials.apply(state, ev("2017-01-03T00:00:00Z", "EngineerCraft", Ingredients=[{"Name": "nickel", "Count": 3}]))
        self.assertEqual((state["counts"]["iron"], state["counts"]["nickel"], "painite" in state["counts"]), (7, 6, False))


class Routes(unittest.TestCase):
    """Batch 3: Plot Route and carrier trips (the page's half: tests/page_unit.js)."""

    def setUp(self):
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)

    def test_eccentric_orbits(self):
        """#175: Newton's method diverged for a negative mean anomaly at e >= 0.8, and offset() always gives one."""
        for e in (0.8, 0.85, 0.9, 0.95, 0.99, 0.999):
            for k in range(-628, 629):
                m = k / 100
                E = outrider.orbits.kepler(m, e)
                self.assertLess(abs(E - e * math.sin(E) - m), 1e-6, (m, e))

    def test_the_window_shows_a_resumed_loops_next_stop(self):
        """#53: back at a long loop's start, the list and the Map showed only the stops already flown."""
        n = 201
        rows = [{"system": f"S{i % (n - 1)}", "id64": 1000 + i % (n - 1), "x": float(i), "y": 0.0, "z": 0.0, "jumps": 1,
                 "bodies": [{"id64": i, "body_id": 1, "name": f"S{i} 1", "type": "Planet", "subtype": "x", "ls": 1, "scan": 1, "map": 1,
                             "terraformable": False}]} for i in range(n)]
        self.j.pos = {"id64": 1000, "name": "S0", "x": 0.0, "y": 0.0, "z": 0.0}
        with unittest.mock.patch.object(self.state, "riches_state", lambda: ({"id": 1, "kind": "riches", "at": 0, "furthest": 150, "resume": 151}, rows)), \
                unittest.mock.patch.object(self.state, "riches_next_open", lambda rc, r: (151, [])), \
                unittest.mock.patch.object(self.state, "riches_system_out", lambda rc, r, i: {"i": i}), \
                unittest.mock.patch.object(self.state, "route_newest", lambda: "riches"):
            rt = self.state.riches_view()["route"]
            self.assertEqual((rt["next"], rt["first"], rt["systems"][0]["i"], rt["systems"][-1]["i"]), (151, 141, 141, 200))
            self.assertEqual(self.state.map_route()["rows"][0]["name"], "S151")

    def trip(self, **c):
        self.j.carrier = dict({"id": 7, "id64": 1, "system": "Sol", "name": "x"}, **c)

    def test_a_replot_keeps_the_typed_hold_and_cargo(self):
        """#52: re-plotting a trip planned from typed figures took the carrier for empty."""
        self.trip()
        req = {"from": "Sol", "to": "Colonia", "via": None, "fuel": 700, "hold": 3000, "used": 15000, "type": "fleet", "estimated": False}
        for flown, want in ((110, (590, 3000, 15000)), (900, (0, 2800, 14800))):
            legs = [{"system": "Sol", "fuel": 0}, {"system": "A", "fuel": flown}, {"system": "Colonia", "fuel": 110}]
            ed_outrider.meta_set(self.db, "carrier_trip", {"request": req, "legs": legs, "at": 1, "off": {"system": "Elsewhere"}})
            sent = []
            with unittest.mock.patch.object(self.state, "_carrier_trip_plot", lambda params, request: sent.append((params, request))), \
                    unittest.mock.patch("asyncio.get_running_loop") as loop:
                loop.return_value.create_task = lambda x: None
                out, status = self.state.carrier_trip_plot({"replot": True})
            self.assertEqual(status, 202, out)
            params, request = sent[-1]
            self.assertEqual((request["fuel"], request["hold"], request["used"], request["estimated"]), (*want, True))
            self.assertEqual((params["fuel_loaded"], params["tritium_stored"], params["capacity_used"]), want)

    def plotted(self):
        async def plot(*a, **k):
            return {}
        legs = [{"system": "Sol", "id64": 1, "fuel": 0}, {"system": "A", "id64": 2, "fuel": 110}]
        self.state.carrier_trip_plotting = {"state": "running"}
        self.state.spansh.plot = plot
        with unittest.mock.patch.object(ed_outrider.outrider.cargo, "carrier_route_legs", lambda *a: (legs, {})):
            asyncio.run(self.state._carrier_trip_plot({}, {"fuel": 700, "hold": 0}))
        return self.state.carrier_trip_summary()["trip"]["ready_at"]

    def test_a_trip_plotted_in_a_cooldown_counts_it_down(self):
        """#69: a trip plotted just after a jump had no cooldown and never said it was over."""
        now = int(time.time())
        self.trip(jumped={"departure": ed_outrider.iso_ts(now - 120), "system": "Sol"})
        self.assertEqual(self.plotted(), now - 120 + ed_outrider.CARRIER_COOLDOWN_S)
        self.trip(jumped={"departure": ed_outrider.iso_ts(now - 900), "system": "Sol"})
        self.assertIsNone(self.plotted())

    def test_the_payload_has_the_games_target(self):
        """#109: "← destination" used the target of the last time Plot Route's data was read."""
        with unittest.mock.patch.object(self.state, "game_target", lambda: {"id64": 5, "name": "Colonia", "via": "fsd"}):
            self.assertEqual(self.state.payload()["game_target"], {"name": "Colonia", "id": "5"})
        self.assertIsNone(self.state.payload()["game_target"])


class Desktop(unittest.TestCase):
    """Batch 4: the overlay, the keys, auto-target, Windows and the launchers (auto-target's runs: tests/test_highway.py)."""

    def test_a_game_on_a_scaled_second_screen(self):
        """#0: Qt keeps a screen's top-left native; multiplied by the ratio, the panels landed on the first screen."""
        T = outrider.overlay_tracking
        second = T.ScreenInfo("B", (3840, 0, 1920, 1080), (3840, 0, 3840, 2160), 2.0)
        self.assertEqual(T.native_rect_to_qt((3840, 0, 3840, 2160), second), (3840, 0, 1920, 1080))
        self.assertEqual(T.native_rect_to_qt((4040, 100, 800, 600), second), (3940, 50, 400, 300))

    def test_without_xwininfo_wmctrls_place_is_kept(self):
        """#166: a game on the monitor at 0,0 was moved to a primary one beside it."""
        T = outrider.overlay_tracking
        monitors = [("primary", 1920, 0, 1920, 1080), ("left", 0, 0, 1920, 1080)]
        S = lambda x, y: T.WindowState(x=x, y=y, width=1920, height=1080, is_foreground=True, is_visible=True, identifier="0x1")
        at = lambda x, y: (lambda st: (st.x, st.y))(T._augment_state_with_monitors(S(x, y), monitors, LOG))
        self.assertEqual((at(0, 0), at(1920, 0)), ((0, 0), (1920, 0)))

    def test_switched_off_and_on_tries_again_at_once(self):
        """#168: off and on between two of the runner's looks left "it keeps stopping" standing."""
        R = outrider.overlay_runner
        run = R.OverlayRunner("http://x", popen=None, has_qt=lambda: True, log=lambda *a: None)
        run.state, run.why, run.crashes, run.next_try, run.install_error = "failed", "it keeps stopping", 9, 1e12, "no pip"
        run.forget()
        self.assertEqual((run.state, run.why, run.crashes, run.next_try, run.install_error), ("off", None, 0, 0.0, None))

    def test_the_launchers_help_is_outriders(self):
        """#192: --help printed the overlay step's own help first, and --set was taken for --setup."""
        R = outrider.overlay_runner
        with unittest.mock.patch.object(R, "setup") as setup, contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(R.main(["--setup", "--help"]), 0)
            self.assertEqual(R.main(["--set"]), 0)
            self.assertEqual((setup.called, out.getvalue()), (False, ""))
            R.main(["--setup", "--port", "8"])
            self.assertTrue(setup.called)

    def test_keyboard_layouts(self):
        """#171: a Dvorak variant, and a second layout, passed for a US keyboard."""
        import subprocess
        import support
        T, K = outrider.target, support.REAL_KEYBOARD_LAYOUT
        words = lambda x: T.entry_check(x, None)["typing"]
        ran = lambda text: K(platform="linux", env={}, run=lambda argv, **kw: subprocess.CompletedProcess(argv, 0, stdout=text))
        self.assertEqual(ran("layout:     us\nvariant:    dvorak\n"), "us(dvorak)")
        self.assertEqual(ran("layout:     us,de\nvariant:    ,nodeadkeys\n"), "us,de(nodeadkeys)")
        self.assertEqual(ran("layout:     us\n"), "us")
        for good in ("us", "us(altgr-intl)", "us,us(euro)"):
            self.assertEqual(words(good), "typing: US layout ✓", good)
        self.assertIn("your layout is us(dvorak): prefer paste", words("us(dvorak)"))
        self.assertIn("only while the US layout is the one in use (yours: us,de)", words("us,de"))

        def windows(hkl):
            u = types.SimpleNamespace(GetForegroundWindow=lambda: 0, GetKeyboardLayout=lambda t: hkl)
            return K(platform="win32", window=None, user32=u)
        self.assertEqual([windows(h) for h in (0x04090409, 0xF0020409, 0xF0010409, 0x04070409, 0x04070407, 0x04090407, 0x04070809, 0xF0020809)],
                         ["us", "us(dvorak)", "us(international)", "us(another variant)", "0407", "us", "0407", "0809(another variant)"])

    def test_show_reads_values_as_the_server(self):
        """#173: what the server takes in another form, or clamps, --show takes so too."""
        T = outrider.target
        odd = {"entry": " Paste", "map_wait": "8", "search_wait": -1, "key_delay": 100, "step_pause": 9, "route_target": 1, "keys": {"enter": "kpenter"}}
        args = argparse.Namespace(journals=None, legacy=None, host=None, port=None, radius=None, db=None)
        server = ed_outrider.settings_from({"highway": {"autotarget_" + k: v for k, v in odd.items()}}, args)["highway"]
        got = T.checked_config(odd, self.fail)
        self.assertEqual(got, {k: server["autotarget_" + k] for k in odd})
        said = []
        self.assertEqual(T.checked_config({"map_wait": True, "route_target": "yes", "keys": {"Enter": "KEY_A B"}}, said.append), {})
        self.assertEqual(len(said), 3)

    def test_show_leaves_out_a_bad_value(self):
        """#173: a bad autotarget_* value ended --show in a traceback; the server says it and uses the default."""
        T, said = outrider.target, []
        good = {"entry": "paste", "keys": {"Enter": "KEY_KPENTER"}}
        self.assertEqual(set(T.checked_config(dict(good), said.append)), set(good))
        self.assertEqual(said, [])
        bad = {"entry": "speak", "keys": {"Enter": 5}}
        step = next(k for k, v in T.DEFAULTS.items() if isinstance(v, list))
        bad[step] = ["no such step at all"]
        self.assertEqual(T.checked_config(bad, said.append), {})
        self.assertEqual(len(said), 3)
        self.assertEqual(T.checked_config({"keys": {"NoSuchControl": "KEY_A"}}, said.append), {})   # as the server has it

    def test_the_panels_legal_state_has_spaces(self):
        """#172"""
        import outrider.panel as P
        light = next(x for x in P.lights(1 << 24, legal="IllegalCargo") if x["id"] == "wanted")
        self.assertEqual(light["words"], "illegal cargo")

    def test_a_letter_another_layout_moves_is_said(self):
        """#170: keys are pressed by their US place; a German keyboard's Z is not there."""
        import xml.etree.ElementTree as ET
        H = outrider.honk
        root = lambda lay: ET.fromstring(f"<Root><KeyboardLayout>{lay}</KeyboardLayout></Root>")
        self.assertIn("on a de-DE keyboard Z may be another key", H.layout_note(root("de-DE"), ["KEY_Z"]))
        for lay, key in (("de-DE", "KEY_K"), ("en-US", "KEY_Z"), ("en-GB", "KEY_Z"), ("fr-CA", "KEY_A"), ("", "KEY_Z")):
            self.assertEqual(H.layout_note(root(lay), [key]), "", (lay, key))
        self.assertIn("Y may", H.layout_note(root("sr-Latn-RS"), ["KEY_Y"]))
        self.assertIn("A and", H.layout_note(root("fr-FR"), ["KEY_A", "KEY_W"]))
        self.assertEqual(H.layout_note(ET.fromstring("<Root/>"), ["KEY_Z"]), "")

    def test_rail_places(self):
        """#57: "you are not in the foot now"."""
        self.assertEqual(set(outrider.rail.CONTEXT_PLACE), set(outrider.rail.CONTEXTS))
        self.assertEqual(outrider.rail.CONTEXT_PLACE["foot"], "on foot")

    def test_the_real_pictures_folder(self):
        """#11: OneDrive's folder backup moves Pictures away from beside Saved Games."""
        S = outrider.screenshots
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        journals = os.path.join(tmp, "Saved Games", "Frontier Developments", "Elite Dangerous")
        old = os.path.join(tmp, "Pictures", "Frontier Developments", "Elite Dangerous")
        real = os.path.join(tmp, "OneDrive", "Pictures")
        for d in (journals, old, os.path.join(real, "Frontier Developments", "Elite Dangerous")):
            os.makedirs(d)
        find = lambda known: S.pictures_from_journals([journals], lambda: known)
        with unittest.mock.patch.dict(os.environ, {"USERPROFILE": tmp}):
            self.assertEqual(find(real), os.path.join(real, "Frontier Developments", "Elite Dangerous"))
            self.assertEqual((find(None), find(os.path.join(tmp, "none"))), (old, old))

    def test_the_startup_files_code_page(self):
        """#9: cmd.exe reads a .cmd in the console's code page: C:\\Users\\Jörg in UTF-8 was not found."""
        B = outrider.service.cmd_bytes
        text = '@echo off\r\ncall "C:\\Users\\Jörg\\launch_outrider.bat"\r\n'
        self.assertEqual(B(text, "cp850"), text.encode("cp850"))
        self.assertEqual(B(text.replace("ö", "o"), "cp850"), text.replace("ö", "o").encode())
        polish = text.replace("ö", "Щ")
        self.assertEqual(B(polish, "cp850").decode("utf-8"), polish.replace("off\r\n", "off\r\nchcp 65001 >nul\r\n"))


class Voice(unittest.TestCase):
    """Batch 5: the voice and the spoken answers (the page's half: tests/page_unit.js)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def state(self):
        db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        return ed_outrider.State(db, ed_outrider.Journals(db), types.SimpleNamespace(cached=lambda i: (None, None)), 25)

    def answer(self, command, answers, text="", limits=None):
        """A fixed command's words from faked tool answers ({path: body})."""
        async def get(path, params):
            return answers[path]
        return asyncio.run(outrider.ask.fixed_answer(command, get, text=text, limits=limits))

    def test_a_system_codes_letters(self):
        """#138: the A's of "Byoomao AA-A h5" were read as the article."""
        C = outrider.tts.code_letters
        self.assertEqual(C("Jumping to [[x]] A A E, a 5 1.", "en-gb-x-rp"), "Jumping to [[x]] [[ˈeɪ ˈeɪ ˈiː,]] [[ˈeɪ]] 5 1.")
        self.assertEqual(C("a black hole at A.", "en-us"), "a black hole at [[ˈeɪ.]]")
        for same in ("Look at A Belt", "at [[ˈeɪ]] 1", "arrive at Achenar", "K7F-3XZ"):
            self.assertEqual(C(same, "en-us"), same)
        self.assertEqual(C("Smojooe A R E, b 25", "de"), "Smojooe A R E, b 25")

    def test_a_broken_pronounce_file_is_kept(self):
        """#140: a typo in it dropped every word without a word, and the next save wrote over the file."""
        own, shipped = os.path.join(self.tmp, "pronounce.json"), os.path.join(self.tmp, "shipped.json")
        with open(shipped, "w") as f:
            json.dump({"words": {}}, f)
        with open(own, "w") as f:
            json.dump({"words": {"Ratraii": "ruh-TRY", "Jaques Station": "zhahk"}}, f)
        t = outrider.pronounce.Table(shipped, own)
        self.assertEqual((t.words(), t.error()), ({"ratraii": "ruh-TRY"}, None))
        self.assertTrue(t.save("Osseus", "OSS-ee-uss"))
        with open(own) as f:
            self.assertIn("Jaques Station", json.load(f)["words"])       # an entry it cannot use is not thrown away
        with open(own, "w") as f:
            f.write('{"words": {"Ratraii": "ruh-TRY",}}')
        os.utime(own, (1, 1))
        self.assertIn("could not be read", t.error())
        self.assertEqual(set(t.words()), {"ratraii", "osseus"})          # the last good words stay in use
        with self.assertRaises(ValueError):
            t.save("Hypa", "HY-puh")
        with open(own) as f:
            self.assertIn("ruh-TRY", f.read())

    def test_a_broken_bans_file_is_kept(self):
        """#141"""
        path = os.path.join(self.tmp, "speech.json")
        with open(path, "w") as f:
            json.dump({"styles": {"business": "B"}, "lines": {"heat": {"business": ["Hot.", "Heat.", "Too hot."]}}}, f)
        sl = outrider.speech.SpeechLines(path, dirs=())
        self.assertEqual(sl.set_ban("heat", "Hot.")[0], 200)
        bans = outrider.speech.banned_path(path)
        with open(bans, "w") as f:
            f.write('{"heat": ["Hot.",]}')
        os.utime(bans, (1, 1))
        self.assertEqual(sl.lines()["lines"]["heat"]["business"], ["Heat.", "Too hot."])
        self.assertIn("speech_banned.json could not be read", sl.info()["problems"][0])
        self.assertEqual(sl.set_ban("heat", "Heat.")[0], 409)
        with open(bans) as f:
            self.assertEqual(f.read(), '{"heat": ["Hot.",]}')

    def test_a_lines_file_broken_while_running_is_said(self):
        """#142: the banner was cleared, since the last good copy was still in use."""
        st, sp = self.state(), {"version": "1", "error": None, "problems": [], "file": "speech.json"}
        st.speech_notice(sp)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            for _ in range(2):
                st.speech_notice(dict(sp, error="speech.json could not be read"))
        self.assertIn("could not be read", json.dumps(st.notices.active()))
        self.assertEqual(err.getvalue().count("could not be read"), 1)
        st.speech_notice(sp)
        self.assertNotIn("could not be read", json.dumps(st.notices.active()))

    def test_whats_left_judges_as_the_page(self):
        """#143, #144: lost scans were left out, and small biology and big maps judged by other rules."""
        left = {"honked": True, "unscanned": 0, "bio_pending": [{"body": "1", "potential": 8_418_000, "partial": {}}],
                "unmapped": [{"body": "2", "increment": 600_000}, {"body": "3", "increment": 600_000, "mapped_before": True},
                             {"body": "4", "increment": 100}]}
        ask = lambda l, lim: self.answer("whats_left", {"/api/status": {"id64": "1"}, "/api/system/1": {"leaving": l}}, limits=lim)
        lim = (500_000, 10_000_000, 0, True, False)
        self.assertEqual(ask(left, lim), "Still to do here: map 2.")
        self.assertEqual(ask(left, (500_000, 1_000_000, 0, True, False)), "Still to do here: biology on 1; map 2.")
        lost = dict(left, unmapped=[], rescan={"bodies": [{"name": "1"}, {"name": "Sys"}], "value": 6810})
        self.assertEqual(ask(lost, lim), "Still to do here: redo 2 lost scans in the FSS, worth 7 thousand.")
        self.assertEqual(ask(dict(left, unmapped=[]), lim), "Nothing worth staying for here.")

    def test_no_claim_from_an_unfinished_list(self):
        """#150, #145: "none within 25 ly" while the list loads; locked on the system you are in is around you."""
        row = {"id": "2", "name": "X", "distance": 4.0, "visited": False, "main_scoopable": True, "xyz": [4, 0, 0]}
        p = {"position": {"id": "1", "x": 0, "y": 0, "z": 0}, "radius": 25, "systems": [], "status": "asking Spansh about systems near Y"}
        go = lambda c, **k: self.answer(c, {"/api/nearby": dict(p, **k), "/api/status": {"jump_range": 50}})
        self.assertEqual(go("nearest_unvisited"), "The list of systems around you is still loading: ask again in a moment.")
        self.assertIn("X, 4.0 light years, scoopable. Spansh could not be reached", go("nearest_unvisited", systems=[row], status="Spansh unavailable"))
        self.assertEqual(go("nearest_scoop"), "The list of systems around you is still loading: ask again in a moment.")
        self.assertEqual(go("nearest_unvisited", status="ok"), "No known unvisited system within 25.0 light years.")
        self.assertIn("X, 4.0 light years, scoopable. Spansh could not be reached",      # beyond the part known in full: still no "none"
                      go("nearest_unvisited", systems=[row], status="Spansh unavailable", sphere_cut=2.0))
        locked = {"around": "lock", "name": "Here", "x": 0, "y": 0, "z": 0}
        self.assertEqual(go("nearest_unvisited", status="ok", systems=[row], near_around=locked), "Nearest unvisited: X, 4.0 light years, scoopable.")
        self.assertIn("set around Here", go("nearest_unvisited", status="ok", systems=[row], near_around=dict(locked, x=90)))

    def test_nearest_station_or_carrier(self):
        """#147: both named is either; #151: a station asked for is never your own carrier."""
        Q = outrider.ask.nearest_query
        self.assertEqual([Q(t)[1] for t in ("nearest station or carrier", "nearest station", "nearest carrier", "nearest uc")],
                         [None, "station", "carrier", None])
        rows = [{"kind": "carrier", "name": "BLUE", "system": "C", "ly": 20, "own": True, "services": [], "warn": []},
                {"kind": "station", "name": "Dock", "system": "D", "ly": 300, "services": [], "warn": []}]
        async def get(path, params):
            return {"rows": rows}
        said, place = asyncio.run(outrider.ask.nearest_dock(get, "nearest station"))
        self.assertEqual((place["name"], "BLUE" in said), ("Dock", False))
        self.assertEqual(asyncio.run(outrider.ask.nearest_dock(get, "nearest place to dock"))[1]["name"], "BLUE")

    def test_unsold_not_known_yet(self):
        """#148"""
        go = lambda u: self.answer("unsold", {"/api/nearby": {"unsold": u}, "/api/firsts": {}})
        self.assertIn("not worked out yet", go(None))
        self.assertIn("failed", go({"error": "x"}))
        self.assertEqual(go({"total": 0}), "Nothing unsold aboard.")

    def test_unhush_with_no_hush(self):
        """#28: nothing was said, and the app was told it had been."""
        st = self.state()
        ask = lambda: asyncio.run(st.ask("unhush", None)) and (st.copilot["action"], st.copilot["words"])
        self.assertEqual(ask(), ("say", "The voice is not hushed."))
        st.set_hush("30m")
        self.assertEqual(ask(), ("caption", "Voice back on."))

    def test_a_body_by_its_full_name_and_a_hanging_spansh(self):
        """#146: the full name with a system id gave an empty record; #153: the voice waited for Spansh up to a minute."""
        st, asked = self.state(), []
        async def hang(id64):
            asked.append(id64)
            await asyncio.sleep(30)
        st.spansh.lookup = hang
        detail = {"name": "Sys", "bodies": [{"name": "1", "type": "Planet"}]}
        async def go(name, quick):
            return await asyncio.wait_for(st.body_detail(1, name, quick=quick), 5)
        with unittest.mock.patch.object(st, "system_detail", lambda i: detail), unittest.mock.patch.object(ed_outrider, "QUICK_WAIT_S", 0.02):
            self.assertEqual(asyncio.run(go("Sys 1", True))["row"], detail["bodies"][0])
            self.assertEqual(asked, [])                       # its own scan answers it: Spansh not asked
            out = asyncio.run(go("9", True))
            self.assertEqual((out["row"], asked, "TimeoutError" in out["spansh_error"]), (None, [1], True))
            async def twice():
                return [await go("9", True), await go("9", True)]
            asyncio.run(twice())
            self.assertEqual(asked, [1, 1])                   # asked again while it hangs: the same lookup, not a second

    def test_the_voices_own_ask_is_quick(self):
        """#153: /api/system/<id>?quick=1 does not wait for a hanging Spansh either."""
        from aiohttp.test_utils import TestClient, TestServer
        st = self.state()
        async def hang(id64):
            await asyncio.sleep(30)
        async def go():
            async with TestClient(TestServer(ed_outrider.make_app(st))) as c:
                r = await asyncio.wait_for(c.get("/api/system/1?quick=1"), 5)
                return r.status
        with unittest.mock.patch.object(st, "ensure_records", hang), unittest.mock.patch.object(ed_outrider, "QUICK_WAIT_S", 0.02), \
                unittest.mock.patch.object(st, "system_detail", lambda i: {"name": "Sys", "bodies": []}):
            self.assertEqual(asyncio.run(go()), 200)

    def test_piper_is_given_the_letters_sounds(self):
        """#138: _synth runs code_letters, after the pronounce rules."""
        sp, said = object.__new__(outrider.tts.Speaker), []
        sp.SynthesisConfig = None
        voice = types.SimpleNamespace(config=types.SimpleNamespace(espeak_voice="en-us"), synthesize_wav=lambda text, wf, syn_config: said.append(text))
        with contextlib.suppress(Exception):   # no audio is written
            sp._synth(voice, "a black hole at A.", 1.0)
        self.assertEqual(said, ["a black hole at [[ˈeɪ.]]"])

    def test_a_callsign_is_no_amount(self):
        """#79: "K7B-T3M" was read "K7 billion-T3 million"."""
        s = outrider.speech.spoken_text
        for same in ("Docked at K7B-T3M.", "X9Z-42M it is", "Q1B-99B", "42M-ABC"):
            self.assertEqual(s(same), same)
        self.assertEqual(s("2.3M, 45k and 12.6B"), "2.3 million, 45 thousand and 12.6 billion")
        self.assertIn("resources/speech.json", outrider.speech.SpeechLines(os.path.join(outrider.ROOT, "resources", "speech.json")).info()["path"])


class Uploads(unittest.TestCase):
    """Batch 6: the EDSM and Inara uploads."""

    def test_the_one_playing_gets_a_row_for_a_key(self):
        """#40: under [journals] commander the other one's uploads waited for a key Settings gave no row for."""
        db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        state = ed_outrider.State(db, ed_outrider.Journals(db), types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        state.journals.commander, state.journals.other_playing = {"name": "Alpha"}, "Beta"
        for rows in (state.edsm_account_list, state.inara_account_list):
            self.assertEqual([(a["commander"], a["set"]) for a in rows()], [("Alpha", False), ("Beta", False)])
        state.edsm_accounts = lambda: {"Beta": {"name": "B", "key": "k" * 40}}
        self.assertEqual([(a["commander"], a["set"]) for a in state.edsm_account_list()], [("Alpha", False), ("Beta", True)])
        state.journals.other_playing = None
        state.edsm_accounts = dict
        self.assertEqual([a["commander"] for a in state.edsm_account_list()], ["Alpha"])

    def test_a_shuttle_or_a_suit_is_no_ship_of_yours(self):
        """#155: a shuttle's Loadout went to Inara as the current ship; a login on foot named the suit."""
        f = test_inara.Feed()
        f(*test_inara.login())
        shuttle = {"timestamp": test_inara.ts(5), "event": "Loadout", "Ship": "adder_taxi", "ShipID": 4293000003,
                   "Modules": [{"Slot": "Armour", "Item": "x"}]}
        self.assertEqual(f(shuttle), [])
        self.assertEqual(f.session.track["inara"]["ship"]["type"], "mandalay")
        f(*test_inara.login(20, Ship="ExplorationSuit_Class1", ShipID=4293000001))
        got = f({"timestamp": test_inara.ts(30), "event": "CarrierJump", "Docked": True, "StationName": "G0X-85Z", "MarketID": 1,
                 "StarSystem": "Sys B", "SystemAddress": 78, "StarPos": [1.0, 2.0, 3.0]})
        self.assertTrue(got)
        self.assertNotIn("ExplorationSuit", json.dumps(got))
        got = f(dict(shuttle, Ship="mandalay", ShipID=74))
        self.assertIn("setCommanderShip", test_inara.names(got))

    def test_a_locker_stays_with_its_commander(self):
        """#156: a commander without Odyssey writes no ShipLocker: the last one's was sent to their profile."""
        locker = {"timestamp": test_inara.ts(3), "event": "ShipLocker", "Items": [{"Name": "secretplans", "Count": 3}],
                  "Components": [], "Consumables": [], "Data": []}
        mats = {"timestamp": test_inara.ts(3), "event": "Materials", "Raw": [{"Name": "iron", "Count": 9}], "Manufactured": [], "Encoded": []}
        cargo = {"timestamp": test_inara.ts(4), "event": "Cargo", "Vessel": "Ship", "Count": 0, "Inventory": []}
        for same_file in (False, True):
            f = test_inara.Feed()
            self.assertIn("secretplans", json.dumps(f(*test_inara.login(), mats, locker, cargo)))
            head, who, load = test_inara.login(100, cmdr="Bravo", Odyssey=False)
            theirs = dict(mats, Raw=[{"Name": "zinc", "Count": 2}])
            got = json.dumps(f(*([] if same_file else [head]), who, theirs, load, dict(cargo, timestamp=test_inara.ts(104))))
            self.assertNotIn("secretplans", got)
            self.assertIn("zinc", got)       # their own, written before LoadGame, stays
            self.assertNotIn("iron", got)

    def test_a_lost_connection_is_tried_again(self):
        """#157: a plain OSError in aiohttp's connection errors was "other": an hour's import stopped at one blip."""
        import aiohttp
        key = types.SimpleNamespace(host="www.edsm.net", port=443, ssl=True, is_ssl=True)
        sem = OSError(22, "The semaphore timeout period has expired")
        sem.winerror = 121
        cut = aiohttp.ClientConnectorSSLError(key, ssl.SSLEOFError(8, "EOF occurred in violation of protocol"))
        cases = [(aiohttp.ClientConnectorError(key, sem), "timeout"), (aiohttp.ClientOSError(22, "x"), "refused"),
                 (aiohttp.ClientConnectionError("Connection closed"), "refused"), (cut, "tls"),
                 (aiohttp.ClientPayloadError("Response payload is not completed"), "bad_answer")]
        for exc, kind in cases:
            self.assertEqual(outrider.health.classify(exc)[0], kind, repr(exc))
            self.assertEqual(outrider.readclient.transient(exc), kind)
        self.assertEqual(outrider.health.classify(RuntimeError("x"))[0], "other")
        for exc in (RuntimeError("x"), aiohttp.ClientConnectorSSLError(key, ssl.SSLError(1, "wrong version number"))):
            self.assertIsNone(outrider.readclient.transient(exc))

    def test_inaras_warning_is_no_refusal(self):
        """#152: 202 (other names match too) with the profile was "Inara refused the key"."""
        got = outrider.readclient.inara_profile_answer({"header": {"eventStatus": 200}, "events": [
            {"eventStatus": 202, "eventStatusText": "Other names found", "eventData": {
                "userName": "wes", "commanderName": "Wes", "inaraURL": "https://inara.cz/elite/cmdr/1/", "otherNamesFound": ["Wesley"]}}]})
        self.assertEqual((got["ok"], got["name"], got["url"]), (True, "Wes", "https://inara.cz/elite/cmdr/1/"))


@only_own
class BackfillGaps(test_backfill.Server):
    """#41, on test_backfill's server (its own tests not run again)."""

    def test_a_row_dropped_here_is_a_gap(self):
        rows, _ = outrider.backfill.rebuild([self.live], *[outrider.backfill.parse_when(self.range()[k]) for k in ("start", "end")], "Sample Pilot")
        self.assertEqual(len(rows), 2)
        who = types.SimpleNamespace(cmdr="Sample Pilot", gameversion="4.4", gamebuild="r1")
        for r in rows:
            outrider.uploads.enqueue(self.db, "edsm", r["event"], r["source"], r["ts"], who, r["message"])
        count = lambda: self.post([(200, {})], dict(self.range(), action="preview"))[0][1]["preview"]["summary"]["events"]   # noqa: E731
        for state, status, want in (("queued", None, 0), ("sent", "100 OK", 0), ("dropped", None, 0), ("dropped", "303 refused", 0),
                                    ("dropped", "not sent: no EDSM account for CMDR Sample Pilot (Settings -> Uploads)", 2)):
            self.db.execute("UPDATE upload_queue SET state = ?, last_status = ? WHERE service = 'edsm'", (state, status))
            self.assertEqual(count(), want, (state, status))


@only_own
class ImportEach(test_edsm_import.Server):
    """#42, on test_edsm_import's server (its own tests not run again)."""

    def test_each_commanders_log_once(self):
        self.state.set_edsm_account("Second Pilot", "Second EDSM", "f" * 40)
        second = {"action": "start", "commander": "Second Pilot"}
        self.assertEqual(self.start(self.weeks())[0][0], 202)
        self.assertEqual(self.post([self.logs()] * 3, second)[0][0], 202)          # was 409: Remove them first
        p = self.state.edsm_import()
        self.assertEqual((p["state"], p["commander"], p["entries"], p["imported"]), ("done", "Second Pilot", 0, ["Sample Pilot", "Second Pilot"]))
        self.assertEqual(self.state.edsm_import_summary()["stored"], 5)            # the first one's stay
        for who in ("Sample Pilot", "Second Pilot"):
            [(status, j)] = self.post([], {"action": "start", "commander": who})
            self.assertEqual(status, 409)
            self.assertIn(who, j["error"])
        self.post([], {"action": "remove"})
        self.assertIsNone(self.state.edsm_import())
        # one done before `imported` was kept
        ed_outrider.meta_set(self.db, "edsm_import", {"state": "done", "commander": "Sample Pilot"})
        self.assertEqual(self.state.edsm_import()["imported"], ["Sample Pilot"])


class Figures(unittest.TestCase):
    """Batch 7: the server's figures and lists."""

    def setUp(self):
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.now = time.time()

    def at(self, ago):
        return ed_outrider.iso_ts(self.now - ago)

    def jump(self, ago, id64, name, x):
        self.j.handle({"event": "FSDJump", "timestamp": self.at(ago), "StarSystem": name, "SystemAddress": id64, "StarPos": [x, 0, 0]})

    def test_a_partly_scanned_system_keeps_the_searchs_bodies(self):
        """#59: the star scanned as you arrived replaced Spansh's planets: no biology found there."""
        self.jump(900, 700, "Far", 10)
        self.j.handle({"event": "Scan", "timestamp": self.at(890), "ScanType": "AutoScan", "BodyName": "Far", "BodyID": 0,
                       "StarSystem": "Far", "SystemAddress": 700, "StarType": "K", "DistanceFromArrivalLS": 0.0, "StellarMass": 0.7,
                       "Radius": 5e8, "SurfaceTemperature": 4500.0, "WasDiscovered": True, "WasMapped": False})
        self.jump(30, 9, "Home", 0)
        self.db.commit()

        async def body_search(filters, pos, radius, pages):
            return [{"name": "Far 3", "type": "Planet", "subtype": "Rocky body", "body_id": 5, "is_landable": True, "system_name": "Far",
                     "system_id64": 700, "system_x": 10.0, "system_y": 0.0, "system_z": 0.0, "distance": 10.0, "gravity": 0.1,
                     "signals": [{"name": "Biological", "count": 2}], "atmosphere": "Thin Ammonia", "surface_temperature": 170.0}], None
        s = ed_outrider.Searcher(ed_outrider.State(self.db, self.j, types.SimpleNamespace(body_search=body_search), 25))

        async def go():
            s.start({"radius": 50, "source": "spansh", "bio": ["any"]})
            await s.task
        asyncio.run(go())
        self.assertEqual([(r["name"], [b["body"] for b in r["matches"]["bio"]]) for r in s.result["results"]], [("Far", ["3"])])

    def test_the_search_workers_codex_copy_goes(self):
        """#60: each search left the whole codex in memory under a closed connection."""
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        path = os.path.join(d, "x.sqlite")
        ed_outrider.open_db(path).close()
        s = types.SimpleNamespace(state=types.SimpleNamespace(db_path=path), db=None)
        ed_outrider._CODEX_EN.clear()   # other tests' closed connections, whose id the worker's may be given
        self.assertEqual(asyncio.run(ed_outrider.Searcher.off_loop(s, lambda db: list(ed_outrider.codex_en(db)))), [])
        self.assertEqual(ed_outrider._CODEX_EN, {})

    def test_a_new_database_never_gets_a_closed_ones_codex(self):
        """2026-12-25: the copy is kept by id(db), which Python gives out again: a test now and then read the codex of
        the test before."""
        import sqlite3
        import unittest.mock
        connect = sqlite3.connect

        def reused(*a, **kw):
            db = connect(*a, **kw)
            ed_outrider._CODEX_EN[id(db)] = ((None, None), ["a closed one's"])
            return db
        with unittest.mock.patch.object(sqlite3, "connect", reused):
            db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        self.assertNotIn(id(db), ed_outrider._CODEX_EN)

    def test_sales_at_two_docks_are_two_trips(self):
        """#35: sales under an hour apart were one, whatever lay between."""
        state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        t0 = ed_outrider.ts_seconds("2026-01-01T00:00:00Z")

        def sale(minute, station, market):
            self.db.execute("INSERT INTO sale_events (ts, kind, total, systems, source, station, market_id) VALUES (?, 'carto', 100, 1, ?, ?, ?)",
                            (ed_outrider.iso_ts(t0 + minute * 60), f"x:{minute}", station, market))
        sale(0, "A", 1)
        sale(10, "A", 1)       # a second batch
        sale(20, "B", 2)       # another station of the system
        sale(30, None, None)   # not known where: nothing between
        self.db.execute("INSERT INTO jumps (ts, id64, name, x, y, z) VALUES (?, 5, 'Next', 0, 0, 0)", (ed_outrider.iso_ts(t0 + 35 * 60),))
        sale(40, "B", 2)       # there again after a jump
        self.db.commit()
        self.assertEqual([t["paid_carto"] for t in state.ledger()["trips"]], [100, 200, 200])

    def test_tons_that_cost_nothing_sell_first(self):
        """#182: the average was charged for the mined tons too."""
        C = outrider.cargo
        self.assertEqual(C.profit_of(60000, 44000, 64, 24), 64 * 60000 - 40 * 44000)
        self.assertEqual(C.profit_of(60000, 44000, 20, 24), 20 * 60000)
        self.assertEqual(C.profit_of(60000, 44000, 10), 160000)
        self.assertIsNone(C.profit_of(60000, None, 10))
        r = {"name": "St", "system_name": "S", "market_id": 1, "type": "Coriolis Starport", "has_large_pad": True, "distance": 1,
             "distance_to_arrival": 1, "services": [], "market": [{"commodity": "Platinum", "sell_price": 60000, "demand": 30}]}
        self.assertEqual(C.market_rows([r], "Platinum", "sell", 64, avg=44000, free=24, now=1)[0]["profit"], 2_080_000)
        [row] = C.hold_rows([[r]], [("Platinum", 64, 44000, 24)], now=1)
        self.assertEqual((row["profit"], row["takes"]["of_tons"]), (30 * 60000 - 6 * 44000, 64))

    def test_the_lookup_knows_which_tons_were_free(self):
        """#182, on the way there: the hold's line says how many tons its average covers."""
        got = {}
        state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        self.j.pos = {"id64": 9, "name": "Home", "x": 0, "y": 0, "z": 0}

        async def nothing(*a, **k):
            return {}
        state.commodity_list = nothing
        state.spansh.market_search = nothing
        state.cargo_summary = lambda: {"ship": {"pad": "L", "lines": [{"id": "platinum", "name": "Platinum", "count": 69, "mission": 5, "priced": 40,
                                                                       "avg": 44000, "lots": 1}]}, "carrier": None}
        with unittest.mock.patch.object(outrider.cargo, "market_rows", lambda *a, **k: got.update(free=k["free"]) or []), \
                unittest.mock.patch.object(outrider.cargo, "hold_rows", lambda r, lines, **k: got.update(lines=lines) or []):
            self.assertEqual(asyncio.run(state.cargo_lookup({"mode": "sell", "commodity": "platinum", "tons": "64", "from": "ship"}))[1], 200)
            self.assertEqual(asyncio.run(state.cargo_hold_lookup({}))[1], 200)
        self.assertEqual(got, {"free": 29, "lines": [("Platinum", 64, 44000, 24)]})   # the hold's: without the mission's tons

    def test_brain_trees_by_their_own_name(self):
        """#179: the genus is the DSS's plural, the species singular."""
        self.assertEqual(outrider.checklist.short_name({"name": "Roseum Brain Tree", "genus": "Brain Trees"}), "Roseum")
        self.assertEqual(outrider.checklist.short_name({"name": "Roseum Sinuous Tubers", "genus": "Sinuous Tubers"}), "Roseum")

    def test_small_unsold_totals(self):
        """#62: "unsold 0.0M cr" for 12,000 cr."""
        state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        state.unsold = {"total": 12_000}
        from aiohttp.test_utils import TestClient, TestServer

        async def go():
            async with TestClient(TestServer(ed_outrider.make_app(state))) as c:
                return await (await c.get("/api/status.txt?fields=unsold")).text()
        self.assertEqual(asyncio.run(go()).strip(), "unsold 12k cr")


@only_own
class Leash(test_devices.SurfaceRigs):
    """#30 and #32, on the surface map's tests' setUp."""

    def test_a_short_leash_warns_again(self):
        with unittest.mock.patch.object(ed_outrider, "RIG_WARN", 150):
            self.launch()
            self.status(10, 0, 0, heading=180)
            self.state.mark_rig(self.base + 10)
            for s, north in ((20, 160), (30, 140), (40, 160), (50, 100), (60, 160)):   # 140 m: not back yet
                self.status(s, north, 0)
                self.state.watch_surface(self.base + s)
            self.assertEqual(len(self.texts(("rig_leash",))), 2)

    def test_a_location_locked_on_the_ground_is_elsewhere(self):
        at = lambda n: {"System": self.SYS, "Body": self.BODY, "Name": f"$SAA_Unknown_Signal:#type=$PlanetaryMiningLocation_Name;:#index={n};"}   # noqa: E731
        landed = 1 << 1

        def tick(s, n, **kw):
            self.status(s, s, 0, **({"Destination": at(n)} if n else {}), **kw)
            self.state.watch_surface(self.base + s)
            return sorted((r[0], round(r[1] * math.pi / 180 * self.R)) for r in self.db.execute("SELECT idx, lat FROM mining_locations"))
        self.assertEqual(tick(10, 1, flags=0, alt=300), [])
        self.assertEqual(tick(20, 1, flags=landed), [(1, 20)])
        self.assertEqual(tick(30, 3, flags=landed), [(1, 20)])   # locked to see how far it is
        self.launch(31)
        self.assertEqual(tick(40, 3), [(1, 20)])                 # nor from the SRV
        self.assertEqual(tick(50, 1), [(1, 20)])
        self.assertEqual(tick(60, 3, flags=0, alt=300), [(1, 20)])
        self.assertEqual(tick(70, 3, flags=landed), [(1, 20), (3, 70)])   # flown there
        self.assertEqual(tick(80, 1, flags=0, alt=300), [(1, 20), (3, 70)])
        self.assertEqual(tick(90, 1, flags=landed), [(1, 90), (3, 70)])   # a new landing moves it


@only_own
class PinHere(test_pins.Pins):
    """#51, on the pins' tests' setUp."""

    def test_a_pin_where_you_are_is_to_come_back_to(self):
        lon = test_pins.lon_for
        self.post(action="here", name="My ship")
        self.state.pin_watch()
        self.assertEqual(self.said(), [])
        self.assertEqual(self.state.pins_summary()["here"]["active"]["name"], "My ship")
        for m in (120, 400, 990, 1005, 995, 5000, 900, 1005, 900, 30):   # the bands once each on the way back
            self.at(0.0, lon(m))
            self.state.pin_watch()
        self.assertEqual(self.said(), [("near", "My ship"), ("arrived", "My ship")])
        self.assertEqual([w for w, _ in self.said()].count("arrived"), 1)
        self.post(action="activate", id=self.state.pins_body(1, "Sys B 7")[0]["id"])   # chosen again while there
        self.state.pin_watch()
        self.assertEqual(len(self.said()), 2)
        self.assertEqual(self.state.pins_summary()["here"]["active"]["name"], "My ship")
        # reset while standing there: the same; so is the map's 📍 by the ship beside you
        n = len(self.said())
        self.post(action="add", system="1", sysname="Sys B", body="Sys B 7", name="Ship", lat=0.0, lon=lon(30), active=True)
        self.state.pin_watch()
        self.assertEqual(len(self.said()), n)
        self.post(action="delete", id=self.state.pins_body(1, "Sys B 7")[-1]["id"])
        self.post(action="reset", id=self.state.pins_body(1, "Sys B 7")[0]["id"])
        self.state.pin_watch()
        self.assertEqual(len(self.said()), n)
        self.assertFalse(self.state.pins_summary()["here"]["pins"][0]["reached"])


@only_own
class Around(test_nearby_around.NearbyAround):
    """#36, #37, #38: Nearby around a chosen centre."""

    def test_here_and_the_visited_marks(self):
        self.run_ticks(None)
        self.assertEqual(self.state.dumps_given_up(), "giving up on them until you move")
        self.run_ticks(lambda: self.state.set_near_around("77"))
        self.assertIn("press refresh", self.state.dumps_given_up())
        pos = self.j.pos
        self.assertNotIn(9, self.state.systems)
        self.state.overlay_detail = lambda i: {"value_now": 1234, "bodies": []}
        self.assertEqual(self.state.overlay_now_info(pos, 0)["value_now"], 1234)
        self.jump(900, "Out There", 900.0)
        self.db.commit()
        row = lambda i, n: {"id": str(i), "system": n, "x": 0, "y": 0, "z": 0}   # noqa: E731
        got = self.state.find_answer("X", None, self.j.pos, [row(900, "Out There"), row(901, "Never")], 2, "Canonn")
        self.assertEqual([r["visited"] for r in got["rows"]], [True, False])
        self.assertEqual(self.state.find_answer("X", None, self.j.pos, [], 0, "Canonn")["rows"], [])


@only_own
class NearlyFull(test_mining.Stints):
    """#33, on the mining tests' setUp."""

    def test_a_ton_still_free_is_not_full(self):
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger", "ShipIdent": "DG",
                       "CargoCapacity": 41, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.j.handle({"event": "Cargo", "timestamp": self.at(2), "Vessel": "Ship", "Count": 0, "Inventory": []})
        self.drop(10, dest={"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Platinum_name;;"})
        for i in range(40):
            self.refine(20 + i * 14, "platinum")
        self.j.status_json = {"live": True, "flags": 0}
        m = self.state.mining_live(now=ed_outrider.ts_seconds(self.at(10)) + 600)
        self.assertEqual((m["free"], m["full_min"]), (1, 1))
        self.assertIn("full in ~1 min", m["text"])


@only_own
class ShotsAtTheEnd(test_screenshots.Server):
    """#189 and #190, on the screenshots' tests' setUp."""

    def stop_during(self, wait_for):
        async def go():
            self.st.shots_step()
            await asyncio.sleep(0)
            await asyncio.get_running_loop().run_in_executor(None, wait_for)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                await ed_outrider.finish_shot(self.st)
            return out.getvalue()
        return asyncio.run(go())

    def test_the_shot_being_converted_is_recorded(self):
        started, real = threading.Event(), outrider.screenshots.convert

        def slow(*a, **k):
            started.set()
            time.sleep(0.1)
            return real(*a, **k)
        self.shoot()
        self.shoot("Screenshot_0002.bmp")
        with unittest.mock.patch.object(outrider.screenshots, "convert", slow):
            said = self.stop_during(lambda: started.wait(5))
        [r] = self.db.execute("SELECT original, error, full FROM screenshots").fetchall()
        self.assertIsNone(r["error"])
        self.assertTrue(os.path.isfile(r["full"]))
        self.assertIn("1 still waiting", said)
        self.assertFalse(self.st.shots_queue)

    def test_a_file_that_never_comes_holds_nothing_up(self):
        self.shoot(make=False)
        t = time.monotonic()
        said = self.stop_during(lambda: time.sleep(0.05))
        self.assertLess(time.monotonic() - t, 5)
        self.assertIn("not converted: Outrider stopped first", said)
        self.assertIsNone(self.st.notices.active() or None)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM screenshots").fetchone()[0], 0)   # given up, not failed

    def test_a_picture_filed_late_is_said(self):
        self.st.shots_cfg["codex"] = True
        self.shoot()
        self.j.shots_new[0]["ts"] = self.at(-600)       # taken ten minutes before its codex entry let it go
        self.run_queue()
        [m] = [m for m in self.j.moments if m["kind"] == "codex_picture"]
        self.assertGreater(m["ts"], self.at(30))


class Page(unittest.TestCase):
    """Batch 8 (the page's half: tests/page_unit.js)."""

    def test_a_moments_age(self):
        """#71: Now's arrival card was timed by the tablet's clock against the PC's."""
        a = {"ts": "2026-12-23T12:00:00Z", "seq": 3}
        self.assertEqual(ed_outrider.aged(a, outrider.core.ts_seconds(a["ts"]) + 4.26), dict(a, age_s=4.3))
        self.assertEqual(ed_outrider.aged(a, 0)["age_s"], 0.0)
        self.assertIsNone(ed_outrider.aged(None))
        self.assertNotIn("age_s", a)


class OtherTabs(unittest.TestCase):
    """Batch 9 (the page's half: tests/page_unit.js)."""

    def setUp(self):
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)

    def test_everything_is_everything(self):
        """#99: journals and EDSM logs from over 3,650 days ago were left out."""
        self.db.execute("INSERT INTO jumps (ts, id64, name, x, y, z) VALUES ('2015-03-02T10:00:00Z', 5, 'Old', 0, 0, 0)")
        self.assertEqual(len(self.state.history(3650)["sessions"]), 1)
        self.assertEqual(len(self.state.history(365)["sessions"]), 0)
        files = [(("2015-03-02T100000",), "a"), (("2015-04-02T100000",), "b"), (("2015-05-02T100000",), "c")]
        self.assertEqual(len(outrider.log.window(files, 3650)), 3)
        self.assertEqual(len(outrider.log.window(files, 365)), 1)

    def test_a_bounty_is_no_earnings(self):
        """#126: a pass over all your history at every limpet."""
        v = self.j.earnings_version
        for name in ("Bounty", "LaunchDrone", "MiningRefined"):
            self.j.handle_commander(name, {"event": name, "timestamp": "2026-12-01T10:00:00Z"}, "2026-12-01T10:00:00Z")
        self.assertEqual(self.j.earnings_version, v)
        self.j.handle_commander("Loadout", {"event": "Loadout", "timestamp": "2026-12-01T10:00:00Z", "Ship": "mandalay", "ShipID": 1}, "2026-12-01T10:00:00Z")
        self.assertEqual(self.state.payload()["earnings_version"], v + 1)

    def test_a_run_under_way_keeps_its_worth_in_the_voice(self):
        """#92's twin."""
        b = {"body": "A 1", "up_to": 20_000_000, "started": ["Stratum"], "species": [{"genus": "Bacterium", "up_to": 1_000_000}]}
        got = outrider.ask.species_worth(b, 2_000_000)
        self.assertEqual((got["up_to"], got["started"], got["species"]), (19_000_000, True, []))

    def test_the_tablet_has_no_settings_link(self):
        """#135"""
        with open(os.path.join(outrider.ROOT, "static", "page.js"), encoding="utf-8") as f:
            js = f.read()
        self.assertTrue('if (TABLET) hEl("hwyAutoStepsLink").replaceWith(' in js)


if __name__ == "__main__":
    unittest.main()
