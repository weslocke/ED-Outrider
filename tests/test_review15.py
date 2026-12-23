"""The fixes from the whole-codebase review of 2026-12-23 (round 15), one class per batch; #N is the review's number."""
import argparse
import asyncio
import contextlib
import io
import os
import socket
import sqlite3
import sys
import types
import unittest
import unittest.mock

from support import ed_outrider  # also puts the repository root on sys.path

import outrider.auth  # noqa: E402
import outrider.serverlog  # noqa: E402
from test_settings import TempConfig  # noqa: E402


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
        # the same folder by a spelling the text does not show (Windows' \\\\?\\, a disk that ignores case)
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


if __name__ == "__main__":
    unittest.main()
