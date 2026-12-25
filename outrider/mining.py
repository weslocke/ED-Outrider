"""The hotspot record: your mining trips (stints) by ring and hotspot, rated by the hotspot's own mineral. Pure: rows in,
plain dicts out (State.mining_hotspots reads the tables). A trip's hotspot is your own mark (mining_marks), else the one the
live drop was aimed at (mining_hotspot_drops), else not known: grouped then by the mineral it refined the most, as a guess."""
import bisect

NOTE_MAX = 200
SPOTS_MAX = 20   # a ring's same-mineral hotspots are numbered 1 to this at most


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
    """The mineral's share in each counted rock, in order (0 without it); [] with no mineral to rate."""
    return [round(p[0].get(mineral, 0), 1) for p in counted if p[1]] if mineral else []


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
    """A trip's rocks and place for each login it was mined in: {login: {rocks, whole}}; whole: all of the trip was in that
    login (its tons are then the login's). logins: every login's ts, sorted. A rock with no time is the first login's."""
    at = lambda ts: logins[i - 1] if (i := bisect.bisect_right(logins, ts)) else None   # noqa: E731
    first, last = at(trip["start"]), at(trip["end"])
    out = {first: {"rocks": [], "whole": first == last}}
    for p in trip["counted"]:
        out.setdefault(at(p[2]) if p[2] else first, {"rocks": [], "whole": False})["rocks"].append(p)
    return {k: v for k, v in out.items() if k}


def session_hotspots(trips, logins):
    """{login: [{system, system_name, ring, hotspot, spot, guess, mineral, note, tons (None when a trip went on through a
    relog), prospected, rocks: the mineral's share in each counted one, prospects: shown (for the page's hits)}]}, each login's hotspots in the order mined."""
    out = {}
    for t in trips:
        for login, part in by_login(t, logins).items():
            if not part["rocks"] and not (part["whole"] and t["tons"]):
                continue
            g = out.setdefault(login, {}).setdefault((t["system"], t["ring"], t["hotspot"], t["spot"], t["guess"]), dict(
                {k: t[k] for k in ("system", "system_name", "ring", "hotspot", "spot", "guess", "note")},
                refined={}, tons=0, prospected=0, parts=[]))
            g["tons"] = g["tons"] + t["tons"] if part["whole"] and g["tons"] is not None else None
            for k, v in t["refined"].items():
                g["refined"][k] = g["refined"].get(k, 0) + v
            g["prospected"] += len(part["rocks"])
            g["parts"] += part["rocks"]
    for login, gs in out.items():
        rows = []
        for g in gs.values():
            mineral = g["hotspot"] or g["guess"] or most(g["refined"])
            rows.append(dict({k: v for k, v in g.items() if k not in ("parts", "refined")}, mineral=mineral,
                             rocks=series(g["parts"], mineral), prospects=shown(g["parts"])))
        out[login] = rows
    return out
