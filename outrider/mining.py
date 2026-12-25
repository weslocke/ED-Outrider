"""The hotspot record: your mining trips (stints) by ring and hotspot, rated by the hotspot's own mineral. Pure: rows in,
plain dicts out (State.mining_hotspots reads the tables). A trip's hotspot is your own mark (mining_marks), else the one the
live drop was aimed at (mining_hotspot_drops), else not known: grouped then by the mineral it refined the most, as a guess."""
import bisect
from datetime import datetime

NOTE_MAX = 200
SPOTS_MAX = 20   # a ring's same-mineral hotspots are numbered 1 to this at most


# Found only by cracking a core (page.js RING_MINERALS: core, never laser): never in a prospected rock's shares (checked
# 2026-12-25 on the author's journals since 2023), so a hotspot of one is rated by its cores alone.
CORE_ONLY = frozenset(("alexandrite", "benitoite", "grandidierite", "monazite", "musgravite", "opal", "rhodplumsite", "serendibite"))
CORE_ANY = CORE_ONLY | {"bromellite", "lowtemperaturediamond", "painite", "platinum"}
CORE_GAP_S = 300   # a ton this long after the core's last one (or its cracking) is not the core's
# A core of a mineral lasers give too: no ton this long after its cracking, or past this many, is the core's (JOURNAL_REFERENCE:
# 12 to 19 t, all within 7 minutes). A core of a CORE_ONLY mineral needs neither: nothing else gives a ton of it.
CORE_FOR_S = 600
CORE_TONS = 20
CORE_STRAY = 2     # as many laser tons can take a crack to the wrong core before the right one's tons take it back

# A trip's cores (mining_stints.cores), oldest first: [mineral (a commodity id, None for one cracked unprospected, until its
# first ton), found ts or None, cracked ts or None, tons, ts of its last ton]. The journal ties nothing together:
# ProspectedAsteroid names the motherlode, AsteroidCracked only the ring, MiningRefined only the mineral.


def core_found(cores, mineral, ts, again=False):
    """A motherlode prospected. again: a rock prospected before in this trip (the same shares): not another core."""
    if again and any(c[0] == mineral for c in cores):
        return cores
    return [*cores, [mineral, ts, None, 0, None]]


def core_cracked(cores, ts):
    """An asteroid cracked: the newest core not cracked yet, else one never prospected."""
    out = [list(c) for c in cores]
    c = next((c for c in reversed(out) if not c[2]), None)
    if c is None:
        c = [None, None, None, 0, None]
        out.append(c)
    c[2] = ts
    return out


def _secs(a, b):
    return (datetime.fromisoformat(b.replace("Z", "+00:00")) - datetime.fromisoformat(a.replace("Z", "+00:00"))).total_seconds()


def _giving(core, ts):
    """Can a ton of its mineral at `ts` still be this cracked core's? One lasers give too would go on for ever."""
    if _secs(core[4] or core[2], ts) > CORE_GAP_S:
        return False
    return core[0] is None or core[0] in CORE_ONLY or (core[3] < CORE_TONS and _secs(core[2], ts) <= CORE_FOR_S)


def core_ton(cores, mineral, ts):
    """A ton refined: the newest cracked core's of that mineral, while it can still be giving (_giving). Any other ton is a
    laser's, but for a crack given to the wrong core, which is put right (_right_core)."""
    if mineral not in CORE_ANY:
        return cores
    out = [list(c) for c in cores]
    cracked = sorted((c for c in out if c[2]), key=lambda c: c[2], reverse=True)
    if not cracked:
        return cores
    c = _right_core(out, cracked[0], mineral, ts) or next((c for c in cracked if c[0] == mineral), None)
    if c is None or not _giving(c, ts):
        return cores
    c[3], c[4] = c[3] + 1, ts
    return out


def _right_core(out, last, mineral, ts):
    """The core really cracked when `last` was, by a ton of another mineral; `out` is changed to say so. None: `last` stays.
    It moves while `last` has given nothing, or only a stray ton or two of a mineral lasers give too (a skipped bromellite
    core and a last bromellite ton off the lasers), so a wrong move is put right by the core's own tons."""
    if last[0] == mineral or not _giving(last, ts):
        return None
    stray = last[3] and last[0] not in CORE_ONLY and last[3] <= CORE_STRAY
    if last[3] and not stray:
        return None
    if last[0] is None:                        # cracked unprospected: its first ton names it
        last[0] = mineral
        return last
    c = next((x for x in reversed(out) if x[0] == mineral and not x[2] and x[1] and x[1] <= last[2]), None)
    if c is None or (stray and mineral not in CORE_ONLY and c[1] < (last[1] or "")):
        # no such core found: one never prospected, when only a core gives the mineral and no other cracked one still can
        if c is not None or mineral not in CORE_ONLY or any(x[0] == mineral and x[2] and _giving(x, ts) for x in out):
            return None
        c = [mineral, None, None, 0, None]
        out.append(c)
    c[2], last[2], last[3], last[4] = last[2], None, 0, None
    if not last[1]:                            # it was only ever named by the stray ton
        out[:] = [x for x in out if x is not last]
    return c


