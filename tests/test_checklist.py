"""Unit tests: the exobiology checklist (outrider.checklist): where each species can grow, its colours, and your best
state with it per region.

Run all: python3 -m unittest discover tests (or scripts/verify.sh).
"""
import unittest

from support import ed_outrider  # also puts the repository root on sys.path
import outrider.bio  # noqa: E402
import outrider.checklist as cl  # noqa: E402

# regions 1..3; a ruleset's "regions" is the list of region numbers it allows (the stand-in for outrider.bio's)
region_ok = lambda r, region: "regions" not in r or region in r["regions"]   # noqa: E731
SPECIES = [
    {"id": "$A1;", "genus": "Aleoida", "name": "Aleoida Arcus", "value": 7252500, "rulesets": [{"regions": [1, 2]}],
     "colors": {"star": {"F": "Teal", "G": "Teal", "M": "Emerald"}}},
    {"id": "$B1;", "genus": "Bacterium", "name": "Bacterium Nebulus", "value": 5289900, "rulesets": [{}],
     "colors": {"element": {"polonium": "Gold", "antimony": "Magenta"}}},
    {"id": "$T1;", "genus": "Sinuous Tubers", "name": "Roseum Sinuous Tubers", "value": 111300,
     "rulesets": [{"tuber": ["Galactic Center"]}], "colors": None},
    {"id": "$S4;", "genus": "Stratum", "name": "Stratum Aranaemus", "value": 2448900, "rulesets": [], "colors": None},
    {"id": "$S4;", "genus": "Stratum", "name": "Stratum Araneamus", "value": 2448900, "rulesets": [{"regions": [3]}],
     "colors": {"star": {"F": "Lime"}}},
]


def rows(t):
    return {r["name"]: r for g in t["genera"] for r in g["species"]}


