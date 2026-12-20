"""The nearest places to sell (State.maybe_find_sellers, sellers_summary): Now's at-risk line names one you can fly to.
Fakes only, no Spansh."""
import asyncio
import contextlib
import io
import json
import types
import unittest

from support import ed_outrider  # also puts the repository root on sys.path
import outrider.cargo as cargo  # noqa: E402


def place(name, d, carrier):
    return {"name": name, "system": f"Sys {name}", "id64": str(1000 + d), "distance": d,
            "type": cargo.CARRIER_TYPE if carrier else "Coriolis Starport", "updated_at": "2026-10-29T00:00:00Z",
            "ls": 100, "large_pad": True, "x": float(d), "y": 0.0, "z": 0.0}


class Sellers(unittest.TestCase):
    def setUp(self):
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        self.j.pos = {"id64": 1, "name": "Deep", "x": 0.0, "y": 0.0, "z": 0.0}
        self.asked = []

        async def stations(service, pos, size=20, permanent=False):
            self.asked.append((service, permanent))
            if permanent:
                return [place("Far Port", 900, False)]
            return [place(f"C{i}", 10 + i, True) for i in range(20)]   # the 20 nearest: other players' carriers
        self.dssa_asked = []

        async def get_if_changed(url, etag, modified):
            self.dssa_asked.append(url)
            return 304, None, None, None
        self.state.spansh = types.SimpleNamespace(stations=stations, get_if_changed=get_if_changed)

    def test_all_carriers_nearest(self):
        """Review 8: when the 20 nearest UC / Vista places are all other players' carriers, the nearest permanent
        stations are asked for too, so Now's sell line names a place (it named none, far out where it matters most)."""
        async def go():
            self.state.maybe_find_sellers()
            await self.state.seller_task
        asyncio.run(go())
        self.assertEqual(self.asked, [("Universal Cartographics", False), ("Vista Genomics", False),
                                      ("Universal Cartographics", True), ("Vista Genomics", True)])
        self.assertEqual(self.dssa_asked, [ed_outrider.DSSA_URL])   # the DSSA list asked for with them (issue #28)
        s = self.state.sellers_summary()
        self.assertEqual((s["uc"]["sell"]["name"], s["vista"]["sell"]["name"], s["uc"]["nearest"]["name"]),
                         ("Far Port", "Far Port", "C0"))


def dssa(callsign, name, system, x, services, seen=None):
    """One carrier as EDAstro's DSSA-carriers.json writes it."""
    return {"status": "Carrier Operational", "callsign": callsign, "name": name, "designatedSystem": system,
            "lastSeenSystem": seen or system, "lastSeenDate": "2026-11-27 06:09:23", "until": "December 31, 2030",
            "coords": {"x": str(x), "y": "0", "z": "0"}, "services": services}


