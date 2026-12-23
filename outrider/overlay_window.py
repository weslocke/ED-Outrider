"""The in-game overlay's window, on the game PC beside Elite (borderless or windowed). Outrider on the game PC starts
and stops it itself (outrider/overlay_runner.py): the overlay is a game-PC feature, as the key presses are (the
author, 2026-10-10), never drawn from a server. By hand, for development:

    python3 -m outrider.overlay_window                     (this PC's Outrider, at [server] port)
    python3 -m outrider.overlay_window --render frame.png  (draw one frame into a picture and stop: nothing on screen)

It asks Outrider for the panels (GET /api/overlay, about once a second) and paints them over Elite's window: a
frameless, translucent, always-on-top window that lets every click through to the game, follows Elite's window and
hides when the game is not in front (or, with [overlay] show_inactive, only when the game is out of sight or covered by
other windows: S25). Each GET also says what it sees (`&w=`, `track_code`: drawing, behind, no window...), which
Outrider turns into the page's overlay pill (S8). Needs PyQt6 (requirements-overlay.txt; installed automatically while the overlay
is on: outrider/overlay_runner.py; never in the Docker image). On Linux it finds Elite's window with wmctrl, xprop and
xwininfo; on a Wayland session it runs through XWayland, as Elite under Proton does.

The window's flags and the Windows click-through call are adapted from EDMC Modern Overlay
(https://github.com/SweetJonnySauce/EDMCModernOverlay, overlay_client/setup_surface.py and
overlay_client/platform_integration.py at commit c78df18, release 0.9.2), copyright its authors, GNU GPL version 3;
changed for ED Outrider on 2026-10-10 (only those flags and that call; the rest of this file is ED Outrider's own).
Finding the game's window: outrider/overlay_tracking.py.

The layout maths, the colours and the HTTP client are plain Python (tested without Qt); everything Qt is inside
run_window() and paint().
"""
import argparse
import http.client
import json
import logging
import math
import os
import sys
import threading
import urllib.error
import urllib.request

from . import overlay as O
from . import read_toml

POLL_S = 1.0           # how often the window asks Outrider for the panels
FOLLOW_MS = 500        # how often it looks where Elite's window is
HTTP_TIMEOUT = 5
FONT_PX = O.FONT_PX    # text sizes in canvas units (scaled with the panel; never drawn under O.MIN_TEXT_PX)
RADIUS = 6             # the panels' corner rounding in canvas units

log = logging.getLogger("outrider.overlay_window")


# ---- the layout, in window pixels (pure) ----

base_scale = O.base_scale   # canvas units to window pixels (the canvas's height is the game window's)


def panel_scale_of(data, pct=None):
    """All panels' size as a factor: `pct` (Arrange mode's Ctrl + wheel, not saved yet), else GET /api/overlay's
    panel_scale (%; 100 when missing, as from an older Outrider)."""
    v = pct if pct is not None else (data or {}).get("panel_scale", 100)
    return v / 100 if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 else 1.0


def panel_rect(entry, pw, ph, win_w, win_h, s=None):
    """Where a panel goes in a game window of win_w x win_h px: (x, y, w, h). entry: one panel's layout (corner, x, y
    as shares of the window from that corner, scale); s: canvas units to pixels (paint's O.effective_scale), else
    base_scale × the entry's scale. Kept inside the window."""
    s = base_scale(win_h) * entry["scale"] if s is None else s
    w, h = pw * s, ph * s
    ox, oy = entry["x"] * win_w, entry["y"] * win_h
    corner = entry["corner"]
    x = (win_w - w) / 2 if corner in ("n", "s") else win_w - ox - w if corner in ("ne", "se") else ox
    y = win_h - oy - h if corner in ("sw", "se", "s") else oy
    x = min(max(0.0, x), max(0.0, win_w - w))
    y = min(max(0.0, y), max(0.0, win_h - h))
    return x, y, w, h


def place(x, y, w, h, win_w, win_h):
    """A panel moved to (x, y) as a layout entry's corner and offsets: the corner nearest the panel's centre, so it
    stays put against that edge when the window changes size."""
    cx, cy = x + w / 2, y + h / 2
    east, south = cx > win_w / 2, cy > win_h / 2
    if abs(cx - win_w / 2) < CENTRE_SNAP * win_w:   # dropped about the middle: centred along that edge
        oy = (win_h - y - h) if south else y
        lo_y, hi_y = O.LIMITS["y"]
        return {"corner": "s" if south else "n", "x": 0.0, "y": round(min(hi_y, max(lo_y, oy / win_h)), 4) if win_h else 0.0}
    corner = ("s" if south else "n") + ("e" if east else "w")
    ox = (win_w - x - w) if east else x
    oy = (win_h - y - h) if south else y
    lo_x, hi_x = O.LIMITS["x"]
    lo_y, hi_y = O.LIMITS["y"]
    return {"corner": corner, "x": round(min(hi_x, max(lo_x, ox / win_w)), 4) if win_w else 0.0,
            "y": round(min(hi_y, max(lo_y, oy / win_h)), 4) if win_h else 0.0}


# ---- Arrange mode (pure): which panel is under the mouse, what a drag or the wheel makes of its layout ----

HANDLE_PX = 16          # the square at a panel's bottom-right corner that sizes it
CENTRE_SNAP = 0.06      # a panel dropped with its centre this close to the window's middle (a share of the width) is centred
DONE_W, DONE_H = 220, 34
WHEEL_STEP = 0.05       # one wheel notch: this much more or less opacity
ALL_STEP = 5            # one Ctrl + wheel notch: all panels' size this many % bigger or smaller


def done_rect(win_w):
    """Arrange mode's Done button, at the top middle of the game window: (x, y, w, h)."""
    return win_w / 2 - DONE_W / 2, 10, DONE_W, DONE_H


def inside(rect, x, y):
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


