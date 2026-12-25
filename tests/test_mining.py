"""Mining (branch `mining`, project/PLAN-mining-2026-10-18.md): the limpet reminder on undocking (A). The page's side
(Settings → Mining's switch and its alerts table): tests/page_smoke.js ("mining alerts"). Fakes only."""
import time
import unittest

from support import ed_outrider  # also puts the repository root on sys.path


class LimpetReminder(unittest.TestCase):
    def setUp(self):
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.now = time.time()

    def at(self, s):
        return ed_outrider.iso_ts(self.now - 120 + s)

    def loadout(self, s, *items, ship_id=7):
        self.j.handle({"event": "Loadout", "timestamp": self.at(s), "Ship": "python", "ShipID": ship_id, "ShipName": "Digger",
                       "ShipIdent": "DG-01", "CargoCapacity": 128, "MaxJumpRange": 20.0,
                       "Modules": [{"Slot": f"Slot0{i}", "Item": it} for i, it in enumerate(items)]})

    def cargo(self, s, **counts):
        self.j.handle({"event": "Cargo", "timestamp": self.at(s), "Vessel": "Ship", "Count": sum(counts.values()),
                       "Inventory": [{"Name": k, "Count": v, "Stolen": 0} for k, v in counts.items()]})

    def undock(self, s, **kw):
        self.j.handle(dict({"event": "Undocked", "timestamp": self.at(s), "StationName": "Hub", "StationType": "Coriolis",
                            "MarketID": 1, "Taxi": False, "Multicrew": False}, **kw))

    def said(self):
        return [m["what"] for m in self.j.moments if m["kind"] == "limpets"]

    def test_mining_ship_without_limpets(self):
        self.loadout(0, "int_refinery_size4_class5", "int_dronecontrol_collection_size5_class5")
        self.cargo(1, platinum=4)
        self.undock(2)
        self.assertEqual(self.said(), ["none"])
        # limpets aboard: nothing; a taxi or multicrew: nothing
        self.cargo(3, drones=20)
        self.undock(4)
        self.cargo(5)
        self.undock(6, Taxi=True)
        self.undock(7, Multicrew=True)
        self.assertEqual(self.said(), ["none"])

    def test_limpets_you_could_synthesise_on_the_reminder(self):
        """The review's #10: the reminder carries how many limpets your materials make (whole syntheses that fit the
        hold); None while the materials are unknown for this login."""
        self.loadout(0, "int_refinery_size4_class5", "int_dronecontrol_collection_size5_class5")
        self.cargo(1, platinum=4)
        self.undock(2)
        self.assertEqual([m.get("synth") for m in self.j.moments if m["kind"] == "limpets"], [None])   # no Materials line yet
        self.j.handle({"event": "LoadGame", "timestamp": self.at(3), "Commander": "X"})
        self.j.handle({"event": "Materials", "timestamp": self.at(4), "Raw": [{"Name": "iron", "Count": 35}, {"Name": "nickel", "Count": 50}]})
        self.undock(5)
        self.assertEqual([m.get("synth") for m in self.j.moments if m["kind"] == "limpets"], [None, 12])

    def test_which_ships_count(self):
        """A refinery, a prospector controller, or a multi-limpet mining or universal one makes a mining ship; a ship
        without them (a collector alone included), or whose loadout or hold is not known, says nothing."""
        for i, item in enumerate(("int_refinery_size1_class1", "int_dronecontrol_prospector_size1_class4",
                                  "int_multidronecontrol_mining_size3_class3", "int_multidronecontrol_universal_size7_class5")):
            self.j.moments.clear()
            self.loadout(10 * i, item)
            self.cargo(10 * i + 1)
            self.undock(10 * i + 2)
            self.assertEqual(self.said(), ["none"], item)
        self.j.moments.clear()
        self.loadout(50, "int_fuelscoop_size5_class5", "int_dronecontrol_repair_size3_class5")
        self.cargo(51)
        self.undock(52)
        self.assertEqual(self.said(), [])
        # a collector controller alone is an explorer's (materials, salvage), not a miner's (the author's Caspian,
        # 2026-10-20: repair, collector and research controllers, warned "no limpets" on undocking)
        self.loadout(60, "int_dronecontrol_repair_size3_class2", "int_dronecontrol_collection_size1_class1",
                     "int_dronecontrol_unkvesselresearch", ship_id=39)
        self.cargo(61)
        self.undock(62)
        self.assertEqual(self.said(), [])

    def test_hold_counted_but_not_listed(self):
        """2026-10-19: the game's Cargo said 200 t aboard with no list and Cargo.json still empty: what is in the hold
        is not known, so no warning (the limpets themselves are now followed by BuyDrones, tests/test_cargo.py)."""
        self.loadout(0, "int_refinery_size4_class5")
        self.cargo(1)
        self.j.handle({"event": "Cargo", "timestamp": self.at(2), "Vessel": "Ship", "Count": 200})
        self.undock(3)
        self.assertEqual(self.said(), [])
        self.j.handle({"event": "Cargo", "timestamp": self.at(4), "Vessel": "Ship", "Count": 0})   # sold it all
        self.undock(5)
        self.assertEqual(self.said(), ["none"])

    def test_hold_or_ship_unknown_and_old_lines(self):
        j2 = ed_outrider.Journals(self.db)
        self.j = j2
        self.loadout(0, "int_refinery_size4_class5")
        self.undock(1)                      # no Cargo snapshot yet: the hold is not known
        self.assertEqual(self.said(), [])
        self.cargo(2)
        self.j.handle({"event": "Undocked", "timestamp": "2020-01-01T00:00:00Z", "StationName": "Hub", "MarketID": 1})
        self.assertEqual(self.said(), [])   # a journal caught up on: never said


