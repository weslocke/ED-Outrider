"""GET /obs (issue #32): the overlay's panels for an OBS Browser Source, served whole (static/obs.js inlined) by the real
app and by the starting app, and its polling never taken for the overlay window. The drawing itself: page_smoke
obs_page."""
import asyncio
import os
import shutil
import tempfile
import unittest
import unittest.mock

from support import ed_outrider
import outrider.serverlog as L  # noqa: E402


class ObsPage(unittest.TestCase):
    def setUp(self):
        self.db = ed_outrider.open_db(":memory:")
        self.addCleanup(self.db.close)
        self.state = ed_outrider.State(self.db, ed_outrider.Journals(self.db), None, 25)

    def get(self, app, paths, headers=None):
        from aiohttp.test_utils import TestClient, TestServer

        async def go():
            out = []
            async with TestClient(TestServer(app)) as c:
                for path in paths:
                    r = await c.get(path, headers=headers or {})
                    out.append((r.status, r.headers.get("Content-Type", ""), r.headers.get("Cache-Control"), await r.text()))
            return out
        return asyncio.run(go())

    def test_served_whole_by_both_apps(self):
        (status, ctype, cache, page), = self.get(ed_outrider.make_app(self.state), ["/obs"])
        self.assertEqual((status, ctype.split(";")[0], cache), (200, "text/html", "no-store"))
        self.assertNotIn("<script src", page)   # inlined: the starting app answers /static/ with 503
        self.assertIn("function obsSvg(", page)
        self.assertIn('.replace(/</g, "&lt;")', page)   # obs.js's own "</" kept as it is
        starting = ed_outrider.Starting("", True, L.ServerLog())
        (s_status, _, _, s_page), = self.get(ed_outrider.make_starting_app(starting), ["/obs"])
        self.assertEqual((s_status, s_page), (200, page))

    def test_only_a_closing_script_tag_is_escaped(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        shutil.copy(os.path.join(ed_outrider.STATIC_DIR, "obs.html"), tmp)
        with open(os.path.join(tmp, "obs.js"), "w", encoding="utf-8") as f:
            f.write('const a = "</SCRIPT><b>", b = /</g, c = `<text></text>`;\n')
        with unittest.mock.patch.object(ed_outrider, "STATIC_DIR", tmp):
            page = ed_outrider.load_obs_page()
        self.assertIn('const a = "<\\/SCRIPT><b>", b = /</g, c = `<text></text>`;', page)
        self.assertEqual(page.lower().count("</script>"), 1)

    def test_a_browser_polling_is_not_the_overlay_window(self):
        self.state.overlay_seen = 0
        (status, _, _, body), = self.get(ed_outrider.make_app(self.state), ["/api/overlay?w=drawing&h=1080"],
                                         {"User-Agent": "Mozilla/5.0 (Windows NT 10.0) Chrome/127.0 OBS/31.0"})
        self.assertEqual(status, 200)
        self.assertIn('"panels"', body)
        self.assertEqual((self.state.overlay_seen, self.state.overlay_track, self.state.overlay_win_h), (0, None, None))


if __name__ == "__main__":
    unittest.main()