def hit(geoms, x, y):
    """geoms: [(panel id, (x, y, w, h))] in drawing order. The topmost panel under (x, y) and what a press there does:
    (id, "resize") on its corner handle, (id, "move") elsewhere on it; None off every panel."""
    for pid, (px, py, pw, ph) in reversed(geoms):
        if inside((px, py, pw, ph), x, y):
            return pid, ("resize" if x >= px + pw - HANDLE_PX and y >= py + ph - HANDLE_PX else "move")
    return None


def dragged(entry, start_rect, dx, dy, mode, nat_w, nat_h, win_w, win_h, panel_scale=1.0, smallest=None):
    """A panel's layout entry after dragging (dx, dy) px from where it was (start_rect): moved (kept inside the
    window), or sized from its corner handle (top left kept, the aspect kept, the scale within LIMITS; drawn as paint
    draws it: times all panels' size, `panel_scale`, held at the text floor for its `smallest` font); its corner and
    offsets re-chosen from where it ends up (place)."""
    x, y, w, h = start_rect
    if mode == "move":
        nx = min(max(0.0, x + dx), max(0.0, win_w - w))
        ny = min(max(0.0, y + dy), max(0.0, win_h - h))
        return dict(entry, **place(nx, ny, w, h, win_w, win_h))
    lo, hi = O.LIMITS["scale"]
    gx, gy = (dx / w if w else 0.0), (dy / h if h else 0.0)
    grow = gx if abs(gx) >= abs(gy) else gy   # the direction dragged more: smaller as well as bigger
    scale = round(min(hi, max(lo, entry["scale"] * (1 + grow))), 4)
    s = O.effective_scale(win_h, panel_scale, scale, smallest)
    return dict(entry, scale=scale, **place(x, y, nat_w * s, nat_h * s, win_w, win_h))


def wheel_saved(data, pct):
    """Outrider's answer has the size wheeled here for all panels (Ctrl + wheel), so the local figure can go. pct None:
    nothing was wheeled (a drag, Done or a one-panel wheel was saved): round(None) there raised in the window's timer
    slot and PyQt aborted the overlay (review round 9)."""
    return pct is None or (data or {}).get("panel_scale") == round(pct)


def wheel_key(shift, ctrl):
    """What the wheel over a panel changes in Arrange mode: its background's opacity ("bg"), with Shift the whole
    panel's ("alpha"), with Ctrl all panels' size ("all", [overlay] panel_scale; the 4K TV report, 2026-10-14)."""
    return "all" if ctrl else "alpha" if shift else "bg"


def wheeled(entry, key, notches):
    """The entry with its background's ("bg") or whole panel's ("alpha") opacity moved by `notches` wheel steps."""
    lo, hi = O.LIMITS[key]
    return dict(entry, **{key: round(min(hi, max(lo, entry[key] + WHEEL_STEP * notches)), 4)})


def wheeled_all(pct, notches):
    """All panels' size (%) after `notches` Ctrl + wheel steps, within PANEL_SCALE_LIMITS, kept unrounded while the
    wheel turns (a high-resolution wheel's tenth of a notch was rounded away each time: stuck, or overshooting; complete
    review 2026-10-30); rounded only when sent (round())."""
    lo, hi = O.PANEL_SCALE_LIMITS
    return min(hi, max(lo, pct + ALL_STEP * notches))


WS_EX_LAYERED, WS_EX_TRANSPARENT = 0x80000, 0x20   # Windows' extended window styles (click-through: both)


def win_exstyle(style, through):
    """A window's extended style with Windows' click-through on or off: WS_EX_TRANSPARENT added (with WS_EX_LAYERED)
    while clicks pass to the game, taken away again for Arrange mode (it was only ever added: the window never got
    the mouse on Windows)."""
    return (style | WS_EX_LAYERED | WS_EX_TRANSPARENT) if through else (style & ~WS_EX_TRANSPARENT)


# #1, the game's mouse lock (the author's trials in game, 2026-10-15, GNOME on Wayland): in the DSS and on foot Elite
# locks the pointer, and XWayland/GNOME grant that only while no other window lies over the game where the pointer is.
# A window over the whole game broke it, even click-through and even shaped down to one pixel (a window counts with its
# whole rectangle); one only as big as its panels kept it, and none at all when there is nothing to draw. So a window per
# panel (window_plan), none in the middle unless a panel is put there. Linux only: the Windows overlay was confirmed
# working with one window over the whole game, and this was not tried there (with nothing to draw it hides there too).
FIT_WINDOW = sys.platform.startswith("linux")
PANEL_PAD = 6   # px around the panels in the window's own rectangle, so a panel's edge is drawn whole


def game_resized(game, painted):
    """Whether a panel window was last drawn for another size of the game window (a windowed game made larger, moved
    to a bigger screen): its panel is laid out again for the new one (Linux's panel windows stayed the old size and
    place until the next payload: complete review 2026-10-30). Never drawn yet: no."""
    return bool(game) and painted is not None and tuple(painted) != tuple(game[2:])


def window_rect(geoms, win_w, win_h, pad=PANEL_PAD):
    """A panel's window's own rectangle (x, y, w, h) inside the game window (FIT_WINDOW): just big enough for the panels
    as drawn (geoms: [(id, (x, y, w, h))]: its one panel), each grown by `pad`, kept inside the game window, in whole
    pixels; one pixel in the corner when nothing is drawn yet."""
    rs = []
    for _pid, (x, y, w, h) in geoms:
        x0, y0 = max(0, math.floor(x - pad)), max(0, math.floor(y - pad))
        x1, y1 = min(win_w, math.ceil(x + w + pad)), min(win_h, math.ceil(y + h + pad))
        if x1 > x0 and y1 > y0:
            rs.append((x0, y0, x1, y1))
    if not rs:
        return 0, 0, 1, 1
    x0, y0 = min(r[0] for r in rs), min(r[1] for r in rs)
    return x0, y0, max(r[2] for r in rs) - x0, max(r[3] for r in rs) - y0


