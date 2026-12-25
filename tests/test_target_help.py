"""The auto-target steps' cheatsheet (outrider/target_help.py, GET /help/autotarget): built from outrider.target, so
it lists what the steps accept and nothing else."""
import asyncio
import types
import unittest

import ed_outrider
import outrider.target as T
import outrider.target_help as H
from outrider import honk


class Cheatsheet(unittest.TestCase):
    def test_every_control_and_key_is_explained(self):
        self.assertEqual(set(T.KEY_HELP), set(T.ACTIONS) | set(T.FIXED_KEYS))   # in step with the controls
        self.assertEqual(H.ungrouped(), [])                                       # every key name is listed

    def test_the_page(self):
        page = H.cheatsheet_html({"UI_Select": (["KEY_SPACE"], "binding"), "GalaxyMapOpen": (["KEY_LEFTALT", "KEY_RIGHTALT", "KEY_T"], "b"),
                                  "UI_Down": (None, "UI Down has no keyboard binding")})
        for name in T.ACTIONS + tuple(T.FIXED_KEYS):
            self.assertIn(f"<code>{name}</code>", page)
        for step in T.DEFAULT_SEARCH + T.DEFAULT_SUBMIT + T.DEFAULT_PLOT + T.DEFAULT_TARGET:        # each box's default, as ↺ puts it
            self.assertIn(step, page)
        self.assertIn("<th>Your key</th>", page)
        self.assertIn("<td>Space</td>", page)
        self.assertIn("<td>Left Alt + Right Alt + T</td>", page)
        self.assertIn('<td class="warn">UI Down has no keyboard binding</td>', page)
        self.assertIn("<code>DOWN</code>", page)
        self.assertIn("<code>LEFTBRACE</code> <span class=\"muted\">[</span>", page)   # the character it types
        self.assertIn("<code>alt</code> is Left Alt", page)
        self.assertIn("autotarget_keys", page)
        # each alias the page names is one the steps take: parse_combo reads it as that key
        for word, key in H.ALIASES:
            self.assertEqual(honk.parse_combo(word), [key])
        self.assertEqual(honk.parse_combo("down"), ["KEY_DOWN"])
        self.assertEqual(T.parse_step("PRESS ui_select"), {"do": "press", "keys": "UI_Select"})
        # no preset read (a server, Docker): no column
        self.assertNotIn("Your key", H.cheatsheet_html(None))

    def test_the_route(self):
        from aiohttp.test_utils import TestClient, TestServer
        db = ed_outrider.open_db(":memory:")
        self.addCleanup(db.close)
        state = ed_outrider.State(db, ed_outrider.Journals(db), types.SimpleNamespace(cached=lambda i: (None, None)), 25)
        state.targeter = types.SimpleNamespace(available=True, bindings=lambda: {"UI_Select": (["KEY_SPACE"], "b")})

        async def go():
            async with TestClient(TestServer(ed_outrider.make_app(state))) as c:
                r = await c.get("/help/autotarget")
                return r.status, r.headers["Content-Type"], await r.text()
        status, ctype, text = asyncio.run(go())
        self.assertEqual((status, ctype.split(";")[0]), (200, "text/html"))
        self.assertIn("<title>Auto-target steps: cheatsheet</title>", text)
        self.assertIn("<td>Space</td>", text)



