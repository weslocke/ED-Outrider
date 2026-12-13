"""Geology as codex entries (S22). Pure.

The codex logs a geological feature once per region (a "Silicate Vapour Gas Vent", a "Water Ice Geyser"...), the first
time you scan one there. A body's volcanism and class say which features it can have, so entries_for() gives the set
of entries a body could log, and the page marks a body where any of them is not in your codex for the region yet.

The table (rebuilt 2026-12-13, the first one being 2026-10-12's 284 entries on 81 bodies): EDDN's geology codex entries
from every sender, 2026-06-13 to 2026-12-13, 40,330 distinct (body, entry) on 19,862 bodies, joined to the scans of
the same bodies (18,962 matched). Each (volcanism, class) below lists every entry logged on its bodies, the share of
them it was logged on in the comment; every entry ran from 42% to 96%, so the set is given, not a likeliest one. A
volcanism's size (minor, major, none) changed nothing: no entry was seen at one size only where several occur.
- Metal-rich bodies show no lava spout (0 of 733 metallic magma, 272 rocky magma, 418 silicate vapour bodies), where
  the same volcanism on a rocky or high metal content body does.
- A rocky ice body has its own sets: the Ice fumarole of its magma's gas, the gas vents and the lava spout.
- Water magma on a rocky body logs the plain (non-Ice) water forms; on an icy body it logs what water geysers do.
- Never seen, so left out (no mark rather than a wrong one): water geysers or carbon dioxide on a rocky body, silicate
  magma and helium volcanism (no geology logged at all), ammonia, methane or nitrogen on anything but an icy body.
Cross-checked against GeoPredictor (github.com/mcmuttons/GeoPredictor, MIT; no code taken): its sets agree; its
size-only rules for a rocky ice body are not borne out (a minor metallic magma one's plain Sulphur Dioxide Fumarole:
none on 43 such bodies; minor or no-size water magma ones with the Ice Fumarole alone: the Ice Geyser on 30 of 36
bodies, 24 of them major). Your codex's geology comes from its lines in your journals only (a scan logs no geology).
"""

# the class a body is, from the journal's PlanetClass or Spansh's subtype (lower case)
CLASSES = {"metal rich body": "metal", "metal-rich body": "metal", "high metal content body": "hmc",
           "high metal content world": "hmc", "rocky body": "rocky", "rocky ice body": "rocky ice",
           "rocky ice world": "rocky ice", "icy body": "icy"}
# (volcanism, class) -> the entries a body of it can log; the comment: the share of EDDN's bodies each was logged on
TABLE = {
    ("metallic magma", "rocky"): (1400102, 1400307, 1400402),       # 87% 79% 77% of 1,631
    ("metallic magma", "hmc"): (1400102, 1400307, 1400402),         # 88% 75% 77% of 1,594
    ("metallic magma", "metal"): (1400102, 1400402),                # 89% 80% of 733
    ("metallic magma", "rocky ice"): (1400152, 1400307, 1400402),   # 95% 89% 78% of 63
    ("rocky magma", "rocky"): (1400102, 1400306, 1400402, 1400414),   # 83% 76% 56% 42% of 143
    ("rocky magma", "hmc"): (1400102, 1400306, 1400402, 1400414),     # 87% 74% 52% 45% of 1,483
    ("rocky magma", "metal"): (1400102, 1400402, 1400414),            # 86% 54% 46% of 272
    ("rocky magma", "rocky ice"): (1400164, 1400306, 1400402),        # 93% 85% 78% of 41
    ("silicate vapour", "rocky"): (1400114, 1400306, 1400414),        # 86% 77% 78% of 2,214
    ("silicate vapour", "hmc"): (1400114, 1400306, 1400414),          # 87% 74% 75% of 1,899
    ("silicate vapour", "metal"): (1400114, 1400414),                 # 87% 81% of 418
    ("silicate vapour", "rocky ice"): (1400164, 1400306, 1400414),    # 84% 86% 78% of 55
    ("water magma", "rocky"): (1400108, 1400208, 1400408),            # 93% 92% 87% of 154
    ("water magma", "rocky ice"): (1400158, 1400258, 1400408),        # 64% 83% 75% of 36
    ("water magma", "icy"): (1400158, 1400258),                       # 65% 91% of 1,535
    ("water geysers", "rocky ice"): (1400158, 1400258, 1400408),      # 79% 86% 78% of 94
    ("water geysers", "icy"): (1400158, 1400258),                     # 74% 93% of 2,419
    ("carbon dioxide", "rocky ice"): (1400159, 1400259, 1400409),     # 86% 90% 90% of 80
    ("carbon dioxide", "icy"): (1400159, 1400259),                    # 76% 93% of 1,233
    ("ammonia", "icy"): (1400160, 1400260),                           # 75% 96% of 459
    ("methane", "icy"): (1400161, 1400261),                           # 64% 94% of 890
    ("nitrogen", "icy"): (1400162, 1400262),                          # 62% 93% of 1,516
}
NAMES = {1400102: "Sulphur Dioxide Fumarole", 1400108: "Water Fumarole", 1400114: "Silicate Vapour Fumarole",
         1400152: "Sulphur Dioxide Ice Fumarole", 1400158: "Water Ice Fumarole", 1400159: "Carbon Dioxide Ice Fumarole",
         1400160: "Ammonia Ice Fumarole", 1400161: "Methane Ice Fumarole", 1400162: "Nitrogen Ice Fumarole",
         1400164: "Silicate Vapour Ice Fumarole", 1400208: "Water Geyser", 1400258: "Water Ice Geyser",
         1400259: "Carbon Dioxide Ice Geyser", 1400260: "Ammonia Ice Geyser", 1400261: "Methane Ice Geyser",
         1400262: "Nitrogen Ice Geyser", 1400306: "Silicate Magma Lava Spout", 1400307: "Iron Magma Lava Spout",
         1400402: "Sulphur Dioxide Gas Vent", 1400408: "Water Gas Vent", 1400409: "Carbon Dioxide Gas Vent",
         1400414: "Silicate Vapour Gas Vent"}
LOW, HIGH = 1400000, 1400499   # the geology entries' range (the 14xxxxx range also holds anomalies)


def material(volcanism):
    """The material a volcanism text names ("major silicate vapour geysers volcanism" -> "silicate vapour"; water
    magma and water geysers kept apart: a rocky body's differ), or None."""
    v = " ".join(str(volcanism or "").lower().split())
    for m in ("metallic magma", "rocky magma", "silicate vapour", "water magma", "water geysers", "carbon dioxide",
              "ammonia", "methane", "nitrogen"):
        if m in v:
            return m
    return None


def entries_for(r):
    """A body record (yours from the journal or Spansh's) -> the geology entries it could log, sorted ([] when none
    is known: not landable, no geological signals, no volcanism, or a combination never seen)."""
    if not isinstance(r, dict) or r.get("type") != "Planet" or not r.get("landable") or not r.get("geo"):
        return []
    ed = r.get("ed") if isinstance(r.get("ed"), dict) else {}
    cls = str(ed.get("PlanetClass") or r.get("subtype") or "").lower()
    m = material(r.get("volcanism"))
    if not m:
        return []
    return sorted(TABLE.get((m, CLASSES.get(cls)), ()))