def window_plan(data, shown, arranging, fit=None):
    """Which windows draw over the game: ("none", []) out of sight or with nothing to draw (no window over the game while
    it locks the mouse: the DSS, the FSS...); ("all", []) one window over the whole game (Arrange mode, where it takes the
    mouse; not FIT_WINDOW); ("panels", [ids]) one window per panel, each only as big as its panel (FIT_WINDOW)."""
    fit = FIT_WINDOW if fit is None else fit
    if not shown:
        return "none", []
    if arranging:
        return "all", []
    ids = [p.get("id") for p in (data or {}).get("panels") or [] if p.get("id")]
    if not ids:
        return "none", []
    return ("panels", ids) if fit else ("all", [])


def should_show(st, data, active=False):
    """Whether the overlay shows over the game's window state `st` (overlay_tracking.WindowState or None): while the
    game is in front, or this window is (Arrange mode takes the mouse), or for Arrange mode and the test panels whatever
    is in front (they are pressed from Outrider's page: the game is behind it then); with show_inactive (S25) also
    while another window is active, unless other windows cover the game (S25b: `st.covered`). Minimised or on
    another desktop (`is_visible` false): never."""
    if not st or not st.is_visible:
        return False
    data = data or {}
    return bool(st.is_foreground or active or data.get("arrange") or data.get("test")
                or (data.get("show_inactive") and not getattr(st, "covered", False)))


def track_code(tracker, st, shown):
    """What the window sees, sent with each GET as &w= (S8; Outrider makes the page's overlay pill of it), one of
    overlay.TRACK_CODES: shown over the game (drawing); the game's window found but not in front (behind), minimised or
    on another desktop (hidden), covered by other windows (covered); no game window (no_window); the tools missing
    (no_wmctrl, no_xprop), or no tracker on this system (no_tracker)."""
    if tracker is None:
        return "no_tracker"
    if getattr(tracker, "missing", False):
        return "no_wmctrl"
    if getattr(tracker, "xprop_missing", False):
        return "no_xprop"
    if st is None:
        return "no_window"
    if shown:
        return "drawing"
    if not st.is_visible:
        return "hidden"
    return "covered" if getattr(st, "covered", False) else "behind"


def window_note(choice, rect, screen):
    """The line the window logs when what it follows changes (issue #33: a KDE player's panels held in a strip at the
    bottom of the screen, with nothing in the log to say why): the tracker's choice (`X11Tracker.choice`; None on
    Windows), the rectangle the panels are laid out in, in Qt's pixels (`rect`, None when no game window is found), and
    the screen it is on (overlay_tracking.ScreenInfo or None) with its scale."""
    if rect is None:
        return "no game window found (nothing to draw over)"
    x, y, w, h = rect
    text = f"drawing in {x},{y} {w}x{h}"
    if screen is not None:
        lx, ly, lw, lh = screen.logical_geometry
        nx, ny, nw, nh = screen.native_geometry
        text += (f" on screen {screen.name or '?'} ({lx},{ly} {lw}x{lh}, native {nx},{ny} {nw}x{nh}, "
                 f"scale {screen.device_ratio:g})")
    return f"{choice}; {text}" if choice else text


def native_monitors(screens):
    """The monitors in native pixels, for the missing-xwininfo check: [(name, x, y, width, height)] from Qt's screens.
    Qt keeps a screen's top-left native and divides only its size by the device pixel ratio, so only the size is
    multiplied back (Fable round 14: the origin was multiplied too, which put a second monitor at twice its place on a
    200 % desktop, and a game rightly on it was warned about)."""
    out = []
    for i, s in enumerate(screens):
        g, dpr = s.geometry(), s.devicePixelRatio()
        out.append((s.name() or f"screen-{i}", g.x(), g.y(), round(g.width() * dpr), round(g.height() * dpr)))
    return out


def screen_for(infos, nx, ny):
    """Of the screens (overlay_tracking.ScreenInfo), the one whose native rectangle holds the point (nx, ny), else the
    first; None with no screens."""
    for info in infos:
        x, y, w, h = info.native_geometry
        if x <= nx < x + w and y <= ny < y + h:
            return info
    return infos[0] if infos else None


def rgba(colour, alpha=1.0):
    """'#RRGGBB' or '#AARRGGBB' -> (r, g, b, a 0-255), times `alpha`; a bad colour is mid grey."""
    c = (colour or "").lstrip("#")
    try:
        if len(c) == 8:
            a, r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4, 6))
        elif len(c) == 6:
            a, (r, g, b) = 255, (int(c[i:i + 2], 16) for i in (0, 2, 4))
        else:
            raise ValueError(c)
    except ValueError:
        r = g = b = 128
        a = 255
    return r, g, b, max(0, min(255, round(a * alpha)))


# ---- talking to Outrider (pure: urllib) ----

def config_url(path=None):
    """This PC's Outrider, at the config file's [server] port (a missing or broken file: 8025). Outrider passes --url
    when it starts the window; this is for a window started by hand."""
    path = path or os.path.join(O_ROOT, "ed_outrider.toml")
    try:
        cfg = read_toml(path)   # a BOM dropped, as the server reads it
    except (OSError, ValueError):
        cfg = {}
    sv = cfg.get("server") if isinstance(cfg.get("server"), dict) else {}
    port = sv.get("port", 8025)
    port = port if isinstance(port, int) and not isinstance(port, bool) else 8025
    return f"http://127.0.0.1:{port}"


