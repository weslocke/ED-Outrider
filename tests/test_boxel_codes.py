"""outrider.boxel_codes: what each boxel mass code tends to hold, measured from players' scans (2026-12-13)."""
import unittest

from support import ed_outrider  # also puts the repository root on sys.path
import outrider.boxel as B
import outrider.boxel_codes as C


class Data(unittest.TestCase):

    def test_shape(self):
        """Every code and the average have one value per item, shares within 0-100."""
        self.assertEqual(list(C.DATA), list(B.CODES) + ["all"])
        for code, (n, main, vals) in C.DATA.items():
            self.assertEqual(len(vals), len(C.KEYS), code)
            self.assertGreater(n, 0)
            for (key, _, mean), v in zip(C.ITEMS, vals):
                self.assertTrue(0 <= v <= (60 if mean else 100), (code, key, v))
            self.assertTrue(all(p >= 10 for _, p in main), code)
        self.assertEqual(sum(C.DATA[c][0] for c in B.CODES), C.DATA["all"][0])   # the codes add up to the whole
        # your own figures count only rows the table has (State.boxel_code_stats)
        self.assertLessEqual({k for k, _ in ed_outrider.BOXEL_OWN_KINDS}, set(C.KEYS))

    def test_the_report_s_headline(self):
        """A few figures as the EDDN report gives them, so a slip in the table shows."""
        self.assertEqual((C.values("c")["bio"], C.values("d")["elw"], C.values("e")["ring_met"], C.values("g")["bh"]),
                         (31.92, 1.38, 6.39, 54.0))
        self.assertAlmostEqual(C.lift("d", "elw"), 1.79, places=2)
        self.assertAlmostEqual(C.lift("e", "anemones"), 26.3, places=1)
        self.assertAlmostEqual(C.signals_where_life("d"), 6.55, places=2)


class Line(unittest.TestCase):

    def test_lines(self):
        """The heading's short line (main stars, few systems said) and the fold's line (biology, what is above average
        in the explorer's order)."""
        self.assertEqual(C.main_line("d"), "main star F 38%, neutron stars 22%, A 18%")
        self.assertEqual(C.main_line("h"), "main star Wolf-Rayets 38%, black holes 25%, O 13% · only 6,240 systems measured")
        self.assertNotIn("measured", C.main_line("f"))   # 20,302: enough
        self.assertEqual(C.kind_line("d"), "biology in 26% of systems (0.9×), 6.6 signals where there is life · more Earth-likes "
                         "1.8×, terraformables 1.7×, water worlds 1.6×, high metal content 1.3×, metallic rings 1.8×")
        self.assertEqual(C.kind_line("a"), "biology in 25% of systems (0.9×) · nothing above average")
        # Fable round 14: h has its remnant stars far above the average, not "nothing"
        self.assertEqual(C.kind_line("h"), "biology in 7% of systems (0.3×) · more black holes 32×, Wolf-Rayets 506×")
        self.assertEqual(C.kind_line("e"), "biology in 12% of systems (0.4×) · more metallic rings 2.5×, metal-rich bodies 2.4×, "
                         "white dwarfs 3.5×, anemones 26×")
        self.assertEqual(B.KINDS, {c: C.main_line(c) for c in B.CODES})

    def test_table(self):
        t = C.table()
        self.assertEqual([i[0] for i in t["items"]], list(C.KEYS))
        self.assertEqual(t["codes"]["h"]["main"][0], ["Wolf-Rayets", 38])
        self.assertEqual(t["codes"]["c"]["line"], C.kind_line("c"))
        self.assertEqual((t["all"]["systems"], t["lift"]), (3151597, C.LIFT))


if __name__ == "__main__":
    unittest.main()
