// ED Outrider's overlay for a stream (issue #32, static/obs.html at /obs): the in-game overlay's panels as SVG, for
// an OBS Browser Source. It draws what the overlay window draws (outrider/overlay_window.py paint, paint_frame), from
// the same GET /api/overlay, at the source's size in place of the game window's: the layout you arranged in game lands
// in the same places. Nothing runs while no source has it open. A browser's GET is not the overlay window's (its
// User-Agent), so it never touches the page's overlay pill.
"use strict";

const OBS_POLL_MS = 1000;        // as the overlay window's POLL_S
const OBS_CLEAR_MS = 5000;       // no answer this long: the panels go (nothing stale on the stream)
const FONT_PX = {small: 12, normal: 15, large: 19, huge: 48};   // outrider.overlay.FONT_PX
const CANVAS_H = 960, MIN_TEXT_PX = 9, RADIUS = 6;              // outrider.overlay CANVAS_H, MIN_TEXT_PX; window RADIUS
const LAYOUT_FALLBACK = {corner: "nw", x: 0.02, y: 0.16, scale: 1.0, bg: 0.65, alpha: 1.0};   // LAYOUT_DEFAULT["system"]

// '#RRGGBB' or '#AARRGGBB' (overlay_window.rgba) as CSS, its alpha times `alpha`; a bad colour is mid grey
function obsColour(c, alpha = 1) {
  const h = String(c || "").replace(/^#/, "");
  let r = 128, g = 128, b = 128, a = 255;
  if (/^[0-9a-f]{8}$/i.test(h)) [a, r, g, b] = [0, 2, 4, 6].map(i => parseInt(h.slice(i, i + 2), 16));
  else if (/^[0-9a-f]{6}$/i.test(h)) [r, g, b] = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
  const al = Math.max(0, Math.min(255, Math.round(a * alpha))) / 255;
  return `rgba(${r},${g},${b},${+al.toFixed(3)})`;
}

const obsEsc = s => String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const obsNum = v => +(+v || 0).toFixed(2);

// all panels' size as a factor (overlay_window.panel_scale_of)
function obsPanelScale(data) {
  const v = (data || {}).panel_scale;
  return typeof v === "number" && v > 0 ? v / 100 : 1;
}

// the smallest text a panel draws, in canvas units (outrider.overlay.smallest_font); null with no text
function obsSmallestFont(panel) {
  const sizes = [];
  for (const it of panel.items || []) {
    if (it.t === "text") sizes.push(it.size);
    else if (it.t === "runs") for (const r of it.runs || []) if (r.length > 2) sizes.push(r[2]);
  }
  return sizes.length ? Math.min(...sizes.map(x => FONT_PX[x] || FONT_PX.normal)) : null;
}

// canvas units to pixels for one panel (outrider.overlay.effective_scale): its text never under MIN_TEXT_PX
function obsScale(winH, every, size, smallest) {
  const s = Math.max(0.1, winH / CANVAS_H) * every * size;
  return smallest ? Math.max(s, MIN_TEXT_PX / smallest) : s;
}

// where a panel goes in a window of winW x winH (overlay_window.panel_rect), kept inside it: [x, y, w, h]
function obsPanelRect(entry, pw, ph, winW, winH, s) {
  const w = pw * s, h = ph * s, ox = entry.x * winW, oy = entry.y * winH, c = entry.corner;
  let x = c === "n" || c === "s" ? (winW - w) / 2 : c === "ne" || c === "se" ? winW - ox - w : ox;
  let y = c === "sw" || c === "se" || c === "s" ? winH - oy - h : oy;
  x = Math.min(Math.max(0, x), Math.max(0, winW - w));
  y = Math.min(Math.max(0, y), Math.max(0, winH - h));
  return [x, y, w, h];
}

// a font's ascent in pixels, for the overlay window's text placed by its top (y + ascent is the baseline): measured
// where the browser can (OBS's is Chromium), else about what common sans fonts have
const obsAscents = {};
function obsAscent(px, bold) {
  const k = px + (bold ? "b" : "");
  if (obsAscents[k] == null) {
    let a = null;
    try {
      if (typeof OffscreenCanvas !== "undefined") {
        const ctx = new OffscreenCanvas(1, 1).getContext("2d");
        ctx.font = `${bold ? "bold " : ""}${px}px "Segoe UI", system-ui, sans-serif`;
        a = ctx.measureText("Hg").fontBoundingBoxAscent;
      }
    } catch (e) { a = null; }
    obsAscents[k] = a > 0 ? a : px * 0.93;
  }
  return obsAscents[k];
}

const obsFont = (size, bold) => `font-size="${FONT_PX[size] || FONT_PX.normal}"${bold ? ' font-weight="bold"' : ""}`;
const obsStroke = (c, lw) => c ? `stroke="${obsColour(c)}" stroke-width="${obsNum(lw == null ? 1 : lw)}"` : 'stroke="none"';
const obsAnchor = a => a === "right" ? ' text-anchor="end"' : a === "center" ? ' text-anchor="middle"' : "";

// a panel's background at `opacity` and its frame in the theme's style (overlay_window.paint_frame)
function obsFrame(panel, opacity) {
  const w = panel.w, h = panel.h, style = panel.style || "rounded";
  const fill = `fill="${obsColour(panel.bg, opacity)}"`;
  const line = opacity >= 0.15 ? obsStroke(panel.frame, 1) : 'stroke="none"';
  if (style === "chamfer") {
    const cut = 10, pts = [[cut, 0], [w, 0], [w, h - cut], [w - cut, h], [0, h], [0, cut]];
    return `<polygon points="${pts.map(p => p.map(obsNum).join(",")).join(" ")}" ${fill} ${line}/>`;
  }
  if (style === "double")
    return `<rect x="0" y="0" width="${obsNum(w)}" height="${obsNum(h)}" ${fill} ${line}/>` +
      `<rect x="3" y="3" width="${obsNum(w - 6)}" height="${obsNum(h - 6)}" fill="none" ${line}/>`;
  if (style === "lcars") {   // a bar down the left and one across the top, in the theme's title colour
    const bar = `fill="${obsColour(panel.accent || panel.frame, Math.max(opacity, 0.6))}" stroke="none"`;
    return `<rect x="0" y="0" width="${obsNum(w)}" height="${obsNum(h)}" ${fill} ${line}/>` +
      `<rect x="0" y="0" width="5" height="${obsNum(h)}" ${bar}/><rect x="0" y="0" width="${obsNum(w * 0.4)}" height="3" ${bar}/>`;
  }
  return `<rect x="0" y="0" width="${obsNum(w)}" height="${obsNum(h)}" rx="${RADIUS}" ry="${RADIUS}" ${fill} ${line}/>`;
}

// one item of a panel, in the panel's own units (overlay_window.paint's loop)
function obsItem(it) {
  const fillOf = f => f ? `fill="${obsColour(f)}"` : 'fill="none"';
  if (it.t === "text") {
    const px = FONT_PX[it.size] || FONT_PX.normal;
    return `<text x="${obsNum(it.x)}" y="${obsNum(it.y + obsAscent(px, it.bold))}" ${obsFont(it.size, it.bold)} fill="${obsColour(it.c)}"` +
      `${obsAnchor(it.align)}>${obsEsc(it.s)}</text>`;
  }
  if (it.t === "runs") {   // coloured parts of one line on one baseline, each after the last
    const runs = it.runs || [];
    const base = it.y + Math.max(0, ...runs.map(([, , size, bold]) => obsAscent(FONT_PX[size] || FONT_PX.normal, bold)));
    return `<text x="${obsNum(it.x)}" y="${obsNum(base)}"${obsAnchor(it.align)}>` +
      runs.map(([s, c, size, bold]) => `<tspan ${obsFont(size, bold)} fill="${obsColour(c)}">${obsEsc(s)}</tspan>`).join("") + "</text>";
  }
  if (it.t === "rect")
    return `<rect x="${obsNum(it.x)}" y="${obsNum(it.y)}" width="${obsNum(it.w)}" height="${obsNum(it.h)}" ${fillOf(it.f)} ${obsStroke(it.c, it.lw)}/>`;
  if (it.t === "circle")
    return `<circle cx="${obsNum(it.x)}" cy="${obsNum(it.y)}" r="${obsNum(it.r)}" ${fillOf(it.f)} ${obsStroke(it.c, it.lw)}/>`;
  if (it.t === "line")
    return `<polyline points="${(it.pts || []).map(p => p.map(obsNum).join(",")).join(" ")}" fill="none" ${obsStroke(it.c, it.lw)}/>`;
  if (it.t === "marker") {
    const c = obsColour(it.c), r = it.r == null ? 6 : it.r, x = it.x, y = it.y;
    if (it.kind === "dot") return `<circle cx="${obsNum(x)}" cy="${obsNum(y)}" r="${obsNum(r)}" fill="${c}" stroke="none"/>`;
    if (it.kind === "cross")
      return `<path d="M${obsNum(x - r)},${obsNum(y - r)}L${obsNum(x + r)},${obsNum(y + r)}M${obsNum(x - r)},${obsNum(y + r)}L${obsNum(x + r)},${obsNum(y - r)}"` +
        ` fill="none" stroke="${c}" stroke-width="2"/>`;
    if (it.kind === "diamond")   // a surface pin (#16)
      return `<polygon points="${obsNum(x)},${obsNum(y - r)} ${obsNum(x + r)},${obsNum(y)} ${obsNum(x)},${obsNum(y + r)} ${obsNum(x - r)},${obsNum(y)}" fill="${c}" stroke="none"/>`;
    // an arrow: a triangle pointing up, turned rot degrees clockwise
    return `<path transform="translate(${obsNum(x)},${obsNum(y)}) rotate(${obsNum(it.rot || 0)})"` +
      ` d="M0,${obsNum(-r)}L${obsNum(r * 0.7)},${obsNum(r)}L0,${obsNum(r * 0.45)}L${obsNum(-r * 0.7)},${obsNum(r)}Z" fill="${c}" stroke="none"/>`;
  }
  return "";
}

// every panel of `data` (GET /api/overlay's answer) for a winW x winH source, as the SVG's inner markup
function obsSvg(data, winW, winH) {
  const layout = (data || {}).layout || {}, every = obsPanelScale(data);
  let out = "";
  for (const panel of (data || {}).panels || []) {
    const entry = layout[panel.id] || LAYOUT_FALLBACK;
    const s = obsScale(winH, every, entry.scale, obsSmallestFont(panel));
    const [x, y] = obsPanelRect(entry, panel.w, panel.h, winW, winH, s);
    out += `<g data-panel="${obsEsc(panel.id)}" transform="translate(${obsNum(x)},${obsNum(y)}) scale(${+s.toFixed(4)})" opacity="${obsNum(entry.alpha)}">` +
      (entry.bg > 0 ? obsFrame(panel, entry.bg) : "") + (panel.items || []).map(obsItem).join("") + "</g>";
  }
  return out;
}

// ---- the page: ask once a second, draw at the source's size ----

let obsVersion = null, obsData = null, obsFailedAt = null, obsTimer = null;

function obsDraw() {
  const svg = document.getElementById("ov");
  if (svg) svg.innerHTML = obsData ? obsSvg(obsData, window.innerWidth, window.innerHeight) : "";
  obsHint();
}

// opened in an ordinary browser tab, a transparent page with nothing on it is a white page: say what it is for and why
// it is empty (the author, 2026-12-17). Never inside OBS (its Browser Source has window.obsstudio): the stream stays clear
function obsHint() {
  const el = document.getElementById("hint");
  if (!el) return;
  const empty = !(obsData && (obsData.panels || []).length);
  el.hidden = typeof window.obsstudio !== "undefined" || !empty;
  if (el.hidden) return;
  const why = obsFailedAt !== null ? "Outrider is not answering: the panels come back when it does."
    : !obsData ? "Waiting for Outrider…"
    : !obsData.enabled ? "The in-game overlay is off: switch it on in Outrider's Settings → In-game overlay."
    : "Nothing to draw now: the panels appear while the game is running. Show test panels (Settings → In-game overlay) shows them now.";
  el.innerHTML = "<b>ED Outrider's overlay, for an OBS Browser Source.</b> In OBS this page is transparent around the panels; " +
    "a browser tab shows it white.<br>" + obsEsc(why);
}

// Outrider answered again after not answering: it restarted, perhaps updated, so the page is fetched again
function obsReload() { location.reload(); }

async function obsPoll() {
  try {
    const r = await fetch("/api/overlay" + (obsVersion ? "?since=" + encodeURIComponent(obsVersion) : ""), {cache: "no-store"});
    // signed out (a [server] password, the session ended or never began): the page again, which Outrider sends to its
    // sign-in (Fable round 14: it waited for a 200 that never came, a blank source with nothing to sign in to)
    if (r.status === 401) { obsReload(); return; }
    if (!r.ok) throw new Error("HTTP " + r.status);
    const d = await r.json();
    if (obsFailedAt !== null) { obsFailedAt = null; obsReload(); return; }
    if (!d.same) { obsData = d; obsVersion = d.version || null; obsDraw(); }
  } catch (e) {
    if (obsFailedAt === null) obsFailedAt = Date.now();
    if (obsData && Date.now() - obsFailedAt >= OBS_CLEAR_MS) { obsData = null; obsVersion = null; }
    obsDraw();
  }
}

function obsStart() {
  addEventListener("resize", obsDraw);
  obsPoll();
  obsTimer = setInterval(obsPoll, OBS_POLL_MS);
}

if (typeof module !== "undefined" && module.exports)
  module.exports = {obsSvg, obsColour, obsPanelRect, obsScale, obsSmallestFont};
else if (typeof document !== "undefined") obsStart();