O_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Client:
    """GET /api/overlay and POST the layout, to Outrider on this PC (loopback: no sign-in, whatever [server]
    password says)."""

    def __init__(self, url, opener=None):
        self.url = url.rstrip("/")
        # this PC's own Outrider: never through an http_proxy from the environment (complete review 2026-10-30: every
        # request went to the proxy, and nothing was ever drawn)
        self.opener = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _request(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.url + path, data=data, method=method,
                                     headers={"User-Agent": "outrider-overlay", "Content-Type": "application/json"})
        try:
            with self.opener.open(req, timeout=HTTP_TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            with e:   # its body read (or not) and closed
                try:
                    return json.loads(e.read().decode("utf-8"))
                except ValueError:
                    raise RuntimeError(f"HTTP {e.code}") from None

    def view(self, since=None, track=None, height=None):
        """The panels; since: the version drawn (an unchanged answer is {same}); track: what the window sees (S8);
        height: the game window's, in this window's pixels (Settings' "≈ N px text")."""
        q = "&".join(f"{k}={urllib.request.quote(str(v))}" for k, v in (("since", since), ("w", track), ("h", height)) if v)
        return self._request("GET", "/api/overlay" + (f"?{q}" if q else ""))

    def set_layout(self, change):
        return self._request("POST", "/api/overlay/layout", change)

    def set(self, body):
        return self._request("POST", "/api/overlay", body)


class Feed:
    """The panels as last fetched, kept fresh by a thread asking once a second (`since` the last version, so an
    unchanged answer is a few bytes). The window reads `data` and `seq` (it repaints when seq changes)."""

    def __init__(self, client):
        self.client, self.data, self.seq, self.error = client, None, 0, None
        self.track = None   # what the window sees (track_code), set by the window, sent with each GET
        self.height = None  # the game window's height in this window's pixels (None: no game window), sent too
        self._stop = threading.Event()
        self._lock = threading.Lock()

    def _failed(self, why):
        with self._lock:
            if self.error != why:
                log.warning("overlay: %s", why)
            self.error = why
            if self.data is not None:   # Outrider gone or failing: nothing stale stays on screen
                self.data, self.seq = None, self.seq + 1

    def fetch_once(self):
        try:
            got = self.client.view(self.data["version"] if self.data else None, self.track, self.height)
        except (OSError, RuntimeError, ValueError, urllib.error.URLError, http.client.HTTPException) as e:
            # HTTPException: a connection cut mid-answer (IncompleteRead, BadStatusLine) is none of the others
            return self._failed(str(e))
        if not isinstance(got, dict) or (not got.get("same") and not isinstance(got.get("panels"), list)):
            # an error answer (a panel that failed to build: its JSON 500) kept the last system drawn (review M8)
            return self._failed(str(got.get("error") if isinstance(got, dict) and got.get("error") else "no panels in the answer"))
        with self._lock:
            if self.error:
                log.info("overlay: connected to %s", self.client.url)
            self.error = None
            if isinstance(got, dict) and not got.get("same") and isinstance(got.get("panels"), list):
                self.data, self.seq = got, self.seq + 1

    def run(self):
        while not self._stop.is_set():
            self.fetch_once()
            self._stop.wait(POLL_S)

    def start(self):
        threading.Thread(target=self.run, name="overlay-feed", daemon=True).start()

    def stop(self):
        self._stop.set()


# ---- Qt: painting and the window ----

def paint(painter, data, win_w, win_h, arrange=False, override=None, all_pct=None):
    """Draw every panel of `data` (GET /api/overlay's answer) for a game window of win_w x win_h px. arrange: frame
    and label each panel for moving and sizing, and the Done button (Arrange mode); override: {panel: layout entry}
    being dragged here, not saved yet; all_pct: all panels' size being wheeled here (%), not saved yet. Each panel at
    O.effective_scale: its text never under O.MIN_TEXT_PX. -> [(panel id, (x, y, w, h))] as drawn (for hit tests)."""
    from PyQt6.QtCore import QPointF, QRectF, Qt
    from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QPainterPath, QPen, QPolygonF

    def colour(c, a=1.0):
        return QColor(*rgba(c, a))

    def pen(c, lw=1.0):
        p = QPen(colour(c)) if c else QPen(Qt.PenStyle.NoPen)
        if c:
            p.setWidthF(lw)
        return p

    layout = dict((data or {}).get("layout") or O.clean_layout(None), **(override or {}))
    every = panel_scale_of(data, all_pct)
    geoms = []
    painter.setRenderHint(painter.RenderHint.Antialiasing, True)
    painter.setRenderHint(painter.RenderHint.TextAntialiasing, True)
    for panel in (data or {}).get("panels") or []:
        entry = layout.get(panel.get("id")) or O.LAYOUT_DEFAULT.get(panel.get("id")) or O.LAYOUT_DEFAULT["system"]
        s = O.effective_scale(win_h, every, entry["scale"], O.smallest_font(panel))
        x, y, w, h = panel_rect(entry, panel["w"], panel["h"], win_w, win_h, s)
        painter.save()
        painter.setOpacity(entry["alpha"])
        painter.translate(x, y)
        painter.scale(s, s)
        if entry["bg"] > 0:
            paint_frame(painter, panel, entry["bg"])
        for it in panel.get("items") or []:
            t = it.get("t")
            painter.setBrush(Qt.BrushStyle.NoBrush)
            if t == "text":
                f = QFont()
                f.setPixelSize(FONT_PX.get(it.get("size"), 15))
                f.setBold(bool(it.get("bold")))
                painter.setFont(f)
                painter.setPen(colour(it.get("c")))
                fm = QFontMetricsF(f)
                tx = it["x"] - fm.horizontalAdvance(it["s"]) if it.get("align") == "right" else it["x"]
                painter.drawText(QPointF(tx, it["y"] + fm.ascent()), it["s"])
            elif t == "runs":   # coloured parts of one line, each after the last at the font's real width, on one baseline
                fonts = []
                for s_, c_, size_, bold_ in it.get("runs") or []:
                    f = QFont()
                    f.setPixelSize(FONT_PX.get(size_, 15))
                    f.setBold(bool(bold_))
                    fonts.append((s_, c_, f, QFontMetricsF(f)))
                base = it["y"] + max((fm.ascent() for *_, fm in fonts), default=0)
                fm_x = it["x"]
                if it.get("align") == "center":   # x is the line's middle: measured with the real fonts
                    fm_x -= sum(fm.horizontalAdvance(s_) for s_, _, _, fm in fonts) / 2
                elif it.get("align") == "right":   # x is the line's right end
                    fm_x -= sum(fm.horizontalAdvance(s_) for s_, _, _, fm in fonts)
                for s_, c_, f, fm in fonts:
                    painter.setFont(f)
                    painter.setPen(colour(c_))
                    painter.drawText(QPointF(fm_x, base), s_)
                    fm_x += fm.horizontalAdvance(s_)
            elif t == "rect":
                painter.setPen(pen(it.get("c"), it.get("lw", 1)))
                if it.get("f"):
                    painter.setBrush(QBrush(colour(it["f"])))
                painter.drawRect(QRectF(it["x"], it["y"], it["w"], it["h"]))
            elif t == "circle":
                painter.setPen(pen(it.get("c"), it.get("lw", 1)))
                if it.get("f"):
                    painter.setBrush(QBrush(colour(it["f"])))
                painter.drawEllipse(QPointF(it["x"], it["y"]), it["r"], it["r"])
            elif t == "line":
                painter.setPen(pen(it.get("c"), it.get("lw", 1)))
                painter.drawPolyline(QPolygonF([QPointF(px, py) for px, py in it.get("pts") or []]))
            elif t == "marker":
                c, r, mx, my = it.get("c"), it.get("r", 6), it["x"], it["y"]
                kind = it.get("kind")
                if kind == "dot":
                    painter.setPen(QPen(Qt.PenStyle.NoPen))
                    painter.setBrush(QBrush(colour(c)))
                    painter.drawEllipse(QPointF(mx, my), r, r)
                elif kind == "cross":
                    painter.setPen(pen(c, 2))
                    painter.drawLine(QPointF(mx - r, my - r), QPointF(mx + r, my + r))
                    painter.drawLine(QPointF(mx - r, my + r), QPointF(mx + r, my - r))
                elif kind == "diamond":   # a surface pin (#16)
                    painter.setPen(QPen(Qt.PenStyle.NoPen))
                    painter.setBrush(QBrush(colour(c)))
                    painter.drawPolygon(QPolygonF([QPointF(mx, my - r), QPointF(mx + r, my), QPointF(mx, my + r), QPointF(mx - r, my)]))
                else:   # arrow: a triangle pointing up, turned rot degrees clockwise
                    painter.save()
                    painter.translate(mx, my)
                    painter.rotate(it.get("rot", 0))
                    path = QPainterPath()
                    path.moveTo(0, -r)
                    path.lineTo(r * 0.7, r)
                    path.lineTo(0, r * 0.45)
                    path.lineTo(-r * 0.7, r)
                    path.closeSubpath()
                    painter.setPen(QPen(Qt.PenStyle.NoPen))
                    painter.setBrush(QBrush(colour(c)))
                    painter.drawPath(path)
                    painter.restore()
        painter.restore()
        geoms.append((panel.get("id"), (x, y, w, h)))
        if arrange:
            paint_arrange_frame(painter, panel, (x, y, w, h))
    if arrange:
        paint_done(painter, win_w)
    return geoms


def frame_points(style, w, h, cut=10):
    """The outline of a panel's frame for a polygon style ("chamfer": the top left and bottom right corners cut), in
    the panel's own units; None for the other styles (pure: tested without Qt)."""
    if style == "chamfer":
        return [(cut, 0), (w, 0), (w, h - cut), (w - cut, h), (0, h), (0, cut)]
    return None


def paint_frame(painter, panel, opacity):
    """A panel's background at `opacity` and its frame in the theme's style."""
    from PyQt6.QtCore import QPointF, QRectF, Qt
    from PyQt6.QtGui import QBrush, QColor, QPen, QPolygonF
    w, h, style = panel["w"], panel["h"], panel.get("style") or "rounded"
    fill = QBrush(QColor(*rgba(panel.get("bg"), opacity)))
    line = QPen(QColor(*rgba(panel.get("frame")))) if opacity >= 0.15 else QPen(Qt.PenStyle.NoPen)
    painter.setPen(line)
    painter.setBrush(fill)
    pts = frame_points(style, w, h)
    if pts:
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in pts]))
    elif style == "double":
        painter.drawRect(QRectF(0, 0, w, h))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(3, 3, w - 6, h - 6))
    elif style == "lcars":   # a solid bar down the left and one across the top, in the theme's title colour
        painter.drawRect(QRectF(0, 0, w, h))
        bar = QColor(*rgba(panel.get("accent") or panel.get("frame"), max(opacity, 0.6)))
        painter.setPen(QPen(Qt.PenStyle.NoPen))
        painter.setBrush(QBrush(bar))
        painter.drawRect(QRectF(0, 0, 5, h))
        painter.drawRect(QRectF(0, 0, w * 0.4, 3))
    else:
        painter.drawRoundedRect(QRectF(0, 0, w, h), RADIUS, RADIUS)


