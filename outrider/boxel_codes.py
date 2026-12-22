"""What each boxel mass code tends to hold, measured (the author, 2026-12-13: "which boxel you might want to explore
when looking for certain items"). Pure.

The figures come from players' EDDN journal traffic, 2026-06-10 to 2026-12-13 UTC: 3,151,597 procedurally named
systems whose star and planet scans reached the honk's body count (a test that held for 99.3 % of the 3.16 million
systems with FSSAllBodiesFound). Each value is the share of those systems with at least one (%), except `bodies` and
`bio_signals`, which are means per system. Counted per system, de-duplicated by system and body. Main stars are the
lowest-numbered star, at 10 % of the code or more.

They are visited systems, not the galaxy. Biology and geology need an FSS and anemones a codex scan, so those are lower
bounds. Remnants depend on place: black holes and neutron stars collapse beyond about 15 kly from Sagittarius A* and
are far commoner over 1,000 ly off the plane; the order of the codes holds everywhere, and the n1 number (the 13 of
c13) changes nothing. f's phenomena, space crystals and Lagrange clouds come from one sector (Wepaa), a place and not
the mass code, so they are left out. h rests on 6,240 systems.
"""

PERIOD = "June to December 2026"
THIN = 10000          # fewer complete systems than this: the line says how few
LIFT = 1.3            # "more" in the line: this many times the average or more ...
MIN_SHARE = 1.0       # ... in at least this share of the code's systems (%)
BEST_MAX = 5

# (key, the table's label, a mean rather than a share)
ITEMS = (
    ("bio", "Biology", False), ("bio_signals", "Bio signals a system", True), ("geo", "Geology", False),
    ("elw", "Earth-like world", False), ("ww", "Water world", False), ("aw", "Ammonia world", False),
    ("hmc", "High metal content", False), ("tf", "Terraformable", False), ("mr", "Metal-rich body", False),
    ("gg_wl", "Water-life giant", False), ("gg_al", "Ammonia-life giant", False),
    ("ring_met", "Metallic rings", False), ("ring_mr", "Metal-rich rings", False), ("ring_icy", "Icy rings", False),
    ("bh", "Black hole", False), ("ns", "Neutron star", False), ("wd", "White dwarf", False), ("wr", "Wolf-Rayet", False),
    ("anemones", "Anemones (logged)", False), ("bodies", "Bodies a system", True),
)
KEYS = tuple(k for k, _, _ in ITEMS)

# code: (complete systems, main stars [[kind, %]], values in KEYS' order)
DATA = {
    "a": (128878, [["brown dwarf", 90]],
          (24.95, 0.56, 9.17, 0.0, 0.14, 0.02, 3.25, 0.14, 0.0, 0.17, 0.17, 0.01, 0.73, 2.75, 0.0, 0.0, 0.0, 0.0, 0.0, 6.82)),
    "b": (922236, [["M", 94]],
          (28.67, 0.93, 23.17, 0.13, 2.87, 0.57, 24.64, 3.98, 0.35, 3.17, 2.51, 0.35, 7.65, 18.03, 0.0, 0.0, 0.0, 0.0, 0.0, 9.76)),
    "c": (885308, [["K", 74], ["G", 15]],
          (31.92, 1.48, 29.37, 0.88, 8.07, 1.41, 46.82, 15.6, 6.11, 8.5, 5.59, 2.23, 16.17, 23.98, 0.0, 0.0, 0.0, 0.0, 0.0, 11.22)),
    "d": (1069207, [["F", 38], ["neutron", 22], ["A", 18]],
          (25.8, 1.69, 29.45, 1.38, 12.12, 1.62, 53.98, 23.95, 10.13, 8.83, 4.42, 4.69, 19.45, 12.35, 0.0, 22.39, 1.68, 0.0, 0.0, 10.92)),
    "e": (97801, [["B", 46], ["neutron", 33]],
          (12.19, 0.56, 28.92, 0.47, 5.61, 0.54, 45.55, 9.7, 14.08, 5.24, 1.5, 6.39, 19.99, 3.9, 4.08, 33.75, 2.51, 0.0, 1.08, 10.19)),
    "f": (20302, [["black hole", 43], ["B", 41]],
          (11.77, 0.53, 22.32, 0.14, 2.02, 0.9, 35.84, 3.23, 18.97, 3.53, 1.53, 2.57, 13.75, 10.22, 42.97, 18.56, 5.46, 0.0, 0.41, 9.75)),
    "g": (21625, [["black hole", 54], ["O", 31]],
          (15.57, 0.73, 20.7, 0.15, 2.67, 0.92, 20.88, 4.57, 9.43, 3.05, 1.14, 2.97, 16.0, 7.58, 54.0, 23.31, 2.79, 0.0, 0.67, 8.78)),
    "h": (6240, [["Wolf-Rayet", 38], ["black hole", 25], ["O", 13]],
          (7.12, 0.31, 10.69, 0.27, 1.97, 0.46, 8.0, 4.31, 2.48, 1.67, 0.59, 1.46, 7.96, 2.88, 26.38, 4.71, 0.95, 40.51, 0.13, 5.0)),
    # anemones and Wolf-Rayets to three places: two would round the average enough to move their lifts
    "all": (3151597, [],
            (27.7, 1.31, 26.6, 0.77, 7.43, 1.14, 40.61, 14.04, 5.89, 6.53, 3.88, 2.56, 14.24, 16.56, 0.83, 8.93, 0.71, 0.080, 0.041, 10.44)),
}