class Checklist(unittest.TestCase):
    def test_possibility(self):
        self.assertEqual(cl.possibility(SPECIES[0], 1, region_ok), "yes")
        self.assertIsNone(cl.possibility(SPECIES[0], 3, region_ok))                 # the rules rule it out
        self.assertEqual(cl.possibility(SPECIES[2], 3, region_ok), "parts")        # tubers: in their zones only
        self.assertEqual(cl.possibility(SPECIES[3], 2, region_ok), "yes")          # no rules at all: unknown, not "no"
        both = {"rulesets": [{"guardian": True, "regions": [1]}, {"regions": [1]}]}
        self.assertEqual(cl.possibility(both, 1, region_ok), "yes")                # plainly allowed by one ruleset
        self.assertEqual(cl.possibility({"rulesets": [{"guardian": True}]}, 2, region_ok), "parts")
        self.assertEqual(cl.possibility({"rulesets": [{"guardian": False}]}, 2, region_ok), "yes")   # no tie

    def test_colours(self):
        self.assertEqual(cl.colours(SPECIES[0]), [("Teal", ["F", "G"]), ("Emerald", ["M"])])
        self.assertEqual(cl.colours(SPECIES[1]), [("Gold", ["polonium"]), ("Magenta", ["antimony"])])
        self.assertEqual(cl.colours(SPECIES[2]), [])
        self.assertEqual(cl.colour_of("Aleoida Arcus - Teal", "Aleoida Arcus"), "teal")
        self.assertIsNone(cl.colour_of("Aleoida Arcus", "Aleoida Arcus"))          # before the 2023 patch
        self.assertIsNone(cl.colour_of("Other Thing - Teal", "Aleoida Arcus"))

    def test_variant_colour(self):
        """A sample's colour in English whatever the game's language (the screenshot codex folders): its variant's codex
        code first (a star class, a material), else its name's colour when the table has it; "" with no colours."""
        self.assertEqual(cl.variant_colour(SPECIES[0], "$Codex_Ent_Aleoids_01_F_Name;"), "Teal")
        self.assertEqual(cl.variant_colour(SPECIES[0], "$Codex_Ent_Aleoids_01_m_Name;"), "Emerald")   # any case
        self.assertEqual(cl.variant_colour(SPECIES[1], "$Codex_Ent_Bacterial_04_Polonium_Name;", "Bakterium - Gelb"), "Gold")
        self.assertEqual(cl.variant_colour(SPECIES[1], None, "Bacterium Nebulus - magenta"), "Magenta")   # older rows
        self.assertIsNone(cl.variant_colour(SPECIES[1], None, "Bacterium Nebulus - Gelb"))   # not in its table
        self.assertIsNone(cl.variant_colour(SPECIES[1], "$Codex_Ent_Bacterial_04_Tin_Name;"))   # nor that material
        self.assertIsNone(cl.variant_colour(SPECIES[1], "$Codex_Ent_Bacterial_04_Name;", "Bacterium Nebulus"))
        self.assertEqual(cl.variant_colour(SPECIES[2], None, "Roseum Sinuous Tubers"), "")   # no colours: one for all
        # review 2026-10-26: no colour tables loaded yet (a first start offline): every species looks colourless, so
        # nothing is told; a species with one colour has it whatever the code says
        self.assertIsNone(cl.variant_colour(SPECIES[2], None, "Roseum Sinuous Tubers", tables=False))
        self.assertIsNone(cl.variant_colour(SPECIES[1], "$Codex_Ent_Bacterial_04_Polonium_Name;", tables=False))
        one = {"name": "Stratum Araneamus", "colors": {"star": {"B": "Emerald", "A": "Emerald"}}}
        self.assertEqual(cl.variant_colour(one, "$Codex_Ent_Stratum_04_F_Name;", "Stratum Araneamus"), "Emerald")
        # the misspelled duplicate's colour conditions join the kept one's (Stratum Aranaemus held F)
        merged, _ = cl.merge_species([dict(SPECIES[3], colors={"star": {"F": "Lime", "G": "Lime"}}), SPECIES[4]])
        self.assertEqual((merged[0]["name"], merged[0]["colors"]), ("Stratum Araneamus", {"star": {"F": "Lime", "G": "Lime"}}))
        self.assertEqual(SPECIES[4]["colors"], {"star": {"F": "Lime"}})   # the rules' own entry untouched

    def test_duplicate_species_merged(self):
        merged, names = cl.merge_species(SPECIES)
        self.assertEqual([s["name"] for s in merged], ["Aleoida Arcus", "Bacterium Nebulus", "Roseum Sinuous Tubers",
                                                       "Stratum Araneamus"])   # the one with rules
        self.assertEqual(names["stratum aranaemus"], names["stratum araneamus"])
        # the real rules have that duplicate: one row for it, possible somewhere
        R = outrider.bio.load_rules()
        if not R:
            self.skipTest("no bio rules")
        t = cl.table(R["species"], None, outrider.bio.ruleset_region_ok, [], [], len(R["region_names"]) - 1)
        names = [r["name"] for g in t["genera"] for r in g["species"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(t["summary"]["possible"], len(names))   # every species can grow somewhere

    def test_bark_mounds(self):
        """The game (and Canonn) say "Bark Mounds", the rules "Bark Mound" (their genus has the plural): a codex entry
        under the game's name counts (the Fable review of 2026-10-10, #2)."""
        sp = [{"id": "$Codex_Ent_Cone_Name;", "genus": "Bark Mounds", "name": "Bark Mound", "value": 1471900,
               "rulesets": [{}], "colors": None}]
        t = rows(cl.table(sp, 1, region_ok, [], [{"name": "Bark Mounds", "region": 1}], 3))
        self.assertEqual(t["Bark Mound"]["state"], "logged")
        # in the real rules it is the only species named so; no genus name is taken for a species of another name
        R = outrider.bio.load_rules()
        if not R:
            self.skipTest("no bio rules")
        merged, names = cl.merge_species(R["species"])
        self.assertEqual(names["bark mounds"], "$Codex_Ent_Cone_Name;")
        self.assertNotIn("bacterium", names)
        # complete review 2026-10-30: the lookup the composition scanner's tag uses knows it too (it was never stored)
        self.assertEqual(outrider.bio.species_by_name("Bark Mounds")["id"], "$Codex_Ent_Cone_Name;")
        self.assertIsNone(outrider.bio.species_by_name("Bacterium"))
        self.assertIsNotNone(outrider.bio.region_allows("Bark Mounds", 18))

    def test_states_by_region(self):
        runs = [{"species_id": "$A1;", "species": "Aleoida Arcus", "variant": "Aleoida Arcus - Teal", "region": 1, "state": "lost"},
                {"species_id": "$A1;", "species": "Aleoida Arcus", "variant": "Aleoida Arcus - Teal", "region": 1, "state": "sold"},
                {"species_id": "$A1;", "species": "Aleoida Arcus", "variant": "Aleoida Arcus - Emerald", "region": 2, "state": "aboard"},
                {"species_id": "$S4;", "species": "Stratum Araneamus", "variant": "Stratum Araneamus", "region": 3,
                 "state": "in progress"},
                {"species_id": None, "species": "Unknown Thing", "variant": None, "region": 1, "state": "sold"}]
        codex = [{"name": "Bacterium Nebulus - Gold", "region": 1}, {"name": "Roseum Sinuous Tubers", "region": 3}]
        t = rows(cl.table(SPECIES, 1, region_ok, runs, codex, 3))
        a = t["Aleoida Arcus"]
        self.assertEqual((a["state"], a["runs"], a["possible"]), ("sold", 2, "yes"))   # sold beats lost; region 2's not here
        self.assertEqual([(v["colour"], v["where"], v["state"]) for v in a["variants"]["list"]],
                         [("Teal", "F, G stars", "sold"), ("Emerald", "M stars", None)])
        self.assertEqual((a["variants"]["found"], a["variants"]["total"]), (1, 2))
        self.assertEqual((t["Bacterium Nebulus"]["state"], t["Bacterium Nebulus"]["variants"]["found"]), ("logged", 1))
        self.assertIsNone(t["Stratum Araneamus"]["possible"])                       # region 3 only
        self.assertIsNone(t["Roseum Sinuous Tubers"]["state"])                      # logged in region 3, not here
        self.assertEqual(t["Roseum Sinuous Tubers"]["elsewhere"], "logged")        # ...but found elsewhere
        self.assertIsNone(t["Aleoida Arcus"]["elsewhere"])                          # found here: no "elsewhere"
        self.assertEqual(t["Roseum Sinuous Tubers"]["short"], "Roseum")
        t3 = rows(cl.table(SPECIES, 3, region_ok, runs, codex, 3))
        self.assertEqual(t3["Stratum Araneamus"]["state"], "logged")               # a run under way
        self.assertEqual((t3["Roseum Sinuous Tubers"]["state"], t3["Roseum Sinuous Tubers"]["variants"]["found"]),
                         ("logged", 1))                                              # its own one variant
        everywhere = cl.table(SPECIES, None, region_ok, runs, codex, 3)
        a = rows(everywhere)["Aleoida Arcus"]
        self.assertEqual((a["state"], [v["state"] for v in a["variants"]["list"]]), ("sold", ["sold", "aboard"]))
        s = everywhere["summary"]
        self.assertEqual((s["possible"], s["found"], s["sold"], s["logged"]), (4, 4, 1, 3))
        # Arcus is sold (Teal) and aboard (Emerald): it counts as aboard too (the author, 2026-10-11)
        self.assertEqual(s["aboard"], 1)
        self.assertEqual(cl.table(SPECIES, 1, region_ok, runs, codex, 3)["summary"]["aboard"], 0)   # Emerald is region 2's
        self.assertEqual(s["colours_found"], 4)   # Teal, Emerald, Gold, the tubers' own one (Araneamus's run has no colour)

    def test_colours_found_only_where_it_can_grow(self):
        """Complete review 2026-10-30: a colour found of a species the rules rule out in the region counted in
        colours_found but not in colours ("colours 2 of 1")."""
        runs = [{"species_id": "$A1;", "species": "Aleoida Arcus", "variant": f"Aleoida Arcus - {c}", "region": 3, "state": "sold"}
                for c in ("Teal", "Emerald")]
        t = cl.table(SPECIES, 3, region_ok, runs, [], 3)
        self.assertEqual(rows(t)["Aleoida Arcus"]["state"], "sold")          # still shown as found there
        s = t["summary"]
        self.assertEqual(s["colours_found"], 0)
        self.assertLessEqual(s["colours_found"], s["colours"])

    def test_a_retrograde_orbit_is_no_short_one(self):
        """Complete review 2026-10-30: the tubers' max_orbital_period compared the signed period, and a retrograde
        orbit's is negative: every one passed."""
        check = lambda op: outrider.bio._check("max_orbital_period", 86400, {"orbital_period_s": op}, None)
        self.assertEqual((check(3600), check(-3600), check(864000), check(-864000)), (True, True, False, False))

    def test_the_server_has_it(self):
        self.assertIs(ed_outrider.outrider.checklist, cl)

    def test_value_from_the_price_list(self):
        """The rules carry BioScan's figure, a placeholder for Concha Biconcavis (16,777,215): the row shows the price
        list's, as My Samples and the predictions do (review 2026-10-11)."""
        sp = [{"id": "$C1;", "genus": "Concha", "name": "Concha Biconcavis", "value": 16_777_215, "rulesets": [{}], "colors": None},
              {"id": "$Z1;", "genus": "Zz", "name": "Not Priced", "value": 1234, "rulesets": [{}], "colors": None}]
        t = rows(cl.table(sp, 1, region_ok, [], [], 3, value_of=outrider.bio.species_value))
        self.assertEqual(t["Concha Biconcavis"]["value"], 19_010_800)
        self.assertEqual(t["Not Priced"]["value"], 1234)            # not in the list: the rules' own
        import types
        import unittest.mock
        seen = {}
        real = cl.table

        def spy(*a, **k):
            seen.update(k)
            return real(*a, **k)
        db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        state = ed_outrider.State(db, ed_outrider.Journals(db), types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        with unittest.mock.patch.object(cl, "table", spy):
            state.checklist("all")
        self.assertIs(seen.get("value_of"), outrider.bio.species_value)   # the server's checklist uses it

    def test_completion(self):
        """Each possible species scores the share of its colours found there (any state), averaged over the region's
        possible species: half of every species is 50% with none finished (the author's measure, 2026-10-09)."""
        runs = [{"species_id": "$A1;", "species": "Aleoida Arcus", "variant": "Aleoida Arcus - Teal", "region": 1, "state": "sold"},
                {"species_id": "$A1;", "species": "Aleoida Arcus", "variant": "Aleoida Arcus - Emerald", "region": 2, "state": "lost"},
                {"species_id": "$S4;", "species": "Stratum Araneamus", "variant": "Stratum Araneamus", "region": 3, "state": "aboard"}]
        codex = [{"name": "Bacterium Nebulus - Gold", "region": 1}, {"name": "Roseum Sinuous Tubers", "region": 3}]
        done = cl.completion(SPECIES, region_ok, runs, codex, 3)
        # region 1: Arcus 1/2, Nebulus 1/2, tubers 0 -> 33.33; region 3: Nebulus 0, tubers 1, Araneamus 0 (no colour) -> 33.33
        # all: Arcus 2/2, Nebulus 1/2, tubers 1, Araneamus 0 -> 62.5
        self.assertEqual((done[1], done[3], done["all"]), (33.33, 33.33, 62.5))
        # the table's summary says the same for its region
        self.assertEqual([cl.table(SPECIES, r, region_ok, runs, codex, 3)["summary"]["completion"] for r in (1, 3, None)],
                         [33.33, 33.33, 62.5])
        self.assertIsNone(cl.completion([], region_ok, [], [], 3)[1])   # nothing can grow: no figure

    def test_colours_in_another_language(self):
        """Complete review 2026-10-30: the colour was the word after " - ", compared with the English table, so a German
        game's "Blaugrün" counted no colour. The variant's code says it in any language; the word stays the fallback."""
        runs = [{"species_id": "$A1;", "species": "Aleoida Arcus", "variant": "Aleoida Arcus - Blaugrün",
                 "code": "$Codex_Ent_Aleoids_01_F_Name;", "region": 1, "state": "sold"}]
        codex = [{"name": "Bacterium Nebulus - Golden", "code": "$Codex_Ent_Bacterial_04_Polonium_Name;", "region": 1}]
        done = cl.completion(SPECIES, region_ok, runs, codex, 3)
        self.assertEqual(done[1], 33.33)   # Arcus 1/2 (Teal), Nebulus 1/2 (Gold), tubers 0
        no_code = [dict(r, code=None) for r in runs]
        self.assertEqual(cl.completion(SPECIES, region_ok, no_code, [], 3)[1], 0.0)   # the word alone: not found, as before

    def test_geology(self):
        """The geology checklist: an entry is logged in a region or not; "possible" is reported there (Canonn's sites)."""
        E = [{"id": 1, "name": "Water Ice Geyser", "kind": "Geology", "group": "Geyser", "regions": {"1": 50, "2": 3}},
             {"id": 2, "name": "Caeruleum Lagrange Cloud", "kind": "Cloud", "group": "Lagrange Cloud", "regions": {"2": 7}},
             {"id": 3, "name": "K01-Type Anomaly", "kind": "Anomaly", "group": "K-Type Anomaly", "regions": {"3": 1}}]
        self.assertEqual([cl.geo_short(e) for e in E], ["Water Ice", "Caeruleum", "K01"])
        codex = [{"entry_id": 1, "region": 2}, {"entry_id": 2, "region": 2}]
        t = rows(cl.geo_table(E, 1, codex, 3))
        self.assertEqual((t["Water Ice Geyser"]["sites"], t["Water Ice Geyser"]["state"], t["Water Ice Geyser"]["elsewhere"]),
                         (50, None, "logged"))
        self.assertIsNone(t["Caeruleum Lagrange Cloud"]["possible"])               # not reported in region 1
        t2 = cl.geo_table(E, 2, codex, 3)
        self.assertEqual([g["genus"] for g in t2["genera"]], ["Geyser", "Lagrange Cloud", "K-Type Anomaly"])   # geology first
        self.assertEqual((t2["summary"]["logged"], t2["summary"]["possible"], t2["summary"]["completion"]), (2, 2, 100.0))
        done = cl.geo_completion(E, codex, 3)
        self.assertEqual((done[1], done[2], done[3], done["all"]), (0.0, 100.0, 0.0, 66.67))

    def test_geo_codex_resource(self):
        """resources/geo_codex.json (scripts/build_geo_codex.py, from Canonn): the codex's Geology and Anomalies entries,
        each with its reported sites per region (1-42)."""
        import json
        with open(ed_outrider.GEO_CODEX_FILE, encoding="utf-8") as f:
            doc = json.load(f)
        E = doc["entries"]
        self.assertGreaterEqual(len(E), 80)
        self.assertEqual({e["kind"] for e in E}, {"Geology", "Cloud", "Anomaly"})
        self.assertEqual(len({e["id"] for e in E}), len(E))
        for e in E:
            self.assertTrue(e["name"] and e["group"])
            self.assertTrue(all(1 <= int(r) <= 42 and n > 0 for r, n in e["regions"].items()), e["name"])
        self.assertIn("Canonn", doc["source"])

    def test_short_names(self):
        self.assertEqual(cl.short_name({"name": "Aleoida Arcus", "genus": "Aleoida"}), "Arcus")
        self.assertEqual(cl.short_name({"name": "Luteolum Anemone", "genus": "Anemone"}), "Luteolum")
        self.assertEqual(cl.short_name({"name": "Bark Mound", "genus": "Bark Mound"}), "Bark Mound")



class ChecklistServer(unittest.TestCase):
    """State.checklist and GET /api/checklist: your runs (their fates as Samples has them) and codex entries, placed by
    region; where you are by default."""

    def setUp(self):
        import types
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.j = ed_outrider.Journals(self.db)
        self.state = ed_outrider.State(self.db, self.j, types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        if not outrider.bio.load_rules():
            self.skipTest("no bio rules")

    def jump(self, ts, id64, name, pos):
        self.j.handle({"event": "FSDJump", "timestamp": ts, "StarSystem": name, "SystemAddress": id64, "StarPos": pos})

    def organic(self, system, variant, done):
        self.db.execute("INSERT INTO own_organic (system, body_id, species, genus_name, species_name, variant_name, samples,"
                        " done_ts, ts) VALUES (?, 1, '$Codex_Ent_Stratum_07_Name;', 'Stratum', 'Stratum Tectonicas', ?, 3, ?, ?)",
                        (system, variant, done, done))

    def test_a_game_in_another_language(self):
        """Complete review 2026-10-30: a run keeps its variant's code (the checklist's colour in any language), and a
        codex entry's region comes from its system's place, its localised region name ("Innerer Orion-Sporn") only as
        the fallback (it matched none of the English names)."""
        self.jump("2026-01-01T00:00:00Z", 1, "Near Sol", [0, 0, 0])                         # Inner Orion Spur (18)
        self.j.handle({"event": "ScanOrganic", "timestamp": "2026-01-01T00:10:00Z", "ScanType": "Log",
                       "Genus": "$Codex_Ent_Stratum_Genus_Name;", "Genus_Localised": "Stratum",
                       "Species": "$Codex_Ent_Stratum_07_Name;", "Species_Localised": "Stratum Tectonicas",
                       "Variant": "$Codex_Ent_Stratum_07_K_Name;", "Variant_Localised": "Stratum Tectonicas - Limonengrün",
                       "SystemAddress": 1, "Body": 1})
        self.assertEqual(self.db.execute("SELECT variant FROM own_organic").fetchone()[0], "$Codex_Ent_Stratum_07_K_Name;")
        self.db.execute("INSERT INTO codex (ts, entry_id, name, region, system) VALUES ('2026-01-01T00:05:00Z', 2310101,"
                        " 'Bacterium Aurasus - Blaugrün', 'Innerer Orion-Sporn', 1)")
        self.db.commit()
        out, status = self.state.checklist("18")
        row = next(r for g in out["genera"] for r in g["species"] if r["name"] == "Bacterium Aurasus")
        self.assertEqual((status, row["state"]), (200, "logged"))

    def codex_de(self, ts, entry_id, code, local, body=1, category="$Codex_Category_Biology;", sub="Organische Strukturen", **extra):
        """A CodexEntry as a German game writes it (Inner Orion Spur, system 1)."""
        self.j.handle(dict({"event": "CodexEntry", "timestamp": ts, "EntryID": entry_id, "Name": code, "Name_Localised": local,
                            "Category": category, "SubCategory_Localised": sub, "Region": "$Codex_RegionName_18;",
                            "Region_Localised": "Innerer Orion-Sporn", "System": "Near Sol", "SystemAddress": 1, "BodyID": body,
                            "IsNewEntry": True}, **extra))

    def test_a_game_in_another_language_everywhere(self):
        """Review round 9: batch 4 placed the bio list by the system, but the codex stayed in the game's own words
        elsewhere: the Geology list by the localised region (no progress anywhere), codex-only species by their
        localised name (never "logged"), every species new to your codex in its region (codex_species), codex-seen
        pricing never applied (codex_species_seen: an "organic" subcategory) and a tagged amphora never stored. Each
        now goes by the entry's code and its system's place."""
        self.jump("2026-01-01T00:00:00Z", 1, "Near Sol", [0, 0, 0])                         # Inner Orion Spur (18)
        self.codex_de("2026-01-01T00:01:00Z", 2320000, "$Codex_Ent_Seed_Name;", "Rosa Hirnbaum")
        self.codex_de("2026-01-01T00:02:00Z", 2310400, "$Codex_Ent_Bacterial_04_Name;", "Bacterium Acies - Rot", body=2)
        self.codex_de("2026-01-01T00:03:00Z", 2100400, "$Codex_Ent_Vents_Name;", "Amphorapflanze", body=3,
                      Latitude=1.5, Longitude=2.5)
        self.codex_de("2026-01-01T00:04:00Z", 1400102, "$Codex_Ent_SulphurDioxideFumarole_Name;", "Schwefeldioxid-Fumarole",
                      category="$Codex_Category_Biology;", sub="Geologie")
        self.db.commit()
        row = lambda out, name: next(r for g in out["genera"] for r in g["species"] if r["name"] == name)   # noqa: E731
        out, _ = self.state.checklist("18")
        self.assertEqual(row(out, "Roseum Brain Tree")["state"], "logged")
        out, status = self.state.checklist("18", kind="geo")
        self.assertEqual((status, next(r for g in out["genera"] for r in g["species"] if r["id"] == "1400102")["state"]),
                         (200, "logged"))
        names, species = ed_outrider.codex_species(self.db, "Inner Orion Spur")
        self.assertTrue({"roseum brain tree", "bacterium acies", "amphora plant"} <= species, species)
        # in English, as codex_en names the row (round 10 B3): the species alone, as "Rot" cannot be told without a variant
        # code; with the entry's code, which finds the body's codex row in the game's words (review round 13 W)
        self.assertEqual(ed_outrider.codex_species_seen(self.db, 1)[2],
                         {"Bacterium": ("Bacterium Acies", "Bacterium Acies", "$Codex_Ent_Bacterial_04_Name;")})
        [x] = ed_outrider.with_codex_species([{"genus": "Bacterium", "best": "Bacterium Aurasus", "value": 1}],
                                             ed_outrider.codex_species_seen(self.db, 1)[2])
        self.assertEqual((x["best"], x["variant"], x["variant_code"], x["seen"]),
                         ("Bacterium Acies", "Bacterium Acies", "$Codex_Ent_Bacterial_04_Name;", True))
        self.assertEqual(self.db.execute("SELECT species FROM bio_tags").fetchone()[0], "$Codex_Ent_Vents_Name;")
        self.assertIn(1400102, ed_outrider.codex_types_logged(self.db, {}).get("Inner Orion Spur", []))

    def test_a_localised_codex_entry_reaches_here(self):
        """Fable round 14: round 13 W's variant_code was dropped by system_detail's bio_guess, so the page matched the
        body's codex row by its English name only, and a German game listed the species twice on Here."""
        import time
        now = time.time()
        at = lambda s: ed_outrider.iso_ts(now - 60 + s)   # noqa: E731
        name = "Near Sol"
        self.j.handle({"event": "FSDJump", "timestamp": at(0), "StarSystem": name, "SystemAddress": 9, "StarPos": [0, 0, 0],
                       "StarClass": "K"})
        self.j.handle({"event": "Scan", "timestamp": at(5), "ScanType": "Detailed", "StarSystem": name, "SystemAddress": 9,
                       "BodyID": 4, "BodyName": name + " B 3", "PlanetClass": "Icy body", "Atmosphere": "thin neon atmosphere",
                       "AtmosphereType": "Neon", "Landable": True, "SurfaceGravity": 2.0, "SurfaceTemperature": 30.0,
                       "SurfacePressure": 500.0, "Volcanism": "", "DistanceFromArrivalLS": 900.0, "WasDiscovered": True,
                       "WasMapped": False})
        self.j.handle({"event": "SAASignalsFound", "timestamp": at(7), "BodyName": name + " B 3", "BodyID": 4,
                       "SystemAddress": 9, "Signals": [{"Type": "$SAA_SignalType_Biological;", "Count": 1}],
                       "Genuses": [{"Genus": "$Codex_Ent_Bacterial_Genus_Name;", "Genus_Localised": "Bacterium"}]})
        self.j.handle({"event": "CodexEntry", "timestamp": at(8), "EntryID": 2310403, "Name": "$Codex_Ent_Bacterial_04_K_Name;",
                       "Name_Localised": "Bacterium Acies - Limonengrün", "Category": "$Codex_Category_Biology;",
                       "Region": "$Codex_RegionName_18;", "System": name, "SystemAddress": 9, "BodyID": 4,
                       "IsNewEntry": True})
        self.db.commit()
        b = next(b for b in self.state.system_detail(9)["bodies"] if b["name"] == "B 3")
        self.assertEqual(b["bio_guess"][0]["variant_code"], b["codex"][0]["code"])
        self.assertEqual(b["codex"][0]["code"], "$Codex_Ent_Bacterial_04_K_Name;")

    def test_checklist(self):
        if not outrider.bio.colours_available():   # the colours' states below need ExploData's tables (downloaded)
            self.skipTest("ExploData's colour tables not downloaded (bio_colours.json)")
        self.jump("2026-01-01T00:00:00Z", 1, "Near Sol", [0, 0, 0])                         # Inner Orion Spur (18)
        self.organic(1, "Stratum Tectonicas - Lime", "2026-01-01T00:10:00Z")
        self.j.handle({"event": "Died", "timestamp": "2026-01-01T00:20:00Z"})                # lost with the ship
        self.jump("2026-01-02T00:00:00Z", 2, "Near Colonia", [-9530.5, -910.28, 19808.1])    # Inner Scutum-Centaurus (9)
        self.organic(2, "Stratum Tectonicas - Emerald", "2026-01-02T00:10:00Z")                  # aboard
        self.db.execute("INSERT INTO codex (ts, entry_id, name, region) VALUES ('2026-01-01T00:05:00Z', 2310101,"
                        " 'Bacterium Aurasus - Teal', 'Inner Orion Spur')")
        self.jump("2026-01-03T00:00:00Z", 1, "Near Sol", [0, 0, 0])
        self.db.commit()
        row = lambda out, name: next(r for g in out["genera"] for r in g["species"] if r["name"] == name)   # noqa: E731
        out, status = self.state.checklist()
        self.assertEqual((status, out["region"], out["here"], out["region_name"]), (200, 18, 18, "Inner Orion Spur"))
        t = row(out, "Stratum Tectonicas")
        self.assertEqual((t["state"], t["runs"]), ("lost", 1))
        self.assertEqual({v["colour"]: v["state"] for v in t["variants"]["list"]}["Lime"], "lost")
        self.assertEqual(row(out, "Bacterium Aurasus")["state"], "logged")
        out, _ = self.state.checklist("9")
        self.assertEqual((row(out, "Stratum Tectonicas")["state"], row(out, "Bacterium Aurasus")["state"]), ("aboard", None))
        out, _ = self.state.checklist("all")
        self.assertEqual((out["region"], row(out, "Stratum Tectonicas")["state"], row(out, "Stratum Tectonicas")["runs"]),
                         (None, "aboard", 2))
        self.assertEqual(len(out["regions"]), 42)
        self.assertTrue(all(isinstance(r["completion"], float) for r in out["regions"]))
        self.assertGreater(out["completion_all"], 0)
        for bad in ("99", "0", "x"):
            self.assertEqual(self.state.checklist(bad)[1], 400, bad)
        # the panel: where it can grow, where you sampled it
        sid = row(out, "Stratum Tectonicas")["id"]
        sp, status = self.state.checklist_species(sid)
        self.assertEqual((status, sp["name"]), (200, "Stratum Tectonicas"))
        self.assertEqual(sorted((r["system"], r["state"]) for r in sp["runs"]), [("Near Colonia", "aboard"), ("Near Sol", "lost")])
        self.assertTrue(sp["regions"] and set(sp["regions"].values()) <= {"yes", "parts"})
        self.assertEqual(self.state.checklist_species("$Nope;")[1], 404)
        # Bark Mound's picture: Canonn keys it "bark mounds", as the game names it (the Fable review of 2026-10-10, #2)
        bark, status = self.state.checklist_species("$Codex_Ent_Cone_Name;")
        self.assertEqual(status, 200)
        self.assertTrue(bark["images"] and all(i["url"].startswith("https://") for i in bark["images"].values()))
        # its pictures, linked from Canonn by the codex's names (resources/codex_images.json): one per colour
        self.assertTrue(sp["images"] and all(i["url"].startswith("https://") for i in sp["images"].values()))
        self.assertLessEqual(set(sp["images"]), {c.lower() for c, _ in outrider.checklist.colours(
            next(s for s in outrider.bio.load_rules()["species"] if s["name"] == "Stratum Tectonicas"))})
        # the geology checklist (the shipped resources/geo_codex.json), from your codex entries by entry id
        self.db.execute("INSERT INTO codex (ts, entry_id, name, region, system) VALUES ('2026-01-01T00:06:00Z', 1400258,"
                        " 'Water Ice Geyser', 'Inner Orion Spur', 1)")
        self.db.commit()
        geo, status = self.state.checklist(kind="geo")
        self.assertEqual((status, geo["kind"], geo["region"]), (200, "geo", 18))
        self.assertEqual(row(geo, "Water Ice Geyser")["state"], "logged")
        self.assertGreater(row(geo, "Water Ice Geyser")["sites"], 0)
        self.assertGreater(geo["summary"]["completion"], 0)
        one, status = self.state.checklist_geo("1400258")
        self.assertEqual((status, one["name"], [r["system"] for r in one["runs"]]), (200, "Water Ice Geyser", ["Near Sol"]))
        self.assertTrue(one["image"]["url"].startswith("https://"))
        self.assertEqual(self.state.checklist_geo("1")[1], 404)
        self.assertEqual(self.state.checklist(kind="x")[1], 400)

    def test_picture_list_refreshed_from_canonn(self):
        """The checklists' picture links: fetched from Canonn's codex reference into data/ (here a scratch file), used
        over the shipped list; an answer of a changed shape (too few entries) changes nothing; a damaged copy falls back
        to the shipped list."""
        import asyncio
        import outrider.codex_images as ci
        from support import _HwSession
        ref = {str(i): {"hud_category": "Biology", "english_name": f"Test Species {i} - Teal",
                        "image_url": f"https://example.org/{i}.jpg", "image_cmdr": "Tester"} for i in range(ci.MIN_ENTRIES)}
        ref["x"] = {"hud_category": "Stars", "english_name": "A star", "image_url": "https://example.org/s.jpg"}   # not ours
        sp = ed_outrider.Spansh(self.db)
        sp.session = _HwSession([(200, ref)])
        self.state.spansh = sp
        shipped = self.state.codex_images()
        self.assertIn("water ice geyser", shipped)                     # the shipped list to begin with
        self.assertTrue(asyncio.run(self.state.refresh_codex_images()))
        self.assertEqual(sp.session.calls[0][0], ci.REF)
        now = self.state.codex_images()
        self.assertEqual((len(now), now["test species 7 - teal"]), (ci.MIN_ENTRIES, ["https://example.org/7.jpg", "Tester"]))
        self.assertLess(ci.cache_age(), 60)
        sp.session = _HwSession([(200, {"1": ref["1"]})])            # a changed shape: refused, the list kept
        with self.assertRaises(ValueError):
            asyncio.run(self.state.refresh_codex_images())
        self.assertEqual(len(self.state.codex_images()), ci.MIN_ENTRIES)
        with open(ci.CACHE, "w") as f:
            f.write("{not json")
        self.assertEqual(ci.load(), shipped)                            # a damaged copy: the shipped list
        import os
        os.remove(ci.CACHE)
        self.assertIsNone(ci.cache_age())

    def test_endpoint(self):
        import asyncio
        from aiohttp.test_utils import TestClient, TestServer

        async def go():
            async with TestClient(TestServer(ed_outrider.make_app(self.state))) as c:
                r = await c.get("/api/checklist?region=all")
                return r.status, (await r.json())["summary"]["possible"]
        status, possible = asyncio.run(go())
        self.assertEqual(status, 200)
        self.assertGreater(possible, 100)


if __name__ == "__main__":
    unittest.main()