def paint_done(painter, win_w):
    """Arrange mode's Done button and what the mouse does, at the top middle."""
    from PyQt6.QtCore import QRectF, Qt
    from PyQt6.QtGui import QBrush, QColor, QFont, QPen
    x, y, w, h = done_rect(win_w)
    painter.setPen(QPen(Qt.PenStyle.NoPen))
    painter.setBrush(QBrush(QColor(255, 200, 60)))
    painter.drawRoundedRect(QRectF(x, y, w, h), 6, 6)
    f = QFont()
    f.setPixelSize(15)
    f.setBold(True)
    painter.setFont(f)
    painter.setPen(QColor(20, 20, 20))
    painter.drawText(QRectF(x, y, w, h), int(Qt.AlignmentFlag.AlignCenter), "✓ Done arranging")
    f.setPixelSize(13)
    f.setBold(False)
    painter.setFont(f)
    painter.setPen(QColor(255, 200, 60))
    painter.drawText(QRectF(win_w / 2 - 400, y + h + 8, 800, 20), int(Qt.AlignmentFlag.AlignHCenter),
                     "drag: move · drag the corner: size · wheel: background · Shift+wheel: panel · Ctrl+wheel: all panels' size")


def paint_arrange_frame(painter, panel, rect):
    """Arrange mode's frame around a panel: a dashed outline, its name, the corner handle that sizes it."""
    from PyQt6.QtCore import QPointF, QRectF, Qt
    from PyQt6.QtGui import QBrush, QColor, QFont, QPen
    x, y, w, h = rect
    p = QPen(QColor(255, 200, 60))
    p.setWidthF(2)
    p.setStyle(Qt.PenStyle.DashLine)
    painter.setPen(p)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(QRectF(x, y, w, h))
    painter.setBrush(QBrush(QColor(255, 200, 60)))
    painter.setPen(QPen(Qt.PenStyle.NoPen))
    painter.drawRect(QRectF(x + w - HANDLE_PX, y + h - HANDLE_PX, HANDLE_PX, HANDLE_PX))
    f = QFont()
    f.setPixelSize(13)
    f.setBold(True)
    painter.setFont(f)
    painter.setPen(QColor(255, 200, 60))
    painter.drawText(QPointF(x + 4, y - 6 if y > 20 else y + h + 16), O.PANEL_NAMES.get(panel.get("id"), panel.get("id", "")))