STAR_WORDS = {"brown dwarf": "brown dwarfs", "neutron": "neutron stars", "black hole": "black holes", "Wolf-Rayet": "Wolf-Rayets"}
# the line's "more": the order an explorer weighs them in, not by lift
BEST = (("elw", "Earth-likes"), ("tf", "terraformables"), ("ww", "water worlds"), ("hmc", "high metal content"),
        ("ring_met", "metallic rings"), ("mr", "metal-rich bodies"), ("aw", "ammonia worlds"), ("gg_wl", "water-life giants"),
        ("gg_al", "ammonia-life giants"), ("ring_icy", "icy rings"), ("wd", "white dwarfs"), ("anemones", "anemones"))
# the stars past the main ones, said only for a code with nothing in BEST above the average (Fable round 14: h read
# "nothing above average" over a table with its Wolf-Rayets 500× the average)
REMNANTS = (("bh", "black holes"), ("ns", "neutron stars"), ("wr", "Wolf-Rayets"))


def values(code):
    """{key: value} for mass code `code` (or "all")."""
    return dict(zip(KEYS, DATA[code][2]))


def lift(code, key):
    """How many times the average `code` has `key`, or None when the average is 0."""
    avg = values("all")[key]
    return values(code)[key] / avg if avg else None


def signals_where_life(code):
    """Mean biological signals in a system with any."""
    v = values(code)
    return v["bio_signals"] * 100 / v["bio"] if v["bio"] else 0.0


def _times(x):
    return f"{x:.0f}×" if x >= 10 else f"{x:.1f}×"


def main_line(code):
    """The heading's short line for mass code `code` (outrider.boxel.KINDS): its main stars, and how few systems when
    under THIN (the author, 2026-12-13: the full line went into the table's fold, the headings back to short)."""
    n, main, _ = DATA[code]
    line = "main star " + ", ".join(f"{STAR_WORDS.get(k, k)} {p}%" for k, p in main)
    return line + (f" · only {n:,} systems measured" if n < THIN else "")


def kind_line(code):
    """What mass code `code` is good for, the fold's line above the table: its biology and what it has more often than
    the average (LIFT times or more, in MIN_SHARE % of its systems at least, BEST's order, at most BEST_MAX)."""
    v = values(code)
    bio = f"biology in {v['bio']:.0f}% of systems ({_times(lift(code, 'bio'))})"
    rich = signals_where_life(code) / signals_where_life("all")
    if rich >= LIFT:
        bio += f", {signals_where_life(code):.1f} signals where there is life"
    more = [f"{word} {_times(lift(code, k))}" for k, word in BEST if v[k] >= MIN_SHARE and (lift(code, k) or 0) >= LIFT] \
        or [f"{word} {_times(lift(code, k))}" for k, word in REMNANTS if v[k] >= MIN_SHARE and (lift(code, k) or 0) >= LIFT]
    return bio + " · " + ("more " + ", ".join(more[:BEST_MAX]) if more else "nothing above average")


def table():
    """The page's table: {items [[key, label, mean]], codes {code: {systems, main, line (kind_line), values}}, all
    {...}, period}."""
    return {"items": [list(i) for i in ITEMS], "period": PERIOD, "lift": LIFT,
            "codes": {c: {"systems": n, "main": [[STAR_WORDS.get(k, k), p] for k, p in main], "line": kind_line(c), "values": values(c)}
                      for c, (n, main, _) in DATA.items() if c != "all"},
            "all": {"systems": DATA["all"][0], "values": values("all")}}