class Stints(unittest.TestCase):
    """B: a drop into a ring until leaving it, with what was prospected and refined there; the hotspot from a live
    drop's Status.json Destination (none: the ring; unknown: an older journal)."""
    def setUp(self):
        import types
        import unittest.mock
        # a stint spans half an hour: every line in it is live here (an older journal's are years old)
        p = unittest.mock.patch.object(ed_outrider, "SHUTDOWN_LIVE_S", 10 ** 6)
        p.start()
        self.addCleanup(p.stop)
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        self.now = time.time()
        self.j.handle({"event": "Loadout", "timestamp": self.at(0), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": []})

    def at(self, s):
        return ed_outrider.iso_ts(self.now - 3000 + s)

    def drop(self, s, ring="Sys 4 B Ring", body=18, dest=None, ts=None):
        self.j.status_json = {"live": True, "destination": dest}
        self.j.handle({"event": "SupercruiseExit", "timestamp": ts or self.at(s), "StarSystem": "Sys", "SystemAddress": 9,
                       "Body": ring, "BodyID": body, "BodyType": "PlanetaryRing"})

    def prospect(self, s, ts=None, remaining=100.0, lode=None, **mats):
        ev = {"event": "ProspectedAsteroid", "timestamp": ts or self.at(s), "Content": "$AsteroidMaterialContent_High;",
              "Remaining": remaining, "Materials": [{"Name": k, "Proportion": v} for k, v in mats.items()]}
        if lode:
            ev.update(MotherlodeMaterial=lode, MotherlodeMaterial_Localised="Void Opal" if lode == "Opal" else lode)
        self.j.handle(ev)

    def refine(self, s, kind, ts=None):
        self.j.handle({"event": "MiningRefined", "timestamp": ts or self.at(s), "Type": f"${kind}_name;",
                       "Type_Localised": {"opal": "Void Opal"}.get(kind, kind.title())})   # as the game names them

    def leave(self, s, ts=None):
        self.j.handle({"event": "SupercruiseEntry", "timestamp": ts or self.at(s), "StarSystem": "Sys", "SystemAddress": 9})

    def groups(self):
        return {(g["ring"], g["hotspot"]): g for g in self.state.mining_hotspots()["hotspots"]}

    def test_a_hotspot_stint(self):
        hot = {"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Alexandrite_name;;", "Name_Localised": "Alexandrite Hotspot"}
        self.drop(0, dest=hot)
        self.j.handle({"event": "LaunchDrone", "timestamp": self.at(5), "Type": "Prospector"})
        self.prospect(10, platinum=31.5, Painite=4.2)
        self.prospect(20, remaining=60.0, gold=40.0)
        self.prospect(30, lode="Opal", water=12.0)
        for i in range(6):
            self.refine(40 + i, "platinum")
        self.j.handle({"event": "AsteroidCracked", "timestamp": self.at(50), "Body": "Sys 4 B Ring"})
        self.refine(1800, "opal")
        self.leave(1900)
        g = self.groups()[("4 B Ring", "alexandrite")]
        self.assertEqual((g["stints"], g["tons"], g["refined"], g["motherlodes"], g["cracked"], g["seconds"], g["open"]),
                         (1, 7, {"platinum": 6, "opal": 1}, 1, 1, 1800, False))
        self.assertEqual(g["prospects"], [[{"platinum": 31.5, "painite": 4.2}, 1], [{"gold": 40.0}, 0], [{"water": 12.0}, 1]])
        self.assertEqual([(x["name"], x["tons"]) for x in g["ships"]], [("Digger", 7)])
        names = self.state.mining_hotspots()["names"]
        self.assertEqual((names["opal"], names["painite"]), ("Void Opal", "Painite"))
        # live prospects are moments for the page's call-out, with the minerals' names
        p = [m for m in self.j.moments if m["kind"] == "prospect"]
        self.assertEqual([(m["untouched"], m["motherlode"], m["content"]) for m in p], [(True, None, "High"), (False, None, "High"), (True, "opal", "High")])
        self.assertEqual((p[2]["motherlode_name"], p[0]["names"]), ("Void Opal", {"platinum": "Platinum", "painite": "Painite"}))

    def test_your_record_at_the_drop(self):
        """The review's #9: a live drop at a hotspot in a mining ship is a moment (the page says your record there); none
        aimed at the ring itself, in a ship with no mining kit, or for an old line. Each group carries the stint under way
        (open_stint) and the latest closed stint's end, and the strip its system."""
        hot = {"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Alexandrite_name;;"}
        drops = lambda: [(m["ring"], m["hotspot"], m["name"], m["start"]) for m in self.j.moments if m["kind"] == "hotspot_drop"]   # noqa: E731
        self.drop(0, dest=hot)                                   # Loadout without a mining kit: no moment
        self.leave(10)
        self.j.handle({"event": "Loadout", "timestamp": self.at(20), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.drop(30, dest=None)                                 # aimed at the ring: no moment
        self.leave(40)
        self.assertEqual(drops(), [])
        self.drop(100, dest=hot)
        self.prospect(110, platinum=31.5)
        self.refine(120, "platinum")
        self.leave(400)
        self.drop(1000, dest=hot)
        self.prospect(1010, platinum=10.0)
        self.prospect(1020, remaining=50.0, gold=40.0)
        self.refine(1030, "platinum")
        self.assertEqual(drops(), [("4 B Ring", "alexandrite", "Alexandrite", self.at(100)), ("4 B Ring", "alexandrite", "Alexandrite", self.at(1000))])
        g = self.groups()[("4 B Ring", "alexandrite")]
        self.assertEqual((g["stints"], g["last_end"], g["open"]), (2, self.at(120), True))   # its last activity
        self.assertEqual(g["open_stint"], {"start": self.at(1000), "ship_id": 7, "tons": 1, "seconds": 30, "refined": {"platinum": 1}, "prospects": 2,
                                           "cracked": 0, "prospectors": 0})
        self.j.status_json = {"live": True, "flags": 0}
        self.assertEqual(self.state.mining_live()["system"], "9")
        self.leave(1100)
        g = self.groups()[("4 B Ring", "alexandrite")]
        self.assertEqual((g["open_stint"], g["last_end"]), (None, self.at(1030)))
        self.drop(2000, dest=hot, ts="2020-01-01T00:00:00Z")   # an old line: no moment
        self.assertEqual(len(drops()), 2)

    def test_no_hotspot_unknown_and_empty(self):
        ring = {"System": 9, "Body": 18, "Name": "Sys 4 B Ring"}
        self.drop(0, dest=ring)                       # aimed at the ring itself: no hotspot
        self.refine(10, "platinum")
        self.leave(20)
        self.drop(100, ring="Sys 4 A Ring", body=17)  # a drop with nothing done there: not kept
        self.leave(150)
        self.drop(0, ts="2020-01-01T00:00:00Z")       # an older journal: the hotspot is not known
        self.refine(0, "platinum", ts="2020-01-01T00:05:00Z")
        self.leave(0, ts="2020-01-01T00:10:00Z")
        self.assertEqual({k: g["tons"] for k, g in self.groups().items()}, {("4 B Ring", ""): 1, ("4 B Ring", None): 1})

    def relog(self, s, ring="Sys 4 B Ring"):
        """A relog as the game writes it: Shutdown (to the desktop) or not, then LoadGame, then the login's Location."""
        self.j.handle({"event": "Shutdown", "timestamp": self.at(s)})
        self.j.handle({"event": "LoadGame", "timestamp": self.at(s + 20), "Commander": "Tester", "Ship": "python", "ShipID": 7})
        self.j.handle({"event": "Location", "timestamp": self.at(s + 25), "StarSystem": "Sys", "SystemAddress": 9, "Body": ring,
                       "BodyID": 18, "BodyType": "PlanetaryRing", "StarPos": [0, 0, 0]})

    def test_relog_in_the_ring_and_a_reread(self):
        """Review 2026-10-20 M3: the LoadGame the game writes before the login's Location closed the stint, so a relog to
        respawn the rocks split it and filed the rest under an unknown hotspot (the test had sent the Location alone)."""
        hot = {"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Platinum_name;;"}
        self.drop(0, dest=hot)
        self.refine(10, "platinum")
        self.relog(35)
        self.refine(70, "platinum")
        g = self.groups()[("4 B Ring", "platinum")]
        self.assertEqual((g["stints"], g["tons"], g["open"]), (1, 2, True))   # still the same stint, still open
        # a journal re-read rebuilds the stints; the hotspot a live drop was aimed at is kept
        self.db.executescript(ed_outrider.RESET_JOURNAL_DATA)
        self.assertEqual(self.db.execute("SELECT count(*) FROM mining_stints").fetchone()[0], 0)
        self.assertEqual(self.db.execute("SELECT hotspot FROM mining_hotspot_drops").fetchall()[0][0], "platinum")

    def test_sessions_say_where(self):
        """CMDR → Sessions' Where (the author, 2026-10-20): a mining session keeps the ring it mined in (the open stint)
        and the body the SRV mined on, the most tons first."""
        self.j.handle({"event": "LoadGame", "timestamp": self.at(-5), "Commander": "Tester", "Ship": "python", "ShipID": 7})
        self.j.handle({"event": "FSDJump", "timestamp": self.at(-2), "StarSystem": "Sys", "SystemAddress": 9, "StarPos": [0, 0, 0]})
        self.drop(0)
        self.prospect(5, platinum=20.0)
        for s in (10, 20, 30):
            self.refine(s, "platinum")
        self.leave(40)
        self.j.handle({"event": "ApproachBody", "timestamp": self.at(50), "StarSystem": "Sys", "SystemAddress": 9, "Body": "Sys A 1", "BodyID": 3})
        self.j.handle({"event": "Touchdown", "timestamp": self.at(60), "SystemAddress": 9, "Body": "Sys A 1", "BodyID": 3,
                       "PlayerControlled": True, "Latitude": 0, "Longitude": 0})
        self.j.handle({"event": "LaunchSRV", "timestamp": self.at(70), "SRVType": "testbuggy", "ID": 1, "PlayerControlled": True})
        self.refine(80, "gold")
        s = self.state.commander_sessions(now=ed_outrider.ts_seconds(self.at(100)))["sessions"][0]["mining"]
        self.assertEqual(s["places"], [{"id64": "9", "system": "Sys", "body": "4 B Ring", "tons": 3},
                                       {"id64": "9", "system": "Sys", "body": "A 1", "tons": 1}])

    HOT = {"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Platinum_name;;"}

    def login(self, s):
        self.j.handle({"event": "LoadGame", "timestamp": self.at(s), "Commander": "Tester", "Ship": "python", "ShipID": 7})

    def test_the_hotspot_minerals_own_figures(self):
        """The author, 2026-12-25: a hotspot is rated by its own mineral: its share in every rock not mined before, a rock
        prospected twice in a trip counted once (at the journal's shares, not the rounded ones); a trip whose hotspot is
        not known is a guess by what it refined the most, apart from the known ones."""
        self.drop(0, dest=self.HOT)
        self.j.handle({"event": "LaunchDrone", "timestamp": self.at(1), "Type": "Prospector"})
        self.prospect(5, platinum=30.04)
        self.prospect(6, platinum=30.01)               # the same to one decimal: another rock
        self.prospect(7, platinum=30.04)               # prospected again
        self.prospect(8, gold=20.0)
        self.prospect(9, remaining=40.0, platinum=60.0)
        self.refine(10, "platinum")
        self.leave(20)
        self.drop(0, ts="2020-01-01T00:00:00Z")
        self.prospect(0, platinum=12.0, gold=5.0, ts="2020-01-01T00:01:00Z")
        self.refine(0, "gold", ts="2020-01-01T00:05:00Z")
        self.leave(0, ts="2020-01-01T00:10:00Z")
        known, guess = self.groups()[("4 B Ring", "platinum")], self.groups()[("4 B Ring", None)]
        self.assertEqual((known["mineral"], known["guess"], known["prospectors"], [t["rocks"] for t in known["trips"]]),
                         ("platinum", None, 1, [[30.0, 30.0, 0]]))
        self.assertEqual([p[1] for p in known["prospects"]], [1, 1, 0, 1, 0])
        self.assertEqual((guess["mineral"], guess["guess"], [t["rocks"] for t in guess["trips"]]), ("gold", "gold", [[5.0]]))

    def test_which_of_two_same_mineral_hotspots(self):
        """The game names a ring's two Platinum hotspots alike: which one a trip was at is yours to say, with a note on
        each; both kept through a journal re-read, and carried by a relog after a long break."""
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger", "ShipIdent": "DG",
                       "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": [{"Slot": "S", "Item": "int_refinery_size4_class5"}]})
        self.j.handle({"event": "SAASignalsFound", "timestamp": self.at(2), "SystemAddress": 9, "BodyName": "Sys 4 B Ring", "BodyID": 18,
                       "Signals": [{"Type": "Platinum", "Count": 2}, {"Type": "Opal", "Count": 1}], "Genuses": []})
        self.drop(10, dest=self.HOT)
        self.refine(20, "platinum")
        self.j.status_json = {"live": True, "flags": 0}
        post = lambda **kw: self.state.mining_post(dict({"system": "9"}, **kw))   # noqa: E731
        self.assertEqual(self.state.mining_hotspots()["spots"], {"9|Sys 4 B Ring": {"platinum": 2, "opal": 1}})
        live = self.state.mining_live()
        self.assertEqual((live["spots"], live["spot"], live["spot_notes"]), (2, None, {}))
        before = self.j.mining_version
        out, status = post(action="trip", start=self.at(10), hotspot="platinum", spot=2)
        self.assertEqual((status, [(g["hotspot"], g["spot"]) for g in out["hotspots"]]), (200, [("platinum", 2)]))
        self.assertGreater(self.j.mining_version, before)
        out, status = post(action="note", ring="Sys 4 B Ring", hotspot="platinum", spot=2, note="  closest to\n the planet ")
        self.assertEqual((status, out["hotspots"][0]["note"]), (200, "closest to the planet"))
        live = self.state.mining_live()
        self.assertEqual((live["spot"], live["spot_notes"]), (2, {"2": "closest to the planet"}))
        self.assertEqual(live["ring_full"], "Sys 4 B Ring")   # what a note from Now is kept under
        self.assertIn("4 B Ring · Platinum 2 ·", live["text"])
        self.relog(1500)                                 # after a long break: a new trip, still there
        self.refine(1600, "platinum")
        self.assertEqual([(g["spot"], g["stints"]) for g in self.state.mining_hotspots()["hotspots"]], [(2, 2)])
        self.db.executescript(ed_outrider.RESET_JOURNAL_DATA)
        self.assertEqual([self.db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("mining_stints", "mining_marks", "mining_notes")], [0, 2, 1])

    def test_a_lone_hotspots_note_reaches_now(self):
        """A ring with one hotspot of the mineral (or never mapped): its note, under 0, is Now's too."""
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger", "ShipIdent": "DG",
                       "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": [{"Slot": "S", "Item": "int_refinery_size4_class5"}]})
        self.drop(10, dest=self.HOT)
        self.refine(20, "platinum")
        self.j.status_json = {"live": True, "flags": 0}
        self.assertEqual(self.state.mining_live()["spot_notes"], {})
        self.state.mining_post({"action": "note", "system": "9", "ring": "Sys 4 B Ring", "hotspot": "platinum", "spot": None, "note": "far side"})
        self.assertEqual(self.state.mining_live()["spot_notes"], {"0": "far side"})

    def test_your_word_is_checked_and_taken_back(self):
        self.drop(0, dest=self.HOT)
        self.refine(10, "platinum")
        self.leave(20)
        post = lambda **kw: self.state.mining_post(dict({"action": "trip", "system": "9", "start": self.at(0)}, **kw))   # noqa: E731
        for bad, status in (({"hotspot": "gold"}, 400), ({"hotspot": "platinum", "spot": 0}, 400), ({"hotspot": "platinum", "spot": True}, 400),
                            ({"hotspot": "", "spot": 1}, 400), ({"system": "x", "hotspot": ""}, 400), ({"system": "9" * 20, "hotspot": ""}, 400),
                            ({"action": "drop"}, 400), ({"action": "note", "hotspot": "platinum", "ring": "Sys 4 B Ring"}, 400),
                            ({"hotspot": "platinum", "start": "no"}, 404), ({"action": "note", "hotspot": "platinum", "ring": "X", "note": "a"}, 404)):
            self.assertEqual(post(**bad)[1], status, bad)
        self.assertEqual(post(hotspot="opal")[0]["hotspots"][0]["hotspot"], "opal")
        self.assertEqual(post(hotspot="")[0]["hotspots"][0]["hotspot"], "")
        self.assertEqual(post(hotspot=None)[0]["hotspots"][0]["hotspot"], "platinum")   # the live drop's again
        note = {"action": "note", "ring": "Sys 4 B Ring", "hotspot": "platinum"}
        self.assertEqual(len(post(**note, note="x" * 500)[0]["hotspots"][0]["note"]), 200)
        self.assertIsNone(post(**note, note=" ")[0]["hotspots"][0]["note"])

    def test_sessions_by_hotspot(self):
        """Sessions: a login's rocks by hotspot, a row each; a trip that went on through a relog is split by login, its tons
        not said there (they are the trip's, not the login's)."""
        self.login(-5)
        self.drop(0, dest=self.HOT)
        self.prospect(5, platinum=30.0)
        self.j.handle({"event": "LaunchDrone", "timestamp": self.at(6), "Type": "Prospector"})
        self.refine(10, "platinum")
        self.leave(20)
        self.drop(30, dest=dict(self.HOT, Name="$SAA_RingHotspot:#type=$Painite_name;;"))
        self.prospect(35, painite=10.0)
        self.relog(40)                                   # LoadGame at 60
        self.prospect(70, gold=50.0)
        self.leave(80)
        got = self.state.commander_sessions(now=ed_outrider.ts_seconds(self.at(100)))["sessions"]
        rows = [[(h["ring"], h["hotspot"], h["tons"], h["prospected"], h["rocks"]) for h in s["mining"]["hotspots"]] for s in got]
        self.assertEqual(got[1]["mining"]["hotspots"][0]["prospects"], [[{"platinum": 30.0}, 1]])   # every mineral: the page's hits
        # a whole trip's what, time and limpets on its row (2026-12-25: they were blank); none for one split by a relog
        figs = [[(h["refined"], h["seconds"], h["prospectors"]) for h in x["mining"]["hotspots"]] for x in got]
        self.assertEqual(figs, [[(None, None, None)], [({"platinum": 1}, 10, 1), (None, None, None)]])
        self.assertEqual(rows, [[("4 B Ring", "painite", None, 1, [0])],
                                [("4 B Ring", "platinum", 1, 1, [30.0]), ("4 B Ring", "painite", None, 1, [10.0])]])

    def crack(self, s):
        self.j.handle({"event": "AsteroidCracked", "timestamp": self.at(s), "Body": "Sys 4 B Ring"})

    def cores(self):
        return [c for h in self.state.mining_hotspots()["hotspots"] for t in h["trips"] for c in t["cores"]]

    def test_each_core_and_its_tons(self):
        """2026-12-25: a trip keeps each core: a rock prospected twice is one core, the tons go to the core cracked last, one
        left uncracked gives none, laser tons are nobody's; the hotspot's figures are not percentages of a mineral that no
        rock ever lists; Now's line and the recap say them."""
        self.jump(-50)
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.drop(2, dest=dict(self.HOT, Name="$SAA_RingHotspot:#type=$Rhodplumsite_name;;"))
        self.j.status_json = {"live": True, "flags": 0}
        text = lambda: self.state.mining_live(now=ed_outrider.ts_seconds(self.at(1000)))["text"]   # noqa: E731
        self.prospect(5, gold=12.0)
        self.assertNotIn("cores", text())
        self.prospect(10, lode="Rhodplumsite", gold=12.5)
        self.prospect(15, lode="Rhodplumsite", gold=12.5)        # the same rock again
        self.assertIn(" · cores 1/2 (50 %)", text())
        self.crack(60)
        for i in range(12):
            self.refine(70 + i, "rhodplumsite")
        self.refine(85, "gold")
        self.prospect(100, lode="Serendibite", gold=3.0)         # left alone
        self.prospect(200, lode="Monazite", gold=7.0)
        self.crack(260)
        for i in range(10):
            self.refine(270 + i, "monazite")
        self.assertIn(" · cores 3/4 (75 %) · 2 cracked · 22 t · last Monazite 10 t", text())
        self.refine(900, "monazite")                             # long after: not the core's
        self.assertEqual(self.cores(), [["rhodplumsite", 1, 12], ["serendibite", 0, 0], ["monazite", 1, 10]])
        d = self.state.mining_hotspots()
        self.assertEqual((d["hotspots"][0]["motherlodes"], d["hotspots"][0]["trips"][0]["rocks"]), (3, []))
        self.assertTrue({"rhodplumsite", "opal"} <= set(d["core_only"]) and "platinum" not in d["core_only"])
        self.assertEqual(d["names"]["serendibite"], "Serendibite")
        self.leave(1000)
        self.dock(1100)
        self.assertEqual([(m["cracked"], m["core_tons"]) for m in self.j.moments if m["kind"] == "mining_recap"], [(2, 22)])

    def test_a_core_put_right_by_its_tons(self):
        """The journal never says which asteroid was cracked: the newest core found is taken, and the first ton of an
        earlier one puts it right; one cracked unprospected is named by its first ton."""
        self.drop(0)
        self.prospect(5, lode="Opal", water=12.0)
        self.prospect(10, lode="Alexandrite", water=9.0)
        self.crack(60)
        self.refine(70, "opal")
        self.refine(71, "opal")
        self.crack(100)
        self.refine(110, "alexandrite")
        self.crack(200)
        self.refine(205, "water")                                # a laser's
        self.refine(210, "lowtemperaturediamond")
        self.assertEqual(self.cores(), [["opal", 1, 2], ["alexandrite", 1, 1], ["lowtemperaturediamond", 1, 1]])

    def tons(self, s, mineral, n, every=10):
        for i in range(n):
            self.refine(s + i * every, mineral)

    def test_laser_tons_after_a_core_of_the_same_mineral(self):
        """Review 2026-12-25 #8: each laser ton kept the core going, 45 t and rising."""
        self.drop(0)
        self.prospect(1, lode="LowTemperatureDiamond", water=9.0)
        self.crack(10)
        self.tons(20, "lowtemperaturediamond", 15)
        self.tons(700, "lowtemperaturediamond", 30, 120)
        self.assertEqual(self.cores(), [["lowtemperaturediamond", 1, 15]])
        self.prospect(5000, lode="LowTemperatureDiamond", water=8.0)
        self.crack(5010)
        self.tons(5020, "lowtemperaturediamond", 40, 5)          # lasering at once
        self.assertEqual(self.cores()[1], ["lowtemperaturediamond", 1, 20])

    def test_a_core_only_minerals_core_has_no_limit(self):
        self.drop(0)
        self.prospect(1, lode="Opal", water=9.0)
        self.crack(10)
        self.tons(200, "opal", 18, 60)                           # collected slowly
        self.assertEqual(self.cores(), [["opal", 1, 18]])

    def test_a_stray_laser_ton_does_not_keep_the_crack(self):
        """#4, #9: a bromellite core skipped, an opal one cracked, one last bromellite ton off the lasers."""
        self.drop(0)
        self.prospect(1, lode="Bromellite", water=9.0)
        self.prospect(50, lode="Opal", water=8.0)
        self.crack(60)
        self.tons(65, "bromellite", 1)
        self.tons(80, "opal", 15)
        self.assertEqual(self.cores(), [["bromellite", 0, 0], ["opal", 1, 15]])

    def test_a_second_core_of_the_mineral_soon_after_the_first(self):
        """#5: the first alexandrite core took the second's tons, and the monazite one's went to nobody."""
        self.drop(0)
        self.prospect(1, lode="Alexandrite", water=9.0)
        self.crack(10)
        self.tons(20, "alexandrite", 15)
        self.prospect(180, lode="Alexandrite", water=8.0)
        self.prospect(200, lode="Monazite", water=7.0)
        self.crack(240)
        self.tons(260, "alexandrite", 14)
        self.crack(700)
        self.tons(710, "monazite", 13)
        self.assertEqual(self.cores(), [["alexandrite", 1, 15], ["alexandrite", 1, 14], ["monazite", 1, 13]])

    def test_a_core_never_prospected_beside_a_skipped_one(self):
        """#6: its tons were nobody's, and the skipped core read as cracked."""
        self.drop(0)
        self.prospect(1, lode="Bromellite", water=9.0)
        self.crack(60)
        self.tons(80, "monazite", 12)
        self.assertEqual(self.cores(), [["bromellite", 0, 0], ["monazite", 1, 12]])
        self.crack(400)                                          # the bromellite one after all, and a stray platinum ton
        self.tons(410, "bromellite", 13)
        self.crack(1200)
        self.tons(1210, "platinum", 1)
        self.tons(1230, "opal", 12)
        self.assertEqual(self.cores(), [["bromellite", 1, 13], ["monazite", 1, 12], ["opal", 1, 12]])

    def test_a_reread_carries_no_mark_again(self):
        """#2: a re-read marked the trip after a relog by today's marks: one you took off came back."""
        def play():
            self.drop(0, dest=self.HOT)
            self.refine(10, "platinum")
            self.relog(1500)
            self.refine(1600, "platinum")
        marks = lambda: [r[0] for r in self.db.execute("SELECT start_ts FROM mining_marks")]   # noqa: E731
        play()
        first, second = [r[0] for r in self.db.execute("SELECT start_ts FROM mining_stints ORDER BY start_ts")]
        self.assertEqual(self.state.mining_post({"action": "trip", "system": "9", "start": first, "hotspot": "platinum", "spot": 2})[1], 200)
        self.db.executescript(ed_outrider.RESET_JOURNAL_DATA)
        play()
        self.assertEqual(marks(), [first])
        self.assertEqual(len(self.db.execute("SELECT * FROM mining_stints").fetchall()), 2)

    def test_a_mark_wakes_the_pages(self):
        """#3: the tablet and the overlay kept the old one until something else changed."""
        self.drop(0, dest=self.HOT)
        start = self.db.execute("SELECT start_ts FROM mining_stints").fetchone()[0]
        v = self.state.version
        self.state.mining_post({"action": "trip", "system": "9", "start": "never", "hotspot": "platinum"})
        self.assertEqual(self.state.version, v)
        self.state.mining_post({"action": "trip", "system": "9", "start": start, "hotspot": "platinum", "spot": 1})
        self.assertGreater(self.state.version, v)

    def test_a_logins_own_cores(self):
        """Sessions: a trip that went on through a relog gives each login the cores cracked in it."""
        self.login(-5)
        self.drop(0, dest=self.HOT)
        self.prospect(5, lode="Opal", water=12.0)
        self.crack(10)
        self.refine(20, "opal")
        self.relog(40)                                   # LoadGame at 60
        self.prospect(70, lode="Alexandrite", water=8.0)
        self.crack(75)
        self.leave(80)
        got = self.state.commander_sessions(now=ed_outrider.ts_seconds(self.at(100)))["sessions"]
        self.assertEqual([[h["cores"] for h in s["mining"]["hotspots"]] for s in got], [[[["alexandrite", 1, 0]]], [[["opal", 1, 1]]]])

    def recaps(self):
        return [(m["ring"], m["tons"], m["seconds"], m["motherlodes"], m["stints"], m["top"], m["how"], m["system"])
                for m in self.j.moments if m["kind"] == "mining_recap"]

    def jump(self, s, system=9, name="Sys", ts=None):
        self.j.handle({"event": "FSDJump", "timestamp": ts or self.at(s), "StarSystem": name, "SystemAddress": system,
                       "StarPos": [system, 0, 0]})

    def dock(self, s, ts=None):
        self.j.handle({"event": "Docked", "timestamp": ts or self.at(s), "StationName": "Hub", "StationType": "Coriolis",
                       "MarketID": 5, "StarSystem": "Sys", "SystemAddress": 9, "Taxi": False, "Multicrew": False})

    def test_a_restart_does_not_repeat_the_recap(self):
        """Sweep 2026-11-09: recap_mark lived in memory only, so a restart between two docks said the same recap again."""
        self.jump(-50)
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.drop(2)
        self.prospect(10, lode="Opal", water=12.0)
        for i in range(22):
            self.refine(100 + i * 40, "platinum")
        self.leave(1000)
        self.dock(1100)
        self.assertEqual(len(self.recaps()), 1)
        self.j = ed_outrider.Journals(self.db)
        self.j.handle({"event": "Undocked", "timestamp": self.at(1200), "StationName": "Hub", "StationType": "Coriolis", "MarketID": 5})
        self.dock(1300)
        self.assertEqual(self.recaps(), [])

    def test_a_re_read_does_not_repeat_the_recap(self):
        """Fable round 14: a re-read replays an old death, which moved the kept recap_mark back before the last recap,
        so the next jump out said it again."""
        self.jump(-50)
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.drop(2)
        self.prospect(10, lode="Opal", water=12.0)
        for i in range(22):
            self.refine(100 + i * 40, "platinum")
        self.leave(1000)
        self.dock(1100)
        self.assertEqual(len(self.recaps()), 1)
        mark = self.j.recap_mark
        self.j = ed_outrider.Journals(self.db)
        self.j.handle({"event": "Died", "timestamp": "2021-01-01T00:00:00Z"})   # an old death, read again
        self.assertEqual(self.j.recap_mark, mark)
        self.j.handle({"event": "Undocked", "timestamp": self.at(1200), "StationName": "Hub", "StationType": "Coriolis", "MarketID": 5})
        self.dock(1300)
        self.assertEqual(self.recaps(), [])

    def test_the_recap_on_leaving_or_docking(self):
        """Round 10's S21: a recap as you dock or jump away after mining, never at a ring exit (the author's answer 17):
        the ring of the latest stint, its stints since you arrived (or since the last recap), MINING_RECAP_MIN_T tons at
        least; none after a death, in a ship with no mining kit, or for a line read late."""
        self.jump(-50)
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.drop(2)
        self.prospect(10, lode="Opal", water=12.0)
        for i in range(18):
            self.refine(100 + i * 50, "platinum")   # the last at 950
        self.leave(1000)
        self.drop(1100)
        self.prospect(1110, lode="Opal", water=12.0)
        for i in range(4):
            self.refine(1200 + i * 100, "opal")      # the last at 1500
        self.leave(1600)
        self.assertEqual(self.recaps(), [])          # leaving the ring: not yet
        self.dock(1700)
        self.assertEqual(self.recaps(), [("4 B Ring", 22, 948 + 400, 2, 2, ["platinum", "Platinum", 18], "dock", "9")])
        self.jump(1800, system=10, name="Next")       # nothing mined since the recap
        self.assertEqual(len(self.recaps()), 1)
        # back, under MINING_RECAP_MIN_T, then jumping straight out of the ring: none
        self.jump(2000)
        self.drop(2100)
        for i in range(5):
            self.refine(2110 + i, "platinum")
        self.jump(2200, system=10, name="Next")
        self.assertEqual(len(self.recaps()), 1)
        # a death ends a stint with nothing said, even when you dock in that system after the respawn
        self.jump(3000)
        self.drop(3100)
        for i in range(25):
            self.refine(3110 + i, "platinum")
        self.j.handle({"event": "Died", "timestamp": self.at(3200)})
        self.dock(3300)
        self.assertEqual(len(self.recaps()), 1)
        # mined since the death and jumped away from the ring: the recap counts from it
        self.drop(3400)
        for i in range(20):
            self.refine(3410 + i, "platinum")
        self.jump(3500, system=10, name="Next")
        self.assertEqual(self.recaps()[-1][:2] + self.recaps()[-1][6:], ("4 B Ring", 20, "jump", "9"))
        # an old line (a re-read): nothing
        self.jump(0, ts="2020-01-01T00:00:00Z")
        self.assertEqual(len(self.recaps()), 2)

    def test_the_stints_best_rock(self):
        """Plan 2026-11-06, part 3: each prospect moment carries `best`, the highest share of each mineral among the
        untouched rocks before it in this stint (a rock already mined never counts, nor the rock itself, nor another
        stint's); None for the first."""
        self.drop(0)
        self.prospect(10, platinum=20.0, gold=5.0)
        self.prospect(20, remaining=60.0, platinum=50.0)   # mined before: not a best
        self.prospect(30, platinum=31.5)
        self.prospect(40, platinum=25.0, painite=8.0)
        self.leave(50)
        self.drop(100)                                     # a new stint starts afresh
        self.prospect(110, gold=12.0)
        self.assertEqual([m["best"] for m in self.j.moments if m["kind"] == "prospect"],
                         [None, {"platinum": 20.0, "gold": 5.0}, {"platinum": 20.0, "gold": 5.0},
                          {"platinum": 31.5, "gold": 5.0}, None])
        self.assertEqual(ed_outrider.prospect_best([[{"water": 3}, 0], "junk", [{"water": 9.5}, 1]]), {"water": 9.5})
        self.assertIsNone(ed_outrider.prospect_best([[{"water": 3}, 0]]))

    def test_the_recap_names_the_best_rock(self):
        """Plan 2026-11-06, part 3 (Q7): the recap's `best` is the best untouched rock in the mineral refined most,
        else the richest share of any; None when no rock prospected was untouched."""
        self.jump(-50)
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 128, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        best = lambda: [m["best"] for m in self.j.moments if m["kind"] == "mining_recap"]   # noqa: E731
        self.drop(2)
        self.prospect(10, platinum=31.5, gold=40.0)
        self.prospect(20, remaining=50.0, platinum=60.0)
        for i in range(20):
            self.refine(100 + i, "platinum")
        self.leave(200)
        self.dock(300)
        self.assertEqual(best(), [["platinum", "Platinum", 31.5]])
        self.jump(400, system=10, name="Next")
        self.jump(450)                                     # back (the ring is in system 9)
        self.drop(500)
        self.prospect(510, gold=22.0)                      # no untouched platinum: the richest of any
        for i in range(20):
            self.refine(600 + i, "platinum")
        self.jump(700, system=10, name="Next")
        self.jump(750)
        self.drop(800)
        self.prospect(810, remaining=40.0, platinum=60.0)  # only rocks mined before: none
        for i in range(20):
            self.refine(900 + i, "platinum")
        self.jump(1000, system=10, name="Next")
        self.assertEqual(best()[1:], [["gold", "Gold", 22.0], None])

    def test_no_recap_in_a_ship_without_mining_kit(self):
        self.jump(-50)   # the Loadout of setUp has no mining kit
        self.drop(0)
        for i in range(30):
            self.refine(10 + i, "platinum")
        self.leave(100)
        self.dock(200)
        self.assertEqual(self.recaps(), [])

    def test_back_in_the_ring_after_a_long_break(self):
        """Over MINING_RELOG_GAP_S away (logged out for the night in the ring): a new stint, still the hotspot you
        dropped on; logging in elsewhere ends it at its last ton."""
        self.drop(0, dest={"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Platinum_name;;"})
        self.refine(10, "platinum")
        self.relog(10 + ed_outrider.MINING_RELOG_GAP_S + 60)
        self.refine(ed_outrider.MINING_RELOG_GAP_S + 200, "platinum")
        g = self.groups()[("4 B Ring", "platinum")]
        self.assertEqual((g["stints"], g["tons"]), (2, 2))
        self.j.handle({"event": "LoadGame", "timestamp": self.at(ed_outrider.MINING_RELOG_GAP_S + 300), "Commander": "Tester"})
        self.j.handle({"event": "Location", "timestamp": self.at(ed_outrider.MINING_RELOG_GAP_S + 305), "StarSystem": "Sys",
                       "SystemAddress": 9, "Body": "Sys", "BodyID": 0, "BodyType": "Star", "StarPos": [0, 0, 0]})   # elsewhere
        self.assertEqual(self.db.execute("SELECT count(*), max(end_ts) FROM mining_stints WHERE open = 0").fetchone()[:],
                         (2, self.at(ed_outrider.MINING_RELOG_GAP_S + 200)))   # ended at its last ton

    def test_a_legacy_stint_is_not_todays_ship(self):
        """Review 2026-10-20 L3: a stint from a legacy folder read after the live one was credited to the ship flown now
        (self.ship), where the rest of the reader takes a line older than the Loadout as an unknown ship."""
        old = "2024-03-01T09:00:00Z"
        self.drop(0, ts=old)
        self.refine(0, "platinum", ts="2024-03-01T09:01:00Z")
        self.leave(0, ts="2024-03-01T09:30:00Z")
        row = self.db.execute("SELECT ship_id, ship FROM mining_stints WHERE start_ts=?", (old,)).fetchone()
        self.assertEqual(tuple(row), (None, None))

    def test_the_mining_strip(self):
        """D: while you mine in a ring (an open stint, normal space, a mining ship): the ring and hotspot, t/h, the hold,
        limpets, minutes to full, and the line in words (Now and the overlay's system strip); nothing otherwise."""
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 64, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.j.handle({"event": "Cargo", "timestamp": self.at(2), "Vessel": "Ship", "Count": 10,
                       "Inventory": [{"Name": "drones", "Count": 10, "Stolen": 0}]})
        self.drop(10, dest={"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Platinum_name;;"})
        for i in range(30):
            self.refine(20 + i * 60, "platinum")
        now = ed_outrider.ts_seconds(self.at(10)) + 1800   # half an hour after the drop: 30 t, 60 t/h
        self.j.status_json = {"live": True, "flags": 0}
        m = self.state.mining_live(now=now)
        self.assertEqual((m["ring"], m["hotspot"], m["tons"], m["tph"], m["count"], m["free"], m["limpets"], m["full_min"]),
                         ("4 B Ring", "platinum", 30, 60.0, 40, 24, 10, 24))
        self.assertEqual(m["text"], "⛏ 4 B Ring · Platinum · 60 t/h · hold 40/64 t (Platinum 30) · limpets 10 · full in ~24 min")
        # in supercruise, Status.json not live, or a ship with no mining kit: nothing
        self.j.status_json = {"live": True, "flags": ed_outrider.FLAG_SUPERCRUISE}
        self.assertIsNone(self.state.mining_live(now=now))
        self.j.status_json = {"live": False, "flags": 0}
        self.assertIsNone(self.state.mining_live(now=now))
        # the overlay's system strip: a third line while mining
        import outrider.overlay as O
        pal = O.palette("elite") if hasattr(O, "palette") else None
        if pal:
            info = {"name": "Sys", "mining": m["text"]}
            texts = [r[0] for it in O.strip_panel(info, pal)["items"] for r in it.get("runs", [])]
            self.assertIn(m["text"], texts)
            # the cores make it longer: rows of its own, never past the canvas
            long = " · ".join(["⛏ 4 B Ring", "cores 12 found", "last Low Temperature Diamonds 18 t", "limpets 80 (+12 by synthesis)"] * 3)
            p = O.strip_panel(dict(info, mining=long), pal)
            rows = [it["runs"][0][0] for it in p["items"] if it.get("runs")][1:]
            rows = [r for r in rows if r in long]
            self.assertEqual(" · ".join(rows), long)
            self.assertGreater(len(rows), 1)
            self.assertTrue(all(O.text_width(r, "normal") <= O.CANVAS_W - 40 - O.PAD * 2 - 10 for r in rows))

    def test_synthesised_limpets_reach_the_hold(self):
        """Review 8: the strip says "(+N by synthesis)"; following it, the game writes Synthesis and a Cargo count only
        (the author's journals, 2024-10-13), so the new limpets never showed. Now 4 per Limpet Basic."""
        import outrider.cargo as cargo
        import outrider.materials as materials
        self.assertEqual(cargo.SYNTH_LIMPETS, materials.LIMPETS_PER_SYNTH)
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 64, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.j.handle({"event": "LoadGame", "timestamp": self.at(2), "Commander": "X"})
        self.j.handle({"event": "Materials", "timestamp": self.at(3), "Raw": [{"Name": "iron", "Count": 40}, {"Name": "nickel", "Count": 40}]})
        self.j.handle({"event": "Cargo", "timestamp": self.at(4), "Vessel": "Ship", "Count": 3,
                       "Inventory": [{"Name": "drones", "Count": 2, "Stolen": 0}, {"Name": "platinum", "Count": 1, "Stolen": 0}]})
        self.drop(10, dest={"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Platinum_name;;"})
        self.j.status_json = {"live": True, "flags": 0}
        self.assertEqual((self.state.mining_live()["limpets"], self.state.mining_live()["limpets_synth"]), (2, 16))
        self.j.handle({"event": "Synthesis", "timestamp": self.at(30), "Name": "Limpet Basic",
                       "Materials": [{"Name": "iron", "Count": 10}, {"Name": "nickel", "Count": 10}]})
        self.j.handle({"event": "Cargo", "timestamp": self.at(33), "Vessel": "Ship", "Count": 7})
        m = self.state.mining_live()
        self.assertEqual((m["limpets"], m["limpets_synth"]), (6, 12))
        self.assertIn("hold 7/64 t", m["text"])
        # any other synthesis puts nothing in the hold
        self.j.handle({"event": "Synthesis", "timestamp": self.at(40), "Name": "FSD Basic",
                       "Materials": [{"Name": "carbon", "Count": 1}]})
        self.assertEqual(self.state.mining_live()["limpets"], 6)

    def test_the_strip_says_the_limpets_you_could_synthesise(self):
        """The review's #10: under LIMPETS_SYNTH_SHOW limpets the strip adds what your materials make, whole syntheses
        that fit the free hold; not with the materials from before this login."""
        self.j.handle({"event": "Loadout", "timestamp": self.at(1), "Ship": "python", "ShipID": 7, "ShipName": "Digger",
                       "ShipIdent": "DG", "CargoCapacity": 64, "MaxJumpRange": 20.0, "Modules": [{"Slot": "Slot01", "Item": "int_refinery_size4_class5"}]})
        self.j.handle({"event": "LoadGame", "timestamp": self.at(2), "Commander": "X"})
        self.j.handle({"event": "Materials", "timestamp": self.at(3), "Raw": [{"Name": "iron", "Count": 25}, {"Name": "nickel", "Count": 40}]})
        self.j.handle({"event": "Cargo", "timestamp": self.at(4), "Vessel": "Ship", "Count": 4,
                       "Inventory": [{"Name": "drones", "Count": 4, "Stolen": 0}]})
        self.drop(10, dest={"System": 9, "Body": 18, "Name": "$SAA_RingHotspot:#type=$Platinum_name;;"})
        self.j.status_json = {"live": True, "flags": 0}
        m = self.state.mining_live()
        self.assertEqual((m["limpets"], m["free"], m["limpets_synth"]), (4, 60, 8))   # iron 25: two syntheses
        self.assertIn("limpets 4 (+8 by synthesis)", m["text"])
        self.j.handle({"event": "Cargo", "timestamp": self.at(20), "Vessel": "Ship", "Count": 59,
                       "Inventory": [{"Name": "drones", "Count": 4, "Stolen": 0}, {"Name": "platinum", "Count": 55, "Stolen": 0}]})
        self.assertEqual(self.state.mining_live()["limpets_synth"], 4)          # 5 t free: one synthesis fits
        self.j.handle({"event": "LoadGame", "timestamp": self.at(400), "Commander": "X"})   # a login with no Materials line
        m = self.state.mining_live()
        self.assertIsNone(m["limpets_synth"])
        self.assertIn("limpets 4 ·", m["text"] + " ·")

    def test_limpets_makeable(self):
        import outrider.materials as M
        st = {"counts": {"iron": 25, "nickel": 40}, "recipes": {}}
        self.assertEqual([M.limpets_makeable(st, f) for f in (100, 5, 3, None, True)], [8, 4, 0, None, None])
        own = dict(st, recipes={"Limpet Basic": {"materials": {"iron": 5, "nickel": 5}, "n": 1}})   # your own recipe wins
        self.assertEqual(M.limpets_makeable(own, 100), 20)

    def test_what_mined_ore_sold_for(self):
        self.db.execute("INSERT INTO mining_sales (ts, source, commodity, tons, mined_tons, total, mined_total, own_carrier) "
                        "VALUES ('t1', 's', 'platinum', 10, 10, 2000000, 2000000, 0), ('t2', 's', 'platinum', 10, 10, 1000000, 1000000, 0), "
                        "('t3', 's', 'painite', 5, 5, 9000000, 9000000, 1)")
        self.assertEqual(self.state.mining_hotspots()["per_ton"], {"platinum": 150000})   # your own carrier left out


if __name__ == "__main__":
    unittest.main()