_APP = None      # render_png's application when none runs (kept: Qt must not lose it mid-paint)


def render_png(data, path, win_w=1920, win_h=1080, arrange=False):
    """One frame of `data` drawn into a PNG over a dark stand-in for the game (testing, screenshots): no window."""
    global _APP
    from PyQt6.QtGui import QColor, QGuiApplication, QImage, QPainter
    if QGuiApplication.instance() is None:   # fonts need an application, even with nothing on screen
        _APP = QGuiApplication(sys.argv[:1])
    img = QImage(win_w, win_h, QImage.Format.Format_ARGB32)
    img.fill(QColor(20, 24, 30))
    painter = QPainter(img)
    try:
        paint(painter, data, win_w, win_h, arrange)
    finally:
        painter.end()
    return img.save(path)


def run_window(client, title_hint=None):   # pragma: no cover - needs a display; checked by hand
    """The overlay window: follows Elite's window, paints the feed's panels, passes clicks through."""
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QGuiApplication, QPainter
    from PyQt6.QtWidgets import QApplication, QWidget
    from . import overlay_tracking

    app = QApplication.instance() or QApplication(sys.argv[:1])
    feed = Feed(client)
    feed.start()
    tracker = overlay_tracking.create_tracker(log, title_hint or overlay_tracking.TITLE_HINT,
                                              monitor_provider=lambda: [
                                                  (s.name() or f"screen-{i}", s.geometry().x(), s.geometry().y(),
                                                   s.geometry().width(), s.geometry().height())
                                                  for i, s in enumerate(QGuiApplication.screens())],
                                              # the same in native pixels (issue #33's missing-xwininfo check:
                                              # wmctrl's rectangle is native)
                                              native_monitor_provider=lambda: native_monitors(QGuiApplication.screens()))

    def screen_of(st):
        """The screen the game's window is on (by its centre, in native pixels), as overlay_tracking.ScreenInfo."""
        infos = []
        for s in QGuiApplication.screens():
            g, dpr = s.geometry(), s.devicePixelRatio()
            infos.append(overlay_tracking.ScreenInfo(s.name(), (g.x(), g.y(), g.width(), g.height()),
                                                     # Qt keeps a screen's top-left native (native_monitors)
                                                     (g.x(), g.y(), round(g.width() * dpr), round(g.height() * dpr)), dpr))
        return screen_for(infos, st.x + st.width / 2, st.y + st.height / 2)

    def overlay_window(w, title):
        """Modern Overlay's window: frameless, on top, translucent, never activated, clicks passed through."""
        w.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Window
        if sys.platform.startswith("linux"):
            flags |= Qt.WindowType.X11BypassWindowManagerHint
        else:
            flags |= Qt.WindowType.Tool
        w.setWindowFlags(flags)
        w.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        w.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        w.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        w.setWindowTitle(title)

    def set_click_through(w, through):
        w.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, through)
        handle = w.windowHandle()
        if handle is not None:
            handle.setFlag(Qt.WindowType.WindowTransparentForInput, through)
        if sys.platform.startswith("win"):   # Modern Overlay's platform_integration, both ways
            try:
                import ctypes
                user32 = ctypes.windll.user32
                hwnd = int(w.winId())
                style = user32.GetWindowLongW(hwnd, -20)   # GWL_EXSTYLE
                user32.SetWindowLongW(hwnd, -20, win_exstyle(style, through))
            except Exception as e:  # noqa: BLE001 -- best effort
                log.debug("Windows click-through: %s", e)

    def panel_of(pid):
        return next((p for p in (feed.data or {}).get("panels") or [] if p.get("id") == pid), None)

    class PanelWindow(QWidget):
        """One panel's own window (FIT_WINDOW: window_plan's "panels"), only as big as the panel, always click-through:
        the rest of the game window, its middle where the locked mouse lives, is not covered at all."""
        def __init__(self, pid):
            super().__init__()
            overlay_window(self, f"ED Outrider overlay: {pid}")
            self.pid, self.game, self.off, self.geoms = pid, None, (0, 0), []

        def place(self):
            """Around its panel as last drawn (window_rect), in the game window's rectangle."""
            if not self.game:
                return
            x, y, w, h = self.game
            if game_resized(self.game, getattr(self, "painted", None)):
                self.update()   # laid out for the old size: drawn again, then placed again (complete review 2026-10-30)
                return
            ox, oy, ww, wh = window_rect(self.geoms, w, h)
            if self.off != (ox, oy):
                self.off = (ox, oy)
                self.update()   # drawn again at the new offset
            if (self.x(), self.y(), self.width(), self.height()) != (x + ox, y + oy, ww, wh):
                self.setGeometry(x + ox, y + oy, ww, wh)

        def paintEvent(self, _event):
            panel = panel_of(self.pid)
            p = QPainter(self)
            try:
                gw, gh = self.game[2:] if self.game else (self.width(), self.height())
                self.painted = (gw, gh)
                p.translate(-self.off[0], -self.off[1])   # the panel laid out in the game window, this window a part of it
                self.geoms = paint(p, dict(feed.data or {}, panels=[panel] if panel else []), gw, gh)
            finally:
                p.end()
            QTimer.singleShot(0, self.place)   # grown, moved or new: the window follows (not inside the paint)

    class Overlay(QWidget):
        """The window over the whole game: Arrange mode (it takes the mouse there), and every panel where not
        FIT_WINDOW; it also follows the game's window for the panel windows (window_plan)."""
        def __init__(self):
            super().__init__()
            overlay_window(self, "ED Outrider overlay")
            self.seq = -1
            self.click_through = True
            self.game = None     # the game window's rectangle (x, y, w, h), in Qt's pixels: the panels are laid out in it
            self.panes = {}      # panel id -> its PanelWindow (FIT_WINDOW), made as a panel first shows, kept hidden after
            # Arrange mode: the panels as drawn (for hit tests), the drag under way, the edits not saved yet
            # dirty: an edit not sent yet (kept over Outrider's answers until it is); saved_at: the feed's seq when the
            # last edit was sent (the next answer carries it, and the local copy can go)
            self.geoms, self.drag, self.override, self.saved_at, self.dirty = [], None, {}, None, False
            self.all_pct = None   # all panels' size (%) being wheeled (Ctrl + wheel), kept until Outrider's answer has it
            self.noted = None     # the last window_note logged (issue #33): logged again only when it changes
            self.wheel_timer = QTimer(self)
            self.wheel_timer.setSingleShot(True)
            self.wheel_timer.timeout.connect(self.save_override)

        def arranging(self):
            return bool(feed.data and feed.data.get("arrange"))

        def post(self, fn, *args):
            """Send to Outrider off the GUI thread (a slow server must not freeze the overlay)."""
            def run():
                try:
                    fn(*args)
                except (OSError, RuntimeError, ValueError, http.client.HTTPException) as e:
                    log.warning("overlay: %s", e)
                self.saved_at = feed.seq   # the next answer after this one carries the change: the edits can go
            threading.Thread(target=run, daemon=True).start()

        def edited(self):
            self.dirty, self.saved_at = True, None

        def save_override(self):
            change = {pid: {k: e[k] for k in ("corner", "x", "y", "scale", "bg", "alpha")} for pid, e in self.override.items()}
            self.dirty = False
            if change:
                self.post(client.set_layout, change)
            if self.all_pct is not None:
                self.post(client.set, {"panel_scale": round(self.all_pct)})

        def entry(self, pid):
            lay = (feed.data or {}).get("layout") or O.clean_layout(None)
            return dict(self.override.get(pid) or lay.get(pid) or O.LAYOUT_DEFAULT[pid])

        def panel(self, pid):
            return panel_of(pid)

        def mousePressEvent(self, ev):
            if not self.arranging():
                return
            x, y = ev.position().x(), ev.position().y()
            if inside(done_rect(self.width()), x, y):
                self.post(client.set, {"arrange": False})
                return
            got = hit(self.geoms, x, y)
            if got:
                pid, mode = got
                rect = dict(self.geoms)[pid]
                self.drag = (pid, mode, x, y, rect, self.entry(pid))

        def mouseMoveEvent(self, ev):
            if not self.drag:
                return
            pid, mode, x0, y0, rect, start = self.drag
            p = self.panel(pid)
            if not p:
                return
            self.override[pid] = dragged(start, rect, ev.position().x() - x0, ev.position().y() - y0, mode, p["w"], p["h"],
                                         self.width(), self.height(), panel_scale_of(feed.data, self.all_pct), O.smallest_font(p))
            self.edited()
            self.update()

        def mouseReleaseEvent(self, _ev):
            if self.drag:
                self.drag = None
                self.save_override()

        def wheelEvent(self, ev):
            if not self.arranging():
                return
            got = hit(self.geoms, ev.position().x(), ev.position().y())
            if not got:
                return
            notches = ev.angleDelta().y() / 120 or ev.angleDelta().x() / 120
            mods = ev.modifiers()
            key = wheel_key(bool(mods & Qt.KeyboardModifier.ShiftModifier), bool(mods & Qt.KeyboardModifier.ControlModifier))
            if key == "all":   # every panel at once: [overlay] panel_scale, sent once the wheel stops
                self.all_pct = wheeled_all(self.all_pct if self.all_pct is not None
                                           else round(panel_scale_of(feed.data) * 100), notches)
            else:
                self.override[got[0]] = wheeled(self.entry(got[0]), key, notches)
            self.edited()
            self.update()
            self.wheel_timer.start(400)   # saved once the wheel stops

        def apply_click_through(self, through):
            self.click_through = through
            set_click_through(self, through)

        def follow(self):
            if tracker:   # S25: asked whether the game is out of sight or covered only while it may show behind
                tracker.inactive_checks = bool(feed.data and feed.data.get("show_inactive"))
            st = tracker.poll() if tracker else None
            arranging = self.arranging()
            if self.click_through == arranging:   # Arrange mode takes the mouse; otherwise every click goes to the game
                self.apply_click_through(not arranging)
            shown = should_show(st, feed.data, self.isActiveWindow())
            feed.track = track_code(tracker, st, shown)
            screen = screen_of(st) if st else None
            rect = overlay_tracking.native_rect_to_qt((st.x, st.y, st.width, st.height), screen) if st else None
            note = window_note(getattr(tracker, "choice", None), rect, screen)
            if note != self.noted:
                self.noted = note
                log.info("overlay: %s", note)
            feed.height = round(rect[3]) if rect else None   # the game window's height, as paint sees it
            kind, ids = window_plan(feed.data, shown, arranging)
            self.game = tuple(round(v) for v in rect) if rect else None
            for pid, pane in self.panes.items():
                if pane.isVisible() and (kind != "panels" or pid not in ids):
                    pane.hide()
            if kind != "all" and self.isVisible():
                self.hide()
            if kind == "all":
                x, y, w, h = self.game
                if (self.x(), self.y(), self.width(), self.height()) != (x, y, w, h):
                    self.setGeometry(x, y, w, h)
                if not self.isVisible():
                    self.show()
                    self.apply_click_through(self.click_through)
                self.raise_()
            for pid in ids:   # "panels": each its own window
                pane = self.panes.get(pid)
                if pane is None:
                    pane = self.panes[pid] = PanelWindow(pid)
                pane.game = self.game
                pane.place()
                if not pane.isVisible():
                    pane.show()
                    set_click_through(pane, True)
                pane.raise_()

        def tick(self):
            if feed.seq != self.seq:
                self.seq = feed.seq
                if self.saved_at is not None and self.seq > self.saved_at and not self.drag and not self.dirty:
                    self.override, self.saved_at = {}, None   # Outrider has the edits now
                    if wheel_saved(feed.data, self.all_pct):
                        self.all_pct = None
                if not self.arranging():
                    self.override, self.drag, self.all_pct = {}, None, None
                self.update()
                for pane in self.panes.values():
                    if pane.isVisible():
                        pane.update()

        def paintEvent(self, _event):
            p = QPainter(self)
            try:
                self.geoms = paint(p, feed.data, self.width(), self.height(), arrange=self.arranging(), override=self.override,
                                   all_pct=self.all_pct)
            finally:
                p.end()

    win = Overlay()
    follow = QTimer(win)
    follow.timeout.connect(win.follow)
    follow.start(FOLLOW_MS)
    ticker = QTimer(win)
    ticker.timeout.connect(win.tick)
    ticker.start(250)
    win.follow()
    log.info("overlay: drawing from %s%s", client.url, "" if tracker else " (cannot follow the game's window here)")
    try:
        return app.exec()
    finally:
        feed.stop()