class EntryCheck(unittest.TestCase):
    """S7-S1: the Auto-target box says whether typing (US key positions) and paste (the clipboard tool) can work here."""

    def test_the_words(self):
        E = T.entry_check
        self.assertEqual(E("us", "xclip"), {"typing": "typing: US layout ✓", "paste": "paste: xclip ✓"})
        self.assertEqual(E("de,us", "wl-copy")["typing"], "typing: US key positions are typed and your layout is de,us: prefer paste")
        self.assertIn("takes the keyboard focus", E("de", "wl-copy")["paste"])
        self.assertIn("layout unknown", E(None, None)["typing"])
        self.assertIn("install xclip", E(None, None)["paste"])

    def test_which_way_a_name_goes_in(self):
        """Issue #37: automatic pastes where US key positions type other characters."""
        F = T.entry_for
        for layout, tool, want in (("us", "xclip", "type"), ("gb", "xclip", "type"), ("0809", "Windows", "type"),
                                   (None, "xclip", "type"), ("de", "xclip", "paste"), ("0407", "Windows", "paste"),
                                   ("us(dvorak)", "xclip", "paste"), ("de", "wl-copy", "paste"), ("de", None, "type"),
                                   ("us,de", "xclip", "paste"), ("us,de", "wl-copy", "type")):
            self.assertEqual(F("auto", layout, tool), want, (layout, tool))
        self.assertEqual((F("paste", "us", None), F("always_type", "de", "xclip")), ("paste", "type"))
        self.assertEqual([T.entry_value(v) for v in ("type", " Paste", "auto", "always_type")],
                         ["auto", "paste", "auto", "always_type"])          # "type": in every config Outrider wrote
        self.assertRaises(ValueError, T.entry_value, "speak")
        self.assertEqual(T.entry_check("gb", "xclip")["typing"], "typing: gb layout ✓")

    def test_wayland_asks_the_desktop_first(self):
        """Issue #37: under Wayland setxkbmap asks XWayland, which can say "us" whatever the layout is."""
        import subprocess
        import support

        def layout(desktop, answers):
            def run(argv, **kw):
                if " ".join(argv) not in answers:
                    raise FileNotFoundError(argv[0])
                return subprocess.CompletedProcess(argv, 0, stdout=answers[" ".join(argv)] + "\n")
            return support.REAL_KEYBOARD_LAYOUT(run=run, platform="linux",
                                                env={"WAYLAND_DISPLAY": "wayland-0", "XDG_CURRENT_DESKTOP": desktop})
        x = {"setxkbmap -query": "layout:     us", "localectl status": "   X11 Layout: fr"}
        g, k = "gsettings get org.gnome.desktop.input-sources ", "kreadconfig6 --file kxkbrc --group Layout --key "
        two = {g + "sources": "[('xkb', 'us'), ('xkb', 'de+nodeadkeys')]"}
        self.assertEqual(layout("ubuntu:GNOME", {**x, **two, g + "mru-sources": "[('xkb', 'de+nodeadkeys'), ('xkb', 'us')]"}),
                         "de(nodeadkeys)")                                 # the one in use
        self.assertEqual(layout("ubuntu:GNOME", {**x, **two, g + "mru-sources": "@a(ss) []"}), "us,de(nodeadkeys)")
        self.assertEqual(layout("KDE", {**x, k + "Use": "true", k + "LayoutList": "de,us", k + "VariantList": ",euro"}), "de,us(euro)")
        self.assertEqual(layout("KDE", {**x, k + "Use": "false", k + "LayoutList": "de"}), "fr")
        self.assertEqual(layout("sway", x), "fr")
        self.assertEqual(layout("sway", {"setxkbmap -query": "layout:     us"}), "us")

    def test_the_layout_is_read_not_pressed(self):
        import subprocess
        import support
        calls = []

        def run(argv, **kw):
            calls.append(argv[0])
            if argv[0] == "setxkbmap":
                raise FileNotFoundError(argv[0])
            return subprocess.CompletedProcess(argv, 0, stdout="   System Locale: LANG=de_DE.UTF-8\n       X11 Layout: de\n")
        self.assertEqual(support.REAL_KEYBOARD_LAYOUT(run=run, platform="linux", env={}), "de")
        self.assertEqual(calls, ["setxkbmap", "localectl"])
        ok = lambda argv, **kw: subprocess.CompletedProcess(argv, 0, stdout="rules:      evdev\nlayout:     us\n")
        self.assertEqual(support.REAL_KEYBOARD_LAYOUT(run=ok, platform="linux", env={}), "us")

    def test_windows_reads_the_games_window_not_its_own_thread(self):
        """Sweep 2026-11-09: GetKeyboardLayout(0) is the caller's thread, Outrider's own; a layout is kept per window."""
        import support
        class User32:
            def GetForegroundWindow(self):
                return 0x20
            def GetWindowThreadProcessId(self, hwnd, _):
                return {0x10: 1, 0x20: 2}[hwnd]
            def GetKeyboardLayout(self, thread):
                return {0: 0x0409, 1: 0x0419, 2: 0x0407}[thread]
        self.assertEqual(support.REAL_KEYBOARD_LAYOUT(platform="win32", window="10", user32=User32()), "0419")   # the game's, once found
        self.assertEqual(support.REAL_KEYBOARD_LAYOUT(platform="win32", user32=User32()), "0407")               # else the window in front


if __name__ == "__main__":
    unittest.main()