class DssaSellers(unittest.TestCase):
    """Issue #28 (Hiner399, 2026-12-01): far out, Now's sell line named a colony 9,492 ly away while a DSSA carrier,
    stationed for explorers, was much nearer: DSSA carriers count as places to sell, and Universal Cartographics at a
    carrier pays 75 % (Vista in full)."""
    def setUp(self):
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        self.j.pos = {"id64": 1, "name": "Deep", "x": 0.0, "y": 0.0, "z": 0.0}
        self.uc = [place("Colony", 9492, False), place("ABC-123", 300, True)]   # Spansh: a far station, a carrier
        ed_outrider.meta_set(self.db, "sellers", {"pos": dict(self.j.pos), "fetched": 0, "uc": self.uc,
                                                  "vista": [place("Colony", 9492, False)]})

    def keep(self, rows, checked=1.0):
        ed_outrider.meta_set(self.db, "dssa", {"checked": checked, "data": rows})

    def test_a_dssa_carrier_is_a_place_to_sell(self):
        self.keep([dssa("TFF-34Z", "DSSA Sleeper Service", "Oorb", 120, ["Repair", "UC", "Vista", "Genomics"]),
                   dssa("AWY-001", "DSSA Away", "Home", 50, ["UC"], seen="Restock Run"),   # away: not where listed
                   dssa("UCO-001", "DSSA Carto Only", "Carto", 80, ["UC"])])
        s = self.state.sellers_summary()
        uc, vista = s["uc"]["sell"], s["vista"]["sell"]
        self.assertEqual((uc["name"], uc["carrier_name"], uc["system"], uc["dssa"], uc["uc_share"]),
                         ("UCO-001", "DSSA Carto Only", "Carto", True, 0.75))
        self.assertEqual((vista["name"], vista["uc_share"]), ("TFF-34Z", 0.75))   # (a Vista sale pays in full)
        self.assertNotIn("AWY-001", [x["name"] for x in (s["uc"]["nearest"], s["uc"]["fresh"], uc)])
        self.assertEqual(s["uc"]["station"]["name"], "Colony")
        self.assertIsNone(s["uc"]["station"]["uc_share"])                  # a station pays in full
        self.assertEqual(s["uc"]["nearest"]["name"], "UCO-001")
        self.assertTrue(s["uc"]["fresh"]["dssa"])                          # trusted whatever its report's age
        json.dumps(s)                                                      # the payload stays JSON (services a list)

    def test_spansh_report_of_a_dssa_carrier_gives_way(self):
        """One place per carrier: the list's, with Spansh's id64 when Spansh puts it in the same system (🎯)."""
        self.uc.append(dict(place("TFF-34Z", 120, True), system="Oorb", id64="777"))
        ed_outrider.meta_set(self.db, "sellers", {"pos": dict(self.j.pos), "fetched": 0, "uc": self.uc, "vista": []})
        self.keep([dssa("TFF-34Z", "DSSA Sleeper Service", "Oorb", 120, ["Repair"])])   # the list omits UC: Spansh has it
        s = self.state.sellers_summary()
        rows = [x for x in (s["uc"]["sell"], s["uc"]["nearest"]) if x["name"] == "TFF-34Z"]
        self.assertTrue(rows and all(x["dssa"] and x["id64"] == "777" for x in rows), rows)

    def test_your_own_carrier_pays_less_for_uc_too(self):
        """2026-12-20: 46 of the author's 47 bonuses at their own carrier are multiples of 750, not 1,000."""
        self.j.carrier = {"callsign": "OWN-001"}
        own = {"callsign": "OWN-001", "x": 10.0, "y": 0.0, "z": 0.0, "system": "Near", "id64": 5, "distance": 10, "has_uc": True}
        with unittest.mock.patch.object(self.state, "carrier_summary", lambda *a, **k: own):
            x = self.state.sellers_summary()["uc"]["sell"]
        self.assertEqual((x["name"], x["yours"], x["uc_share"]), ("OWN-001", True, 0.75))

    def test_other_carriers_pay_less_for_uc(self):
        self.keep([])
        s = self.state.sellers_summary()
        self.assertEqual(s["uc"]["nearest"]["name"], "ABC-123")
        self.assertEqual((s["uc"]["nearest"]["uc_share"], s["uc"]["nearest"]["dssa"]), (0.75, False))
        self.assertEqual(s["uc"]["sell"]["name"], "Colony")                # another player's carrier is never the pick

    def test_a_failed_dssa_check_never_stops_the_lookup(self):
        asked = []

        async def stations(service, pos, size=20, permanent=False):
            asked.append(service)
            return [place("Port", 40, False)]

        async def get_if_changed(url, etag, modified):
            raise RuntimeError("edastro down")
        self.state.spansh = types.SimpleNamespace(stations=stations, get_if_changed=get_if_changed)
        self.j.pos = {"id64": 2, "name": "Moved", "x": 500.0, "y": 0.0, "z": 0.0}

        async def go():
            self.state.maybe_find_sellers()
            await self.state.seller_task
        with contextlib.redirect_stderr(io.StringIO()) as err:
            asyncio.run(go())
        self.assertIn("DSSA carrier list not checked", err.getvalue())
        self.assertEqual(asked, ["Universal Cartographics", "Vista Genomics"])
        self.assertEqual(self.state.sellers_summary()["uc"]["sell"]["name"], "Port")


if __name__ == "__main__":
    unittest.main()
