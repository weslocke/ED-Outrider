// Page unit tests: node tests/page_unit.js <search options JSON file> [node_modules]
// The page's own functions (formatting, parsing, the small rules) checked in about a second, with no server: page.html
// and page.js are loaded from disk into jsdom (page.js inlined, so its top-level functions are the window's), the
// search options filled in as the server would, and fetch never answers. A JS logic fix gets its failing test here;
// page behaviour (clicks, payloads, views) stays in tests/page_smoke.js. scripts/verify.sh runs it with a fixed
// locale (numbers are formatted by toLocaleString) and writes the options file from ed_outrider.SEARCH_OPTIONS.
const fs = require("fs"), path = require("path"), assert = require("node:assert");
const optsFile = process.argv[2];
if (!optsFile) {
  console.error("usage: node tests/page_unit.js <search options JSON> [node_modules]  (scripts/verify.sh writes the file)");
  process.exit(2);
}
const repo = path.resolve(__dirname, "..");
const mods = process.argv[3] || path.join(repo, "node_modules");
const {loadPage} = require("./page_load.js");   // the page from disk in jsdom: shared with tests/page_consts.js
const {w, errors, pageJs} = loadPage(fs.readFileSync(optsFile, "utf8"), mods);
let ok = 0, failed = 0;
const t = (name, fn) => {
  try { fn(); ok++; console.log("OK |", name); }
  catch (e) { failed++; console.log("FAIL |", name, "|", e.message.split("\n").slice(0, 6).join(" ")); }
};
const ev = src => w.eval(src);
const eq = (src, want) => assert.deepStrictEqual(JSON.parse(JSON.stringify(ev(src) ?? null)), want, src);
const ROUTE_ROW = {"body_count": null, "bodies_known": 0, "stars": 0, "scoopable_stars": 0, "main_star": "K", "main_scoopable": true, "planets": 0, "star_types": {}, "planet_types": {}, "terraformable": 0, "notable": {}, "est_value": null, "bio_potential": null, "bio_bodies_guessed": 0, "ringed": 0, "detail": {"rings": {}, "ring_bodies": {}, "ringed_types": {}, "ringed_stars": 0, "belts": {}, "landable": 0, "bio": 0, "bio_bodies": 0, "geo": 0, "geo_bodies": 0, "mining": 0, "mining_bodies": 0, "hotspots": [], "rings_mapped": 0, "ring_count": 0}, "stale_bio": null, "spansh_date": null, "spansh_old": null, "bio_unknown": null, "id64": 3, "id": "3", "name": "S3", "source": "route", "in_spansh": false, "visited": false, "distance": 0.0, "xyz": [-3970.0, 0, 3000.0], "own_scans": 0, "firsts": null, "mapped": 0, "value_now": 0, "value_max": 0, "value_parts": {"carto_now": 0, "bio_now": 0, "carto_left": 0, "bio_left": 0}, "no_dump": false, "phenomena": [], "rare_stars": [], "ggg": [], "ggg_green": 0, "sights": [], "codex_types": [], "region": "Inner Orion Spur", "sites": [], "pois": [], "curiosity_list": [], "curiosities": 0, "status": "unreported", "main_class": "K", "n": 2, "along": 20.0, "from_you": 17.5};