def cores_shown(cores):
    """[[mineral, cracked (0/1), tons]] for the page."""
    return [[c[0], int(bool(c[2])), c[3]] for c in cores]


def rocks(prospects):
    """[[{mineral: %}, untouched (0/1), ts]] as mining_stints keeps them, with a rock prospected again in the same trip
    counted as touched: the same minerals at the same shares. A rock with nothing in it is never taken for another."""
    out, seen = [], set()
    for p in prospects or []:
        mats, fresh, ts = p[0], bool(p[1]), p[2] if len(p) > 2 else None
        key = tuple(sorted(mats.items()))
        out.append([mats, int(fresh and not (key and key in seen)), ts])
        seen.add(key)
    return out


def shown(counted):
    """[[{mineral: %}, counted (0/1)]] for the page, at one decimal as the call-out rates them."""
    return [[{k: round(v, 1) for k, v in p[0].items()}, p[1]] for p in counted]


def series(counted, mineral):
    """The mineral's share in each counted rock, in order (0 without it); [] with no mineral to rate, or one only cores
    give (CORE_ONLY)."""
    if not mineral or (mineral in CORE_ONLY and not any(p[0].get(mineral) for p in counted)):
        return []
    return [round(p[0].get(mineral, 0), 1) for p in counted if p[1]]


def most(refined):
    """The mineral refined the most (the first by name of equals), None with none."""
    return min(refined, key=lambda k: (-refined[k], k)) if refined else None


def place(drop, mark, refined):
    """A trip's (hotspot, spot, guess): the mineral's commodity id, "" for none, None when not known; which of the ring's
    same-mineral hotspots (your mark), or None; and for a hotspot not known, the mineral refined the most."""
    if mark:
        return mark[0], mark[1], None
    return drop, None, most(refined) if drop is None else None


def by_login(trip, logins):
    """A trip's rocks, cores and place for each login it was mined in: {login: {rocks, cores, whole}}; whole: all of the trip was in that
    login (its tons are then the login's). logins: every login's ts, sorted. A rock with no time is the first login's."""
    at = lambda ts: logins[i - 1] if (i := bisect.bisect_right(logins, ts)) else None   # noqa: E731
    first, last = at(trip["start"]), at(trip["end"])
    out = {first: {"rocks": [], "cores": [], "whole": first == last}}
    part = lambda ts: out.setdefault(at(ts) if ts else first, {"rocks": [], "cores": [], "whole": False})   # noqa: E731
    for p in trip["counted"]:
        part(p[2])["rocks"].append(p)
    for c in trip.get("cores") or []:
        part(c[2] or c[1])["cores"].append(c)
    return {k: v for k, v in out.items() if k}


def session_hotspots(trips, logins):
    """{login: [{system, system_name, ring, hotspot, spot, guess, mineral, note, tons, seconds, prospectors, collectors
    and refined (None when a trip went on through a relog: they are the trip's, not the login's), prospected, rocks: the mineral's share in each counted one, prospects: shown (for the page's hits), cores: cores_shown}]}, each login's hotspots in the order mined."""
    out = {}
    for t in trips:
        for login, part in by_login(t, logins).items():
            if not part["rocks"] and not part["cores"] and not (part["whole"] and t["tons"]):
                continue
            g = out.setdefault(login, {}).setdefault((t["system"], t["ring"], t["hotspot"], t["spot"], t["guess"]), dict(
                {k: t[k] for k in ("system", "system_name", "ring", "hotspot", "spot", "guess", "note")},
                refined={}, whole=True, tons=0, seconds=0, prospectors=0, collectors=0, prospected=0, parts=[], cores=[]))
            g["whole"] = g["whole"] and part["whole"]
            for k in ("tons", "seconds", "prospectors", "collectors"):
                g[k] += t[k]
            for k, v in t["refined"].items():
                g["refined"][k] = g["refined"].get(k, 0) + v
            g["prospected"] += len(part["rocks"])
            g["parts"] += part["rocks"]
            g["cores"] += cores_shown(part["cores"])
    for login, gs in out.items():
        rows = []
        for g in gs.values():
            mineral = g["hotspot"] or g["guess"] or most(g["refined"])
            own = {} if g["whole"] else dict.fromkeys(("tons", "seconds", "prospectors", "collectors", "refined"))
            rows.append(dict({k: v for k, v in g.items() if k not in ("parts", "whole")}, **own, mineral=mineral,
                             rocks=series(g["parts"], mineral), prospects=shown(g["parts"])))
        out[login] = rows
    return out