def main(argv=None):
    p = argparse.ArgumentParser(description="ED Outrider's in-game overlay: panels drawn over Elite's window.")
    p.add_argument("--url", help="this PC's Outrider (default: http://127.0.0.1:<[server] port>; Outrider passes it)")
    p.add_argument("--config", help="the config file to read [server] port from (default: ed_outrider.toml here)")
    p.add_argument("--title", help="a part of the game window's title (default: Elite - Dangerous)")
    p.add_argument("--render", metavar="PNG", help="draw one frame of the current panels into this picture and stop")
    p.add_argument("--size", default="1920x1080", help="--render's game window size (default 1920x1080)")
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    client = Client(a.url or config_url(a.config))
    if a.render and not os.environ.get("QT_QPA_PLATFORM"):
        os.environ["QT_QPA_PLATFORM"] = "offscreen"   # a picture needs no screen
    elif sys.platform.startswith("linux") and os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland" \
            and not os.environ.get("QT_QPA_PLATFORM"):
        os.environ["QT_QPA_PLATFORM"] = "xcb"   # XWayland: a Wayland window cannot place itself over the game
    if os.environ.get("QT_QPA_PLATFORM") == "xcb":
        # Qt's GNOME theme starts Gtk, which follows GDK_BACKEND (wayland on a GNOME session): on the same X display
        # as Qt, or without a Wayland display it exits the program
        os.environ["GDK_BACKEND"] = "x11"
    try:
        from PyQt6.QtWidgets import QApplication
    except ModuleNotFoundError as e:
        if e.name and e.name.startswith("PyQt6"):
            print("The overlay needs PyQt6: pip install -r requirements-overlay.txt (in Outrider's .venv)", file=sys.stderr)
            return 2
        print(f"The overlay's PyQt6 could not load ({e}): a library it needs is missing", file=sys.stderr)
        return 2
    except ImportError as e:   # PyQt6 is there but cannot load (a system library: libEGL, a DLL): its own words
        print(f"The overlay's PyQt6 is installed but could not load ({e}): a system library it needs is missing "
              "(Linux: libEGL1 / libxkbcommon from your distribution; Windows: reinstall PyQt6)", file=sys.stderr)
        return 2
    if a.render:
        try:
            w, h = (int(v) for v in a.size.lower().split("x"))
        except ValueError:
            p.error("--size is WIDTHxHEIGHT, e.g. 1920x1080")
        app = QApplication.instance() or QApplication(sys.argv[:1])
        try:
            data = client.view()
        except (OSError, RuntimeError, ValueError) as e:
            print(f"cannot reach {client.url}: {e}", file=sys.stderr)
            return 1
        ok = render_png(data, a.render, w, h, arrange=bool(data.get("arrange")))
        app.quit()
        print(f"{'wrote' if ok else 'could not write'} {a.render}: {len(data.get('panels') or [])} panels")
        return 0 if ok else 1
    return run_window(client, a.title)


if __name__ == "__main__":
    sys.exit(main())