t("page.js loads with no server and no payload", () => assert.deepStrictEqual(errors, []));
t("esc: what HTML needs, double-quoted attributes", () =>
  eq(`esc(${JSON.stringify(`<a href="x">&'</a>`)})`, "&lt;a href=&quot;x&quot;&gt;&amp;'&lt;/a&gt;"));
t("icon: the title is escaped (complete review 2026-10-30: a station name with a quote in the ring icon)", () => {
  const box = w.document.createElement("div");
  box.innerHTML = ev(`icon("ring", "i-ring", 2, ${JSON.stringify(`Best nearby: Painite at Bob's "Port" x onmouseover="alert(1)`)})`);
  const span = box.firstElementChild;
  assert.deepStrictEqual([...span.attributes].map(a => a.name), ["class", "title"]);
  assert.strictEqual(span.title, `Best nearby: Painite at Bob's "Port" x onmouseover="alert(1)`);
});
t("credits: k, M, B at their rounding edges", () =>
  eq(`[credits(950), credits(999.4), credits(999.5), credits(12345), credits(1234567), credits(999.94e6), credits(999.95e6), credits(2.5e9)]`,
     ["950", "999", "1k", "12k", "1.2M", "999.9M", "1.00B", "2.50B"]));
t("tons, fmtK, signedCr, spokenNumber", () => {
  eq(`[tons(1234), tons(null), fmtK(12345.6), fmtK(null)]`, ["1,234 t", "0 t", "12,346", "?"]);
  eq(`[signedCr(-1500), signedCr(2.5e6), spokenNumber(12.345), spokenNumber("7")]`, ["−2k", "+2.5M", "12.3", "7"]);
});
t("etaText, lsShort and lsSpoken", () => {
  eq(`[etaText(30), etaText(125), etaText(3600), etaText(3720), etaText(125, true), etaText(3720, true), etaText(7200, true)]`,
     ["1 min", "2 min", "1 h", "1 h 02", "2 minutes", "1 hour 2", "2 hours"]);
  // the order's distances (never times, 2026-11-08); the overlay's ls_short has the same cases (test_overlay)
  eq(`[0.4, 443, 999.4, 999.6, 1517, 1250, 9949, 9951, 33400, 999400, 999600, 1250000].map(lsShort)`, ["0 ls", "443 ls", "999 ls", "1k ls", "1.5k ls", "1.3k ls", "9.9k ls", "10k ls", "33k ls", "999k ls", "1M ls", "1.3M ls"]);
  eq(`[lsSpoken(4), lsSpoken(443), lsSpoken(1517)]`, ["about 10 light seconds", "about 440 light seconds", "about 1,500 light seconds"]);
});
t("andList, orList", () => eq(`[andList(["a"]), andList(["a", "b"]), andList(["a", "b", "c"]), orList(["x", "y", "z"])]`,
  ["a", "a and b", "a, b and c", "x, y or z"]));
t("orbitLs: km for a tight moonlet, a decimal under 10 ls", () =>
  eq(`[orbitLs(0.05), orbitLs(2.61), orbitLs(15), orbitLs(1234.5)]`, ["14,990 km", "2.6 ls", "15 ls", "1,235 ls"]));
t("parsePinCoords: the common layouts, and the errors", () => {
  eq(`parsePinCoords("12.5, -3.25")`, {lat: 12.5, lon: -3.25});
  eq(`parsePinCoords("12.34 S, 45.67 E")`, {lat: -12.34, lon: 45.67});
  eq(`parsePinCoords("45.67 W 12.34 N")`, {lat: 12.34, lon: -45.67});
  eq(`parsePinCoords("12,5 45,25")`, {lat: 12.5, lon: 45.25});
  for (const bad of ["95, 10", "10, 200", "just 12"]) assert.ok(ev(`parsePinCoords(${JSON.stringify(bad)})`).error, bad);
});
t("pinCoordText", () => eq(`pinCoordText({lat: -12.34, lon: 45.67})`, "12.3400° S, 45.6700° E"));
t("starCode", () => eq(`["Neutron Star", "Black Hole", "White Dwarf (DA) Star", "K (Yellow-Orange) star", "CN star", "MS-type Star",
  "Wolf-Rayet Star", "T Tauri Star", "", null].map(starCode)`, ["N", "BH", "D", "K", "C", "S", "W", "TTS", null, null]));
t("shortForm: stars, atmospheres, dates", () => {
  eq(`["G (White-Yellow) Star", "K (Yellow-Orange giant) Star", "M (Red super giant) Star", "White Dwarf (DA) Star"].map(x => shortForm("star", x))`,
     ["G star", "K giant", "M supergiant", "WD DA"]);
  eq(`["CarbonDioxide", "NeonRich", "Thin Carbon dioxide atmosphere", "No atmosphere"].map(x => shortForm("atmosphere", x))`,
     ["CO₂", "Neon-rich", "Thin CO₂", "none"]);
  eq(`[shortForm("when", "2026-09-19 18:02"), shortForm("day", "2026-09-19"), shortForm("day", "soon")]`, ["09-19 18:02", "09-19", "soon"]);
});
t("dual: both forms, the short one titled; one form when they agree", () => {
  const d = ev(`dual("Earth-like world", "ELW")`);
  assert.match(d, /class="lf"[^>]*>Earth-like world</);
  assert.match(d, /class="sf"[^>]*title="Earth-like world"[^>]*>ELW</);
  eq(`dual("Icy body", "Icy body")`, "Icy body");
});
t("prospectHit: a mineral's own threshold, combined", () => {
  const cfg = `{minerals: ["Painite", "Platinum"], combined: false, pct: 20, pcts: {Platinum: 30}}`;
  eq(`prospectHit({Painite: 25.4, Gold: 50}, ${cfg})`, {total: 25.4, mineral: "Painite", what: "Painite, 25 percent"});
  eq(`prospectHit({Platinum: 25}, ${cfg})`, null);   // under its own 30
  eq(`prospectHit({Gold: 50}, ${cfg})`, null);        // not ticked
  eq(`prospectHit({Painite: 20, Platinum: 15}, {minerals: ["Painite", "Platinum"], combined: true, pct: 30, pcts: {}})`,
     {total: 35, what: "Combined 35 percent: Painite 20, Platinum 15"});
  eq(`prospectHit({Painite: 25}, {minerals: [], combined: false, pct: 20, pcts: {}})`, null);
});
t("scSeconds: the supercruise estimate's ends", () => {
  eq(`[scSeconds(null), scSeconds(-1), scSeconds(1), Math.round(scSeconds(2000)), Math.round(scSeconds(100000))]`, [null, null, 15, 37, 360]);
  assert.ok(ev(`scSeconds(500) < scSeconds(5000) && scSeconds(5000) < scSeconds(50000)`));
});
// The suggested order by where the bodies are (2026-11-07): the shared case runs here and in tests/test_plan_order.py
// against outrider/overlay.py's twin, so the page and the overlay cannot give two orders.
t("orderPlan: the shared cases, as the overlay's order_plan", () => {
  const cases = JSON.parse(fs.readFileSync(path.join(repo, "tests", "fixtures", "plan_order_cases.json"), "utf8"));
  assert.ok(cases.length >= 8);
  for (const c of cases) {
    const got = ev(`(() => { const r = orderPlan(${JSON.stringify(c.items)}, ${JSON.stringify(c.start)}, ${JSON.stringify(c.first)}, ${JSON.stringify(c.prev)});
      return JSON.stringify([r.items.map(it => [it.kind, it.body]), r.items.map(it => it.sec == null ? null : Math.round(it.sec * 1000) / 1000), r.items.map(it => it.legApprox)]); })()`);
    assert.deepStrictEqual(JSON.parse(got), [c.want, c.want_sec, c.want_approx], c.name);
  }
});
t("hereKeyOf: an approach (body_seq) asks Here again in the system you are in, not in another (review round 11 A)", () => {
  const got = JSON.parse(ev(`(() => {
    const d0 = data, h0 = hereData;
    data = Object.assign({}, d0 || {}, {position: {id: "7", id64: 7, name: "Here"}, scan_version: 3, body_seq: 1, screenshots: {n: 0}}); hereData = null;
    try {
      const before = [hereKeyOf("7"), hereKeyOf("9")];
      data.body_seq = 2;   // ApproachBody: no scan, scan_version stays
      const after = [hereKeyOf("7"), hereKeyOf("9")];
      return JSON.stringify({here: before[0] !== after[0], other: before[1] === after[1]});
    } finally { data = d0; hereData = h0; } })()`));
  assert.deepStrictEqual(got, {here: true, other: true});
});
t("nowThen: after the last stop, the honk and the FSS still to do before 'nothing else' (review round 11 F)", () => {
  eq(`(() => { const plan = [{kind: "bio", body: "1 e"}];
    return [nowThen(plan, 1, {honked: true, unscanned: 5}), nowThen(plan, 1, {honked: true, unscanned: 1}), nowThen(plan, 1, {honked: false}),
            nowThen(plan, 1, {honked: true, unscanned: 0}), nowThen([], 0, {honked: false})]; })()`,
     [["then: 5 bodies to find in the FSS"], ["then: 1 body to find in the FSS"], ["then: honk"], ["then: nothing else worth the trip"], []]);
});
t("planItems: from the body you are at, skip? from the detour, ≈ legs, the order kept unless 10% or 30 s better", () => {
  const out = JSON.parse(ev(`(() => {
    planMemo.clear();
    const L = (extra = {}) => Object.assign({id64: "4242", honked: true, unscanned: 0, rescan: null, unmapped_valuable: [], bio_pending: [],
      arrival: {body: "A", pos: [0, 0, 0], approx: false, dist_ls: 0}, at_body: null,
      unmapped: [{body: "A 1", subtype: "Water world", increment: 900000, special: true, dist_ls: 1000, pos: [1000, 0, 0], approx: false},
                 {body: "A 2", subtype: "Rocky body", increment: 600000, dist_ls: 1010, pos: [-1010, 0, 0], approx: true},
                 {body: "A 3", subtype: "Rocky body", increment: 600000, dist_ls: 1050, pos: [1050, 30, 0], approx: false}]}, extra);
    const o = {};
    localStorage.setItem("skipFloor", "1500000");
    let p = planItems(L());
    o.order = p.map(it => it.body + (it.skip ? "?" : ""));            // A 2 across the star: last, the only skip (its detour)
    o.legs = p.map(legDist);
    o.cost = planCost(p[2]).replace(/<[^>]+>/g, "");
    p = planItems(L({at_body: {body: "A 2", pos: [-1010, 0, 0], approx: true, dist_ls: 1010}}));   // you went to A 2 first
    o.fromA2 = p.map(it => it.body);                                     // the old order from there is far worse: replaced
    o.firstLeg = [p[0].sec, legDist(p[0])];                              // at the body: no leg, no distance shown
    planMemo.clear();
    const at3 = L({at_body: {body: "A 3", pos: [1050, 30, 0], approx: false, dist_ls: 1050}});
    o.from3 = planItems(at3).map(it => it.body);
    // A 4 beside A 2: the last two either way round cost about the same, so the order shown stays as it was
    const with4 = l => Object.assign(l, {unmapped: [...l.unmapped, {body: "A 4", subtype: "Rocky body", increment: 600000, dist_ls: 1001, pos: [-1000, 40, 0]}]});
    planMemo.clear();
    const fresh = planItems(with4(L({at_body: at3.at_body}))).map(it => it.body), swapped = [...fresh.slice(0, 2), fresh[3], fresh[2]];
    planMemo.set("4242", {first: null, bodies: swapped});
    o.kept = [planItems(with4(L({at_body: at3.at_body}))).map(it => it.body), swapped];
    planMemo.set("4242", {first: "A 2", bodies: swapped});              // another first stop picked: no memory of it
    o.notKept = planItems(with4(L({at_body: at3.at_body}))).map(it => it.body).join() === fresh.join();
    localStorage.removeItem("skipFloor"); planMemo.clear();
    return JSON.stringify(o); })()`));
  assert.deepStrictEqual(out.order, ["A 1", "A 3", "A 2?"]);
  assert.deepStrictEqual(out.legs, ["1k ls", "58 ls", "≈2.1k ls"]);   // distances, never times (2026-11-08)
  assert.match(out.cost, /≈2.1k ls · 968k\/min skip\?/);   // 600k over its 37 s detour, under the 1.5M floor
  assert.deepStrictEqual(out.fromA2, ["A 2", "A 1", "A 3"]);
  assert.deepStrictEqual(out.firstLeg, [0, ""]);
  assert.deepStrictEqual(out.from3, ["A 3", "A 1", "A 2"]);
  assert.deepStrictEqual(out.kept[0], out.kept[1]);
  assert.ok(out.notKept);
});
t("rockStats: found, the average of those, per rock over them all; few rocks marked (2026-12-25)", () => {
  eq(`rockStats([30, 0, 10, 0])`, {rocks: 4, found: 2, pct: 50, avg: 20, per: 10, few: true});
  eq(`rockStats([])`, {rocks: 0, found: 0, pct: null, avg: null, per: null, few: true});
  eq(`rockStats(Array(30).fill(0)).few`, false);
});
const HSG = {system: "9", system_name: "Sys", ring: "4 B Ring", ring_full: "Sys 4 B Ring", hotspot: "platinum", spot: null, guess: null, mineral: "platinum", note: null,
  stints: 1, seconds: 3600, tons: 40, refined: {platinum: 40}, ships: [{id: 7, name: "Digger", type: "python", tons: 40, seconds: 3600}], prospectors: 4,
  prospects: [[{platinum: 55}, 1], [{platinum: 35}, 1], [{}, 1]], last: "2026-12-25T00:00:00Z",
  trips: [{start: "2026-12-25T00:00:00Z", end: "2026-12-25T01:00:00Z", ship: "Digger", type: "python", seconds: 3600, tons: 40, prospectors: 4, rocks: [55, 35, 0]}]};
t("A ring's same-mineral hotspots: named by number once marked, one record at the drop, a guess never in Here (2026-12-25)", () => {
  const d = {names: {}, spots: {"9|Sys 4 B Ring": {platinum: 2}}, hotspots: []}, one = {...HSG, spot: 1, note: "by the <planet>"}, guess = {...HSG, hotspot: null, guess: "platinum"};
  eq(`(() => { const d = ${JSON.stringify(d)}; return [${JSON.stringify([HSG, one, guess])}.map(g => hotspotName(g, d)), cmHotName(${JSON.stringify(guess)}, d)]; })()`,
     [["Platinum, not marked", "Platinum 1", "hotspot not known"], "Platinum?"]);
  eq(`(() => { const m = hotspotsMerged([{...${JSON.stringify(one)}, open_stint: {start: "S"}}, ${JSON.stringify(HSG)}]); return [m.stints, m.tons, m.trips.length, m.prospects.length, m.ships[0].tons, m.note, !!m.open_stint]; })()`,
     [2, 80, 2, 6, 80, null, true]);
  eq(`[hotspotLine(${JSON.stringify(one)}), hotspotLine(${JSON.stringify(guess)})]`,
     ["Platinum 1: 1 stint · 40 t/h · found 67 %, avg 45 % · 30 % per rock (3 rocks) · “by the <planet>”", "hotspot not known: 1 stint · 40 t/h"]);
});
t("A hotspot opened: a dot per rock by strength, a line and a rule per trip, its trips with the hotspots to choose (2026-12-25)", () => {
  const d = {names: {}, spots: {"9|Sys 4 B Ring": {platinum: 2, opal: 1}}, hotspots: []}, g = {...HSG, spot: 2, note: `a "b" <i>`, trips: [HSG.trips[0], {...HSG.trips[0], start: "2026-12-26T00:00:00Z", rocks: [20, 10]}]};
  const doc = new w.DOMParser().parseFromString(ev(`hotspotDetailHtml(${JSON.stringify(g)}, ${JSON.stringify(d)}, 900)`), "text/html"), q = s => [...doc.querySelectorAll(s)];
  assert.deepStrictEqual(q("circle").map(c => c.getAttribute("class")), ["b3", "b2", "b0", "b1", "b1"]);
  assert.deepStrictEqual([q("polyline").length, q(".rcrule").length, q(".hsnote input")[0].value], [2, 1, `a "b" <i>`]);
  assert.deepStrictEqual(q(".hstrips tbody tr").map(tr => [...tr.children].slice(0, 9).map(x => x.textContent)),
    [["2026-12-26 00:00", "Digger", "2", "2 · 100 %", "15 %", "15.0 %", "40 t", "40", "10.0"], ["2026-12-25 00:00", "Digger", "3", "2 · 67 %", "45 %", "30.0 %", "40 t", "40", "10.0"]]);
  assert.deepStrictEqual([...q("select")[0].options].map(o => o.value), ["-", "|", "opal|", "platinum|", "platinum|1", "platinum|2"]);
  assert.strictEqual(q("select")[0].value, "platinum|2");
});
t("A session's hotspots: one beside the count, several a row each (2026-12-25)", () => {
  const h = (hotspot, rocks, tons) => ({system: "9", system_name: "Sys", ring: "4 B Ring", hotspot, spot: null, guess: null, mineral: hotspot, note: null, tons, prospected: rocks.length, rocks});
  const page = hs => new w.DOMParser().parseFromString(ev(`cmdrSessionsHtml(${JSON.stringify({sessions: [{start: "2026-12-25T00:00:00Z", ship: "python", mining: {ships: [], tons: 5, refined: {}, prospected: 3,
    content: {High: 3}, places: [], hotspots: hs}}], totals: {combat: {}, mining: {}}, hotspots: {hotspots: [], names: {}, spots: {}}})})`), "text/html");
  const rows = p => [...p.querySelectorAll("#cmMining tbody tr")].map(tr => [...tr.children].map(x => x.textContent));
  assert.strictEqual(rows(page([h("platinum", [30, 0, 20], 5)]))[0][6], "3 · Platinum 2/3 (67 %) · avg 25 %");
  // hits by the call-out's minerals (any of them, not only the hotspot's); a rock already mined left out
  const keep = ev(`localStorage.getItem("mining")`);
  ev(`miningSet({minerals: ["platinum", "gold"], pct: 30, pcts: {}, combined: false})`);
  const hit = rows(page([{...h("platinum", [30, 0, 20], 5), prospects: [[{platinum: 30}, 1], [{gold: 40}, 1], [{platinum: 20}, 1], [{platinum: 50}, 0]]}]))[0][6];
  ev(`miningSet({minerals: []})`);
  if (keep == null) ev(`localStorage.removeItem("mining")`); else { w.__k = keep; ev(`localStorage.setItem("mining", __k)`); }
  assert.strictEqual(hit, "3 · Platinum 2/3 (67 %) · avg 25 % · hits 67 %");
  const two = rows(page([h("platinum", [30, 0], 5), h("painite", [0], null)]));
  assert.deepStrictEqual(two.map(r => [r[2], r[3], r[6]]), [["", "5 t", "3"], ["↳ 4 B Ring · Platinum", "5 t", "2 · Platinum 1/2 (50 %) · avg 30 %"], ["↳ 4 B Ring · Painite", "", "1 · Painite 0/1 (0 %)"]]);
});
t("hotspotAgo: whole minutes, then hours, never 60 min (review 8)", () => {
  const ago = sec => ev(`hotspotAgo(new Date(Date.now() - ${sec} * 1000).toISOString())`);
  eq(`[${[30, 3590, 3600, 7150, 7190, 10795].map(x => `hotspotAgo(new Date(Date.now() - ${x * 1000}).toISOString())`).join(", ")}]`,
     ["1 min ago", "1 h ago", "1 h ago", "1 h 59 min ago", "2 h ago", "3 h ago"]);
  assert.match(ago(3 * 86400), /^on \d{4}-\d\d-\d\d$/);
});
t("hotspotBefore: the stint just opened, an older empty one deleted at its close, an older one kept (review 8)", () => {
  const g = os => JSON.stringify({stints: 3, tons: 50, seconds: 3000, refined: {painite: 50}, ships: [{id: 7, tons: 50, seconds: 3000}],
                                  prospects: [[{}, 1], [{}, 0]], open: true, open_stint: os});
  const before = (os, start) => ev(`(() => { const b = hotspotBefore(${g(os)}, ${JSON.stringify(start)}); return [b.stints, b.tons, b.open_stint]; })()`);
  const fresh = {start: "N", ship_id: 7, tons: 0, seconds: 0, refined: {}, prospects: 0, cracked: 0};
  assert.deepStrictEqual(JSON.parse(JSON.stringify(before(fresh, "N"))), [2, 50, null]);            // the new one left out
  assert.deepStrictEqual(JSON.parse(JSON.stringify(before({...fresh, start: "P"}, "N"))), [2, 50, null]);   // empty P: deleted
  assert.deepStrictEqual(JSON.parse(JSON.stringify(before({...fresh, start: "P", tons: 5, seconds: 60, refined: {painite: 5}}, "N"))),
                         [3, 50, null]);                                                             // P held something: a stint
});
t("knownPinned: a name counts only when no other known site shares it (review 8)", () => {
  const sites = `[{kind: "guardian", name: "Guardian ruins", lat: 10, lon: 10}, {kind: "guardian", name: "Guardian ruins", lat: -5, lon: 40},
                  {kind: "guardian", name: "Guardian ruins 1", lat: 1, lon: 1}]`;
  const pins = `[{name: "Guardian ruins", lat: 10, lon: 10}, {name: "Guardian ruins 1", lat: 2, lon: 2}]`;
  eq(`(() => { const s = ${sites}, mine = ${pins}; return s.map(x => knownPinned(x, [x.lat, x.lon], mine, s)); })()`, [true, false, true]);
});
// ---- complete review 2026-10-30, batch 5 ----
t("Map: a tapped card stays when the touch pointer leaves the canvas (batch 5)", () => {
  ev(`popId = "map"; pop.classList.add("taps"); pop.style.display = "block"; M.drag = null`);
  w.document.getElementById("mapCanvas").dispatchEvent(new w.Event("pointerleave"));
  eq(`pop.style.display`, "block");
  ev(`pop.classList.remove("taps"); hidePop()`);
});
t("Plot route waits for Plot Route's form when the tab was never read (batch 5)", () => {
  ev(`window.__subs = 0; hForm.addEventListener("submit", e => { __subs++; e.preventDefault(); e.stopImmediatePropagation(); }, true);
      H.data = null; H.plotWhenLoaded = 0; plotRouteTo("Colonia")`);
  eq(`[__subs, H.plotWhenLoaded > 0]`, [0, true]);   // when it was asked (round 9: it goes ahead only that soon after)
  ev(`H.plotWhenLoaded = 0`);
});
t("Plot route: a plot asked for while the tab loaded never goes ahead late, elsewhere or after a failed load (round 9)", () => {
  const due = (age, tab) => ev(`(() => { const v = view; view = ${JSON.stringify(tab)}; H.plotWhenLoaded = Date.now() - ${age};
      const out = [plotWhenLoadedDue(), H.plotWhenLoaded]; view = v; return out; })()`);
  assert.deepStrictEqual(JSON.parse(JSON.stringify([due(1000, "hwy"), due(3600000, "hwy"), due(1000, "map")])),
                         [[true, 0], [false, 0], [false, 0]]);
  assert.match(ev(`loadHwy.toString()`), /H\.error = d\.error; H\.key = null; H\.plotWhenLoaded = 0;/);   // a failed load drops it
});
// ---- the whole-codebase review of 2026-12-23, batch 3 ----
t("A plot asked for from another tab waits for the ship and cargo as they are now (#93, #103)", () => {
  const out = JSON.parse(ev(`(() => { const o = [], keep = [data, view, H.data, H.key, H.loading, loadHwy];
    try {
      data = Object.assign({}, data || {}, {highway: null, ship: {ship_id: 2, ts: "b"}}); view = "hwy"; __subs = 0;
      loadHwy = () => { o.push("load"); };
      H.data = {fleet: []}; H.loading = false; H.key = "the last ship"; H.plotWhenLoaded = 0;
      plotWhenFresh(); o.push(__subs, H.plotWhenLoaded > 0);
      H.loading = true; plotWhenFresh(true); o.push(__subs, H.plotReplace);   // under way: not asked twice
      H.loading = false; H.key = hwyKey(); H.plotWhenLoaded = 0; plotWhenFresh(); o.push(__subs, H.plotWhenLoaded);
      data.highway = {complete: false, index: 1};   // a route followed: only the Nearest finder's button replaces it
      const due = r => { H.plotWhenLoaded = Date.now(); H.plotReplace = r; return plotWhenLoadedDue(); };
      o.push(due(false), due(true));
      return JSON.stringify(o);
    } finally { [data, view, H.data, H.key, H.loading, loadHwy] = keep; H.plotWhenLoaded = 0; } })()`));
  assert.deepStrictEqual(out, ["load", 0, true, 0, true, 1, 0, false, true]);
  // a survey plotter's own fields come with api/riches: waited for too
  assert.deepStrictEqual(JSON.parse(ev(`(() => { const was = hwyPlotter(), pick = p => { hForm.querySelector('[name=hwyPlotter][value=' + p + ']').checked = true; }, keep = [R.data, R.loading, R.key, H.data, H.loading, H.key], o = [];
    try { H.data = {}; H.loading = false; H.key = hwyKey(); R.data = null; R.loading = true; R.key = richKey();
      for (const p of ["exact", "riches"]) { pick(p); o.push(hwyFresh()); }
      R.data = {}; R.loading = false; o.push(hwyFresh()); return JSON.stringify(o);
    } finally { pick(was); [R.data, R.loading, R.key, H.data, H.loading, H.key] = keep; } })()`)), [true, false, true]);
  assert.match(ev(`renderHwy.toString()`), /H\.plotWhenLoaded && hwyFresh\(\) && plotWhenLoadedDue\(\)/);
});
t("The trade and carrier forms' figures follow the journal until you type your own (#104, #105)", () => {
  const out = JSON.parse(ev(`(() => { const o = [], keep = [data, R.filled, R.station, R.pad], ids = ["tradeStation", "tradeCapital", "tradeCargo", "fcFuel", "fcHold", "fcUsed"];
    const vals = (...w) => w.map(id => hEl(id).value), type = (id, v) => { hEl(id).value = v; hEl(id).dispatchEvent(new Event("input", {bubbles: true})); };
    const d = (sys, st, cap, hold) => ({trade: {station: st, capital: cap, max_cargo: hold}, position: {name: sys}, route: null, defaults: {}});
    try {
      ids.forEach(id => type(id, "")); R.filled = false; R.station = null; R.pad = undefined;
      const trade = () => o.push(vals("tradeStation", "tradeCapital", "tradeCargo"));
      fillRichForm(d("X", "A", 5000000, 100)); trade();
      fillRichForm(d("X", null, 5000000, 100)); trade();      // undocked, still there
      fillRichForm(d("Y", null, 6000000, 100)); trade();      // gone
      type("tradeCapital", "1000"); fillRichForm(d("Y", "B", 80000000, 700)); trade();
      type("tradeCapital", ""); fillRichForm(d("Y", "B", 80000000, null)); trade();
      const fc = f => { data = Object.assign({}, data || {}, {carrier_trip: {defaults: f}}); fillFcForm(); o.push(vals("fcFuel", "fcHold", "fcUsed")); };
      fc({fuel: 1000, hold: 0, used: 9000}); type("fcUsed", "12000"); fc({fuel: 450, hold: 200, used: 9000});
      return JSON.stringify(o);
    } finally { ids.forEach(id => type(id, "")); [data, R.filled, R.station, R.pad] = keep; } })()`));
  assert.deepStrictEqual(out, [["A", "5000000", "100"], ["A", "5000000", "100"], ["", "6000000", "100"], ["B", "1000", "700"], ["B", "80000000", ""],
                               ["1000", "0", "9000"], ["450", "200", "12000"]]);
});
t("A carrier trip's line in the cooldown and past it (#68), and who says it is over (#69)", () => {
  const out = JSON.parse(ev(`(() => { const keep = data, now = Date.now(), o = [];
    try {
      const line = s => { const c = {carrier_id: "9", planned: {system: "B", departure: new Date(now - s * 1000).toISOString()}};
        const x = document.createElement("div"); x.innerHTML = carrierTripLineHtml({at: 0, n: 2, next: {system: "B"}, sure: true}, c.planned, c); return x.textContent.replace(/\\d:\\d\\d/, "m:ss"); };
      o.push(line(20), line(100), line(400));
      const c = {carrier_id: "9", name: "Blue", system: "A", planned: null, jumped: {system: "A", departure: new Date(now - 310e3).toISOString()}};
      for (const ready_at of [null, now / 1000 - 10]) { carrierStageSaid.clear(); data = Object.assign({}, data || {}, {carrier: c, squadron_carrier: null, carrier_trip: {trip: {next: {system: "C"}, ready_at}}});
        o.push(Object.keys(carrierStageDue(now))); }
      return JSON.stringify(o);
    } finally { data = keep; carrierStageSaid.clear(); } })()`));
  assert.deepStrictEqual(out, ["Leg 1/2 → B 📋 · jumping ✕", "Leg 1/2 → B 📋 · cooldown m:ss ✕", "Leg 1/2 → B 📋 · jumped? ✕", ["carrier_ready"], []]);
});
t("A survey plot you stop is cancelled, not failed (#106), and the carrier's 🛣 route is the one shown (#110)", () => {
  assert.match(ev(`clearRoute.toString()`), /if \(rich && !r\.error\) R\.watch = false/);
  assert.match(ev(`loadRich.toString()`), /p\.error === "cancelled" \? "The plot was cancelled\."/);
  assert.match(ev(`plotExactTo.toString()`), /store\.set\("hwyShow", "hwy"\)/);
});
t("Plot route: a hidden plotter's field out of range never blocks a plot (#29: the trade hold at 0 t)", () => {
  // a ship with no cargo rack left the trade form's Hold at 0 (min 1): the browser refused the whole form, Exact included
  const pick = v => ev(`(() => { const x = hForm.querySelector('[name=hwyPlotter][value="${v}"]'); x.checked = true; hwyFormShow(); })()`);
  eq(`hForm.noValidate`, true);
  ev(`hEl("tradeCargo").value = "0"`);
  pick("exact");
  eq(`hwyInvalidShown()`, null);
  pick("neutron");
  eq(`hwyInvalidShown()`, null);
  pick("trade");
  eq(`hwyInvalidShown() && hwyInvalidShown().id`, "tradeCargo");   // on show, it is still checked
  ev(`hEl("tradeCargo").value = ""`);
  pick("exact");
});
t("Map card: the SCO Mk II's boost is ×6 (batch 5)", () => {
  ev(`window.__d = data; data = Object.assign({}, data || {}, {bookmarks: []}); M.data = {supercharge: 6, center: {x: 0, y: 0, z: 0, id: "9"}}`);
  const h = ev(`mapPopHtml({id: "1", name: "N1", boost: "N", x: 0, y: 0, z: 0, distance: 3}, false)`);
  ev(`M.data = null; data = __d`);
  assert.match(h, /boost ×6/);
});
t("Map work colours: asked again when their key moves, never on an equal key (batch 5)", () => {
  ev(`window.__loads = []; loadLeft = () => __loads.push("left"); loadFirsts = () => __loads.push("firsts");
      leftData = {systems: []}; firstsData = {firsts: []}; leftKey = leftKeyNow(); firstsKey = firstsKeyNow(); mapWork()`);
  eq(`__loads`, []);
  ev(`leftKey = "an older place"; mapWork()`);
  eq(`__loads`, ["left"]);
});
t("CMDR ranks: the hover says where the credits to the next rank come from", () => {
  const how = b => ev(`cmRankHow(${JSON.stringify({earned_by: "exploration data sold", basis: b, uncertain: b === "guess"})})`);
  assert.match(how("measured"), /your own rate in this rank: what you sold between two of your logins/);
  assert.match(how("guess"), /about 320M per step past Elite .*itself an estimate$/);
  assert.match(how("previous"), /your own rate in the rank before this one/);
  assert.match(how("table"), /post-Update-14 table/);
  assert.match(how("measured"), /less what you sold since you logged in/);
  const row = {key: "Explore", title: "Exploration", rank: 10, name: "Elite II", progress: 85, next: "Elite III", to_next: 36900000,
               basis: "measured", uncertain: false, earned_by: "exploration data sold"};
  const box = w.document.createElement("div");
  box.innerHTML = ev(`cmdrProfileHtml({profile: {ranks: [${JSON.stringify(row)}], commander: "T", ts: "2026-12-12T08:00:00Z", fleet: [], career: []}})`);
  const span = [...box.querySelectorAll("span[title]")].find(x => x.textContent.startsWith("in about"));
  assert.strictEqual(span.textContent, "in about 36.9M cr");
  assert.match(span.title, /your own rate in this rank/);
});
t("Unsold cartographics at a carrier: 75 % on the tile and in Explorer's rank row, exobiology in full", () => {
  ev(`window.__d = data; data = Object.assign({}, data || {}, {unsold: {total: 260e6, carto: {estimated_payout: 160e6}, bio: {estimated_value: 100e6}}}); renderUnsold()`);
  assert.match(ev(`document.getElementById("unsold").textContent`), /🗺 160\.0M \(120\.0M 🚢\) · 🧬 100\.0M/);
  // a tile too narrow for it: in the line's hover, the exobiology still in sight
  ev(`Object.defineProperty(HTMLElement.prototype, "scrollWidth", {configurable: true, get: () => 201}); Object.defineProperty(HTMLElement.prototype, "clientWidth", {configurable: true, get: () => 168}); renderUnsold(); delete HTMLElement.prototype.scrollWidth; delete HTMLElement.prototype.clientWidth`);
  eq(`[document.querySelector("#unsold .ucAt").hidden, document.querySelector("#unsold .ucAt").parentElement.title.slice(0, 32)]`, [true, "(120.0M 🚢): at a fleet carrier,"]);
  const row = o => { const b = w.document.createElement("div"); b.innerHTML = ev(`cmRankAboard(${JSON.stringify({key: "Explore", to_next: 150e6, ...o})})`); return b; };
  assert.strictEqual(row({}).textContent, " · aboard 160.0M (120.0M 🚢)");
  assert.match(row({}).querySelector("[title]").title, /at a station 160\.0M cr, enough for the next rank\nat a fleet carrier.* 120\.0M cr \(75 %\), about 80% of what is still to go/);
  assert.strictEqual(row({key: "Exobiologist"}).textContent + row({to_next: null}).textContent, "");
  ev(`data.unsold = {total: 1e6, carto: {estimated_payout: 0}, bio: {estimated_value: 1e6}}; renderUnsold()`);   // none aboard: no carrier figure
  assert.doesNotMatch(ev(`document.getElementById("unsold").textContent`), /🚢/);
  assert.strictEqual(row({}).textContent, "");
  ev(`data.unsold = null`);
  assert.strictEqual(row({}).textContent, "");
  ev(`data = __d`);
});
t("CMDR pane: drawn again only when its markup changed (batch 5)", () => {
  ev(`CM.tab = "earnings"; CM.data.earnings = {}; window.__cmh = CM_HTML.earnings; CM_HTML.earnings = () => '<svg><rect x="1"/></svg><details open></details>'`);
  ev(`cmdrDrawBody(); window.__first = document.getElementById("cmdrBody").firstChild; cmdrDrawBody()`);
  assert.ok(ev(`document.getElementById("cmdrBody").firstChild === __first`));
  ev(`CM_HTML.earnings = __cmh`);
});
t("Pins: what you were typing survives the pins section's rewrite (batch 5)", () => {
  ev(`window.__plh = pinsListHtml; pinsListHtml = () => '<div class="srow pinadd"><input data-pinin><input data-pinname></div>';
      (() => { const p = document.createElement("div"); p.id = "bodyPanel"; p.innerHTML = '<div data-sec="pins"><span class="lbl"></span><div class="secbody" data-sys="5" data-body="A 1"></div></div>';
               document.body.appendChild(p); p.querySelector(".secbody").innerHTML = pinsListHtml();
               p.querySelector("input[data-pinin]").value = "-12.34, 45.67"; p.querySelector("input[data-pinname]").value = "camp"; })();
      refreshPinsUi()`);
  eq(`[document.querySelector("#bodyPanel input[data-pinin]").value, document.querySelector("#bodyPanel input[data-pinname]").value]`,
     ["-12.34, 45.67", "camp"]);
  ev(`pinsListHtml = __plh; document.getElementById("bodyPanel").remove()`);
});
t("Overlay layout: an emptied number box posts nothing (batch 5)", () => {
  ev(`window.__posts = []; window.__op = overlayPost; overlayPost = (p, b) => __posts.push(b);
      (() => { const i = document.createElement("input"); i.type = "number"; i.dataset.ovlay = "system"; i.dataset.k = "alpha"; i.value = "";
               document.getElementById("overlayBox").appendChild(i); i.dispatchEvent(new Event("change", {bubbles: true})); i.value = "50";
               i.dispatchEvent(new Event("change", {bubbles: true})); i.remove(); })()`);
  eq(`__posts`, [{system: {alpha: 0.5}}]);
  ev(`overlayPost = __op`);
});
t("Engineering: folds the draw makes under a filter are not taken as yours (batch 5)", () => {
  eq(`(() => { const q = CM.q, c = CM.craft; CM.q = "fsd"; CM.craft = false; const a = cmdrOwnToggle(); CM.q = ""; CM.craft = true;
       const b = cmdrOwnToggle(); CM.craft = false; const d = cmdrOwnToggle(); CM.q = q; CM.craft = c; return [a, b, d]; })()`, [false, false, true]);
});
t("Carrier finance: no upkeep figure and a week gone does not throw (batch 5)", () => {
  assert.match(ev(`carrierFinanceHtml({balance: 5e8, reserve: null, available: null, ts: "2026-09-01T00:00:00Z", upkeep: null, weeks: null, weeks_now: null, weeks_since: 8})`),
               /Balance/);
});
t("Tiles line: a decommissioned carrier is said so, not as a place (batch 5)", () => {
  ev(`window.__d = data; data = Object.assign({}, data || {}, {carrier: {name: "OLD", system: "Far", distance: 4321.5, decommission: {done: true}}})`);
  const h = ev(`tilesLineHtml()`);
  ev(`data = __d`);
  assert.ok(/decommissioned/.test(h) && !/4,322 ly/.test(h), h);
});
t("Schematic: pin marks only for the system you are in (batch 5)", () => {
  ev(`window.__d = data; data = Object.assign({}, data || {}, {position: {id64: "1", name: "Here"}, pins: {counts: {"A 1": 1}}})`);
  const other = ev(`schemSystem = "2"; discHtml({name: "A 1", type: "Planet", subtype: "Rocky body", genera: []}, 0)`);
  const here = ev(`schemSystem = "1"; discHtml({name: "A 1", type: "Planet", subtype: "Rocky body", genera: []}, 0)`);
  ev(`data = __d; schemSystem = ""`);
  assert.ok(!/📍/.test(other) && /📍/.test(here), other);
});
t("Nearest: your carrier in your system is 'here', 'aboard' only docked at it (batch 5)", () => {
  const row = a => ev(`nearRowHtml({kind: "carrier", own: true, here: true, aboard: ${a}, name: "C", callsign: "ABC-123", system: "Here", distance: 0, services: [], pads: "L M"})`);
  assert.ok(row(false).includes('<span class="unk">here</span>') && !row(false).includes(">aboard<") && row(true).includes('<span class="unk">aboard</span>'));
});
t("Plot Route: 'another ship: type its range' sends no ship, said so (batch 6)", () => {
  eq(`(() => { const s = hEl("hwyShip"), was = s.innerHTML; s.innerHTML = '<option value="">another ship: type its range</option><option value="7">Mine</option>';
       s.value = ""; const a = hwyBody(); s.value = "7"; const b = hwyBody(); s.innerHTML = was;
       return [Object.prototype.hasOwnProperty.call(a, "ship_id") && a.ship_id === null, b.ship_id]; })()`, [true, 7]);
});
t("Overlay pill: on the tablet 'behind' is never 'behind this page' (batch 7)", () => {
  const o = `{pill: {state: "wait", code: "behind", why: "Elite is not the active window"}}`;
  eq(`[ovPillState(${o}, ovPillFocus(true, true)).level, ovPillState(${o}, ovPillFocus(false, true)).why, ovPillState(${o}, ovPillFocus(false, false)).level]`,
     ["bad", "Elite is behind this page", "bad"]);
});
const later = [];   // asynchronous checks, awaited before the summary
later.push(["Add pin empties its boxes once saved, keeps them on an error (round 9)", async () => {
  ev(`window.__api = apiJson; window.__lp = loadPins; loadPins = async () => refreshPinsUi();
      window.__sec = document.createElement("div"); __sec.dataset.sec = "pins";
      __sec.innerHTML = '<div class="secbody" data-sys="1" data-sysname="S" data-body="A 1"></div>';
      document.body.appendChild(__sec); __sec.firstChild.innerHTML = pinsListHtml("1", "A 1")`);
  const add = async answer => ev(`(async () => { apiJson = async () => (${answer});
      const b = __sec.firstChild; b.querySelector("[data-pinin]").value = "-12.34, 45.67"; b.querySelector("[data-pinname]").value = "camp";
      await pinPanelClick({target: b.querySelector("[data-pinadd]"), preventDefault() {}});
      return JSON.stringify([b.querySelector("[data-pinin]").value, b.querySelector("[data-pinname]").value]); })()`);
  const saved = await add(`{ok: true}`), refused = await add(`{error: "no such body"}`);
  ev(`apiJson = __api; loadPins = __lp; __sec.remove()`);
  assert.deepStrictEqual([JSON.parse(saved), JSON.parse(refused)], [["", ""], ["-12.34, 45.67", "camp"]]);
}]);
later.push(["Now's mining line: the hotspot's note, written there; a redraw leaves the field alone; several alike want a number first", async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), q = s => w.document.querySelector("#nowBody " + s);
  const ml = o => JSON.stringify({start: "S", system: "9", ring_full: "Sys 4 B Ring", hotspot: "platinum", hotspot_name: "Platinum", spots: 2, spot: 1,
                                  spot_notes: {1: "far side"}, text: "⛏ 4 B Ring", ...o});
  ev(`window.__k = {data, view, fetch: window.fetch, hd: hereData}; window.__sent = []; hereData = null; view = "now";
      window.fetch = (u, o) => { if (String(u) === "api/mining/hotspots" && o) __sent.push(JSON.parse(o.body)); return Promise.resolve({ok: true, json: async () => ({hotspots: []})}); };
      data = Object.assign({}, data || {}, {position: {id64: "9", name: "Sys"}, systems: [], mining_live: ${ml({spot: null})}}); renderNow()`);
  try {
    q("[data-mineedit]").click();
    assert.strictEqual(q("[data-minenote]"), null);   // which of the two is not said yet
    ev(`data.mining_live = ${ml({})}; renderNow()`);
    assert.match(q('[data-slot="mining"]').textContent, /“far side” ✎/);
    q("[data-mineedit]").click();
    const f = q("[data-minenote]");
    assert.ok(f && f === w.document.activeElement && f.value === "far side");
    f.value = "far  side, by the moon";
    ev(`data.mining_live.text = "⛏ 4 B Ring · 300 t/h"; renderNow()`);
    assert.strictEqual(q("[data-minenote]"), f);   // still the same field, with your words
    f.dispatchEvent(new w.KeyboardEvent("keydown", {key: "Enter", bubbles: true}));
    await wait(400);
    eq(`__sent`, [{action: "note", system: "9", ring: "Sys 4 B Ring", hotspot: "platinum", spot: 1, note: "far side, by the moon"}]);
    assert.match(q('[data-slot="mining"]').textContent, /300 t\/h.*“far side, by the moon” ✎/);
    q("[data-mineedit]").click(); q("[data-minenote]").value = "no";   // Escape: as it was, nothing sent
    q("[data-minenote]").dispatchEvent(new w.KeyboardEvent("keydown", {key: "Escape", bubbles: true}));
    await wait(400);
    assert.strictEqual(ev(`__sent.length`), 1);
    assert.match(q('[data-slot="mining"]').textContent, /by the moon” ✎/);
    // ✕: as it was, whatever order the tap's events come in; Back on a tablet only closes the keyboard: saved then
    q("[data-mineedit]").click(); q("[data-minenote]").value = "no";
    q("[data-minecancel]").dispatchEvent(new w.Event("pointerdown", {bubbles: true})); q("[data-minenote]").blur(); q("[data-minecancel]").click();
    await wait(400);
    assert.deepStrictEqual([ev(`__sent.length`), q("[data-minenote]")], [1, null]);
    const high = w.innerHeight, size = h => { Object.defineProperty(w, "innerHeight", {value: h, configurable: true, writable: true}); w.dispatchEvent(new w.Event("resize")); };
    q("[data-mineedit]").click(); size(high - 370); q("[data-minenote]").value = "kept"; size(high);
    await wait(400);
    assert.deepStrictEqual([ev(`__sent[1].note`), ev(`__sent.length`), q("[data-minenote]")], ["kept", 2, null]);
    // not saved: the field stays with your words, ✓ sends them again
    ev(`window.__f2 = window.fetch; window.fetch = () => Promise.reject(new Error("offline"))`);
    q("[data-mineedit]").click(); q("[data-minenote]").value = "again"; q("[data-minenote]").blur();
    await wait(400);
    assert.strictEqual(q("[data-minenote]").value, "again");
    ev(`window.fetch = __f2`); q("[data-minesave]").click();
    await wait(400);
    assert.deepStrictEqual([ev(`__sent[2].note`), q("[data-minenote]")], ["again", null]);
    ev(`data.mining_live = ${ml({spots: 1, spot: null, spot_notes: {}})}; renderNow()`);   // one of its kind: no number needed
    assert.match(q('[data-slot="mining"]').textContent, /✎ note/);
  } finally { ev(`mineNote = null; data = __k.data; view = __k.view; hereData = __k.hd; window.fetch = __k.fetch`); }
}]);
later.push(["Log: rows not yet final are asked again; with 'not sent', rows that went drop off (batch 5)", async () => {
  ev(`window.__aj = apiJson; window.__rl = renderLog; renderLog = () => {}; view = "log"; lUnsent.checked = true;
      apiJson = async () => ({marks: {"J.log|100": [{state: "sent", service: "edsm", why: ""}], "J.log|200": [{state: "held", service: "edsm", why: "no key"}]}});
      L.rows = [{id: "J.log|100", at: 100, ts: "2026-10-30T10:00:00Z", up: [{state: "queued", service: "edsm", why: "waiting"}]},
                {id: "J.log|200", at: 200, ts: "2026-10-30T10:01:00Z", up: [{state: "queued", service: "edsm", why: "waiting"}]}]`);
  await ev(`refreshLogMarks()`);
  eq(`L.rows.map(r => [r.id, r.up[0].state])`, [["J.log|200", "held"]]);
  ev(`apiJson = __aj; renderLog = __rl; L.rows = []; lUnsent.checked = false`);
}]);
t("Targeting sound: not while hushed (batch 5)", () => {
  ev(`window.__hs = hushState; window.__so = soundOn; window.__sp = isSpeaker; soundOn = true; alertSound.discovery = true; isSpeaker = true`);
  const t1 = {fresh: true, sound: "fanfare"};
  const on = ev(`targetSoundOn(${JSON.stringify(t1)})`);
  ev(`hushState = {mode: "30m", end: Date.now() + 60000}`);
  const off = ev(`targetSoundOn(${JSON.stringify(t1)})`);
  ev(`hushState = __hs; soundOn = __so; isSpeaker = __sp`);
  eq(`[${on}, ${off}]`, [true, false]);
});
t("CMDR: a stored module or ship names its station, a carrier marked (Discussion #17)", () => {
  const html = ev(`cmdrInventoryHtml({ships: {ships: [{id: 5, type: "anaconda", system: "Colonia", station: "Jaques Station", station_type: "Bernal"}]},
    modules: {modules: [{name: "Multi-Cannon", system: "Smojooe AR-E b25-8", station: "G0X-85Z", station_type: "FleetCarrier"},
                        {name: "Fuel Scoop", system: "Achenar"}]}})`);
  const div = w.document.createElement("div"); div.innerHTML = html;
  const where = [...div.querySelectorAll("tr")].map(tr => tr.cells[2] && tr.cells[1] ? tr.textContent : "").join("|");
  assert.ok(where.includes("Colonia · Jaques Station"), where);
  assert.ok(where.includes("Smojooe AR-E b25-8 · G0X-85Z (carrier)"), where);
  assert.ok(where.includes("Achenar"), where);
});
t("Commander chooser: every commander, the one followed now, the one playing (Discussion #18)", () => {
  const c = {filter: "alpha", playing: "Beta", list: [{fid: "F1", name: "Alpha", files: 2, last: "2026-10-03"}, {fid: "F2", name: "Beta", files: 1, last: null}]};
  const div = w.document.createElement("div"); div.innerHTML = ev(`cmdrChooserHtml(${JSON.stringify(c)})`);
  const rows = [...div.querySelectorAll("[data-cmdr]")].map(b => [b.dataset.cmdr, b.disabled, b.textContent.replace(/\s+/g, " ").trim()]);
  assert.deepStrictEqual(rows, [["F1", true, "CMDR Alpha 2 journals · last played 2026-10-03 followed now"],
                                ["F2", false, "CMDR Beta 1 journal · playing now"], ["", false, "Every commander one history, mixed"]]);
  assert.ok(ev(`"commander:choose" in NOTICE_ACTIONS`));
});
later.push(["Commander chooser: a pick posts it and closes (Discussion #18)", async () => {
  ev(`window.__aj = apiJson; window.__posts = []; apiJson = async (u, o) => (__posts.push([u, JSON.parse(o.body)]), {ok: true});
      window.__d = data; data = Object.assign({}, data || {}, {commanders: {filter: "", playing: null, list: [{fid: "F1", name: "Alpha", files: 2}, {fid: "F2", name: "Beta", files: 1}]}});
      openCmdrChooser()`);
  const open = ev(`document.getElementById("cmdrDlg").open`);
  ev(`document.querySelector('#cmdrRows [data-cmdr="F2"]').click()`);
  await new Promise(r => setTimeout(r, 20));
  const out = [open, ev(`document.getElementById("cmdrDlg").open`), ev(`JSON.stringify(__posts)`)];
  ev(`apiJson = __aj; data = __d`);
  assert.deepStrictEqual(out, [true, false, JSON.stringify([["api/journals/commander", {commander: "F2"}]])]);
}]);
later.push(["Hold full: the price answer is not said once you have left the ring (batch 5)", async () => {
  ev(`window.__ao = alertOut; window.__said = []; alertOut = (...a) => __said.push(a[1]); window.__d = data; MW.start = "s1";
      window.__ask = async () => [{station: "Hub", system: "Sys", price: 100000, distance: 12, carrier: false}]`);
  ev(`data = Object.assign({}, __d || {}, {mining_live: null, carrier: null})`);
  await ev(`holdFullSell({held: [["platinum", "Platinum", 10]]}, __ask)`);
  const gone = ev(`__said.length`);
  ev(`data = Object.assign({}, __d || {}, {mining_live: {start: "s1"}, carrier: null})`);
  await ev(`holdFullSell({held: [["platinum", "Platinum", 10]]}, __ask)`);
  const still = ev(`__said.length`);
  ev(`alertOut = __ao; data = __d; MW.start = null`);
  assert.deepStrictEqual([gone, still], [0, 1]);
}]);
// ---- review 2026-12-23, batch 5: the voice ----
t("A callsign is no amount (#79); one body is singular (#139); a moon's faint gravity is not 0 (#80)", () => {
  eq(`["Docked at K7B-T3M.", "X9Z-42M", "42M-ABC", "2.3M, 45k and 12.6B"].map(spokenText)`,
     ["Docked at K7B-T3M.", "X9Z-42M", "42M-ABC", "2.3 million, 45 thousand and 12.6 billion"]);
  eq(`["FSS complete. 1 bodies. Nothing.", "All 1 bodies are in.", "Of all 1 bodies, none.", "11 bodies."].map(oneBody)`,
     ["FSS complete. 1 body. Nothing.", "The one body is in.", "Of the one body, none.", "11 bodies."]);
  eq(`[0.04, 0.34].map(g => destSpoken({name: "A 3 a", type: "Planet", gravity: g, genera: []}, {it: null, v: null}))`, ["A 3 a: under 0.1 g", "A 3 a: 0.3 g"]);
});
t("The jumponium line sent with the FSD charge is kept (#81); a dialogue's later lines may wait longer (#119)", () => {
  eq(`(() => { const n = 1e6, j = (at, kind = "jumponium") => ({prio: 3, kind, at});
    return speechForJump([j(n - 10), j(n - 5000), j(n - 10, "find")], n).length; })()`, 1);
  eq(`(() => { const it = maxAge => ({notBefore: 0, sys: null, maxAge}); return speechExpire([it(null), it(90000)], 30000, null).map(x => x.maxAge); })()`, [90000]);
});
t("A honk that gave up says what it waited for (#111)", () => {
  eq(`["the galaxy map is open", "the game is not live", "the comms panel is open", "still in the jump"].map(w => honkSkipped("gave up waiting: " + w))`,
     ["Honk skipped. The map stayed open.", "Honk skipped.", "Honk skipped. A panel stayed open.", "Honk skipped."]);
});
t("Play on this PC does not count off the game PC (#82)", () => {
  eq(`(() => { const d = data, was = store.get("speakOnServer", false); try { store.set("speakOnServer", true); data = {game_pc: false}; const off = serverPlay();
    data = {game_pc: true}; return [off, serverPlay()]; } finally { data = d; store.set("speakOnServer", was); } })()`, [false, true]);
});
t("Back in contact is said once Outrider really answers and Piper is loaded (#129)", () => {
  eq(`(() => { const keep = [disconnected, disconnectedAt, lostSaid, sayConnection, data, render, speechOn, isSpeaker], said = [];
    try { sayConnection = () => said.push(data.tts.engine); render = () => {}; speechOn = isSpeaker = true;
      const slow = {available: true, engine: null, voices: ["v"], status: "loading v"};
      disconnected = "x"; lostSaid = true; data = {tts: {available: true, engine: "piper"}};
      setConnected(true, false); said.push(!!disconnected);                    // starting: connected, nothing said
      data = {tts: slow}; setConnected(true);   // its voice is still loading
      said.push(lostSaid); data = {tts: {available: true, engine: "piper"}}; setConnected(true); setConnected(true);
      // no voice on its way (none installed, one that would not load), or not spoken here: said at once
      for (const [tts, on] of [[{...slow, voices: []}, true], [{...slow, status: "could not load v: x (browser speech is used)"}, true], [slow, false]]) {
        lostSaid = true; speechOn = on; data = {tts}; setConnected(true); said.push(lostSaid); }
      return said; } finally { [disconnected, disconnectedAt, lostSaid, sayConnection, data, render, speechOn, isSpeaker] = keep; } })()`, [false, true, "piper", null, false, null, false, null, false]);
});
t("The crew's samples: no danger line for a member that never says one, down to business where alerts are (#121)", () => {
  eq(`(() => { const keep = [data, speechLib], prof = store.get("speechDangerBusiness", null);
    try { store.set("speechDangerBusiness", true);
      speechLib = {styles: {business: "B", pirate: "P"}, crew_roles: speechLib.crew_roles, lines: {fuel_low: {business: ["Fuel."], pirate: ["Arr."]}, find_bio: {pirate: ["Life."]}}};
      const role = "science", d = (danger, rows) => ({crew: {on: true, danger, rows, members: {science: {personality: "pirate"}}}});
      const texts = () => { const s = new Set(); for (let i = 0; i < 60; i++) { const x = crewSample(role); s.add(x && x.ln.text); } return [...s].sort(); };
      data = d(true, {fuel: role, find: role}); const on = texts(); data = d(false, {fuel: role, find: role}); return [on.includes("Fuel."), texts().includes("Arr.")];
    } finally { [data, speechLib] = keep; store.set("speechDangerBusiness", prof); } })()`, [false, false]);
});
later.push(["A speaker select shows the voice's kept speaker once its list is here (#117)", async () => {
  ev(`window.__sp = speakersOf; speakersOf = async v => { await 0; speakerPicked[v] = 30; return [{id: 0, name: "0"}, {id: 30, name: "30"}]; }; window.__sel = document.createElement("select")`);
  await ev(`fillSpeakers(__sel, "zz", () => speakerPicked.zz ?? 0)`);
  const got = ev(`__sel.value`);
  ev(`speakersOf = __sp; delete speakerPicked.zz`);
  assert.strictEqual(got, "30");
}]);
// round 10's batch 7: S21's mining recap, S22's wanted line and S4's wrong suit (plain words; alertOut stubbed)
const B7_STUB = `window.__ao = alertOut; window.__said = []; window.__d = data; linePlain = true;
  alertOut = (kind, title, body, o) => (__said.push([kind, title, body, o.tag, typeof o.say === "function" ? o.say() : o.say]), true)`;
const B7_UNSTUB = `alertOut = __ao; data = __d; linePlain = false; holdSellSaid = null`;
t("S21: the recap's words: tons, the time spoken, the rate, motherlodes", () => {
  eq(`[recapDuration(45 * 60), recapDuration(3600), recapDuration(70 * 60), recapDuration(125 * 60), recapDuration(95 * 60), recapDuration(20)]`,
     ["45 minutes", "an hour", "an hour and ten", "2 hours and five", "an hour and 35", "a minute"]);
  eq(`miningRecapText({ring: "4 B Ring", tons: 86, seconds: 4200, motherlodes: 3, stints: 2})`,
     {title: "⛏ 4 B Ring: 86 t in 1 h 10", body: "74 t/h · 3 motherlodes · 2 stints",
      say: "4 B Ring: 86 tons in an hour and ten, 74 an hour, 3 motherlodes."});
  eq(`miningRecapText({ring: "A Ring", tons: 30, seconds: 1800, motherlodes: 0, stints: 1}).say`, "A Ring: 30 tons in 30 minutes, 60 an hour.");
});
t("The carrier's cargo sorts by its headings (2026-12-25)", () => {
  const line = (id, name, category, count) => ({id, name, category, count, state: "seen", ts: null, moves: []});
  const keep = ev("JSON.stringify([sortKeys.cargo || null, store.get('sorts', null)])");
  w.__cg = {ship: {lines: []}, carrier: {name: "C", total: 0, reported: null, lines: [line("tritium", "Tritium", "Chemicals", 2100), line("oddity", "Oddity", "", 5000),
    line("water", "Water", "Chemicals", 300), line("gold", "Gold", "Metals", 640)]}};
  ev("w0 = cargoData; renderCargo(__cg)".replace("w0", "window.__cg0"));
  const fresh = ev(`JSON.stringify(sortKeys.cargo)`);   // render() marks the headings from sortKeys alone (review 2026-12-25 #16)
  const rows = () => [...w.document.querySelectorAll("#carrierCargo tbody tr")].map(r => r.dataset.cid).join(" ");
  const on = () => [...w.document.querySelectorAll("#carrierCargo th.on")].map(x => x.dataset.sort + (x.classList.contains("rev") ? " rev" : "")).join();
  const click = k => { w.document.querySelector(`#carrierCargo th[data-sort="${k}"]`).click(); return [rows(), on()]; };
  const got = [[rows(), on()], click("category"), click("category"), click("category"), click("name")];
  const cell = w.document.querySelector('#carrierCargo tr[data-cid="gold"]').children[1].textContent, focus = w.document.activeElement.dataset.sort;
  ev("renderCargo(__cg0)"); const [was, sorts] = JSON.parse(keep); w.__was = was; w.__sorts = sorts;
  ev("__was ? sortKeys.cargo = __was : delete sortKeys.cargo; __sorts ? store.set('sorts', __sorts) : localStorage.removeItem('sorts')");
  assert.deepStrictEqual(got, [["oddity tritium gold water", "stock"], ["tritium water gold oddity", "category"], ["oddity gold water tritium", "category rev"],
    ["oddity tritium gold water", "stock"], ["gold oddity tritium water", "name"]]);
  assert.deepStrictEqual([cell, focus, fresh], ["Metals", "name", '"stock"']);
});
t("Review 2026-12-25 #15: a ring's trips with no known hotspot are one line, whatever each refined", () => {
  const g = (guess, stints, tons) => ({...HSG, system: "9", ring: "4 B Ring", hotspot: null, spot: null, guess, mineral: guess, note: null, stints, tons, seconds: 3600, refined: {[guess]: tons}, ships: [{id: 1, name: "Digger", tons, seconds: 3600}]});
  const keep = ev("MINING.d");
  ev(`MINING.d = ${JSON.stringify({names: {}, spots: {}, per_ton: {}, core_only: [], hotspots: [g("platinum", 2, 60), {...HSG, system: "9", ring: "4 B Ring", hotspot: "platinum"}, g("painite", 1, 40)]})}`);
  const got = JSON.parse(ev(`JSON.stringify(ringRecord({name: "4", ring_details: [{name: "B Ring"}]}, "9")["B Ring"].map(hotspotLine))`));
  w.__m = keep; ev("MINING.d = __m");
  assert.strictEqual(got.length, 2);
  assert.ok(got[1].startsWith("hotspot not known: 3 stints · 50 t/h"), got[1]);
});
later.push(["Review 2026-12-25 #14: Sessions' Hotspots follow a mark made in another window", async () => {
  const keep = [ev("MINING.d"), ev("MINING.v"), ev("CM.data.sessions"), w.fetch];
  w.fetch = async () => ({ok: true, json: async () => ({hotspots: [], names: {}, spots: {}, mark: "new"})});
  ev(`CM.data.sessions = {hotspots: {mark: "old"}}`);
  await ev("loadMining()");
  const got = ev("CM.data.sessions.hotspots.mark");
  w.fetch = keep[3]; w.__k3 = keep; ev("MINING.d = __k3[0]; MINING.v = __k3[1]; CM.data.sessions = __k3[2]");
  assert.strictEqual(got, "new");
}]);
t("Core mining (2026-12-25): a hotspot rated by its cores", () => {
  const trip = (cores, seconds, tons, prospectors) => ({start: "2026-12-25T00:00:00Z", end: "2026-12-25T01:00:00Z", ship: "Digger", type: "python", seconds, tons, prospectors, rocks: [], cores, rated: prospectors * 2});
  const R = "rhodplumsite", a = trip([[R, 1, 16], [R, 0, 0], ["monazite", 1, 14]], 3600, 30, 9), none = trip([], 1800, 0, 6), laser = trip([], 7200, 300, 40);
  const d = {names: {[R]: "Rhodplumsite", monazite: "Monazite"}, spots: {}, per_ton: {}, core_only: [R, "monazite"], hotspots: []};
  // the trip that found nothing counts at a hotspot only cores give; the laser trip never does
  const st = (trips, m) => JSON.parse(ev(`JSON.stringify(coreStats(${JSON.stringify(trips)}, ${JSON.stringify(m)}, ${JSON.stringify(d)}))`));
  const c = st([a, none, laser], R), p = st([a, none, laser], "platinum");
  assert.deepStrictEqual([c.found, c.cracked, c.tons, c.each, +c.perH.toFixed(2), c.limpets, c.few], [3, 2, 30, 15, 1.33, 5, true]);
  assert.deepStrictEqual([p.perH, p.limpets, c.by], [2, 3, [[R, 1, 16], ["monazite", 1, 14]]]);
  assert.strictEqual(st([none], R), null);
  const g = {...HSG, hotspot: R, mineral: R, refined: {}, trips: [a, none]}, plat = {...HSG, trips: [{...HSG.trips[0], cores: []}]};
  const keep = ev("MINING.d"), min = ev(`localStorage.getItem("mining")`);
  ev(`MINING.d = ${JSON.stringify(d)}; miningSet({minerals: ["platinum"], pct: 30, pcts: {}, combined: false})`);
  const line = ev(`hotspotLine(${JSON.stringify(g)})`);
  const page = gs => new w.DOMParser().parseFromString(ev(`CM.hotOpen = hotKey(${JSON.stringify(gs[0])}); hotspotsHtml(${JSON.stringify({...d, hotspots: gs})})`), "text/html");
  const t2 = page([g, plat]), t1 = page([plat]);
  ev("CM.hotOpen = null; miningSet({minerals: []})"); w.__m = keep; ev("MINING.d = __m");
  if (min == null) ev(`localStorage.removeItem("mining")`); else { w.__k = min; ev(`localStorage.setItem("mining", __k)`); }
  assert.strictEqual(line, "Rhodplumsite: 1 stint · 40 t/h · cores 3/30 (10 %), 2 cracked · avg 15 t · 1.3/h");
  // by per rock: the core hotspot before a hotspot of few rocks, not last of all (the author's run, 2026-12-25)
  const row = t2.querySelector("#cmHotspots > tbody > tr"), cells = [...row.children];
  assert.deepStrictEqual([cells.length, cells[2].textContent, cells[5].textContent, cells[6].textContent], [12, "3/30 · 10 %", "1.3/h · 2 × 15 t", ""]);   // no hits by a platinum call-out
  assert.deepStrictEqual([cells[3].textContent, cells[4].textContent], ["15 t", "1.0 t"]);
  assert.deepStrictEqual([...t2.querySelectorAll(".hstrips tbody tr")].map(x => [...x.children].slice(2, 7).map(y => y.textContent)),
    [["12", "", "", "", ""], ["18", "3 · 17 %", "15 t", "1.7 t", "2 × 15 t · 2.0/h"]]);
  assert.ok(cells[5].title.includes("Monazite: 1 core, 14 t") && cells[5].title.includes("5.0 prospector limpets"), cells[5].title);
  assert.ok(t2.querySelector("[data-hotsort=cores]") && t2.querySelector(".hsdetail > td").colSpan === 12);
  assert.ok([...t2.querySelectorAll(".hstrips td")].some(x => x.textContent === "2 × 15 t · 2.0/h"));
  assert.ok(!t1.querySelector("[data-hotsort=cores]") && t1.querySelector(".hsdetail > td").colSpan === 11);   // no core ever found: no column
});
t("Core mining (2026-12-25): the recap and a session say what the cores gave", () => {
  const r = JSON.parse(ev(`JSON.stringify(miningRecapText({ring: "A Ring", tons: 144, seconds: 7200, motherlodes: 11, cracked: 9, core_tons: 144, stints: 1}))`));
  assert.deepStrictEqual([r.body, r.say], ["72 t/h · 9 cores, 144 t, 16 a core · 1 stint", "A Ring: 144 tons in 2 hours, 72 an hour, 9 cores, 16 tons a core."]);
  const h = (cores, rocks) => ({system: "9", system_name: "Sys", ring: "A Ring", hotspot: "opal", spot: null, guess: null, mineral: "opal", note: null, tons: 45, seconds: 1800, prospectors: 25, collectors: 4, refined: {opal: 45}, prospected: 20, rocks, cores,
    prospects: Array(20).fill([{}, 1])});
  const cells = (hs, n, at) => new w.DOMParser().parseFromString(ev(`cmdrSessionsHtml(${JSON.stringify({sessions: [{start: "2026-12-25T00:00:00Z", ship: "python", mining: {ships: [], tons: 45, refined: {}, prospected: 20,
    motherlodes: n, content: {}, places: [], hotspots: hs}}], totals: {combat: {}, mining: {}}, hotspots: {hotspots: [], names: {opal: "Void Opal"}, spots: {}}})})`), "text/html").querySelectorAll("#cmMining tbody tr")[at].children;
  const cell = (hs, n) => cells(hs, n, 0)[6].textContent;
  const o = t => ["opal", t ? 1 : 0, t];
  assert.strictEqual(cell([h([o(14), o(0), o(14), o(17), o(0)], [])], 5), "20 · cores 5/20 (25 %), 3 cracked · avg 15 t · 6.0/h");
  assert.strictEqual(cell([h([o(0)], [])], 1), "20 · 1 core");
  assert.strictEqual(cell([], 0), "20");
  // several hotspots: each row has its own what, t/h, limpets and time
  const sub = [...cells([h([o(45)], []), h([], [])], 1, 1)].map(x => x.textContent);
  assert.deepStrictEqual([sub[3], sub[4], sub[5], sub[6], sub[7]], ["45 t", "Void Opal 45", "90", "20 · cores 1/20 (5 %) · avg 45 t · 2.0/h", "25 / 4"]);
  assert.ok(sub[8]);
});
t("Plan 2026-11-06 part 3: the recap's card names the best rock, the voice does not", () => {
  const m = `{ring: "4 B Ring", tons: 86, seconds: 4200, motherlodes: 0, stints: 1, best: ["platinum", "Platinum", 38.4]}`;
  eq(`[miningRecapText(${m}).body, miningRecapText(${m}).say, miningRecapText({...${m}, best: null}).body]`,
     ["74 t/h · 1 stint · best rock: Platinum 38 %", "4 B Ring: 86 tons in an hour and ten, 74 an hour.", "74 t/h · 1 stint"]);
});
t("Plan 2026-11-06 part 3: a hit against the stint's best rock (prospectVsBest)", () => {
  const one = `{minerals: ["platinum", "gold"], pct: 30, pcts: {}, combined: false}`, comb = `{minerals: ["platinum", "gold"], pct: 30, pcts: {}, combined: true}`;
  eq(`[prospectVsBest({total: 38, mineral: "platinum"}, null, ${one}), prospectVsBest({total: 38, mineral: "platinum"}, {gold: 50}, ${one}),
       prospectVsBest({total: 38, mineral: "platinum"}, {platinum: 31.5}, ${one}), prospectVsBest({total: 31.5, mineral: "platinum"}, {platinum: 31.5}, ${one}),
       prospectVsBest({total: 30, mineral: "platinum"}, {platinum: 42}, ${one})]`,
     [null, null, {beat: true, pct: 31.5}, {beat: false, pct: 31.5}, {beat: false, pct: 42}]);
  // combined: beaten only above the ticked minerals' bests added up; "your best" only when one of them was ever seen
  eq(`[prospectVsBest({total: 61}, {platinum: 40, gold: 20}, ${comb}), prospectVsBest({total: 55}, {platinum: 40, gold: 20}, ${comb}),
       prospectVsBest({total: 45}, {platinum: 40, water: 90}, ${comb}), prospectVsBest({total: 35}, {platinum: 40}, ${comb}),
       prospectVsBest({total: 50}, {water: 90}, ${comb})]`,
     [{beat: true, pct: null}, null, {beat: true, pct: 40}, {beat: false, pct: 40}, null]);
  eq(`prospectHit({platinum: 34.2, gold: 3}, ${one}).mineral`, "platinum");
});
t("Plan 2026-11-06 part 3: the best yet said under its own row; below it, the card only; the first rock, plain", () => {
  ev(B7_STUB + `; window.__ms = localStorage.getItem("mining"); window.__pb = alertSpeak.prospectbest;
    miningSet({minerals: ["platinum"], pct: 30, combined: false}); alertSpeak.prospectbest = true`);
  const out = (mats, best, extra = {}) => { ev(`__said.length = 0; prospectOut(${JSON.stringify(Object.assign({kind: "prospect", materials: mats,
    names: {platinum: "Platinum"}, untouched: true, content: "Low", best}, extra))})`); return JSON.parse(ev(`JSON.stringify(__said.map(x => [x[0], x[1], x[2], x[4]]))`)); };
  const plain = "a prospected rock over your threshold (Settings → Mining)";
  const got = {first: out({platinum: 34.2}, null), best: out({platinum: 38.4}, {platinum: 31, gold: 50}), below: out({platinum: 34}, {platinum: 41.6}),
               dud: out({platinum: 10}, {platinum: 5}), mined: out({platinum: 60}, {platinum: 31}, {untouched: false})};
  ev("alertSpeak.prospectbest = false");
  got.off = out({platinum: 38.4}, {platinum: 31});
  ev(`alertSpeak.prospectbest = __pb; if (__ms === null) localStorage.removeItem("mining"); else localStorage.setItem("mining", __ms); ` + B7_UNSTUB);
  assert.deepStrictEqual(got, {
    first: [["prospect", "⛏ Platinum, 34 percent", plain, "Platinum, 34 percent."]],
    best: [["prospectbest", "⛏ Platinum, 38 percent: the best yet this stint", "your best before it: 31 % (Settings → Mining)",
            "Platinum, 38 percent, the best yet this stint."]],
    below: [["prospect", "⛏ Platinum, 34 percent", plain + " · your best this stint: 42 %", "Platinum, 34 percent."]],
    dud: [], mined: [],
    off: [["prospect", "⛏ Platinum, 38 percent", plain, "Platinum, 38 percent."]]});
});
later.push(["S21: the recap's one best-price follow-up: docked, still in the system, not said by Hold full, Spansh in time", async () => {
  ev(B7_STUB);
  const rows = `[{station: "Hub", system: "Sys", price: 182000, distance: 34.4, carrier: false}]`;
  const run = async (m, here, ask = `async () => ${rows}`) => {
    ev(`__said.length = 0; data = Object.assign({}, __d || {}, {position: {id64: ${here}}})`);
    await ev(`miningRecapOut(${JSON.stringify(Object.assign({ring: "4 B Ring", tons: 86, seconds: 4200, motherlodes: 3, stints: 2,
      top: ["platinum", "Platinum", 80], how: "dock", system: "9"}, m))}, ${ask})`);
    return JSON.parse(ev(`JSON.stringify(__said.map(x => [x[0], x[3], x[4]]))`));
  };
  const docked = await run({}, 9);
  const jumped = await run({how: "jump"}, 9);                                   // a jump: never, whatever the position says
  const left = await run({}, 10);                                                // the answer came after you left
  const off = await run({}, 9, `async () => null`);                              // Spansh off or failing
  ev(`holdSellSaid = "8|"`);
  const before = await run({}, 9);                                               // it named one on an earlier visit elsewhere
  assert.strictEqual(before.length, 2);
  ev(`holdSellSaid = "9|"`);
  const sold = await run({}, 9);                                                 // Hold full named a place here
  ev(B7_UNSTUB);
  const recap = ["ring", "mining_recap", "4 B Ring: 86 tons in an hour and ten, 74 an hour, 3 motherlodes."];
  assert.deepStrictEqual(docked, [recap, ["ring", "mining_recap_sell", "Best price for Platinum within 100 light-years: Hub in Sys, 34 light-years, 182k credits a ton."]]);
  assert.deepStrictEqual([jumped, left, off, sold], [[recap], [recap], [recap], [recap]]);
}]);
t("S21: Hold full's place to sell is remembered for the visit, not for good (#83)", () => {
  eq(`(() => { const d = data; try { data = {position: {id64: 9, ts: "a"}}; const x = visitKey(); data = {position: {id64: 9, ts: "b"}}; return [x, visitKey()]; } finally { data = d; } })()`, ["9|a", "9|b"]);
  assert.ok(/if \(best\) holdSellSaid = visitKey\(\)/.test(pageJs), "holdFullSell sets holdSellSaid");
});
later.push(["S22: wanted: the bounty as danger, the nearest Interstellar Factors in another system first; 'your offences' names it", async () => {
  ev(B7_STUB);
  const m = {kind: "wanted", system: "9", system_name: "Sys", faction: "Brewer Corporation", bounty: 500, crime: "blocking a landing pad"};
  const rows = `[{name: "Here Port", system: "Sys", here: true, ly: 0}, {name: "Far Hub", system: "Next", here: false, ly: 12.4}]`;
  await ev(`wantedOut(${JSON.stringify(m)}, async () => ${rows})`);
  await ev(`wantedOut(${JSON.stringify(m)}, async () => [{name: "Here Port", system: "Sys", here: true, ly: 0}])`);
  await ev(`wantedOut(${JSON.stringify(m)}, async () => null)`);
  const deny = {kind: "docking", what: "denied", reason: "Offences", words: "refused for your offences here", station: "Hub"};
  await ev(`dockDeniedOut(${JSON.stringify(deny)}, async () => ${rows})`);
  await ev(`dockDeniedOut(${JSON.stringify(Object.assign({}, deny, {reason: "NoSpace", words: "no pad free"}))}, async () => { throw new Error("not asked"); })`);
  // batch 9: hostile with a bounty on you this stay (the server's `wanted`) names it too; hostile alone does not
  const hostile = Object.assign({}, deny, {reason: "Hostile", words: "the station is hostile to you"});
  await ev(`dockDeniedOut(${JSON.stringify(Object.assign({}, hostile, {wanted: true}))}, async () => ${rows})`);
  await ev(`dockDeniedOut(${JSON.stringify(Object.assign({}, hostile, {wanted: false}))}, async () => { throw new Error("not asked"); })`);
  const said = JSON.parse(ev(`JSON.stringify(__said)`));
  ev(B7_UNSTUB);
  assert.deepStrictEqual(said[0], ["wanted", "⚖ Wanted: 500 cr bounty", "Brewer Corporation (blocking a landing pad) · nearest Interstellar Factors: Far Hub, Next · 12 ly",
    "wanted", "Brewer Corporation has put a 500 credit bounty on you. Nearest Interstellar Factors: Far Hub in Next, 12 light-years."]);
  assert.strictEqual(said[1][4], "Brewer Corporation has put a 500 credit bounty on you. Nearest Interstellar Factors: Here Port in Sys, here in the system.");
  assert.strictEqual(said[2][4], "Brewer Corporation has put a 500 credit bounty on you.");
  assert.deepStrictEqual(said[3].slice(0, 3), ["docking", "🛬 Docking denied", "Hub: refused for your offences here · nearest Interstellar Factors: Far Hub, Next · 12 ly"]);
  assert.ok(said[3][4].endsWith("Nearest Interstellar Factors: Far Hub in Next, 12 light-years."), said[3][4]);
  assert.strictEqual(said[4][2], "Hub: no pad free");
  assert.strictEqual(said[5][2], "Hub: the station is hostile to you · nearest Interstellar Factors: Far Hub, Next · 12 ly");
  assert.ok(said[5][4].endsWith("Nearest Interstellar Factors: Far Hub in Next, 12 light-years."), said[5][4]);
  assert.strictEqual(said[6][2], "Hub: the station is hostile to you");
  assert.ok(ev(`DANGER.has("wanted") && speechPrio("wanted", "wanted") === 0 && ALERT_GROUPS.hull === "Danger and risk"`));
  const rowsAll = JSON.parse(ev(`JSON.stringify(ALERTS.map(a => a[0]))`));
  assert.ok(rowsAll.indexOf("wanted") > rowsAll.indexOf("hull") && rowsAll.indexOf("wanted") < rowsAll.indexOf("carrier"), "under Danger and risk");
}]);
t("S4: the wrong suit's words, and the on-foot strip's ⚠ only on foot with work left", () => {
  eq(`wrongSuitText({suit: "Maverick", body: "A 3", left: 2, unidentified: 0})`,
     {title: "⚠ Maverick suit on A 3: no Genetic Sampler", body: "two genera left to sample",
      say: "Maverick suit on A 3: no Genetic Sampler. Two genera left to sample."});
  eq(`wrongSuitText({suit: "flight", body: "B 1", left: 0, unidentified: 1}).say`, "Flight suit on B 1: no Genetic Sampler. One bio signal still to identify.");
  const ob = {how: "on foot", suit: "Maverick", sampler: false, suit_quiet: false};
  const b = {genera: ["Bacterium", "Stratum"], organics: [{genus: "Bacterium", samples: 3, done: true}], bio: 2};
  const mark = (o, body) => ev(`wrongSuitMark(${JSON.stringify(o)}, ${JSON.stringify(body)})`);
  assert.ok(/⚠ Maverick suit: no Genetic Sampler/.test(mark(ob, b)));
  const done = {genera: ["Bacterium"], organics: [{genus: "Bacterium", samples: 3, done: true}], bio: 1};
  assert.deepStrictEqual([mark(ob, done), mark(Object.assign({}, ob, {sampler: true}), b), mark(Object.assign({}, ob, {how: "in the SRV"}), b),
                          mark(Object.assign({}, ob, {suit_quiet: true}), b)], ["", "", "", ""]);
});
// the Plotted Route pane (#22): Nearby's row template with the pane's own cells (a row the server's State.route_list made)
t("sysRowHtml: a route pane row has its # cell, Dist along the route and From you; Nearby's has neither", () => {
  const row = ROUTE_ROW;
  ev(`var __d = data; data = {}`);
  const cells = ctx => { const tb = w.document.createElement("tbody"); tb.innerHTML = ev(`sysRowHtml(${JSON.stringify(row)}, ${ctx})`);
    return [...tb.rows[0].cells].map(c => c.textContent.trim()); };
  const route = cells(`{jr: 30, elsewhere: true, prev: null, scoopNext: null, bms: new Map(), aimCol: false, ly: s => s.from_you, dist: s => s.along, lead: s => \`<td class="num">\${s.n}</td>\`}`);
  const near = cells(`{jr: 30, elsewhere: false, prev: null, scoopNext: null, bms: new Map(), aimCol: false}`);
  ev(`data = __d`);
  assert.strictEqual(route.length, near.length + 1);
  assert.deepStrictEqual(route.slice(1, 5), ["2", near[1], "20.00", "17.50"]);
  assert.deepStrictEqual(near.slice(2, 4), ["0.00", ""]);   // Nearby around you: Dist is the row's own, no From you
});
t("surface map zoom: the slider's log scale both ways, clamped; the span in words", () => {
  // the widest is the layout's maxSpan (what this body needs, plus 10 km): 50 km here
  eq(`[surfZoomSpan(0, 50000), surfZoomSpan(100, 50000), surfZoomSpan(50, 50000), surfZoomSpan(-5, 50000), surfZoomSpan(250, 50000), surfZoomSpan(0, 21200)]`,
     [50000, 100, 2236, 50000, 100, 21200]);
  eq(`[0, 13, 50, 87, 100].map(v => surfZoomPos(surfZoomSpan(v, 50000), 50000))`, [0, 13, 50, 87, 100]);
  eq(`[surfZoomPos(50, 50000), surfZoomPos(200000, 50000), surfZoomPos(21200, 21200)]`, [100, 0, 0]);
  eq(`[metresText(500), metresText(2236), metresText(50000)]`, ["500 m", "2.2 km", "50 km"]);
});
t("routeShare: the pane's share of Nearby's height from the divider, 25-75 %", () =>
  eq(`[routeShare(0, 400, 200), routeShare(0, 400, 0), routeShare(0, 400, 390), routeShare(100, 500, 200)]`, [50, 75, 25, 75]));
t("spanshHopNote: a chip's Spansh record in its hover", () =>
  eq(`[spanshHopNote({spansh_bodies: 23, spansh_updated: "2024-06-12 10:00:00+00"}), spanshHopNote({spansh_bodies: 1}),
       spanshHopNote({spansh_updated: "2025-01-02 00:00:00+00"}), spanshHopNote({})]`,
     [" · Spansh: 23 bodies, updated 2024-06-12", " · Spansh: 1 body", " · Spansh: known, updated 2025-01-02", ""]));
t("cmShipsHtml: a session's Ship, start → end from three ships (#23)", () =>
  eq(`[cmShipsHtml({ships: []}, "Left and Leaving"), cmShipsHtml({ships: ["Aside"], ship_last: "Aside"}, "Left and Leaving"),
       cmShipsHtml({ships: ["Aside", "federation_corvette"], ship_last: "Aside"}, "X"), cmShipsHtml(null, ""),
       cmShipsHtml({ships: ["Aside", "Virtute", "<b>"], ship_last: "Virtute"}, "X"),
       cmShipsHtml({ships: ["Aside", "Virtute", "krait_mkii"], ship_last: "Aside"}, "X")]`,
     ["Left and Leaving", "Aside", "Aside, Federal Corvette", "",
      'Aside → Virtute <span class="unk" title="in the order first flown:\nAside\nVirtute\n&lt;b&gt;">+1</span>',
      'Aside → Aside <span class="unk" title="in the order first flown:\nAside\nVirtute\nKrait Mk II">+2</span>']));
t("settingsUnsaved: a fresh page has nothing unsaved (round 10's S1), and Done would close Settings", () => {
  eq(`settingsUnsaved().map(x => x.key)`, []);
  eq(`[settingsHold(), Object.keys(UNSAVED_SECS)]`, [false, ["honk", "autotarget", "screenshots", "uploads", "server"]]);
});
// round 10's suggestions, batch 6: what the CMDR tab and the Unsold tile draw from the server's answers
const html = src => { const box = w.document.createElement("div"); box.innerHTML = ev(src) || ""; return box; };
const words = box => box.textContent.replace(/\s+/g, " ").trim();
t("nowSellPart, sellerTxt: a DSSA carrier as the place to sell, UC there at 75 % (issue #28, Hiner399)", () => {
  const dssa = {name: "TFF-34Z", carrier_name: "DSSA Sleeper Service", system: "Oorb", id64: null, distance: 120, carrier: true,
                dssa: true, until: "December 31, 2030", age_days: 6, uc_share: 0.75};
  const port = {name: "Port", system: "Colony", id64: "9", distance: 9492, carrier: false, dssa: false, uc_share: null};
  ev(`window.__d28 = data`);
  try {
    const set = (uc, vista, where) => ev(`data = ${JSON.stringify({position: {id: "1", name: where || "Deep"}, sellers: {uc: {sell: uc}, vista: {sell: vista}}})}`);
    const u = `{carto: {estimated_payout: 57.3e6}, bio: {estimated_value: 1e6}}`;
    set(dssa, dssa);
    let box = html(`nowSellPart(${u})`), span = box.querySelector(".nowsell");
    assert.strictEqual(words(span), "sell (UC + Vista): Oorb DSSA · UC 75% 120 ly");
    for (const part of ["the DSSA carrier DSSA Sleeper Service (TFF-34Z)", "stationed until December 31, 2030", "last seen there 6 days ago",
                        "pays 75%: about 43.0M of the 57.3M aboard"]) assert.ok(span.title.includes(part), span.title);
    // Vista holding most: UC's share is no matter (Vista pays in full at a carrier)
    set(port, dssa);
    box = html(`nowSellPart({carto: {estimated_payout: 1e6}, bio: {estimated_value: 57.3e6}})`);
    assert.strictEqual(words(box.querySelector(".nowsell")), "sell (Vista): Oorb DSSA 120 ly");
    set(port, port);   // a station: as it was
    assert.strictEqual(words(html(`nowSellPart(${u})`).querySelector(".nowsell")), "sell (UC + Vista): Colony 9,492 ly");
    set(dssa, dssa, "Oorb");   // there already (no id64 for a carrier Spansh has not placed: by name)
    assert.strictEqual(ev(`nowSellPart(${u})`), "");
    const txt = svc => words(html(`sellerTxt(${JSON.stringify(dssa)}, ${JSON.stringify(svc)})`)).replace(/ ≈ \d+ jumps?/, "");
    assert.deepStrictEqual([txt("uc"), txt("vista")], ["DSSA Sleeper Service (DSSA carrier) · Oorb · 120 ly (seen 6 d ago) · pays 75%",
                                                       "DSSA Sleeper Service (DSSA carrier) · Oorb · 120 ly (seen 6 d ago)"]);
  } finally { ev(`data = __d28`); }
});
t("sellableHere: a fleet carrier, your own too, pays 75 % of the cartographics and all of the biology", () => {
  const u = `{total: 140e6, carto: {estimated_payout: 100e6}, bio: {estimated_value: 40e6}}`;
  const at = (type, uc, vista) => ev(`sellableHere({type: ${JSON.stringify(type)}, has_uc: ${uc}, has_vista: ${vista}}, ${u}).value`);
  assert.deepStrictEqual([at("Coriolis", true, true), at("FleetCarrier", true, true), at("FleetCarrier", false, true)], [140e6, 115e6, 40e6]);
});
t("missionKillsHtml: a massacre's kills 'counted', a wing's yours only, ✓ done once redirected, nothing for others (S8)", () => {
  const one = html(`missionKillsHtml({massacre: true, kills: 7, count: 18, wing: false})`);
  assert.deepStrictEqual([words(one), /^kills counted from your journal/.test(one.querySelector("b").title), /yours only|own kills/.test(one.querySelector("b").title)],
                         ["7/18 counted", true, false]);
  const wing = html(`missionKillsHtml({massacre: true, kills: 3, count: 45, wing: true})`);
  assert.deepStrictEqual([wing.querySelector("b").textContent, /your own kills only/.test(wing.querySelector("b").title)], ["3/45", true]);
  assert.strictEqual(words(html(`missionKillsHtml({massacre: true, kills: 2, count: 18, redirected: true})`)), "✓ done");
  eq(`[missionKillsHtml({massacre: false, kills: null, count: 20}), missionKillsHtml({count: 20})]`, [null, null]);
});
t("missionBuyBtn: a Collect mission's 🔍 into Buy for what is still wanted, none once handed in or for another kind (S15)", () => {
  eq(`[missionBuyLeft({collect: true, commodity_id: "agronomictreatment", count: 72, delivered: 30}),
       missionBuyLeft({collect: true, commodity_id: "agronomictreatment", count: 72, delivered: null}),
       missionBuyLeft({collect: true, commodity_id: "x", count: 72, delivered: 72}), missionBuyLeft({collect: false, commodity_id: "x", count: 9}),
       missionBuyLeft({collect: true, commodity_id: null, count: 9})]`, [42, 72, 0, 0, 0]);
  const b = html(`missionBuyBtn({collect: true, commodity_id: "agronomictreatment", commodity: "Agronomic Treatment", count: 72, delivered: 30})`).querySelector("button");
  assert.deepStrictEqual([b.dataset.missionbuy, b.dataset.buyname, b.dataset.buytons, b.title],
                         ["agronomictreatment", "Agronomic Treatment", "42", "where to buy 42 t of Agronomic Treatment near you (Materials → Cargo's Buy, from Spansh)"]);
  eq(`missionBuyBtn({collect: true, commodity_id: "x", count: 5, delivered: 5})`, "");
});
t("cgRowHtml / cmdrMissionsHtml: a Community Goal in the Missions table, the heading counting both (S19)", () => {
  const now = Date.parse("2026-10-12T12:00:00Z");
  const row = html(`"<table><tbody>" + cgRowHtml({id: 836, title: "Opening Sample Campaign", system: "Sample Reach", station: "Sample Glow",
    expiry: "2026-10-15T16:00:00Z", complete: false, contribution: 7408, contributors: 1395, tier: 2, top_tier: 5, band: 25, top_rank: false}, ${now}) + "</tbody></table>"`);
  const cells = [...row.querySelectorAll("td")].map(td => { const c = td.cloneNode(true); c.querySelectorAll(".sf").forEach(x => x.remove()); return words(c); });
  assert.deepStrictEqual(cells, ["Opening Sample Campaign community goal", "", "Sample Reach · Sample Glow", "tier 2 of 5 · yours 7,408 (top 25 %)", "", "3 d 4 h"]);
  const fresh = html(`"<table><tbody>" + cgRowHtml({id: 1, title: "T", system: "S", station: null, expiry: null, complete: true, contribution: 0,
    tier: null, top_tier: 5, band: 100}, ${now}) + "</tbody></table>"`);
  assert.strictEqual(words(fresh.querySelectorAll("td")[3]), "✓ complete · no tier yet of 5 · nothing given yet");
  const head = d => words(html(`cmdrMissionsHtml(${JSON.stringify(d)})`).querySelector(".hwyttl"));
  const m = {id: 1, name: "Courier", faction: "F", system: "S", count: null, reward: 1, expiry: null};
  const g = {id: 9, title: "G", system: "S", expiry: null, tier: null, top_tier: null, contribution: 0};
  assert.deepStrictEqual([head({missions: [m, m]}), head({missions: [m], community_goals: [g]}), head({missions: [], community_goals: [g, g]}), head({missions: []})],
                         ["2 missions", "1 mission · 1 community goal", "2 community goals", "No missions"]);
});
t("vouchersLine / vouchersPopHtml: the vouchers you hold in the Unsold tile, and where to hand them in when docked (S9)", () => {
  const v = {total: 2400000, bounties: 1800000, bonds: 600000, factions: [{name: "Hub Independents", bounties: 1800000, bonds: 0, total: 1800000},
                                                                          {name: "Sample Power", bounties: 0, bonds: 600000, total: 600000}]};
  const line = html(`vouchersLine(${JSON.stringify(v)}, null)`).firstElementChild;
  assert.deepStrictEqual([words(line), line.title.split("\n")],
    ["⚖ vouchers 2.4M (bounties 1.8M · bonds 600k)", ["Bounty vouchers and combat bonds you hold: from your journals since your last death or redemption (a death loses them)",
                                                       "Hub Independents: 1,800,000 cr", "Sample Power: 600,000 cr"]]);
  assert.strictEqual(words(html(`vouchersLine(${JSON.stringify(v)}, {faction: "Hub Independents", has_factors: true})`)),
                     "⚖ vouchers 2.4M (bounties 1.8M · bonds 600k) · Hub Independents controls this station: its 1.8M here");
  assert.strictEqual(words(html(`vouchersLine(${JSON.stringify(v)}, {faction: "Somebody Else", has_factors: true})`)),
                     "⚖ vouchers 2.4M (bounties 1.8M · bonds 600k) · Interstellar Factors here (25 % cut)");
  assert.strictEqual(words(html(`vouchersLine(${JSON.stringify(v)}, {faction: "Somebody Else", has_factors: false})`)), "⚖ vouchers 2.4M (bounties 1.8M · bonds 600k)");
  eq(`[vouchersLine(null, null), vouchersLine({total: 0, factions: []}, null), vouchersPopHtml(null)]`, ["", "", ""]);
  assert.deepStrictEqual([...html(`vouchersPopHtml(${JSON.stringify(v)})`).querySelectorAll("li")].map(words),
                         ["Hub Independents1,800,000 cr", "Sample Power (bonds)600,000 cr"]);
});
t("cmMeritGains: the pledged line's merits this cycle and this login, each only when some were (S19)", () => {
  eq(`[cmMeritGains({cycle: 1240, login: 310}), cmMeritGains({cycle: 1240, login: null}), cmMeritGains({cycle: null, login: null}), cmMeritGains(null)]
      .map(h => h.replace(/<[^>]+>/g, "").trim())`, ["· 1,240 this cycle, 310 this login", "· 1,240 this cycle", "", ""]);
});
t("tripSummaryMd: the trip since your last sale in Markdown, lists only, a line with nothing dropped, the records set since (S17)", () => {
  const ss = {since: "2026-10-01T12:00:00Z", days: 12.3, jumps: 340, ly: 12345.6, systems: 330, max_sol: 23456, firsts: 12, bodies_first: 80,
              mapped: 40, footfalls: 1, samples: 9, codex_new: 5};
  const u = {total: 123400000, carto: {estimated_payout: 100000000}, bio: {estimated_value: 23400000}};
  const recs = [{label: "Hottest body", text: "4,512 K", body: "Testa A 1", system: "Testa", ts: "2026-10-05T00:00:00Z"},
                {label: "Largest star", text: "12.3 solar radii", body: "Old A", system: "Old", ts: "2026-09-01T00:00:00Z"},   // before the trip
                {label: "Farthest from Sol", text: "23,456 ly", body: null, system: "Far Out", ts: "2026-10-09T00:00:00Z"},
                {label: "Densest", text: "9.1 g/cm³", body: "Testa B", system: "Testa", ts: "2026-10-03T00:00:00Z"},
                {label: "Fastest spin", text: "0.1 h", body: "Testa C", system: "Testa", ts: "2026-10-02T00:00:00Z"}];
  eq(`tripSummaryMd(${JSON.stringify(ss)}, ${JSON.stringify(u)}, ${JSON.stringify(recs)})`, [
    "**Trip since 2026-10-01** · 12.3 days",
    "- 340 jumps, 12,346 ly",
    "- 330 systems visited",
    "- Farthest from Sol: 23,456 ly",
    "- First discovered: 12 systems, 80 bodies",
    "- 40 bodies mapped",
    "- Set foot on 1 body",
    "- 9 species sampled",
    "- 5 new codex entries",
    "- Unsold aboard: 123.4M cr (cartography 100.0M · exobiology 23.4M)",
    "- Records set: Farthest from Sol: 23,456 ly (**Far Out**); Hottest body: 4,512 K (**Testa A 1**); Densest: 9.1 g/cm³ (**Testa B**)"].join("\n"));
  // the zeroes left out, nothing aboard, no records: the heading and what there is
  eq(`tripSummaryMd(${JSON.stringify({since: "2026-10-01T12:00:00Z", days: 0, jumps: 1, ly: 20, systems: 1, max_sol: 50, firsts: 0, bodies_first: 2,
                                      mapped: 0, footfalls: 0, samples: 0, codex_new: 0})}, {total: 0}, [])`,
     ["**Trip since 2026-10-01**", "- 1 jump, 20 ly", "- 1 system visited", "- Farthest from Sol: 50 ly", "- First discovered: 2 bodies"].join("\n"));
  eq(`[tripSummaryMd(null, null, null), tripSummaryMd({since: null}, null, null)]`, ["", ""]);
});
t("codexSureMark / codexSureTitle: Nearby's sure ✦/✪ inside the 🧬 tag, its bodies and species in the tag's title (S20)", () => {
  const row = c => ({id: "1", bio_potential: 2000000, bio_bodies_guessed: 1, region: "Inner Orion Spur", notable: {}, codex_sure: c});
  const tag = c => html(`notable(${JSON.stringify(row(c))})`).querySelector(".nb.bio");
  const gal = tag({galaxy: ["1: Bacterium Aurasus"], region: ["1: Bacterium Aurasus"]});
  assert.deepStrictEqual([words(gal), gal.querySelector(".cxn").className, gal.title.split("\n").slice(1)],
    ["🧬≤2.0M ✪", "cxn cxgal", ["✪ surely new to your codex anywhere: 1: Bacterium Aurasus"]]);
  const reg = tag({galaxy: [], region: ["1: Bacterium Aurasus or Stratum Tectonicas", "2: Concha Biconcavis"]});
  assert.deepStrictEqual([words(reg), reg.querySelector(".cxn").className, reg.title.split("\n").slice(1)],
    ["🧬≤2.0M ✦", "cxn", ["✦ surely new to your codex in Inner Orion Spur: 1: Bacterium Aurasus or Stratum Tectonicas; 2: Concha Biconcavis"]]);
  const none = tag(undefined);
  assert.deepStrictEqual([words(none), none.querySelector(".cxn"), none.title.split("\n").length], ["🧬≤2.0M", null, 1]);
});
// round 10's S23 (b): the alert rows' lists in step. A call's argument text, its parentheses balanced (strings and
// templates skipped), from the "(" at `at`; and a call's first argument
function callText(src, at) {
  let depth = 0, q = null;
  for (let i = at; i < src.length; i++) {
    const c = src[i];
    if (q) { if (c === "\\") i++; else if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === "`") q = c;
    else if (c === "/" && src[i + 1] === "/") i = src.indexOf("\n", i);
    else if (c === "(") depth++;
    else if (c === ")" && !--depth) return src.slice(at, i + 1);
  }
  return "";
}
function firstArg(call) {
  let depth = 0, q = null;
  for (let i = 1; i < call.length; i++) {
    const c = call[i];
    if (q) { if (c === "\\") i++; else if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === "`") q = c;
    else if ("([{".includes(c)) depth++;
    else if (")]}".includes(c) && !depth--) return call.slice(1, i);
    else if (c === "," && !depth) return call.slice(1, i);
  }
  return call.slice(1);
}
t("alert rows in step: ALERTS, ALERT_NAMES, ALERT_SHORT, ROW_WORDS; each row under a heading; each line() an alertOut says is in its ROW_KEYS", () => {
  const val = src => JSON.parse(JSON.stringify(ev(src)));   // node's own arrays and objects (deepStrictEqual checks the realm)
  const rows = val("ALERTS.map(a => a[0])"), sorted = xs => [...xs].sort();
  assert.strictEqual(new Set(rows).size, rows.length, "a row twice in ALERTS");
  assert.deepStrictEqual(sorted(val("Object.keys(ALERT_NAMES)")), sorted(rows), "ALERT_NAMES");
  assert.deepStrictEqual(sorted(val("Object.keys(ROW_WORDS)")), sorted(rows), "ROW_WORDS");
  // the tally's names: every row's own, plus the kinds with no row (signals, asked for)
  for (const r of rows) assert.strictEqual(ev(`ALERT_SHORT[${JSON.stringify(r)}]`), ev(`ALERT_NAMES[${JSON.stringify(r)}]`), `ALERT_SHORT ${r}`);
  // a heading starts each group at its first row: the first row has one, and every heading is at a row
  const groups = val("Object.keys(ALERT_GROUPS)");
  assert.ok(groups.includes(rows[0]), `${rows[0]} sits under no ALERT_GROUPS heading`);
  assert.deepStrictEqual(groups.filter(g => !rows.includes(g)), [], "an ALERT_GROUPS heading at no row");
  const keys = val("ROW_KEYS");
  assert.deepStrictEqual(Object.keys(keys).filter(k => !rows.includes(k)), [], "a ROW_KEYS row not in ALERTS");
  // each line("key") said inside an alertOut("row", ...) is one of ROW_KEYS[row] (its keys in the line's first argument,
  // a comparison's word left out: line(lvl === "urgent" ? "unsold_urgent" : "unsold_warn")); a row may say plain words
  const wrong = [];
  let calls = 0;
  for (const m of pageJs.matchAll(/\balertOut\(\s*"(\w+)"/g)) {
    calls++;
    const call = callText(pageJs, m.index + "alertOut".length);
    assert.ok(rows.includes(m[1]), `alertOut("${m[1]}"): not a row of ALERTS`);
    for (const l of call.matchAll(/\bline\(/g)) {
      const arg = firstArg(callText(call, l.index + "line".length)).replace(/[=!]==?\s*"\w+"/g, "");
      for (const [, k] of arg.matchAll(/"(\w+)"/g))
        if (!(keys[m[1]] || []).includes(k)) wrong.push(`${m[1]}: ${k} (page.js line ${pageJs.slice(0, m.index).split("\n").length})`);
    }
  }
  assert.ok(calls > 60, `only ${calls} alertOut("row", ...) calls found: the reading of page.js broke`);
  assert.deepStrictEqual(wrong, [], "said by a row whose ROW_KEYS lacks it");
});
t("the system map's squash: directions and order kept, moons clear, the far star in frame", () => {
  const out = JSON.parse(ev(`(() => {
    const nodes = [{id: 0, parent: null, pos: [0, 0, 0]},
      {id: 1, parent: 0, pos: [700, 0, 0]},            // a planet,
      {id: 2, parent: 1, pos: [702, 0, 0]},            // its moon 2 ls out,
      {id: 3, parent: 0, pos: [0, 3000, 0]},           // a farther planet,
      {id: 4, parent: 0, pos: [-300000, 0, 10]},       // and a star 300,000 ls away
      {id: 5, parent: 3, pos: [0, 3000, 0]}];          // a moon with no place of its own: at its planet
    const {drawn, depth} = sysSquash(nodes), len = v => Math.hypot(...v), d = id => drawn.get(id);
    const unit = v => v.map(x => x / len(v));
    return JSON.stringify({
      dir: [unit(d(1)), unit(d(3)), unit(d(4))].map(v => v.map(x => +x.toFixed(4))),
      order: len(d(1)) < len(d(3)) && len(d(3)) < len(d(4)),
      maxR: +Math.max(...[...drawn.values()].map(len)).toFixed(6),
      moon: +len(d(2).map((x, i) => x - d(1)[i])).toFixed(4), planet: +len(d(1)).toFixed(4),
      atPlanet: len(d(5).map((x, i) => x - d(3)[i])), depth: [depth.get(0), depth.get(1), depth.get(2)]}); })()`));
  assert.deepStrictEqual(out.dir, [[1, 0, 0], [0, 1, 0], [-1, 0, 0]]);   // each offset keeps its direction
  assert.ok(out.order);                                                   // and its order from the star
  assert.strictEqual(out.maxR, 1);                                        // the farthest at the family's radius, in frame
  assert.ok(out.planet >= 0.35 - 1e-9);                                   // the nearest at r0 of it
  assert.ok(out.moon > 0.02 && out.moon < out.planet / 2, JSON.stringify(out));   // a 2 ls moon drawn clear of its planet
  assert.strictEqual(out.atPlanet, 0);
  assert.deepStrictEqual(out.depth, [0, 1, 2]);
});
t("the system map's orbits, rings and model: the body on its drawn orbit, legs from where you are with distances", () => {
  const out = JSON.parse(ev(`(() => {
    const geo = {nodes: [{id: 0, kind: "Star", parent: null, pos: [0, 0, 0], approx: false, orbit: null},
      {id: 1, kind: "Planet", parent: 0, pos: [1000, 0, 0], approx: false, orbit: {c: [0, 0, 0], u: [1000, 0, 0], v: [0, 1000, 0]}},
      {id: 2, kind: "Planet", parent: 0, pos: [0, 4000, 0], approx: false, orbit: {c: [0, 0, 0], u: [0, 4000, 0], v: [-4000, 0, 0]}}]};
    const sq = sysSquash(geo.nodes), f = sq.scale.get(0);
    const pts = sysOrbitPoints(geo.nodes[1].orbit, [0, 0, 0], f, 8);
    const hd = {id64: "9", bodies: [{name: "Sys", body_id: 0, type: "Star"}, {name: "1", body_id: 1, type: "Planet"}, {name: "2", body_id: 2, type: "Planet"}, {name: "3", body_id: 3, type: "Planet"}]};
    const l = {at_body: {body: "1", pos: [1000, 0, 0]}, arrival: {body: "Sys", pos: [0, 0, 0], dist_ls: 0},
               trail: [{body: "2"}, {body: "2"}, {body: "9 not drawn"}, {body: "1"}]};
    const plan = [{body: "2", kind: "bio", ls: 4123, legApprox: false, b: {signals: 2}}, {body: "2", kind: "map", ls: 0, u: {subtype: "Icy body"}},
                  {body: "3", kind: "map", ls: 50, legApprox: true, u: {subtype: "Icy body"}}];
    const m = sysModel(geo, hd, plan, l);
    return JSON.stringify({onOrbit: pts.every(p => Math.abs(Math.hypot(...p) - f(1000)) < 1e-9), closed: Math.hypot(...pts[0].map((x, i) => x - pts[8][i])) < 1e-9, n: pts.length,
      rings: sysRings(geo.nodes, 0, f).map(r => r.ls), start: m.start, stops: m.stops.map(s => [s.n, s.id]),
      legs: m.legs.map(g => [g.from, g.to, legDist(g.it)]), missing: m.missing, trail: m.trail,
      card: [0, 1, 2].map(id => /you were here this visit/.test(sysCardHtml({model: m}, m.nodes.find(n => n.id === id), false)))}); })()`));
  assert.ok(out.onOrbit && out.closed && out.n === 9, JSON.stringify(out));   // on the circle, round to the start
  assert.deepStrictEqual(out.rings, [1000, 2000, 5000]);                     // 1-2-5 between ¾ of the nearest and 1¼ of the farthest
  assert.deepStrictEqual(out.start, {id: 1, body: "1", at: true});           // where you were last
  assert.deepStrictEqual(out.stops, [[1, 2], [2, 2]]);                       // a body's map and bio, one place, two numbers
  assert.deepStrictEqual(out.legs, [[1, 2, "4.1k ls"]]);                     // a distance, never a time; none to the same body
  assert.deepStrictEqual(out.missing, ["3"]);                                // a stop with no place: listed, not drawn
  assert.deepStrictEqual(out.trail, [0, 2, 1]);                             // where you have been: the arrival star, then each stay
  assert.deepStrictEqual(out.card, [false, true, true]);                     // its card says so (the arrival star aside)
});
t("the system map's Fit frames where you have been this visit as well as the stops (the trail)", () => {
  const out = JSON.parse(ev(`(() => {
    const P = (id, x, y) => ({id, kind: "Planet", parent: 0, pos: [x, y, 0], approx: false, orbit: null});
    const geo = {nodes: [{id: 0, kind: "Star", parent: null, pos: [0, 0, 0], approx: false, orbit: null}, P(1, 1000, 0), P(2, -1000, 0), P(3, 0, 1000)]};
    const hd = {id64: "9", bodies: [{name: "Sys", body_id: 0, type: "Star"}, ...[1, 2, 3].map(i => ({name: String(i), body_id: i, type: "Planet"}))]};
    const l = {at_body: {body: "3"}, arrival: {body: "Sys"}, trail: [{body: "2"}, {body: "3"}]};
    const m = sysModel(geo, hd, [{body: "1", kind: "map", ls: 1400}], l);
    const proj = sysCamera({model: m, cam: {yaw: 0, pitch: Math.PI / 2, zoom: 1, panX: 0, panY: 0, fit: "route"}}, 400, 300);
    const q = proj(m.nodes.find(n => n.id === 2).drawn);
    return JSON.stringify({trail: m.trail, inFrame: q[0] >= 0 && q[0] <= 400 && q[1] >= 0 && q[1] <= 300}); })()`));
  assert.deepStrictEqual(out.trail, [0, 2, 3]);
  assert.ok(out.inFrame, JSON.stringify(out));   // 2: visited, neither a stop nor where you are, still on the screen
});
t("the debrief, the leaving warning and the target say a body's whole mapped value, as the list shows it", () => {
  // the author, 2026-11-08: A 4 said "492k to map" while the map's list showed 1.6M (the bonus-free increment)
  const out = JSON.parse(ev(`(() => {
    const u = {body: "A 4", subtype: "High metal content body", terraformable: false, increment: 492000,
               value_mapped: 620000, value_mapped_bonus: 1.6e6, special: true, dist_ls: 10};   // kept: a first map
    const same = Object.assign({}, u, {body: "A 5", value_mapped_bonus: 620000});
    const old = {body: "A 6", subtype: "Icy body", terraformable: false, increment: 30000, special: false, dist_ls: 10};
    const it = {kind: "map", body: "A 4", value: u.increment, u};
    return JSON.stringify({said: [mapSaid(u), mapSaid(same), mapSaid(old)],
      target: destSpoken({name: "A 4", type: "Planet", gravity: 0.3}, {it, v: "worth"}),
      leaving: leavingText({unmapped: [u], bio_pending: []}).replace(/<[^>]+>/g, ""), list: sysWhy(it)[1]}); })()`));
  assert.deepStrictEqual(out.said, ["A 4, High metal content body, 620k to map, 1.6M with bonuses",
                                    "A 5, High metal content body, 620k to map", "A 6, Icy body, 30k to map"]);
  assert.strictEqual(out.target, "A 4: 0.3 g, 620k to map, 1.6M with bonuses, worth it");
  assert.ok(out.leaving.includes("A 4 (High metal content body, 620k/1.6M)"), out.leaving);
  assert.strictEqual(out.list, "1.6M");
});
t("a stop's drop-down gives its leg from the stop before it, the first stop's from where you are", () => {
  // the docs' screenshot (2026-11-08): 5 b, 4 ls after 5 d, read "4 ls from 1" (where you were last)
  const out = JSON.parse(ev(`(() => {
    const st = [{body: "5 d", kind: "bio", ls: 2800}, {body: "5 b", kind: "bio", ls: 4}, {body: "5 e", kind: "bio", ls: 8}];
    const m = {start: {id: 3, body: "1", at: true}, stops: st.map((it, i) => ({n: i + 1, it})), missing: []};
    const leg = body => (sysDetailHtml(body, [st.find(x => x.body === body)], null, m).match(/class="unk">([^<]*)</) || [])[1];
    return JSON.stringify(["5 d", "5 b", "5 e"].map(leg)); })()`));
  assert.deepStrictEqual(out, ["2.8k ls from 1", "4 ls from 5 d", "8 ls from 5 b"]);
});
t("a spoken distance over 1000 stays whole under a browser locale that groups with a dot", () => {
  // sweep 2026-11-09: "4.500 kilometres" went through spokenText's decimal rule and was said "4.5 kilometres"
  const out = JSON.parse(ev(`(() => {
    const was = Number.prototype.toLocaleString;
    Number.prototype.toLocaleString = function (l, o) { return was.call(this, l || "de-DE", o); };
    try { return JSON.stringify([spokenText(pinSpokenDist(4500000)), spokenText(spokenLy(2345)),
                                 spokenText(factorsSaid({name: "Fac", system: "Sol", ly: 1200})),
                                 spokenText(codexWhat(50000, true)), codexWhat(50000, false)]); }
    finally { Number.prototype.toLocaleString = was; } })()`));
  // Fable round 14: the codex voucher too ("50.000 cr" was said "50 credits"); the card keeps the browser's grouping
  assert.deepStrictEqual(out, ["4,500 kilometres", "2,345 light-years", "Nearest Interstellar Factors: Fac in Sol, 1,200 light-years.",
                               "codex voucher, 50,000 credits", "codex voucher · 50.000 cr"]);
  assert.ok(!/toLocaleString\(\)\}? ?(kilometres|light-years)/.test(pageJs), "a spoken distance with a bare toLocaleString()");
});
t("the EDSM Import block's fold is its own, not Fill-gaps'", () => {
  const out = JSON.parse(ev(`(() => {
    const box = document.getElementById("uploadsBox"), d = document.createElement("details");
    d.className = "bfill imlog"; box.appendChild(d); BF.open = false; IM.open = false; d.open = true;
    d.dispatchEvent(new Event("toggle")); const r = [BF.open, IM.open]; d.remove(); return JSON.stringify(r); })()`));
  assert.deepStrictEqual(out, [false, true]);
});
t("Here's checklist names a body skipped on the system map, with the way back", () => {
  const l = {id64: "42", honked: true, unscanned: 0, all_found: true, bio_pending: [], rescan: null, arrival: {body: "A", pos: [0, 0, 0], approx: false, dist_ls: 0},
    unmapped: [{body: "3", subtype: "Water world", terraformable: false, increment: 900000, value_mapped: 1200000, value_mapped_bonus: 1200000, special: false, dist_ls: 800, pos: [0, 800, 0], approx: false}]};
  const html = ev(`(() => { const was = data; data = {position: {id: "42", name: "Sys"}, plan_first: null, plan_skip: {id64: "42", bodies: ["3"]}, defaults: {}};
    try { return checklistHtml(${JSON.stringify(l)}); } finally { data = was; } })()`);
  assert.ok(/skipped: 3/.test(html) && /data-planfirst/.test(html), html);
});
t("Recount: Enter in a lone count field saves instead of closing the dialog", () => {
  const out = JSON.parse(ev(`(() => { const s = document.getElementById("recountSave"), was = s.onclick; let saved = 0; s.onclick = () => saved++;
    const e = new Event("submit", {cancelable: true}); document.querySelector("#recountDlg form").dispatchEvent(e); s.onclick = was;
    return JSON.stringify([e.defaultPrevented, saved]); })()`));
  assert.deepStrictEqual(out, [true, 1]);
});
t("the route pane: a row not placed yet has nothing for Here, so no data-id", () => {
  const out = JSON.parse(ev(`(() => { const was = data, wasD = RT.data; data = {previous: null, position: {id: "1"}};
    document.getElementById("routeWrap").hidden = false;
    RT.data = {choices: [], which: "carrier", more: 0, asking: null, rows: [{name: "Not placed", id: "5", n: 1, along: 1.5, nodata: true, unplaced: true}, {name: "Placed", id: "6", n: 2, along: 2, nodata: true}]};
    try { drawRouteList(); return JSON.stringify([...document.querySelectorAll("#routeRows tr")].map(r => r.dataset.id || null)); }
    finally { data = was; RT.data = wasD; document.getElementById("routeWrap").hidden = true; } })()`));
  assert.deepStrictEqual(out, [null, "6"]);
});
t("chat read aloud: an emoji alone is seen in the captions, not said as a bare name", () => {
  const out = JSON.parse(ev(`(() => { const a = alertOut, c = addCaption, said = [], caps = [];
    alertOut = (...x) => said.push(x); addCaption = t => caps.push(t);
    try { const g = [{sender: "Kurbo", text: "\u{1F44D}", channel: "squadron"}];
      chatSay(g); return JSON.stringify([said.length, caps, chatWords(g), chatWords(g, " And 2 more on squadron."), chatWords([{sender: "Kurbo", text: "hello", channel: "squadron"}])]); }
    finally { alertOut = a; addCaption = c; } })()`));
  assert.deepStrictEqual(out, [0, ["Kurbo: \u{1F44D}"], "", "And 2 more on squadron.", "Kurbo: hello."]);
});
t("the voice lab says no Piper voice is installed", () => {
  const text = ev(`(() => { const was = data; speechLib.lines = {x: {when: "a"}}; data = null;
    try { labOpen(); return document.getElementById("labVoice").textContent; } finally { speechLib.lines = {}; data = was; } })()`);
  assert.ok(/no Piper voice installed/.test(text), text);
});
t("the mining recap's title carries a full hour: never 1 h 60", () =>
  eq(`[miningRecapText({ring: "R", tons: 80, seconds: 7190, stints: 1}).title, miningRecapText({ring: "R", tons: 80, seconds: 4200, stints: 1}).title]`,
     ["⛏ R: 80 t in 2 h 00", "⛏ R: 80 t in 1 h 10"]));
t("parsePinCoords: the hemisphere letter before the number", () => {
  eq(`parsePinCoords("N 12.34 W 45.67")`, {lat: 12.34, lon: -45.67});
  eq(`parsePinCoords("S 12.34 W 45.67")`, {lat: -12.34, lon: -45.67});
  eq(`parsePinCoords("W45.67, S12.34")`, {lat: -12.34, lon: -45.67});
  eq(`parsePinCoords("12.34 S, 45.67 E")`, {lat: -12.34, lon: 45.67});
  eq(`parsePinCoords("Lat -12.34 Lon 45.67")`, {lat: -12.34, lon: 45.67});
});
later.push(["the crew table: a name saved draws no forced rebuild, any other change does", async () => {
  const out = JSON.parse(await ev(`(async () => { const d = drawCrew, api = apiJson, m = drawVoiceMemory, calls = [];
    drawCrew = f => calls.push(f); drawVoiceMemory = () => {}; apiJson = async () => ({});
    try { await crewPost({role: "xo", name: "Mira"}); await crewPost({role: "xo", personality: "sarcastic"}); return JSON.stringify(calls); }
    finally { drawCrew = d; apiJson = api; drawVoiceMemory = m; } })()`));
  assert.deepStrictEqual(out, [false, true]);
}]);
t("a trade route's heading keeps its start once the first stops scroll out of the window", () => {
  const html = ev(`tradeHeadHtml({route: {from: "Start", count: 16, at: 12, options: {station: "First Port"}, systems: [{i: 2, station: "Third Port", cumulative: 5}]}})`);
  assert.ok(html.includes("Trade route from First Port"), html);
});
t("issue #31: the per-species minimum skips cheap species before the body minimum judges a body", () => {
  const out = JSON.parse(ev(`(() => { const was = [bioSpeciesMinCfg, bioMinCfg], o = {};
    const small = {body: "C 1", signals: 3, genera: ["Bacterium", "Fungoida", "Tussock"], partial: {}, potential: 12000000,
                   left: [{genus: "Bacterium", value: 4000000}, {genus: "Fungoida", value: 4000000}, {genus: "Tussock", value: 4000000}]};
    const mixed = {body: "C 2", signals: 2, genera: ["Stratum", "Bacterium"], partial: {}, potential: 20000000,
                   left: [{genus: "Stratum", value: 19000000}, {genus: "Bacterium", value: 1000000}]};
    const run = {body: "C 3", signals: 2, genera: ["Osseus", "Bacterium"], partial: {Osseus: 1}, potential: 1000000, left: [{genus: "Bacterium", value: 1000000}]};
    const old = {body: "C 4", signals: 1, genera: ["Stratum"], partial: {}, potential: 19000000};   // an older server: no left
    const l = {bio_pending: [small, mixed, run, old], unmapped: []};
    const left = {body: "C 2", partial: {}, untouched: [{genus: "Bacterium", value: 1000000}, {genus: "Tussock", value: 6000000}], unidentified: 0};
    try {
      bioMinCfg = 10000000; bioSpeciesMinCfg = null;
      o.off = [worthLeavingFor(l).bio_pending.map(b => b.body), bioLeftText(left)];
      bioSpeciesMinCfg = 5000000;
      const w = worthLeavingFor(l);
      o.on = [w.bio_pending.map(b => b.body), w.bio_pending[0].genera, w.bio_pending[0].potential, w.bio_pending[0].skipped,
              bioLeftText(left), bioLeftText({...left, untouched: [left.untouched[0]]})];
      o.same = bioCounting(old) === old;
      o.leftRow = leftWorth({maps: [], bio: [{body: "C 1", genera: ["Bacterium", "Fungoida"], value: 12000000, left: small.left.slice(0, 2).concat([{genus: "Stratum", value: 4000000}])},
                                             {body: "C 2", genera: ["Stratum", "Bacterium"], value: 20000000, left: mixed.left}]}).bio.map(b => [b.body, b.value, b.genera]);
      return JSON.stringify(o);
    } finally { [bioSpeciesMinCfg, bioMinCfg] = was; } })()`));
  assert.deepStrictEqual(out, {
    off: [["C 1", "C 2", "C 3", "C 4"], "only 2 small ones"],          // the body minimum judges each species, as before (6M < 10M)
    on: [["C 2", "C 3", "C 4"], ["Stratum"], 19000000, 1, "only 2 small ones", "only 1 small one"],   // the 6M Tussock passes 5M, the body not 10M (2026-12-24)
    same: true, leftRow: [["C 2", 19000000, ["Stratum"]]]});
});
t("Left behind keeps codex finds (2026-12-12): under the per-species minimum and the bio minimum, marked; off: the levels decide", () => {
  const out = JSON.parse(ev(`(() => { const keep = [bioSpeciesMinCfg, bioMinCfg, codexNewCounts], o = {};
    try {
      bioMinCfg = 10000000; bioSpeciesMinCfg = 2000000;
      const row = {maps: [], bio: [
        {body: "1", genera: ["Fonticulua", "Tussock"], value: 10500000, codex_new: true,
         left: [{genus: "Tussock", value: 9500000, codex_new: false}, {genus: "Fonticulua", value: 1000000, codex_new: true}]},
        {body: "2", genera: ["Bacterium"], value: 1000000, codex_galaxy: true, left: [{genus: "Bacterium", value: 1000000, codex_galaxy: true}]},
        {body: "3", genera: ["Bacterium"], value: 1000000, left: [{genus: "Bacterium", value: 1000000}]}]};
      codexNewCounts = () => true;
      const on = leftWorth(row);
      o.on = [on.bio.map(b => [b.body, b.value, b.genera]), on.worth];
      o.marks = on.bio.map(b => leftCodexMark(b).replace(/<[^>]+>/g, "").trim());
      codexNewCounts = () => false;
      o.off = leftWorth(row).bio.map(b => b.body);
      o.offMark = leftCodexMark(row.bio[0]);
      o.shared = SHARED_LEVELS.includes("codexNewCounts");
      return JSON.stringify(o);
    } finally { [bioSpeciesMinCfg, bioMinCfg, codexNewCounts] = keep; } })()`));
  assert.deepStrictEqual(out, {
    on: [[["1", 10500000, ["Fonticulua", "Tussock"]], ["2", 1000000, ["Bacterium"]]], 11500000],   // body 3: 1M, nothing new
    marks: ["✦", "✪"], off: [], offMark: "", shared: true});
});
t("a possible codex find before the DSS (2026-12-13): the leaving check and Left behind keep the body while codex finds count", () => {
  // C 5's one signal: the likeliest Bacterium logged and cheap, the other genus it could be (Fonticulua) never logged:
  // the server's maybe_new / maybe_galaxy, which the species minimum cannot drop
  const out = JSON.parse(ev(`(() => { const keep = [bioSpeciesMinCfg, bioMinCfg, codexNewCounts], o = {};
    try {
      bioMinCfg = 10000000; bioSpeciesMinCfg = 2000000;
      const pend = {body: "C 5", signals: 1, genera: null, partial: {}, potential: 1000000, codex_new: true, codex_galaxy: true,
                    maybe_new: true, maybe_galaxy: true, codex_names: ["Fonticulua Campestris - Mauve"],
                    left: [{genus: "Bacterium", value: 1000000, codex_new: false, codex_galaxy: false}]};
      const leaving = {bio_pending: [pend], unmapped: []};
      codexNewCounts = () => true;
      const c = bioCounting(pend);
      o.counted = [c.left.length, c.codex_new, c.codex_galaxy];
      o.worth = worthLeavingFor(leaving).bio_pending.map(b => b.body);
      const row = {maps: [], bio: [{body: "C 5", genera: null, value: 1000000, codex_new: true, codex_galaxy: true, maybe_new: true,
                                    maybe_galaxy: true, left: [{genus: "Bacterium", value: 1000000}]}]};
      o.left = leftWorth(row).bio.map(b => [b.body, b.codex_galaxy]);
      codexNewCounts = () => false;
      o.off = [worthLeavingFor(leaving).bio_pending.length, leftWorth(row).bio.length];
      return JSON.stringify(o);
    } finally { [bioSpeciesMinCfg, bioMinCfg, codexNewCounts] = keep; } })()`));
  assert.deepStrictEqual(out, {counted: [0, true, true], worth: ["C 5"], left: [["C 5", true]], off: [0, 0]});
});
t("round 13 C, #9, D, E: a run keeps its share, an unpriced body stays unknown, codex-new is not small, small ones that add up", () => {
  const out = JSON.parse(ev(`(() => { const was = [bioSpeciesMinCfg, bioMinCfg], o = {};
    // an Osseus run under way (8M of the server's 9M) and a cheap Bacterium
    const run = {body: "C 3", signals: 2, genera: ["Osseus", "Bacterium"], partial: {Osseus: 1}, potential: 9000000, left: [{genus: "Bacterium", value: 1000000}]};
    const unpriced = {body: "C 5", signals: 2, genera: null, partial: {}, potential: null, left: []};
    const mixed = {body: "C 6", signals: 2, genera: ["Stratum", "Bacterium"], partial: {}, potential: 20000000,
                   left: [{genus: "Stratum", value: 19000000}, {genus: "Bacterium", value: 1000000}]};
    const done = (untouched, partial = {}) => ({body: "C 7", species: "Tussock Pennata", partial, untouched, unidentified: 0, touched: true});
    try {
      bioMinCfg = 10000000; bioSpeciesMinCfg = 5000000;
      o.run = bioCounting(run).potential;
      o.unpriced = bioCounting(unpriced).potential;
      o.mixed = bioCounting(mixed).potential;
      const cheapNew = {genus: "Bacterium", value: 1000000, codex_new: true};
      o.smallNew = [bioSmall(cheapNew), bioSmall({...cheapNew, codex_new: false}), bioDoneKey(done([cheapNew])), bioDoneKey(done([{...cheapNew, codex_new: false}]))];
      o.leftNew = leftBodyText(done([cheapNew]));
      bioSpeciesMinCfg = null;
      const two = [{genus: "Bacterium", value: 7000000}, {genus: "Fungoida", value: 6000000}];
      o.off = [bioDoneKey(done(two)), bioDoneKey(done([two[1]])), bioDoneKey(done([])), bioDoneKey(done([], {Osseus: 1}))];
      return JSON.stringify(o);
    } finally { [bioSpeciesMinCfg, bioMinCfg] = was; } })()`));
  assert.deepStrictEqual(out, {
    run: 8000000,               // was 0: the kept species' sum dropped the run's share
    unpriced: null,             // was 0: a body the rules cannot price read as worth nothing and dropped out
    mixed: 19000000,
    smallNew: [false, true, "bio_done_more", "bio_done_enough"],   // was "small" and "nothing worth staying for"
    leftNew: "Bacterium untouched, up to 1.0M",
    off: ["bio_done_more", "bio_done_enough", "bio_done_last", "bio_done_more"]});   // 7M + 6M = 13M: worth staying for
});
t("the system map's stop: the dot only before a figure", () => {
  eq(`[sysWhy({kind: "bio", b: {signals: 3, potential: null}})[0], sysWhy({kind: "bio", b: {signals: 3, potential: 900000, bio_left: 1}})[0]]`, ["bio 3", "bio 3 ·"]);
});
// issue #30: the Map's Galaxy mode (project/PLAN-galaxy-map-2026-12-11.md)
t("galaxy: the camera puts the target in the middle, and a zoom keeps the point under the pointer on the plane", () => {
  const out = JSON.parse(ev(`(() => {
    const cam = {t: [0, 0, 25000], yaw: -0.35, pitch: 0.62, zoom: 1, panX: 0, panY: 0, minZoom: 0.4, maxZoom: 3000};
    const K = gxCamera(cam, 1600, 700), mid = gxProj(cam, K, 0, 0, 25000);
    const A = gxAnchor(cam, K, 300, -120), before = gxProj(cam, K, ...A);
    gxZoomAt(cam, K, 300, -120, 4);
    const K2 = gxCamera(cam, 1600, 700), after = gxProj(cam, K2, ...A);
    // a move of the picture folds into the target: what was in the middle stays there, at the plane's height
    cam.panX = 100; cam.panY = -50;
    const C = gxAnchor(cam, K2, -100, 50); gxFold(cam, K2);
    const K3 = gxCamera(cam, 1600, 700), centre = gxProj(cam, K3, ...C);
    const r = v => Math.round(v * 1000) / 1000;
    return JSON.stringify({mid: [r(mid.sx), r(mid.sy)], anchorY: r(A[1]), before: [r(before.sx), r(before.sy)], after: [r(after.sx), r(after.sy)],
                           zoom: cam.zoom, tY: r(cam.t[1]), pan: [cam.panX, cam.panY], centre: [r(centre.sx), r(centre.sy)]}); })()`));
  assert.deepStrictEqual(out.mid, [800, 350]);
  assert.strictEqual(out.anchorY, 0);   // the point under the pointer is on the galactic plane, not the tilted screen's
  assert.deepStrictEqual(out.before, [1100, 230]);
  assert.deepStrictEqual(out.after, out.before);   // exactly where it was
  assert.strictEqual(out.zoom, 4);
  assert.strictEqual(out.tY, 0);   // the view's centre stays on the plane (it sank 5,000 ly below it, the first draft)
  assert.deepStrictEqual(out.pan, [0, 0]);
  assert.deepStrictEqual(out.centre, [800, 350]);
});
t("galaxy: the dots thinned to one per pixel zoomed out (the newest wins), all of them on screen zoomed in", () => {
  eq(`(() => { const P = (n, sx, sy, ok = true) => ({n, q: {sx, sy, ok}});
    const pts = [P("old", 10.2, 10.1), P("new", 10.4, 9.8), P("far", 5000, 10), P("behind", 20, 20, false), P("other", 30, 30)];
    return [gxThin(pts, true, 800, 600).map(p => p.n), gxThin(pts, false, 800, 600).map(p => p.n)]; })()`,
    [["new", "other"], ["old", "new", "other"]]);
});
t("galaxy: the trail's colours are quiet: by age faint to stronger, by discovery per verdict", () => {
  eq(`(() => { const P = GX_COLS.dark;
    return [gxColour({}, 0, false, P), gxColour({}, 1, false, P), gxColour({verdict: "new"}, 0, true, P), gxColour({verdict: "known"}, 0, true, P),
            gxColour({verdict: null}, 0, true, P), gxRgba([1, 2, 3], 1.7)]; })()`,
    [{rgb: [120, 160, 220], a: 0.22}, {rgb: [225, 155, 85], a: 0.55}, {rgb: [235, 195, 85], a: 0.6}, {rgb: [120, 160, 220], a: 0.42},
     {rgb: [125, 135, 148], a: 0.3}, "rgba(1,2,3,1.000)"]);
});
t("galaxy: a region's name at its label point, or zoomed in where the disc shows the region, or nowhere", () => {
  eq(`(() => { const L = {n: 7, x: 5000, z: 0}, t = [0, 0, 0];
    const at7 = (x, z) => x > 300 ? 7 : 1, none = () => 1;
    return [gxLabelAt(L, t, Infinity, none), gxLabelAt({n: 7, x: 100, z: 0}, t, 1000, none), gxLabelAt(L, t, 1000, at7), gxLabelAt(L, t, 1000, none)]; })()`,
    [[5000, 0], [100, 0], [450, 0], null]);
});
t("galaxy: a view moved by a button or the wheel drops the hover ring and card (they marked where things were)", () => {
  eq(`(() => { const keep = [GX.hover, popId]; GX.hover = {sx: 1, sy: 2, pt: {}}; popId = "map"; pop.style.display = "block";
    gxUnhover(); const out = [GX.hover, popId, pop.style.display]; [GX.hover, popId] = keep; return out; })()`, [null, null, "none"]);
});
t("galaxy: off screen, the arrow to you sits on the edge, pointing your way", () => {
  eq(`(() => { const r = e => e && [Math.round(e.x), Math.round(e.y), Math.round(e.angle * 100) / 100];
    const cam = {t: [0, 0, 0], yaw: 0, pitch: Math.PI / 2, zoom: 1, panX: 0, panY: 0}, K = gxCamera(cam, 800, 600);
    return [r(gxEdge({sx: 2000, sy: 300}, null, cam, K, 800, 600)), r(gxEdge({sx: 400, sy: -900}, null, cam, K, 800, 600)),
            r(gxEdge({sx: 400, sy: 300}, null, cam, K, 800, 600))]; })()`,
    [[782, 300, 0], [400, 18, -1.57], null]);
});
t("galaxy: the rows, the Path setting and the card", () => {
  const out = JSON.parse(ev(`(() => { const keep = [GX.rows, gSettings.path, data];
    try {
      GX.rows = [["2025-01-01T00:00:00Z", "1", "Old One", 0, 0, 0, "Location", null, 0], ["2025-06-01T00:00:00Z", "2", "Deep Down", 27527.6, -1156.9, 24828.1, "FSDJump", "new", 0],
                 ["2025-07-01T00:00:00Z", "3", "On Carrier", 10, 50.4, 10, "CarrierJump", "visited", 1]].map(gxRow);
      data = {since_sale: {ts: "2025-05-01T00:00:00Z"}};
      const shown = p => { gSettings.path = p; return gxShown().map(r => r.name); };
      const res = {all: shown("all"), sale: shown("sale"), last: shown("500"), status: (gSettings.path = "sale", gxStatusHtml())};
      const box = document.createElement("div");
      box.innerHTML = gxPopHtml(GX.rows[1]); res.deep = box.textContent;
      box.innerHTML = gxPopHtml(GX.rows[2]); res.carrier = box.textContent;
      return JSON.stringify(res);
    } finally { [GX.rows, gSettings.path, data] = keep; } })()`));
  assert.deepStrictEqual([out.all, out.sale, out.last], [["Old One", "Deep Down", "On Carrier"], ["Deep Down", "On Carrier"], ["Old One", "Deep Down", "On Carrier"]]);
  assert.strictEqual(out.status, "3 jumps since Jan 2025 · 2 shown");
  assert.ok(out.deep.includes("2025-06-01 00:00 UTC · jump 2 of 3") && out.deep.includes("1,157 ly below the plane") &&
            out.deep.includes("37,088 ly from Sol") && out.deep.includes("you discovered it"), out.deep);
  assert.ok(out.carrier.includes("50 ly above the plane") && out.carrier.includes("you had been here before · a carrier jump · a ride"), out.carrier);
});
t("carrierStage: a booking's stages by the clock from its departure, then the jump made's cooldown, then none", () => {
  const dep = Date.parse("2026-12-12T12:15:00Z"), at = s => dep + s * 1000;
  const booked = {carrier_id: "9", planned: {system: "B", departure: "2026-12-12T12:15:00Z"}};
  const went = {carrier_id: "9", planned: null, jumped: {system: "B", departure: "2026-12-12T12:15:00Z"}};
  const stage = (c, s) => { const r = ev(`carrierStage(${JSON.stringify(c)}, ${at(s)})`); return r && [r.stage, Math.round(r.left)]; };
  assert.deepStrictEqual([-900, -601, -600, -201, -200, -1, 0, 30, 59, 60, 61, 299, 300, 3000].map(s => stage(booked, s)),
    [["booked", 900], ["booked", 601], ["locked", 600], ["locked", 201], ["lockdown", 200], ["lockdown", 1], ["jumping", 0],
     ["jumping", -30], ["jumping", -59], ["cooldown", 240], ["cooldown", 239], ["cooldown", 1], ["unconfirmed", -300], ["unconfirmed", -3000]]);
  // the journal said it went (planned cleared at the departure): the minute's jump and the cooldown, then nothing
  assert.deepStrictEqual([1, 59, 60, 299, 300].map(s => stage(went, s)), [["jumping", -1], ["jumping", -59], ["cooldown", 240], ["cooldown", 1], null]);
  eq(`carrierStage(${JSON.stringify(booked)}, ${at(-700)}).key`, "9|2026-12-12T12:15:00Z");
  eq(`[carrierStage(null), carrierStage({planned: null}), carrierStage({planned: {departure: "junk"}}),
       carrierStage(Object.assign(${JSON.stringify(booked)}, {decommission: {done: true}}), ${at(-700)})]`, [null, null, null, null]);
  // the tile's words and the folded line's bit; red only locked or in lockdown under five minutes, and only away
  const html = (c, s, aboard) => { const d = w.document.createElement("div"); d.innerHTML = ev(`carrierStageHtml(carrierStage(${JSON.stringify(c)}, ${at(s)}), ${aboard})`);
    return [d.textContent, d.firstElementChild.className]; };
  assert.deepStrictEqual([html(booked, -700, false), html(booked, -400, false), html(booked, -250, false), html(booked, -100, true), html(booked, 10, false), html(went, 100, false)],
    [["departs for B in 11:40", ""], ["locked in for B · departs in 6:40", ""], ["locked in for B · departs in 4:10", "noscoop"],
     ["lockdown · departs for B in 1:40", ""], ["jumping to B", ""], ["cooldown 3:20", ""]]);
  const bit = (c, s, aboard) => { const b = ev(`carrierStageBit(carrierStage(${JSON.stringify(c)}, ${at(s)}), ${aboard})`);
    return [b.text.replace(/<[^>]+>/g, ""), b.urgent]; };
  assert.deepStrictEqual([bit(booked, -700, false), bit(booked, -100, false), bit(went, 30, false), bit(went, 100, false), bit(booked, 400, false)],
    [[" · departs in 11:40", false], [" · lockdown, departs 1:40", true], [" · jumping", false], [" · cooldown 3:20", false], ["", false]]);
});
t("carrierStageDue: locked in and the cooldown over once each near their moment, lockdown only aboard, none on a trip", () => {
  const dep = Date.parse("2026-12-12T12:15:00Z"), at = s => dep + s * 1000;
  const out = JSON.parse(ev(`(() => { const keep = data; carrierStageSaid.clear();
    const due = s => Object.fromEntries(Object.entries(carrierStageDue(${dep} + s * 1000)).map(([k, ds]) => [k, ds.map(d => [d.title, d.body, d.say()])]));
    try {
      const fc = {carrier_id: "9", name: "Blue", system: "A", aboard: false, planned: {system: "B", departure: "2026-12-12T12:15:00Z"}};
      const sc = {carrier_id: "7", callsign: "AB1C", system: "Q", aboard: true, planned: {system: "R", departure: "2026-12-12T12:15:00Z"}};
      data = {carrier: fc, squadron_carrier: sc, carrier_trip: null};
      const r = {early: due(-700), locked: due(-590), again: due(-580), late: due(-500), lockdown: due(-190), lockLate: due(-120)};
      fc.planned = null; fc.jumped = {system: "B", departure: "2026-12-12T12:15:00Z"}; fc.system = "B";
      sc.planned = null; sc.jumped = {system: "R", departure: "2026-12-12T12:15:00Z"}; sc.system = "R"; sc.assumed = true;
      r.cooling = due(200); r.ready = due(310); r.readyAgain = due(320);
      carrierStageSaid.clear(); r.readyLate = due(500);
      carrierStageSaid.clear(); data.carrier_trip = {trip: {next: {system: "C"}, off: null, done: false, ready_at: 1}}; r.onTrip = due(310);
      return JSON.stringify(r);
    } finally { data = keep; carrierStageSaid.clear(); } })()`));
  assert.deepStrictEqual(out.early, {});
  assert.deepStrictEqual(out.locked, {carrier_locked: [
    ["Blue is locked in", "departs for B in under 10 minutes: too late to cancel", "Blue is locked in for B. The jump can no longer be cancelled."],
    ["AB1C is locked in", "departs for R in under 10 minutes: too late to cancel", "AB1C is locked in for R. The jump can no longer be cancelled."]]});
  assert.deepStrictEqual([out.again, out.late, out.lockLate, out.cooling, out.readyAgain, out.readyLate, out.onTrip], [{}, {}, {}, {}, {}, {}, {}]);
  // lockdown: only the carrier you are aboard (the squadron's here); away, the departure warning says it
  assert.deepStrictEqual(out.lockdown, {carrier_lockdown: [["AB1C: lockdown", "departs for R in about 3 minutes; its services are offline",
    "AB1C is in lockdown. Departure for R in about three minutes."]]});
  // the cooldown over: not for a jump only assumed (the squadron's here)
  assert.deepStrictEqual(out.ready, {carrier_ready: [["Blue is ready to jump", "its cooldown is over, at B", "Blue has finished its cooldown and can jump again."]]});
});
t("galaxy: your carrier's path: its jumps numbered, the Path setting, Show, its card", () => {
  const out = JSON.parse(ev(`(() => { const keep = [GX.rows, GX.carrier, gSettings.path, gSettings.show, data];
    try {
      GX.rows = [["2026-01-01T00:00:00Z", "1", "Mine A", 0, 0, 0, "FSDJump", "new", 0], ["2026-03-01T00:00:00Z", "2", "Mine B", 10, 5, 10, "FSDJump", null, 0],
                 ["2026-05-01T00:00:00Z", "3", "Mine C", 20, 0, 20, "FSDJump", null, 0]].map(gxRow);
      GX.carrier = {key: "9:1", missing: 0, rows: gxCarrierRows([
        ["2025-12-01T00:00:00Z", "10", "Start", 0, 0, 0, "start", null, null], ["2026-02-01T00:15:00Z", "20", "Hop One", 300, -40, 0, "jump", 301.2, 88],
        ["2026-04-01T00:15:00Z", "30", "Seen", 600, 0, 0, "seen", null, null], ["2026-06-01T00:15:00Z", "40", "Hop Two", 900, 0, 0, "jump", 300, null]])};
      data = {carrier: {name: "Blue"}, since_sale: {ts: "2026-02-15T00:00:00Z"}};
      const names = () => gxCarrierShown().map(r => r.name), r = {};
      gSettings.show = "both"; gSettings.path = "all"; r.all = names(); r.n = GX.carrier.rows.map(x => x.n);
      gSettings.path = "sale"; r.sale = names();   // from your first jump shown, with the stop it was at then
      gSettings.path = "500"; r.last = names();
      gSettings.path = "all"; r.status = gxStatusHtml().replace(/<[^>]+>/g, "");
      gSettings.show = "you"; r.off = names(); r.statusOff = gxStatusHtml();
      gSettings.show = "carrier"; r.only = [names().length, gxShowMode(), gxStatusHtml()];
      gSettings.path = "sale"; r.onlySale = gxStatusHtml(); gSettings.path = "all"; gxShowSync(); r.bar = [mEl("gShowL").hidden, mEl("gColor").disabled];
      // with no carrier path: your path whatever the setting, and no Show
      const cr = GX.carrier; GX.carrier = {key: "x", rows: [], missing: 0}; r.none = gxShowMode(); gxShowSync(); r.barNone = [mEl("gShowL").hidden, mEl("gColor").disabled];
      GX.carrier = cr; gSettings.show = "both"; gxShowSync();
      const box = document.createElement("div");
      box.innerHTML = gxPopHtml(GX.carrier.rows[1]); r.jump = box.textContent;
      box.innerHTML = gxPopHtml(GX.carrier.rows[2]); r.seen = box.textContent;
      box.innerHTML = gxPopHtml(GX.carrier.rows[0]); r.start = box.textContent;
      return JSON.stringify(r);
    } finally { [GX.rows, GX.carrier, gSettings.path, gSettings.show, data] = keep; gxShowSync(); } })()`));
  assert.deepStrictEqual([out.all, out.n], [["Start", "Hop One", "Seen", "Hop Two"], [0, 1, 0, 2]]);
  assert.deepStrictEqual(out.sale, ["Hop One", "Seen", "Hop Two"]);
  assert.deepStrictEqual(out.last, ["Start", "Hop One", "Seen", "Hop Two"]);
  assert.deepStrictEqual([out.off, out.status, out.statusOff], [[], "3 jumps since Jan 2026 · carrier 2", "3 jumps since Jan 2026"]);
  assert.deepStrictEqual([out.only, out.bar, out.none, out.barNone], [[4, "carrier", "your carrier: 2 jumps since Feb 2026"], [false, true], "you", [true, false]]);
  assert.strictEqual(out.onlySale, "your carrier: 2 jumps since Feb 2026");
  assert.ok(out.jump.includes("2026-02-01 00:15 UTC · Blue: jump 1 of 2") && out.jump.includes("40 ly below the plane") &&
            out.jump.includes("a 301.2 ly jump · 88 t of tritium") && !out.jump.includes("you discovered"), out.jump);
  assert.ok(out.seen.includes("Blue: found here, with no booking in your journals") && !out.seen.includes("ly jump"), out.seen);
  assert.ok(out.start.includes("Blue: first seen here in your journals"), out.start);
});
t("round 13 V: shortSpecies / guessName: the epithet after its genus, else the species whole", () => {
  eq(`[shortSpecies("Bacterium Aurasus", "Bacterium"), shortSpecies("Roseum Brain Tree", "Brain Trees"), shortSpecies("Bark Mound", "Bark Mounds"),
       shortSpecies("Luteolum Anemone", "Anemone"), shortSpecies(null, "Bacterium"), shortSpecies("Bacterium", "Bacterium")]`,
     ["Aurasus", "Roseum Brain Tree", "Bark Mound", "Luteolum Anemone", "", "Bacterium"]);
  eq(`[guessName("Bacterium", "Bacterium Aurasus"), guessName("Brain Trees", "Roseum Brain Tree")]`,
     ['Bacterium <span class="unk">Aurasus?</span>', '<span class="unk">Roseum Brain Tree?</span>']);
});
t("Fable round 14: every species after its genus goes through shortSpecies (the legend's \"likely Brain Tree\")", () => {
  // the legend's Unscanned row, Now, the strip, the overlay detail, History: ten places cut the first word off
  assert.ok(!/split\(" "\)\.slice\(1\)/.test(pageJs), "a species name cut at its first space");
});
t("round 13 X: the Local Map's label plate, baseline and nudge step grow with the text size", () => {
  const out = JSON.parse(ev(`(() => { const was = localStorage.getItem("textScale"), o = {};
    try { for (const v of [1, 1.5, 0.8]) { localStorage.setItem("textScale", JSON.stringify(v)); o[v] = mapLabelBox(); } }
    finally { was == null ? localStorage.removeItem("textScale") : localStorage.setItem("textScale", was); }
    return JSON.stringify(o); })()`));
  assert.deepStrictEqual(out, {
    "1": {fs: 12, ph: 15, step: 16, base: 11, mid: 8},     // as before
    "1.5": {fs: 18, ph: 21, step: 22, base: 17, mid: 11},  // was a 15 px plate and 16 px steps under 18 px text
    "0.8": {fs: 10, ph: 13, step: 14, base: 9, mid: 7}});
});
t("galaxy: the carriers' markers: which show, their plates clear of you and each other, their card", () => {
  // the plate: right, else left, below, above; inside the canvas and clear of what is taken
  eq(`gxPlateAt(100, 100, 80, 18, 800, 600, [])`, [114, 91, 194, 109]);
  eq(`gxPlateAt(100, 100, 80, 18, 800, 600, [[110, 90, 200, 110]])`, [6, 91, 86, 109]);                       // right taken: left
  eq(`gxPlateAt(100, 100, 80, 18, 800, 600, [[110, 90, 200, 110], [0, 90, 90, 110]])`, [60, 114, 140, 132]);   // both: below
  eq(`gxPlateAt(780, 100, 80, 18, 800, 600, [])`, [686, 91, 766, 109]);                                         // the right edge: left
  const out = JSON.parse(ev(`(() => { const keep = [data, GX.carrier, gSettings.show, gSettings.squadron];
    try {
      const P = GX_COLS.dark, kinds = () => gxMarkerCarriers(P).map(m => m.kind);
      data = {carrier: {name: "Blue", callsign: "XYZ-123", system: "Here", id64: 5, x: 1, y: -40, z: 2, distance: 56.8},
              squadron_carrier: {name: "Wings", system: "There", id64: 6, x: 3, y: 0, z: 4, distance: 120}};
      GX.carrier = {key: "k", missing: 0, rows: gxCarrierRows([["2026-01-01T00:00:00Z", "5", "Here", 1, -40, 2, "start", null, null]])};
      const r = {};
      gSettings.show = "both"; r.both = kinds();
      gSettings.show = "carrier"; r.only = kinds();
      gSettings.show = "you"; r.mine = kinds();   // Show is your own carrier's: the squadron's has its box
      gSettings.squadron = false; r.noSq = kinds(); gxShowSync(); r.sqBox = mEl("gSquadronL").hidden; gSettings.squadron = true;
      GX.carrier = null; r.noPath = kinds();   // no carrier path to pick from: the setting is moot
      data.carrier.decommission = {done: true}; data.squadron_carrier.x = null; r.none = kinds(); gxShowSync(); r.sqBoxNone = mEl("gSquadronL").hidden;
      data.carrier.decommission = null; data.carrier.planned = {system: "Far", departure: new Date(Date.now() + 900000).toISOString()};
      const box = document.createElement("div");
      box.innerHTML = gxPopHtml({marker: "fc", c: data.carrier, name: "Here", id: "5"}); r.fc = box.textContent;
      box.innerHTML = gxPopHtml({marker: "sc", c: data.squadron_carrier, name: "There", id: "6"}); r.sc = box.textContent;
      return JSON.stringify(r);
    } finally { [data, GX.carrier, gSettings.show, gSettings.squadron] = keep; gxShowSync(); } })()`));
  assert.deepStrictEqual([out.both, out.only, out.mine, out.noSq, out.noPath, out.none], [["fc", "sc"], ["fc", "sc"], ["sc"], [], ["fc", "sc"], []]);
  assert.deepStrictEqual([out.sqBox, out.sqBoxNone], [false, true]);   // the box only with a squadron carrier to mark
  assert.ok(out.fc.startsWith("BlueXYZ-123 · your fleet carrierHere56.8 ly from you · 40 ly below the plane") && /departs in 1[45]:\d\d/.test(out.fc), out.fc);
  assert.ok(out.sc.startsWith("Wingsyour squadron's carrierThere120 ly from you · on the plane"), out.sc);
});
t("sampleValueHtml: a Samples row's value, by code else name, with the first-footfall ×5; none unknown", () => {
  const body = JSON.stringify({value_parts: {bio_factor: 5}, organics: [{code: "$Codex_Ent_Frutexa_01_Name;", species: "Frutexa Acus", value: 7774700},
    {species: "Stratum Paleas", value: 1362000}, {code: "$X;", species: "Tussock Albata", value: null}]});
  const txt = js => { const d = w.document.createElement("div"); d.innerHTML = ev(js); return d.textContent; };
  assert.deepStrictEqual([
    txt(`sampleValueHtml({code: "$Codex_Ent_Frutexa_01_Name;", species: "Frutexa Acus"}, ${body})`),
    txt(`sampleValueHtml({species: "Stratum Paleas"}, ${body})`),                       // no code: by its name
    txt(`sampleValueHtml({code: "$X;", species: "Tussock Albata"}, ${body})`),         // no value known
    txt(`sampleValueHtml({code: "$Other;", species: "Frutexa Acus"}, ${body})`),       // a code is matched by code only
    txt(`sampleValueHtml({species: "Stratum Paleas"}, null)`)],                         // no body data
    [" · 38.9M", " · 6.8M", "", "", ""]);
  eq(`sampleValueHtml({species: "Stratum Paleas"}, {organics: [{species: "Stratum Paleas", value: 1362000}]})`, ` <span class="unk lg-nw"><span class="lg-sep">· </span>1.4M</span>`);
});
t("leaving a body and species complete: with a species minimum, what is left must also reach the body minimum", () => {
  const out = JSON.parse(ev(`(() => { const keep = [bioSpeciesMinCfg, bioMinCfg, bioFootfallCounts, codexNewCounts], o = {};
    const bac = {genus: "Bacterium", value: 1000000}, tus = {genus: "Tussock", value: 1800000};
    const m = (untouched, more) => ({body: "2 c", species: "Tubus Compagibus", partial: {}, untouched, unidentified: 0, touched: true, factor: 5, ...more});
    const said = x => [leftBodyText(x), bioLeftText(x), bioDoneKey(x)];
    try {
      bioMinCfg = 10000000; bioSpeciesMinCfg = 2000000; bioFootfallCounts = () => true; codexNewCounts = () => true;
      o.alone = said(m([bac]));                                   // 5.0M: over 2M, under 10M (the author's 2 c)
      o.together = said(m([bac, tus]));                           // 5.0M + 9.0M reach it
      o.run = said(m([bac], {partial: {Frutexa: 1}}));            // a run under way: you would go back anyway
      o.codex = said(m([{...bac, codex_new: true}]));
      o.unpriced = said(m([bac, {genus: "Fungoida", value: null}]));
      o.unidentified = said(m([bac], {unidentified: 1}));
      return JSON.stringify(o);
    } finally { [bioSpeciesMinCfg, bioMinCfg, bioFootfallCounts, codexNewCounts] = keep; } })()`));
  assert.deepStrictEqual(out, {
    alone: ["", "only 1 small one", "bio_done_enough"],
    together: ["Bacterium untouched, up to 5.0M, and Tussock untouched, up to 9.0M", "Bacterium and Tussock", "bio_done_more"],
    run: ["Frutexa 1 of 3, and Bacterium untouched, up to 5.0M", "Frutexa and Bacterium", "bio_done_more"],
    codex: ["Bacterium untouched, up to 5.0M", "Bacterium", "bio_done_more"],
    unpriced: ["Fungoida untouched", "Fungoida, plus 1 small one", "bio_done_more"],
    unidentified: ["1 signal not identified", "1 more signal not identified, plus 1 small one", "bio_done_more"],
  });
});
t("Here's violet bio highlight follows Count first footfall; the green one never does", () => {
  const out = JSON.parse(ev(`(() => { const keep = bioFootfallCounts;
    const b = (v, f) => ({base_value: 400000, bio_potential: v, organics: [], value_parts: {bio_factor: f}});
    const all = () => [b(7774700, 5), b(7774700, 1), b(12000000, 1), b(1000000, 5)].map(x => hotClasses(x));
    try { bioFootfallCounts = () => false; const off = all(); bioFootfallCounts = () => true; return JSON.stringify([off, all()]); }
    finally { bioFootfallCounts = keep; } })()`));
  assert.deepStrictEqual(out, [["", "", " biohot", ""], [" biohot", "", " biohot", ""]]);
});
t("issue #34: Count first footfall judges both bio levels with a body's ×5, the values shown stay bonus-free", () => {
  const out = JSON.parse(ev(`(() => { const keep = [bioSpeciesMinCfg, bioMinCfg, bioFootfallCounts, data && data.defaults], o = {};
    const txt = h => { const d = document.createElement("div"); d.innerHTML = h; return d.textContent; };
    // a 7.78M Frutexa on a 👣×5 body (38.9M) and on a ×1 one, a 10M bio minimum (Zafford's example)
    const fx = (body, factor) => ({body, signals: 1, genera: ["Frutexa"], partial: {}, potential: 7774700, factor,
                                   left: [{genus: "Frutexa", value: 7774700}]});
    const l = {bio_pending: [fx("F 1", 5), fx("F 2", 1)], unmapped: []};
    const m = f => ({body: "F 1", partial: {}, untouched: [{genus: "Frutexa", value: 7774700}], unidentified: 0, touched: true, factor: f});
    const row = {maps: [], bio: [{body: "1", genera: ["Frutexa"], value: 7774700, factor: 5, left: [{genus: "Frutexa", value: 7774700}]},
                                 {body: "2", genera: ["Frutexa"], value: 7774700, factor: 1, left: [{genus: "Frutexa", value: 7774700}]}]};
    const all = () => [worthLeavingFor(l).bio_pending.map(b => b.body), bioDoneKey(m(5)), bioLeftText(m(5)),
                       leftWorth(row).bio.map(b => b.body), leftWorth(row).worth];
    try {
      bioMinCfg = 10000000; bioSpeciesMinCfg = null; if (data) data.defaults = {};
      o.default = bioFootfallCounts();
      o.off = all();
      bioFootfallCounts = () => true;
      o.on = all();
      o.value = worthLeavingFor(l).bio_pending[0].potential;
      bioMinCfg = 1; bioSpeciesMinCfg = 10000000;                     // the per-species minimum
      o.speciesOn = [worthLeavingFor(l).bio_pending.map(b => b.body), speciesIsSmall(7774700, false, 5), speciesIsSmall(7774700, false, 1),
                     txt(sampleValueHtml({species: "Frutexa Acus"}, {value_parts: {bio_factor: 5}, organics: [{species: "Frutexa Acus", value: 7774700}]}))];
      bioFootfallCounts = keep[2];
      o.speciesOff = [worthLeavingFor(l).bio_pending.map(b => b.body), speciesIsSmall(7774700, false, 5)];
      const had = data; data = {...(data || {}), defaults: {bio_min_footfall: true}};   // the config's default, nothing set here
      o.cfg = bioFootfallCounts(); data = had;
      o.shared = SHARED_LEVELS.includes("bioFootfallCounts") && SETTINGS_KEYS.includes("bioFootfallCounts");
      return JSON.stringify(o);
    } finally { [bioSpeciesMinCfg, bioMinCfg, bioFootfallCounts] = keep; if (data) data.defaults = keep[3]; } })()`));
  assert.deepStrictEqual(out, {
    default: false,
    off: [[], "bio_done_enough", "only 1 small one", [], 0],          // judged bonus-free, as before
    on: [["F 1"], "bio_done_more", "Frutexa", ["1"], 7774700],         // 38.9M with the ×5; the worth shown stays 7.8M
    value: 7774700,
    speciesOn: [["F 1"], false, true, " · 38.9M"],                    // not "small" on the ×5 body
    speciesOff: [[], true],
    cfg: true, shared: true});
});
t("issue #34: the In progress elsewhere reminder at 1 of 3 counts a body's ×5 only with Count first footfall on", () => {
  const out = JSON.parse(ev(`(() => { const keep = [bioSpeciesMinCfg, bioMinCfg, bioFootfallCounts], o = {};
    // a 2M species, 1 of 3, on a 👣×5 body (10M with it), a 5M species level; the server sends the value bonus-free
    const e = (samples, factor) => ({species: "Bacterium Nebulus", samples, body: "4", system: null, value: 2000000, factor});
    try {
      bioMinCfg = 1; bioSpeciesMinCfg = 5000000;
      bioFootfallCounts = () => false;
      o.off = [!!elsewhereText(e(1, 5)), !!elsewhereText(e(2, 5))];
      bioFootfallCounts = () => true;
      o.on = [!!elsewhereText(e(1, 5)), !!elsewhereText(e(1, 1)), !!elsewhereText(e(2, 1))];
      return JSON.stringify(o);
    } finally { [bioSpeciesMinCfg, bioMinCfg, bioFootfallCounts] = keep; } })()`));
  assert.deepStrictEqual(out, {
    off: [false, true],        // 2M under 5M, bonus-free as every other level; 2 of 3 always shows
    on: [true, false, true]});  // 10M with the ×5; a ×1 body stays 2M
});
t("speciesSmallHtml: \"small\" under the per-species minimum (bonus-free), none when off or new to your codex", () => {
  const out = JSON.parse(ev(`(() => { const keep = [bioSpeciesMinCfg, data && data.defaults, codexNewCounts];
    const txt = h => { const d = document.createElement("div"); d.innerHTML = h; return d.textContent; };
    try {
      bioSpeciesMinCfg = null; if (data) data.defaults = {};
      const r = {off: speciesSmallHtml(1000000)};
      bioSpeciesMinCfg = 2000000; codexNewCounts = () => true;
      r.under = speciesSmallHtml(1362000); r.at = speciesSmallHtml(2000000); r.unknown = speciesSmallHtml(null);
      r.codex = speciesSmallHtml(1362000, true);
      r.is = [speciesIsSmall(1362000), speciesIsSmall(2000000), speciesIsSmall(0), speciesIsSmall(1362000, true)];
      codexNewCounts = () => false; r.codexOff = txt(speciesSmallHtml(1362000, true));
      // on a Samples row: the value with the ×5 shown, judged bonus-free (1.4M ×5 = 6.8M is still under 2M as 1.4M)
      r.row = txt(sampleValueHtml({species: "Stratum Paleas"}, {value_parts: {bio_factor: 5}, organics: [{species: "Stratum Paleas", value: 1362000}]}));
      r.big = txt(sampleValueHtml({species: "Frutexa Acus"}, {organics: [{species: "Frutexa Acus", value: 7774700}]}));
      return JSON.stringify(r);
    } finally { [bioSpeciesMinCfg] = keep; if (data) data.defaults = keep[1]; codexNewCounts = keep[2]; } })()`));
  assert.strictEqual(out.off, "");
  assert.ok(/>small<\/span>/.test(out.under) && /under your 2.0M per-species minimum/.test(out.under), out.under);
  assert.deepStrictEqual([out.at, out.unknown, out.codex, out.codexOff], ["", "", "", " small"]);
  assert.deepStrictEqual(out.is, [true, false, false, false]);
  assert.deepStrictEqual([out.row, out.big], [" · 6.8M small", " · 7.8M"]);
});
t("legendCodexHtml: a legend species' 📖 from this body (💰 / ✦), else the guess's ✦ / ✪ while new, else nothing", () => {
  const out = JSON.parse(ev(`(() => {
    const txt = h => { const d = document.createElement("div"); d.innerHTML = h; return d.textContent; };
    const body = {codex: [{name: "Frutexa Acus - Grey", new: true}, {name: "Stratum Paleas - Teal", voucher: 50000}, {name: "Bacterium Volu - Gold"}]};
    return JSON.stringify([
      txt(legendCodexHtml(body, {species: "Frutexa Acus", variant: "Frutexa Acus - Grey"})),
      txt(legendCodexHtml(body, {species: "Stratum Paleas"})),                                   // no colour: by the species
      txt(legendCodexHtml(body, {species: "Bacterium Volu", variant: "Bacterium Volu - Red"})),  // another colour logged here
      txt(legendCodexHtml(body, {species: "Tussock Albata"}, {best: "Tussock Albata", codex_new: true, variants: ["Tussock Albata - Emerald"]}, "Inner Orion Spur")),
      txt(legendCodexHtml(body, {species: "Tussock Albata"}, {best: "Tussock Albata", codex_galaxy_new: true, variants: []})),
      legendCodexHtml(body, {species: "Tussock Albata"}, {best: "Tussock Albata", variants: []}),
      legendCodexHtml(null, {species: "Frutexa Acus"}), legendCodexHtml(body, null)]); })()`));
  assert.deepStrictEqual(out, [" 📖✦", " 📖💰", " 📖", " ✦ Emerald", " ✪", "", "", ""]);
});
t("a reload on Map > Galaxy loads the whole page (review round 13 A: drawGalaxy ran before `const RG`, page.js stopped)", () => {
  const {loadPage} = require("./page_load");
  for (const st of [{view: "map", mapMode: "galaxy"}, {view: "map", mapMode: "nearby"}, {tabletView: "map", mapMode: "galaxy"}]) {
    const p = loadPage(fs.readFileSync(optsFile, "utf8"), mods, st);
    // the last top-level statements ran: RG declared, the poll started (its request pending)
    const ran = p.w.eval("typeof RG === 'object' && typeof RAIL_STATE_WORDS === 'object'");
    assert.deepStrictEqual([p.errors, ran, p.w.eval("view"), p.w.eval("mapMode")], [[], true, st.view || "near", st.mapMode], JSON.stringify(st));
    p.w.close();
  }
});
t("lgDt: a legend row's details in their own span (the tablet's second line); `lead` marks a leading \"· \" to drop", () => {
  const out = JSON.parse(ev(`JSON.stringify([lgDt(""), lgDt(" 1/3"), lgDt(" x", true),
    sampleValueHtml({species: "A"}, {organics: [{species: "A", value: 1000000}]})])`));
  assert.deepStrictEqual(out.slice(0, 3), ["", '<span class="lg-dt"> 1/3</span>', '<span class="lg-dt lead"> x</span>']);
  assert.ok(/^ <span class="unk lg-nw"><span class="lg-sep">· <\/span>1\.0M<\/span>/.test(out[3]), out[3]);
});
later.push(["the strip's reference system: found first, the game's spelling saved; blank is Sol; a miss says why", async () => {
  const out = JSON.parse(await ev(`(async () => { const api = apiJson, rend = renderOverlay, posts = []; renderOverlay = () => {};
    apiJson = async (u, o) => { if (String(u).startsWith("api/find")) return /nowhere/.test(u) ? {error: "No system called nowhere"} : {name: "Beagle Point"};
      posts.push(JSON.parse(o.body)); return {}; };
    try { await ovRefSet(" beagle point "); await ovRefSet("  "); await ovRefSet("nowhere"); return JSON.stringify([posts, overlayNote]); }
    finally { apiJson = api; renderOverlay = rend; overlayNote = ""; } })()`));
  assert.deepStrictEqual(out, [[{strip_reference: "Beagle Point"}, {strip_reference: ""}], "No system called nowhere"]);
  const html = ev(`overlayHtml({enabled: true, theme: "default", text_size: "normal", panels: {}, analysis_only: [], hide_docked: [], hide_on_foot: [], layout: {}, strip_reference: "Beagle Point", strip_reference_known: false})`);
  assert.ok(/data-ovref[^>]*value="Beagle Point"/.test(html) && /not found: the strip says Sol/.test(html), html.slice(0, 300));
}]);
later.push(["round 13 H, P: Galaxy asks again for the rows still without a verdict when the newest arrival's comes, and on a confirmed carrier jump", async () => {
  const out = JSON.parse(await ev(`(async () => {
    const was = {data, view, api: apiJson, rows: GX.rows, key: GX.key, carrier: GX.carrier}, asked = [], o = {};
    const row = (ts, id, kind, verdict) => [ts, id, "S" + id, 0, 0, 0, kind, verdict, 0];
    try {
      view = "now";
      data = {position: {id: "3", id64: 3}, carrier: {moved_ts: "2026-01-01T00:00:00Z", assumed: true},
              streak: {arrivals: [{id: "3", verdict: null}]}};
      GX.rows = [row("2026-01-01T00:01:00Z", "1", "Location", null), row("2026-01-01T00:02:00Z", "2", "FSDJump", "new"),
                 row("2026-01-01T00:03:00Z", "3", "FSDJump", null)].map(gxRow);
      GX.key = gxKey(); GX.carrier = null;
      apiJson = async u => { asked.push(String(u)); return {from: 2, reset: false, rows: [row("2026-01-01T00:03:00Z", "3", "FSDJump", "new")], carrier: null}; };
      await loadGalaxy(); o.same = asked.length;                       // nothing changed: not asked
      data.streak.arrivals[0].verdict = "new";                         // its star's scan
      await loadGalaxy();
      o.asked = asked[0] ? asked[0].replace(/&ckey=.*/, "") : null;
      o.rows = GX.rows.map(r => [r.id, r.verdict, r.i]);
      data.carrier.assumed = false;                                    // the login's CarrierLocation confirms the jump
      await loadGalaxy(); o.again = asked.length;
      o.have = [gxHave(null), gxHave([]), gxHave(Array.from({length: 8}, (_, i) => ({verdict: null})))];
      return JSON.stringify(o);
    } finally { data = was.data; view = was.view; apiJson = was.api; GX.rows = was.rows; GX.key = was.key; GX.carrier = was.carrier; } })()`));
  assert.deepStrictEqual(out, {same: 0, asked: "api/map/galaxy?have=2&last=2026-01-01T00%3A02%3A00Z",
    rows: [["1", null, 0], ["2", "new", 1], ["3", "new", 2]], again: 2, have: [0, 0, 3]});   // at most GX_RECHECK rows again
}]);
t("round 13 K, L: Nearby with no data clears Galaxy's picture; a leg cut at the near limit, not dropped", () => {
  const out = JSON.parse(ev(`(() => { const o = {}, was = {view, mapMode, data: M.data, drawMap, legend: M.legend, fetch: window.fetch, rg: RG.data};
    try {
      view = "map";
      // K: Nearby with no answer yet: the legend Galaxy left is emptied
      mapMode = "nearby"; M.data = null; M.legend = "x"; mEl("mLegend").innerHTML = "<span>Galaxy's legend</span>";
      drawMap(); o.legend = [mEl("mLegend").innerHTML, M.legend];
      // L: zoomed right in, a leg whose far end is behind the eye's near limit
      const cam = {t: [0, 0, 0], yaw: 0, pitch: 0, zoom: 3000, panX: 0, panY: 0}, K = gxCamera(cam, 1200, 700);
      const a = {x: 0, y: 0, z: 0}, b = {x: 0, y: 0, z: -3 * K.D}, c = {x: 0, y: 0, z: -4 * K.D};
      const qa = gxProj(cam, K, a.x, a.y, a.z), qb = gxProj(cam, K, b.x, b.y, b.z), seg = gxSeg(cam, K, a, b);
      o.L = [qa.ok, qb.ok, !!seg, seg && seg[0].sx === qa.sx && seg[0].sy === qa.sy, seg && seg[1].ok && Number.isFinite(seg[1].sx), gxSeg(cam, K, b, c), gxSeg(cam, K, a, a).length];
      return JSON.stringify(o);
    } finally { view = was.view; mapMode = was.mapMode; M.data = was.data; drawMap = was.drawMap; M.legend = was.legend; RG.data = was.rg; } })()`));
  // L: a in front, b behind: the leg runs from a to where it crosses the limit (was dropped); both behind: none
  assert.deepStrictEqual(out, {legend: ["", ""], L: [true, false, true, true, true, null, 2]});
});
later.push(["round 13 J: the regions' answer redraws the Map in Galaxy mode (it drew the path with no plane till something else redrew)", async () => {
  const out = JSON.parse(await ev(`(async () => {
    const was = {view, mapMode, drawMap, fetch: window.fetch, set: hwyRegionsSet, hwy: drawHwyMap, cl: clDrawMap, rg: {...RG}};
    let draws = 0;
    try {
      view = "map"; mapMode = "galaxy"; Object.assign(RG, {data: null, loading: false, gone: false, failedAt: 0});
      drawMap = () => { draws++; }; hwyRegionsSet = d => { RG.data = d; }; drawHwyMap = () => {}; clDrawMap = () => {};
      window.fetch = async () => ({status: 200, json: async () => ({rows: [[1]], size: 1})});
      await loadRegions();
      return JSON.stringify({draws, loaded: !!RG.data});
    } finally { view = was.view; mapMode = was.mapMode; drawMap = was.drawMap; window.fetch = was.fetch; hwyRegionsSet = was.set;
                drawHwyMap = was.hwy; clDrawMap = was.cl; Object.assign(RG, was.rg); } })()`));
  assert.deepStrictEqual(out, {draws: 1, loaded: true});
}]);
later.push(["round 13 S: the body's data landing redraws the surface map (its legend reads it), not only the strip", async () => {
  const out = JSON.parse(await ev(`(async () => {
    const was = {view, data, api: apiJson, rs: renderSurface, rn: renderNow, rob: renderOnBody, obData, obKey}, calls = [];
    try {
      view = "here"; data = {scan_version: 7, on_body: {system: "5"}}; obKey = null;
      apiJson = async () => ({bodies: []}); renderSurface = () => calls.push("surface"); renderNow = () => calls.push("now");
      renderOnBody = () => calls.push("strip");
      await loadOnBody();
      view = "now"; obKey = null; await loadOnBody();
      apiJson = async () => ({error: "down"}); obKey = null; await loadOnBody();   // an error: the strip only
      return JSON.stringify(calls);
    } finally { view = was.view; data = was.data; apiJson = was.api; renderSurface = was.rs; renderNow = was.rn;
                renderOnBody = was.rob; obData = was.obData; obKey = was.obKey; } })()`));
  assert.deepStrictEqual(out, ["strip", "surface", "strip", "now", "strip"]);
}]);
// ---- review 2026-12-23, batch 6: the uploads ----
t("The flight log import: each commander once, Remove always there when done (#42)", () => {
  const html = (progress, more = {}) => ev(`importHtml(${JSON.stringify({edsm: {accounts: ["A", "B"].map(c => ({commander: c, set: true})),
    import: Object.assign({progress, counted: null, stored: 0, gap_s: 10}, more)}})})`);
  const done = html({state: "done", commander: "A", imported: ["A"]});
  assert.ok(/data-imact="remove"/.test(done) && /nothing from before your journals/.test(done), done);
  assert.deepStrictEqual([...done.matchAll(/<option[^>]*>(\w+)/g)].map(m => m[1]), ["B"]);
  assert.ok(/>Import</.test(done));
  const both = html({state: "done", commander: "B", imported: ["A", "B"]}, {stored: 3});
  assert.ok(!/<select|save an EDSM key/.test(both) && (both.match(/data-imact="remove"/g) || []).length === 1, both);
  assert.ok(!/<select|data-imact="remove"/.test(html({state: "running", commander: "A"})));
});
t("The flight log import: the commander picked outlives a redraw, an open list is not redrawn (#123)", () => {
  eq(`(() => { const d = data, box = document.getElementById("uploadsBox"), keep = [IM.commander, uploadsDrawn, box.innerHTML];
    try {
      const up = n => ({edsm: {available: true, sent_24h: n, accounts: ["A", "B"].map(c => ({commander: c, set: true})), import: {progress: null, stored: 0}}});
      const sel = () => box.querySelector("[data-im=commander]");
      IM.commander = ""; data = {uploads: up(1)}; uploadsDrawn = ""; renderUploads();
      sel().value = "B"; sel().dispatchEvent(new Event("input", {bubbles: true}));
      data = {uploads: up(2)}; renderUploads(); const kept = sel().value;
      const was = sel(); was.focus(); data = {uploads: up(3)}; renderUploads(); const held = sel() === was;
      uploadsLetGo(); renderUploads(); return [kept, held, sel() !== was];
    } finally { data = d; [IM.commander, uploadsDrawn] = keep; box.innerHTML = keep[2]; } })()`, ["B", true, true]);
});
// ---- review 2026-12-23, batch 8: Here, Now, Nearby and the maps ----
// a snippet with the page's `data` (and what else it names) put back after it
const kept = (names, body) => ev(`(() => { const keep = [${names}]; try { ${body} } finally { [${names}] = keep; } })()`);
t("parsePinCoords: a comma between whole degrees, hemispheres written out (#75)", () => {
  for (const [s, lat, lon] of [["-12,45.67", -12, 45.67], ["10,20", 10, 20], ["12,5, 45,25", 12.5, 45.25], ["12.34 South, 45.67 West", -12.34, -45.67],
                               ["South 12.34 West 45.67", -12.34, -45.67], ["45.67° east 12.34° north", 12.34, 45.67], ["12.5,-3.25", 12.5, -3.25],
                               ["12,5 / 45.25", 12.5, 45.25], ["12.34 S, 45.67 E on 3 a", -12.34, 45.67]])
    eq(`parsePinCoords(${JSON.stringify(s)})`, {lat, lon});
});
t("surfLocal: the server's great-circle distance and bearing (#74)", () => {
  const go = (lat, lon, la, lo, radius) => { const r = ev(`surfLocal({lat: ${lat}, lon: ${lon}, radius: ${radius}}, ${la}, ${lo})`); return [Math.round(r.dist / 100) / 10, Math.round(r.brg)]; };
  assert.deepStrictEqual(go(80, 0, 82, 20, 300000), [19.3, 48]);
  assert.deepStrictEqual(go(45, 179, 50, -173, 300000), [38.5, 44]);
  const near = ev(`surfLocal({lat: 10, lon: 20, radius: 1e6}, 10.01, 20)`);
  assert.ok(Math.abs(near.north - 174.5) < .1 && Math.abs(near.east) < 1e-6, JSON.stringify(near));
});
t("destVerdict: a body you skipped, one only someone else mapped, are not under your threshold (#73)", () => {
  const go = (l, skip) => kept("data", `data = {plan_skip: {id64: "7", bodies: ${JSON.stringify(skip)}}};
    return destVerdict(null, Object.assign({id64: "7"}, ${JSON.stringify(l)}), [], {name: "1 a", type: "Planet"}).v;`);
  assert.deepStrictEqual([go({bio_pending: [{body: "1 a"}]}, ["1 a"]), go({bio_pending: [{body: "1 a"}]}, []), go({unmapped: [{body: "1 a", mapped_before: true}]}, []),
    go({unmapped: [{body: "1 a"}]}, []), go({}, ["1 a"])], ["skipped", "under", "mapped", "under", "none"]);
  assert.match(ev(`destSpoken({name: "1 a", type: "Planet"}, {it: null, v: "skipped"})`), /you skipped it/);
});
t("Now's arrival card is timed on this device's clock (#71)", () => {
  kept("data", `const old = new Date(Date.now() - 300000).toISOString();   // the PC's clock is five minutes behind
    data = {position: {id: "7"}, arrival: {id64: "7", ts: old, undiscovered: true, age_s: 2}, docking: null}; takeAge(data.arrival);
    window.__a = nowHeadline(null, {}); data = {position: {id: "7"}, arrival: null, docking: {ts: old, words: "no", age_s: 30}}; takeAge(data.docking); window.__b = nowHeadline(null, {});`);
  assert.match(ev("__a"), /Undiscovered/); assert.match(ev("__b"), /Docking denied/);
});
t("Now on a body: a species under your minimum is not the job (#72)", () => {
  const go = genera => { kept("data, obData, bioSpeciesMinCfg", `bioSpeciesMinCfg = 2e6; data = {sampling: null, pins: null, surface: null, levels: null};
    obData = {bodies: [{name: "1 a", bio: ${genera.length}, genera: ${JSON.stringify(genera.map(g => g.genus))}, organics: [], bio_guess: ${JSON.stringify(genera)}}]};
    window.__n = nowBodyNext({body: "1 a"});`); return ev("__n").replace(/<[^>]+>/g, " ").replace(/\s+/g, " "); };
  const small = {genus: "Bacterium", best: "Bacterium Cerbrus", species: ["Bacterium Cerbrus"], value: 1.69e6}, big = {genus: "Stratum", best: "Stratum Tectonicas", species: ["Stratum Tectonicas"], value: 19e6};
  assert.match(go([small, big]), /Stratum 0\/3 .*Tectonicas/);
  const one = go([small]);
  assert.match(one, /nothing worth sampling left on this body/); assert.match(one, /small/);
  assert.match(go([Object.assign({}, small, {codex_new: true}), big]), /Bacterium 0\/3/);
});
t("The legend's pin button goes to the pin already there (#77)", () => {
  const go = pins => kept("data, pinsPost", `const sent = []; pinsPost = b => sent.push([b.action, b.id ?? null]);
    data = {position: {id: "7", name: "Sys"}, pins: {here: {body: "Sys 1 a", pins: ${JSON.stringify(pins)}}}};
    const b = document.createElement("button"); b.dataset.pingo = "1.5,2.5"; b.dataset.pinname = "Site U1"; pinLegendClick({target: b, preventDefault() {}}); return JSON.stringify(sent);`);
  assert.deepStrictEqual([go([{id: 4, lat: 1.50001, lon: 2.5}]), go([{id: 4, lat: 1.6, lon: 2.5}])], ['[["activate",4]]', '[["add",null]]']);
});
t("Here: the system you jumped into is no longer \"viewing\" (#87), a found one's distance follows you (#88)", () => {
  const sys = id => ({id64: id, name: "S" + id, bodies: [], leaving: null, value_now: 0, value_max: 0});
  const go = (at, v, x = 0) => { kept("data, view, pinnedSystem, hereData, hereKey", `hereKey = "x"; view = "${v}"; data = {position: {id: "${at}", x: ${x}, y: 0, z: 0}, systems: [], bookmarks: [], scan_version: 0};
    pinnedSystem = "222"; hereData = ${JSON.stringify(sys("222"))}; foundSys["222"] = {id: "222", x: 300, y: 0, z: 0, distance: 300};
    renderHere(); window.__h = document.getElementById("hereHead").textContent; window.__l = document.getElementById("hereLeaving").textContent;`); return [ev("__h"), ev("__l")]; };
  assert.match(go("111", "here")[0], /viewing.*300\.00 ly away/); assert.match(go("111", "here", 250)[0], /50\.00 ly away/);
  const [h, l] = go("222", "near");
  assert.ok(!/viewing|ly away/.test(h) && /Nothing of yours scanned/.test(l), h + l);
  assert.match(String(ev("render")), /pinnedSystem === posId\(\)/);
});
t("Bookmarks: one removed loses its sweep tick, the button names the ticked (#89)", () => eq(`(() => { const keep = [[...SW.names], SW.bms, data];
  try { const b = (id, name) => ({id, name, distance: 1, created: "", note: ""}); SW.names.clear(); SW.names.add("One"); SW.names.add("Two"); SW.names.add("Left");
    data = {systems: [], bookmarks: []};
    renderBookmarks({1: b("1", "One"), 2: b("2", "Two")}); renderBookmarks({2: b("2", "Two")});
    return [[...SW.names], document.querySelector(".swbtn").title.split("\\n").slice(1)];
  } finally { SW.names.clear(); keep[0].forEach(n => SW.names.add(n)); [, SW.bms, data] = keep; drawSweep(); } })()`, [["Two", "Left"], ["Two", "Left"]]));
later.push(["The body panel drawn again keeps a half-typed pin and the opened list (#90)", async () => {
  const got = JSON.parse(await ev(`(async () => { const keep = [data, bodyData, selectedBody, selectedSystem, apiJson, hereData], panel = document.getElementById("bodyPanel"), html = panel.innerHTML;
    try { data = {position: {id: "7"}, systems: [], pins: null}; hereData = null; selectedBody = "1 a"; selectedSystem = "7"; bodyData = null; let bio = 1, draws = 0;
      const answer = () => ({id64: "7", full_name: "Sys 1 a", name: "1 a", system: "Sys", own: {PlanetClass: "Icy body", ReserveLevel: "PristineResources"}, spansh: null,
        row: {name: "1 a", type: "Planet", bio, genera: ["Stratum"], organics: [], bio_guess: [], ruled_out: [{genus: "Tussock", why: "too cold"}]}, rings: []});
      apiJson = async () => answer();
      await reloadBody(); const i = () => panel.querySelector("input[data-pinin]"), why = () => panel.querySelector("details.ruledout");
      const o = {reserves: /Reserves\\s*Pristine(?!Res)/.test(panel.textContent)};
      i().value = "12.3"; why().open = true; const el = i();
      await reloadBody(); o.same = i() === el;
      data.codex_types = {"Orion Spur": ["x"]}; await reloadBody(); o.codex = i() !== el;
      bio = 2; await reloadBody(); o.drawn = i() !== el; o.kept = [i().value, why().open];
      return JSON.stringify(o);
    } finally { [data, bodyData, selectedBody, selectedSystem, apiJson, hereData] = keep; panel.innerHTML = html; } })()`));
  assert.deepStrictEqual(got, {reserves: true, same: true, codex: true, drawn: true, kept: ["12.3", true]});
}]);
later.push(["Boxel and the route pane: asked only while Nearby shows (#91), a failed ask is made again (#86)", async () => {
  const got = JSON.parse(await ev(`(async () => { const keep = [data, view, fetch, boxelKey, boxelNearKey, boxelGridKey, RT.key, boxelData, drawBoxel, drawRouteList], asked = [], o = {};
    try { store.set("nearMode", "boxel"); store.set("routePane", true); drawBoxel = drawRouteList = () => {}; let up = false;
      data = {position: {id: "7"}, boxel: {key: "k"}, route_lists: {key: "r", choices: [{id: "game"}]}, bookmarks: [], systems: []};
      boxelKey = boxelNearKey = boxelGridKey = RT.key = null;
      fetch = async u => { asked.push(String(u).split("?")[0]); if (!up) throw new Error("down"); return {ok: true, json: async () => ({})}; };
      const go = async v => { view = v; asked.length = 0; renderBoxelMode(); renderRoutePane(); await new Promise(r => setTimeout(r, 20)); return asked.length; };
      o.now = await go("now"); o.near = await go("near"); up = true; o.again = await go("near"); o.done = await go("near");
      return JSON.stringify(o);
    } finally { store.set("nearMode", "standard"); store.set("routePane", false); [data, view, fetch, boxelKey, boxelNearKey, boxelGridKey, RT.key, boxelData, drawBoxel, drawRouteList] = keep; } })()`));
  assert.deepStrictEqual(got, {now: 0, near: 4, again: 4, done: 0});
}]);
later.push(["The maps: one retry at a time (#101), Galaxy asks again after a failure (#100)", async () => {
  const got = JSON.parse(await ev(`(async () => { const keep = [data, view, apiJson, setTimeout, clearTimeout, drawMap, gxKey, GX.rows, GX.key, GX.failedAt, M.key, M.data], o = {}, waiting = new Set(); let n = 0;
    try { data = {position: {id: "7", x: 0, y: 0, z: 0}}; drawMap = () => {}; store.set("mapMode", "nearby");
      setTimeout = (f, ms) => { if (ms === 30000) { waiting.add(++n); return n; } return keep[3](f, ms); }; clearTimeout = h => { waiting.delete(h); };
      apiJson = async () => ({points: [], radius: 50, partial: true});
      for (let i = 0; i < 3; i++) { M.key = null; await loadMap(); }
      o.retries = waiting.size;
      let asked = 0; apiJson = async () => { asked++; return {error: "x"}; }; gxKey = () => "k"; GX.rows = []; GX.key = "k"; GX.failedAt = Date.now() - 31000;
      await loadGalaxy(); await loadGalaxy(); o.galaxy = asked;
      return JSON.stringify(o);
    } finally { [data, view, apiJson, setTimeout, clearTimeout, drawMap, gxKey, GX.rows, GX.key, GX.failedAt, M.key, M.data] = keep; } })()`));
  assert.deepStrictEqual(got, {retries: 1, galaxy: 1});
}]);
t("Now: a double click on a control does not leave it (#76); the stacked layout's hint has its id (#136)", () => {
  eq(`(() => { const keep = [view, viewBeforeNow, render]; let left = 0;
    try { render = () => { left++; }; const v = document.getElementById("nowView"), out = [];
      for (const h of ["<button>Auto</button>", "<label>x</label>", "<p>empty</p>"]) { view = "now"; left = 0; const d = document.createElement("div"); d.innerHTML = h; v.appendChild(d);
        d.firstChild.dispatchEvent(new MouseEvent("dblclick", {bubbles: true})); out.push(left); d.remove(); }
      return [out, !!document.getElementById("ovHint")];
    } finally { [view, viewBeforeNow, render] = keep; saveView(); } })()`, [[0, 0, 1], true]);
});
// ---- review 2026-12-23, batch 9: the other tabs, Settings, the tablet ----
t("Left behind: a run under way keeps its worth with a per-species minimum (#92)", () => {
  const r = {maps: [], bio: [{body: "A 1", value: 20e6, genera: ["Bacterium", "Stratum"], started: ["Stratum"], left: [{genus: "Bacterium", value: 1e6}]}]};
  kept("bioSpeciesMinCfg, data", `data = {levels: null}; bioSpeciesMinCfg = 2e6; window.__w = leftWorth(${JSON.stringify(r)});`);
  assert.deepStrictEqual([ev("__w.worth"), ev("__w.bio[0].value")], [19e6, 19e6]);
});
t("A checklist region with nothing reported shows no empty figure (#94)", () => {
  const keep = ev("[CL.data, CL.open]"); w.__k = keep;
  ev(`CL.open = null; CL.data = {kind: "phen", region: 13, here: 13, region_name: "Izanami", completion_all: null, regions: [{id: 13, name: "Izanami", completion: null}],
    genera: [], summary: {possible: 0, completion: null}}; renderChecklist()`);
  const st = ev(`document.getElementById("clStatus").textContent`), opts = ev(`[...clRegionEl.options].slice(0, 2).map(o => o.textContent)`);
  ev("[CL.data, CL.open] = __k");
  assert.ok(st.includes("logged · reported sites") && !/complete/.test(st), st);
  assert.deepStrictEqual([...opts], ["Where you are (Izanami)", "All regions"]);
});
later.push(["An open checklist species follows your scans, without blanking meanwhile (#97)", async () => {
  const got = JSON.parse(await ev(`(async () => { const keep = [data, apiJson, CL.data, CL.open, CL.species, CL.key, CL.shotKey], o = {seen: []}; let n = 1;
    try { data = {scan_version: 1, position: {id: "7"}}; CL.open = "sp"; CL.species = {id: "sp", runs: [], n: 0, images: {red: {own: true, file: "a"}}}; CL.key = null; CL.shotKey = undefined;
      apiJson = async u => { if (!/species=/.test(u)) return {kind: "bio", regions: [], genera: [], summary: {possible: 0, completion: null}, region: null};
        o.seen.push(CL.species && CL.species.n); return n < 0 ? {error: "x"} : {id: "sp", runs: [], n, images: {red: {own: true, file: "b"}}}; };
      await loadChecklist(); data.scan_version = 2; await loadChecklist(); await new Promise(r => setTimeout(r, 5)); o.after = CL.species.n; o.pic = CL.species.images.red.file;
      n = -1; data.scan_version = 3; await loadChecklist(); await new Promise(r => setTimeout(r, 5)); o.failed = CL.species.n;
      n = 2; data.scan_version = 4; CL.picKey = "new"; await loadChecklist(); await new Promise(r => setTimeout(r, 5)); o.newPic = CL.species.images.red.file; CL.picKey = null;
      return JSON.stringify(o);
    } finally { [data, apiJson, CL.data, CL.open, CL.species, CL.key, CL.shotKey] = keep; } })()`));
  assert.deepStrictEqual(got, {seen: [0, 1, 1], after: 1, pic: "a", failed: 1, newPic: "b"});
}]);
t("toast: the last one's timer does not hide the next (#113)", () => eq(`(() => { const keep = [setTimeout, clearTimeout], live = new Map(); let n = 0;
  try { setTimeout = f => { live.set(++n, f); return n; }; clearTimeout = h => { live.delete(h); }; toast("one"); toast("two"); return live.size; }
  finally { [setTimeout, clearTimeout] = keep; document.getElementById("toast").classList.remove("show"); } })()`, 1));
t("CMDR: a data sale asks the Profile again, a bounty does not ask Earnings again (#184, #126)", () => eq(`(() => { const keep = data;
  try { const k = (tab, d) => { data = Object.assign({commander_version: 1, history_version: 1, earnings_version: 1, materials: {version: 1}}, d); return cmKey(tab); };
    return [k("profile", {}) !== k("profile", {history_version: 2}), k("earnings", {}) === k("earnings", {commander_version: 2}), k("earnings", {}) !== k("earnings", {earnings_version: 2}),
            k("earnings", {}) !== k("earnings", {history_version: 2}), k("missions", {}) !== k("missions", {commander_version: 2})];
  } finally { data = keep; } })()`, [true, true, true, true, true]));
t("Every CMDR table with short forms is fitted (#128)", () => {
  const ids = [...pageJs.matchAll(/"(cm(?:Earn)?[A-Z]\w+)"\)/g)].map(m => m[1]).filter(id => new RegExp(`cmTable\\([^\\n]*|"${id}"`).test(pageJs) && ev(`document.getElementById("${id}")`) === null);
  const fit = ev("FIT_TABLES");
  assert.ok(ids.includes("cmHotspots"), ids.join());
  assert.deepStrictEqual(ids.filter(id => !fit.includes(id)), []);
});
t("Import settings: a shared level it takes away goes from the server too (#132)", () => {
  const stored = ev("JSON.stringify(Object.fromEntries(Object.entries(localStorage)))");
  eq(`(() => { const keep = [data, shareLevels, window.SERVER_DEFAULTS]; let sent = null;
    try { shareLevels = b => { sent = b; }; window.SERVER_DEFAULTS = {settings: {bioSpeciesMinCfg: 3}};
      data = {levels: {bioMinCfg: 20e6, bioSpeciesMinCfg: 2, unsoldCfg: {warn: 1}, fuelJumps: null, codexNewCounts: true}};
      applySettings({version: 1, settings: {codexNewCounts: false}}); return sent;
    } finally { [data, shareLevels, window.SERVER_DEFAULTS] = keep; } })()`, {unsoldCfg: {}, bioMinCfg: null, bioSpeciesMinCfg: 3});
  w.__s = stored; ev("localStorage.clear(); for (const [k, v] of Object.entries(JSON.parse(__s))) localStorage.setItem(k, v)");
});
t("Backups: the command follows the newest zip until a row is clicked (#130)", () => eq(`(() => { const keep = [bk.pick, bk.list], z = (...n) => n.map(name => ({name, ts: 1, size: 1, command: "restore " + name}));
  const box = document.getElementById("srvBackupsBody"), html = box.innerHTML, cmd = () => document.getElementById("bkCmd").textContent;
  try { bk.pick = null; bk.list = {backups: z("a")}; renderBackups(); const o = [cmd()]; bk.list = {backups: z("b", "a")}; renderBackups(); o.push(cmd());
    box.querySelector('[data-bk="a"]').click(); bk.list = {backups: z("c", "b", "a")}; renderBackups(); o.push(cmd()); return o;
  } finally { [bk.pick, bk.list] = keep; box.innerHTML = html; } })()`, ["restore a", "restore b", "restore a"]));
t("The Log's \"not sent\" box with EDDB2 the only upload; its version hold has no Try again (review 2026-12-23)", () => {
  eq(`(() => { const keep = [data, lUnsent.checked], box = document.getElementById("lUnsentBox");
    try { lUnsent.checked = false; data = {uploads: {eddb2: {wanted: true}}}; logUnsentShow(); const on = !box.hidden;
      data = {uploads: {eddb2: {}}}; logUnsentShow();
      return [on, box.hidden, uploadHoldsHtml("eddb2", {key_held: "x", supported: false}).includes("data-uretry"),
              uploadHoldsHtml("eddb2", {key_held: "x", supported: true}).includes("data-uretry")];
    } finally { [data, lUnsent.checked] = keep; } })()`, [true, true, false, true]);
});
t("Where I am: a populated system's security and your standing, the level words coloured (#35)", () => {
  const of = st => `(() => { const s = standHtml(${JSON.stringify(st)}); return s && s.html; })()`;
  eq(of({security: "High Security", kind: "high", faction: "A & B", rep: 100, level: "Allied"}),
    '<b class="s-good">High Security</b> · <b class="s-good">Allied</b> with A &amp; B');
  eq(of({security: "Medium Criminal", kind: "criminal", faction: "X", rep: -95, level: "Hostile"}),
    '<b class="s-bad">Medium Criminal</b> · <b class="s-bad">Hostile</b> with X');
  eq(of({security: "Low Security", kind: "low", faction: "X", rep: null, level: null}), '<b class="s-low">Low Security</b> · controlled by X');
  eq(of({security: "Lawless", kind: null, faction: null}), '<b class="s-plain">Lawless</b>');
  eq(of(null), null);
  eq(`/Enforcers/.test(standHtml({security: "Low Criminal", kind: "criminal", faction: "X", level: "Neutral"}).title)`, true);
});
(async () => {
  for (const [name, fn] of later) {
    try { await fn(); ok++; console.log("OK |", name); }
    catch (e) { failed++; console.log("FAIL |", name, "|", e.message.split("\n").slice(0, 6).join(" ")); }
  }
  console.log(`page unit: ${ok} OK, ${failed} FAIL`);
  process.exit(failed ? 1 : 0);
})();
