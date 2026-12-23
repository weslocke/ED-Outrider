"""Screenshots (a player's request, 2026-10-25: to drop EDDiscovery's): the game's own F10 and Alt+F10 shots, converted
when the live journal's Screenshot event names them. Ideas only from EDDiscovery (EliteDangerousCore, Apache 2.0).

The game writes a 24-bit BMP into its Pictures folder (Windows: Pictures\\Frontier Developments\\Elite Dangerous; under
Proton the same inside the game's prefix) and a journal line {"event":"Screenshot", "Filename":"\\\\ED_Pictures\\\\
Screenshot_0001.bmp", "Width", "Height", "System", "Body"} (on a surface also Latitude, Longitude, Heading). The line
comes ~2 s before the file exists (a 12288x6912 HighRes shot, 255 MB, measured 2026-10-25): wait for it, then for its
size to settle. Names like Screenshot_0001 are reused once the folder is emptied: the event says which shot it is.

Each shot becomes a full-size PNG (or JPG) under [screenshots] folder, in a subfolder by commander (and system), with
optional `medium/` and `small/` JPG copies beside it (long edge, never upscaled: for Reddit and the like), the
system, body, position, commander and what it shows (a plant or a formation within subject_m: `subject`) written
into the image; with [screenshots] codex on, a shot of a plant or formation also copied to Biology/<genus>/<species>/<colour> or
Geology/<group>/<name> under the export folder (the player's own codex: `codex_dir`), which the checklists show
pictures from with codex_show (`codex_pictures`). Pure but for the files: the server queues the shots and runs `convert` on a worker. Needs Pillow (an
optional package: `pillow()` says whether it is there).
"""
import datetime
import math
import os
import re
import shutil
import time

DEFAULTS = {"enabled": False, "pictures": "", "folder": "", "by_cmdr": True, "by_system": False, "subfolder": "",
            "filename": "{system} {body} {date} {time}{highres}", "format": "png", "quality": 90, "full": True,
            "medium": 0, "small": 0, "crop": "", "crop_px": 0, "copies_format": "jpg", "copies_quality": 85,
            "original": "keep", "move_to": "", "subject_m": 50.0, "clipboard": "", "codex": False,
            "codex_format": "", "codex_quality": 90, "codex_show": False}
MEDIUM_PX, SMALL_PX = 1920, 1080   # the sizes a ticked copy starts at (long edge, px)
FORMATS = ("png", "jpg", "webp")   # the full size: lossless PNG; JPG and WebP at `quality` (WebP: smaller at the same)
COPY_FORMATS = ("jpg", "webp")     # medium, small and the crop, at `copies_quality`
CLIPBOARD = ("", "full", "medium", "small", "crop")
CLIPBOARD_MAX_PX = 3840   # the clipboard's picture is never bigger (a HighRes shot is 12288 px wide: the author, 2026-10-26)   # which picture goes on the clipboard after each shot ("" none)
EXT = {"png": "png", "jpg": "jpg", "webp": "webp"}
MIME = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}
ORIGINALS = ("keep", "delete", "move")
TOKENS = ("cmdr", "system", "body", "date", "time", "highres", "subject")
# [screenshots] codex: a shot of a plant or formation copied under the export folder to Biology/<genus>/<species>/<colour>
# or Geology/<group>/<name>, the shipped lists' English names (bio_rules.json and its colour tables, geo_codex.json), so
# the folders are the same in any game language; codex_show: the checklists show a picture from them (CODEX_IMAGES:
# any the player puts there too, edited or cropped)
CODEX_FOLDERS = {"bio": "Biology", "geo": "Geology", "phen": "Phenomena"}   # phen: a shot at a phenomenon in space
CODEX_FORMATS = ("", "png", "jpg", "webp")   # "": a copy of the picture exported; else the shot converted again, full size
CODEX_DECODERS = ("PNG", "JPEG", "WEBP", "GIF")   # what a codex folder's picture is opened as, whatever its name says
# (review 2026-10-26: an EPS named .png ran Ghostscript); XMP_MAX: the metadata read (Outrider's own is under 2 KB)
XMP_MAX = 65536
CODEX_IMAGES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif"}
NAME_MAX = 150           # characters of a file or folder name (Windows' path limit is near)
PICTURES_TAIL = ("Frontier Developments", "Elite Dangerous")
WAIT_S, POLL_S = 60.0, 0.5   # how long a shot's file may take to appear and settle (a HighRes one: under 3 s, 2026-10-25)
MAX_PIXELS = 400_000_000     # Pillow's decompression-bomb guard raised past any HighRes shot (a 4K screen's: 133 MP)
WEBP_MAX_PX = 16383          # libwebp's longest side: a bigger picture (a 5K screen's HighRes) is written as JPG instead
PNG_LEVEL = 1                # zlib level: lossless either way, a HighRes shot in seconds rather than tens of seconds


def pillow():
    """PIL.Image, or None when Pillow is not installed (the feature then says so and stays off)."""
    try:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = MAX_PIXELS   # for every use (review 2026-10-25: a thumbnail after a restart hit the default)
    except ImportError:
        return None
    return Image


def safe_name(s, fallback="Unknown"):
    """A file or folder name that Windows and Linux both take: no <>:"/\\|?* or control characters, no trailing dot or
    space, not a reserved device name, at most NAME_MAX characters."""
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(s or ""))
    s = re.sub(r"\s+", " ", s).strip().rstrip(". ")
    if re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", s):
        s = "_" + s
    return s[:NAME_MAX].rstrip(". ") or fallback


def render(template, fields):
    """`template` with each {token} replaced by fields[token] ("" when unknown); unknown braces left as they are."""
    def one(m):
        return str(fields.get(m.group(1)) or "") if m.group(1) in TOKENS else m.group(0)
    return re.sub(r"\s+", " ", re.sub(r"\{(\w+)\}", one, str(template or ""))).strip()


def short_body(system, body):
    """"Smojooe UW-E c11-22 2 a" -> "2 a"; the system's own name (its main star) stays as it is."""
    system, body = str(system or ""), str(body or "")
    return body[len(system):].strip() if system and body.startswith(system + " ") else body


def fields_for(shot, when=None):
    """The template tokens of a shot ({system, body, cmdr, highres, subject, ts}): the date and time in this PC's local
    time (the player's clock), from the shot's UTC time."""
    t = when
    if t is None:
        try:
            t = datetime.datetime.strptime(shot["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).astimezone()
        except (KeyError, TypeError, ValueError):
            t = datetime.datetime.now().astimezone()
    subj = shot.get("subject") or {}
    # the system's own star (the game's Body in space, away from any planet) is no body of its own in the name: "Sys
    # 2026-10-26 ...", never "Sys Sys 2026-10-26 ..." (the author, 2026-10-26)
    body = short_body(shot.get("system"), shot.get("body"))
    return {"system": shot.get("system") or "Unknown system", "body": "" if body == shot.get("system") else body,
            "cmdr": shot.get("cmdr") or "Unknown commander", "date": t.strftime("%Y-%m-%d"), "time": t.strftime("%H-%M-%S"),
            "highres": " (HighRes)" if "HighRes" in str(shot.get("original") or "") else "",
            "subject": subj.get("name") or ""}


def subfolder_parts(cfg, fields):
    """The folders under [screenshots] folder: the `subfolder` template when set ("/" nests), else by commander and/or
    system (the Settings boxes)."""
    tpl = cfg.get("subfolder") or "/".join([t for t, on in (("{cmdr}", cfg.get("by_cmdr")), ("{system}", cfg.get("by_system"))) if on])
    return [safe_name(render(p, fields)) for p in re.split(r"[\\/]", tpl) if render(p, fields)]


def parse_crop(text):
    """[screenshots] crop "left, top, width, height" in % of the picture (so one setting fits a normal and a HighRes
    shot) -> (x, y, w, h) clamped inside it, or None (empty, unreadable, nothing left)."""
    try:
        x, y, w, h = (float(v) for v in re.split(r"[,\s]+", str(text or "").strip()))
    except ValueError:
        return None
    x, y = min(100.0, max(0.0, x)), min(100.0, max(0.0, y))
    w, h = min(100.0 - x, max(0.0, w)), min(100.0 - y, max(0.0, h))
    return (x, y, w, h) if w >= 1 and h >= 1 else None


def crop_box(size, crop):
    """A parse_crop rectangle in a picture of `size` (w, h) px -> Pillow's (left, top, right, bottom)."""
    (W, H), (x, y, w, h) = size, crop
    left, top = round(W * x / 100), round(H * y / 100)
    return left, top, max(left + 1, round(W * (x + w) / 100)), max(top + 1, round(H * (y + h) / 100))


def plan_paths(cfg, fields, root, exists=os.path.exists):
    """{"dir", "full", "medium", "small", "crop"} for a shot (None for each one off): the full picture under
    root/subfolders, the copies and the crop in its medium/, small/ and crop/ subfolders, one name for all; " (2)",
    " (3)"... when it is taken. The full size is written unless `full` is off and some other picture is (never none)."""
    folder = os.path.join(root, *subfolder_parts(cfg, fields))
    base = safe_name(render(cfg.get("filename") or DEFAULTS["filename"], fields), fallback="Screenshot")
    ext = EXT.get(cfg.get("format"), "png")
    cext = EXT.get(cfg.get("copies_format"), "jpg")
    others = bool(cfg.get("medium") or cfg.get("small") or parse_crop(cfg.get("crop")))
    full = cfg.get("full", True) or not others
    n = 1
    while True:
        name = base if n == 1 else f"{base} ({n})"
        out = {"dir": folder, "full": os.path.join(folder, f"{name}.{ext}") if full else None,
               "medium": os.path.join(folder, "medium", f"{name}.{cext}") if cfg.get("medium") else None,
               "small": os.path.join(folder, "small", f"{name}.{cext}") if cfg.get("small") else None,
               "crop": os.path.join(folder, "crop", f"{name}.{cext}") if parse_crop(cfg.get("crop")) else None}
        if not any(p and exists(p) for k, p in out.items() if k != "dir"):
            return out
        n += 1


def pictures_from_journals(dirs, known=None):
    """The game's Pictures folder beside its Saved Games: ...\\Saved Games\\Frontier Developments\\Elite Dangerous ->
    ...\\Pictures\\Frontier Developments\\Elite Dangerous (Windows; under Proton the prefix's users/steamuser), the first
    that exists; None for none. On Windows the Pictures folder where it really is comes first (`known`, default
    unsold.pictures_dir: OneDrive's folder backup moves it, and an old one may be left beside Saved Games)."""
    from . import unsold
    real = (known or unsold.pictures_dir)()
    if real and os.path.isdir(os.path.join(real, *PICTURES_TAIL)):
        return os.path.join(real, *PICTURES_TAIL)
    for d in dirs or []:
        parts = os.path.normpath(str(d)).split(os.sep)
        for i in range(len(parts) - 1, -1, -1):
            if parts[i].lower() == "saved games":
                cand = os.sep.join(parts[:i] + ["Pictures", *PICTURES_TAIL])
                if os.path.isdir(cand):
                    return cand
                break
    home = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    cand = os.path.join(home, "Pictures", *PICTURES_TAIL)
    return cand if os.path.isdir(cand) else None


def original_path(pictures, filename):
    """The shot's file from the event's Filename ("\\\\ED_Pictures\\\\Screenshot_0001.bmp") in the Pictures folder."""
    name = re.split(r"[\\/]", str(filename or ""))[-1]
    return os.path.join(pictures, name) if pictures and name else None


EMPTY_SETTLE_S = 5.0   # a file still empty this long is one the game will not write (not one it is about to)


def wait_ready(path, timeout=WAIT_S, poll=None, sleep=time.sleep, clock=time.monotonic, stop=None):
    """True once `path` exists and its size has stayed the same over one poll (the game has finished writing it), or
    has stayed empty for EMPTY_SETTLE_S (third in-depth review 2026-10-25: an empty BMP waited the whole minute and was
    called "never appeared"; the conversion then says it is empty); False after `timeout`. Run on a worker thread.
    poll: POLL_S read at each call (the tests shorten it). stop: a threading.Event that ends the wait (Outrider stops)."""
    poll = POLL_S if poll is None else poll
    end, last, empty_since = clock() + timeout, None, None
    while clock() < end:
        try:
            size = os.path.getsize(path)
        except OSError:
            size = None
        if size and size == last:
            return True
        if size == 0:
            empty_since = clock() if empty_since is None else empty_since
            if clock() - empty_since >= EMPTY_SETTLE_S:
                return True
        else:
            empty_since = None
        if stop is not None and stop.is_set():
            return False
        last = size
        sleep(poll)
    return False


def surface_m(lat1, lon1, lat2, lon2, radius):
    """Metres between two points on a body of `radius` m (the haversine)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(a)))


def nearest_subject(lat, lon, radius, subjects, max_m):
    """What a surface shot shows: the nearest of `subjects` ({kind bio|geo, name, lat, lon, entry_id?}: your sample
    spots, plants tagged by the composition scanner, geology formations) within max_m metres, with its distance; None
    without a position, a radius, a subject near enough, or max_m 0 (off)."""
    if lat is None or lon is None or not radius or not max_m:
        return None
    best = None
    for s in subjects or []:
        if s.get("lat") is None or s.get("lon") is None:
            continue
        d = surface_m(lat, lon, s["lat"], s["lon"], radius)
        if d <= max_m and (best is None or d < best[0]):
            best = (d, s)
    if not best:
        return None
    s = best[1]
    return {"kind": s.get("kind"), "name": s.get("name"), "entry_id": s.get("entry_id"), "group": s.get("group"),
            "entry": s.get("entry"), "colour": s.get("colour"), "dist": round(best[0])}


def codex_dir(root, subject):
    """[screenshots] codex: the folder of `subject`'s pictures, root/Biology/<genus>/<species>/<colour> (no colour
    folder for a species with none: colour "") or root/Geology/<group>/<name>; None without a subject whose group,
    entry and (biology) colour are known: never filed by a guess."""
    s = subject or {}
    top = CODEX_FOLDERS.get(s.get("kind"))
    if not root or not top or not s.get("group") or not s.get("entry") or (s["kind"] == "bio" and s.get("colour") is None):
        return None
    return os.path.join(root, top, safe_name(s["group"]), safe_name(s["entry"]),
                        *([safe_name(s["colour"])] if s["kind"] == "bio" and s["colour"] else []))


def picture_facts(path, Image=None):
    """When and where a picture was taken, from what Outrider wrote into it: {taken: "YYYY-MM-DD" (this PC's local date,
    as the file names), system, body}, each None when it is not there: the system and the short body ("7 f") when the
    body's name starts with the system's, else the body's whole name alone ("Earth", not "Sol Earth": review
    2026-10-26). The system and body from XMP_NS's fields, else (a picture from before them, 2026-10-26) the keywords'
    when the body's name starts with the system's; the date from EXIF's DateTimeOriginal, else XMP's CreateDate. {} for a
    picture with none of it (edited by a program that drops it, or not Outrider's). Reads the header only (a PNG's EXIF
    from its eXIf chunk: getexif would decode a PNG without one), as CODEX_DECODERS, the XMP's first XMP_MAX characters
    with patterns that stay linear (review 2026-10-26: a crafted packet froze the server)."""
    from xml.sax.saxutils import unescape
    Image = Image or pillow()
    if Image is None:
        return {}
    try:
        with Image.open(path, formats=CODEX_DECODERS) as im:
            xmp = im.info.get("xmp") or im.info.get("XML:com.adobe.xmp") or ""
            exif = Image.Exif()
            if im.info.get("exif"):
                exif.load(im.info["exif"])
            when = exif.get_ifd(0x8769).get(0x9003) or exif.get(0x0132)
    except Exception:  # noqa: BLE001 -- not a picture Pillow reads (or a broken EXIF): nothing known
        return {}
    xmp = (xmp.decode("utf-8", "replace") if isinstance(xmp, bytes) else str(xmp))[:XMP_MAX]

    def field(tag):
        m = re.search(rf"<{tag}>([^<]*)</{tag}>", xmp)   # the values are escaped: no "<" inside
        return unescape(m.group(1)).strip() if m else None
    system, body = field("edo:System"), field("edo:Body")
    if not system:
        start = xmp.find("<dc:subject>")
        end = xmp.find("</rdf:Bag>", start) if start >= 0 else -1
        kw = [unescape(k).strip() for k in re.findall(r"<rdf:li>([^<]*)</rdf:li>", xmp[start:end])] if end > start else []
        if len(kw) >= 3 and kw[0] == "Elite Dangerous" and kw[2].startswith(kw[1] + " "):
            system, body = kw[1], kw[2]
    taken = None
    m = re.match(r"(\d{4}):(\d{2}):(\d{2})", str(when or ""))
    if m and int(m.group(1)) >= 1970 and 1 <= int(m.group(2)) <= 12 and 1 <= int(m.group(3)) <= 31:
        taken = "-".join(m.groups())
    else:
        try:
            t = datetime.datetime.strptime(field("xmp:CreateDate") or "", "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
            taken = t.astimezone().strftime("%Y-%m-%d")
        except (ValueError, OverflowError, OSError):   # a date out of this PC's range (year 1, before 1970 on Windows)
            pass
    if not (taken or system or body):
        return {}
    short = bool(system and body and body.startswith(system + " "))
    return {"taken": taken, "system": system if short or not body else None,
            "body": short_body(system, body) if short else body or None}


def readable(path, Image=None):
    """Whether `path` opens as one of CODEX_DECODERS (its header read, not its pixels); True when Pillow is not
    installed (nothing to check with: the file is served as it is)."""
    Image = Image or pillow()
    if Image is None:
        return True
    try:
        with Image.open(path, formats=CODEX_DECODERS):
            return True
    except Exception:  # noqa: BLE001 -- empty, not a picture, unreadable
        return False


def under(root, path):
    """Whether `path` (links followed) is inside the folder `root` (a drive or "/" too)."""
    return bool(root and path) and os.path.realpath(path).startswith(os.path.join(os.path.realpath(root), ""))


def codex_pictures(folder):
    """The pictures in a codex folder (CODEX_IMAGES, files only, not hidden), by name; [] when there is none."""
    try:
        names = os.listdir(folder)
    except OSError:
        return []
    return sorted(n for n in names if not n.startswith(".") and os.path.splitext(n)[1].lower() in CODEX_IMAGES
                  and os.path.isfile(os.path.join(folder, n)))


def codex_folders(root):
    """The codex folders under `root` holding a picture codex_own would show (CODEX_IMAGES that open, inside root),
    normcased: Biology's to the colour (three deep) and Geology's to the formation (two), one walk for the whole
    checklist (its 📷 marks); links are not followed (review 2026-10-26: a 📷 for a folder of broken or linked files
    only, where the panel showed Canonn's)."""
    found = set()
    for top, depth in ((CODEX_FOLDERS["bio"], 3), (CODEX_FOLDERS["geo"], 2), (CODEX_FOLDERS["phen"], 2)):
        base = os.path.join(root or "", top)
        if not root or not os.path.isdir(base):
            continue
        for d, dirs, files in os.walk(base):
            if os.path.relpath(d, base).count(os.sep) + (d != base) >= depth:
                dirs[:] = []   # no deeper than a colour (or a formation)
            if any(not f.startswith(".") and os.path.splitext(f)[1].lower() in CODEX_IMAGES
                   and under(root, os.path.join(d, f)) and readable(os.path.join(d, f)) for f in files):   # the first good one ends it
                found.add(os.path.normcase(d))
    return found


def free_path(folder, name):
    """folder/name, else with " (2)", " (3)"... before its extension: the first one not taken."""
    stem, ext = os.path.splitext(name)
    dest, n = os.path.join(folder, name), 2
    while os.path.exists(dest):
        dest, n = os.path.join(folder, f"{stem} ({n}){ext}"), n + 1
    return dest


def to_codex(src, written, full, folder, cfg, shot, Image=None):
    """[screenshots] codex: the shot saved into its codex `folder`, under the name of the first picture `written`:
    a copy of that picture (codex_format "", or the full size `full` is that format at that quality already), else the
    game's BMP `src` converted again at full size to codex_format at codex_quality (small everyday pictures, fine codex
    ones). Its date is the shot's. -> its path."""
    fmt = cfg.get("codex_format") or ""
    fmt = fmt if fmt in FORMATS else ""
    same = full and os.path.splitext(full)[1][1:].lower() == EXT.get(fmt) and (
        fmt == "png" or int(cfg.get("quality") or 90) == int(cfg.get("codex_quality") or 90))
    os.makedirs(folder, exist_ok=True)
    if not fmt or same:
        pic = full if fmt else written[0]
        made = [free_path(folder, os.path.basename(pic))]
        paths = {"full": made[0]}
    else:
        made = [free_path(folder, f"{os.path.splitext(os.path.basename(written[0]))[0]}.{EXT[fmt]}")]
        paths = {"dir": folder, "full": made[0]}
    try:
        if not fmt or same:
            shutil.copy2(pic, made[0])
        else:
            convert(src, paths, dict(cfg, format=fmt, quality=cfg.get("codex_quality") or 90, full=True, medium=0, small=0,
                                     crop=""), shot, Image)
    except BaseException:
        # nothing half written left behind for the checklists to pick (review 2026-10-26): the names chosen here only
        for p in {made[0], paths["full"]}:
            try:
                os.remove(p)
            except OSError:
                pass
        raise
    return paths["full"]   # a JPG instead of a WebP past libwebp's size


def description_parts(m):
    """The description's parts from metadata(): where, what it shows, the position, by whom, when."""
    return [p for p in (m["where"], m["subject"], m["position"], m["cmdr"] and f"CMDR {m['cmdr']}",
                        m["when_iso"] and m["when_iso"].replace("T", " ").replace("Z", " UTC")) if p]


def description(shot):
    """The words written into the image: where it was taken, what it shows, by whom, when."""
    return " · ".join(description_parts(metadata(shot)))


# letters NFKD does not take apart, for EXIF's ASCII fields
ASCII_LETTERS = str.maketrans({"Ł": "L", "ł": "l", "Ø": "O", "ø": "o", "Æ": "AE", "æ": "ae", "Œ": "OE", "œ": "oe",
                               "ß": "ss", "Đ": "D", "đ": "d", "Þ": "Th", "þ": "th", "ı": "i", "°": ""})


def ascii_fold(text):
    """Text for an EXIF ASCII field: accents dropped ("Sjöberg" -> "Sjoberg"), what has no ASCII form left out."""
    import unicodedata
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(text).translate(ASCII_LETTERS)).encode("ascii", "ignore").decode()).strip()


def when_seconds(ts):
    """The journal's "2026-10-25T22:02:14Z" -> epoch seconds, or None."""
    try:
        return datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
    except (TypeError, ValueError):
        return None


def clipboard_image(path, Image=None, dib=True, px=0, crop=None):
    """The picture at path for the clipboard: (PNG bytes, DIB bytes or None) (Linux tools take the PNG; Windows wants a
    device-independent bitmap, CF_DIB, and gets the PNG too for programs that read it). dib=False: no DIB (Linux), and
    no copies past the one each needs (third in-depth review 2026-10-25: about 1 GB for a HighRes shot). `crop` (a
    parse_crop box) cuts it and `px` shrinks it to that long edge first: the copy chosen for the clipboard when no file
    of it is kept (the author, 2026-10-26: the full size went instead, far too big to paste)."""
    import io
    Image = Image or pillow()
    with Image.open(path) as im:
        if crop:
            im = im.crop(crop_box(im.size, crop))
        if px and max(im.size) > px:
            im.draft("RGB", (px, px))
            im.thumbnail((px, px), Image.Resampling.LANCZOS)
        if im.mode != "RGB":
            im = im.convert("RGB")
        png = io.BytesIO()
        im.save(png, "PNG", compress_level=PNG_LEVEL)
        bmp = None
        if dib:
            bmp = io.BytesIO()
            im.save(bmp, "BMP")
    # bytes, not live views of the BytesIO (fourth in-depth review: a kept slice made the buffer un-closeable): one copy
    # of each encoded picture, never of the image itself
    return png.getvalue(), (bmp.getvalue()[14:] if bmp else None)   # CF_DIB: a BMP file without its 14-byte header


def metadata(shot):
    """What goes into every image (the author, 2026-10-25: "almost no metadata, definitely not system and bio
    information"): {title, where, subject, position, cmdr, when_iso, when_exif, keywords}."""
    system, body = shot.get("system") or "", shot.get("body") or ""
    where = body if body and system and body.startswith(system) else " · ".join(p for p in (system, body) if p)
    subj = shot.get("subject") or {}
    # a phenomenon's subject has no distance (Fable round 14: "(None m away)" in every such picture's description)
    subject = "" if not subj.get("name") else subj["name"] if subj.get("dist") is None \
        else f"{subj['name']} ({subj['dist']} m away)"
    position = ""
    if shot.get("lat") is not None and shot.get("lon") is not None:
        position = f"latitude {shot['lat']:.5f}, longitude {shot['lon']:.5f}"
        if shot.get("heading") is not None:
            position += f", heading {shot['heading']}°"
    when_iso = when_exif = when_offset = None
    try:
        t = datetime.datetime.strptime(shot["ts"], "%Y-%m-%dT%H:%M:%SZ")
        # EXIF's dates are read as local time by every viewer (Windows' "Date taken" too): this PC's local time, as the
        # file name, with its offset in OffsetTime (review 2026-10-25: UTC showed hours off); XMP keeps the Z
        local = t.replace(tzinfo=datetime.timezone.utc).astimezone()
        z = local.strftime("%z")
        when_iso, when_exif, when_offset = t.strftime("%Y-%m-%dT%H:%M:%SZ"), local.strftime("%Y:%m:%d %H:%M:%S"), f"{z[:3]}:{z[3:]}"
    except (KeyError, TypeError, ValueError):
        pass
    keywords = ["Elite Dangerous", system, body]
    if subj.get("name") and subj.get("kind") in ("geo", "phen"):   # a formation is its name (third in-depth review: "Water" was a keyword)
        keywords += [subj["name"], "Geology" if subj["kind"] == "geo" else "Phenomena"]
    elif subj.get("name"):
        colour = subj["name"].split(" - ")[1] if " - " in subj["name"] else ""   # the variant's colour ("Yellow")
        keywords += [subj["name"], subj["name"].split(" - ")[0], subj["name"].split()[0], colour,
                     {"bio": "Exobiology", "geo": "Geology"}.get(subj.get("kind"), "")]
    if shot.get("cmdr"):
        keywords.append(f"CMDR {shot['cmdr']}")
    keywords = list(dict.fromkeys(k for k in keywords if k))
    title = " · ".join(p for p in (subj.get("name"), where) if p) or "Elite Dangerous"
    return {"title": title, "where": where, "subject": subject, "position": position, "cmdr": shot.get("cmdr") or "",
            "when_iso": when_iso, "when_exif": when_exif, "when_offset": when_offset, "keywords": keywords,
            "system": system, "body": body}


XMP_NS = "https://github.com/weslocke/ED-Outrider/xmp/1.0/"   # Outrider's own fields: the system and body, read back (picture_facts)


def xmp_packet(m, desc):
    """An XMP packet (what photo managers, Windows and exiftool read first): Dublin Core title, description, creator,
    keywords; the time and the tool; the system and body in fields of Outrider's own (XMP_NS)."""
    from xml.sax.saxutils import escape as x
    alt = lambda v: f'<rdf:Alt><rdf:li xml:lang="x-default">{x(v)}</rdf:li></rdf:Alt>'   # noqa: E731
    bag = "".join(f"<rdf:li>{x(k)}</rdf:li>" for k in m["keywords"])
    return ('<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>'
            '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            f'<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:xmp="http://ns.adobe.com/xap/1.0/" xmlns:edo="{XMP_NS}">'
            f"<dc:title>{alt(m['title'])}</dc:title><dc:description>{alt(desc)}</dc:description>"
            + (f"<dc:creator><rdf:Seq><rdf:li>{x('CMDR ' + m['cmdr'])}</rdf:li></rdf:Seq></dc:creator>" if m["cmdr"] else "")
            + f"<dc:subject><rdf:Bag>{bag}</rdf:Bag></dc:subject>"
            + (f"<xmp:CreateDate>{m['when_iso']}</xmp:CreateDate>" if m["when_iso"] else "")
            + "<xmp:CreatorTool>ED Outrider</xmp:CreatorTool>"
            + "".join(f"<edo:{k}>{x(v)}</edo:{k}>" for k, v in (("System", m.get("system")), ("Body", m.get("body"))) if v)
            + "</rdf:Description></rdf:RDF></x:xmpmeta>"
            '<?xpacket end="w"?>')


def convert(src, paths, cfg, shot, Image=None):
    """Read the BMP `src` and write paths' full image and its medium/small copies, each read back; the shot's details
    written into each (PNG text, JPG EXIF). -> {"width", "height", "written": [paths]}. Raises on a failure (the
    caller records it; what was written stays). Blocking: a worker thread's."""
    Image = Image or pillow()
    if Image is None:
        raise RuntimeError("Pillow is not installed")
    Image.MAX_IMAGE_PIXELS = MAX_PIXELS
    from PIL import PngImagePlugin
    m = metadata(shot)
    desc = description(shot)
    xmp = xmp_packet(m, desc)

    def exif():
        xp = lambda v: v.encode("utf-16-le") + b"\0\0"   # noqa: E731  Windows' Properties -> Details, any script
        e = Image.Exif()
        # ImageDescription and Artist are ASCII: folded to it ("Sjöberg" becomes "Sjoberg"); a name with nothing left
        # (Cyrillic, Japanese...) is left out rather than written "CMDR " (review 2026-10-25); the XP* fields hold it all
        name = ascii_fold(m["cmdr"])
        e[0x010E] = " | ".join(f for f in (ascii_fold(p) for p in description_parts(m)
                                           if not (m["cmdr"] and p == f"CMDR {m['cmdr']}" and not name)) if f)
        e[0x0131] = "ED Outrider"                          # Software
        if m["cmdr"]:
            if name:
                e[0x013B] = "CMDR " + name                  # Artist
            e[0x9C9D] = xp("CMDR " + m["cmdr"])             # XPAuthor
        e[0x9C9B] = xp(m["title"])                          # XPTitle
        e[0x9C9C] = xp(desc)                                # XPComment
        e[0x9C9E] = xp("; ".join(m["keywords"]))            # XPKeywords
        if m["when_exif"]:
            e[0x0132] = m["when_exif"]                      # DateTime (local, as the file name)
            ifd = e.get_ifd(0x8769)
            ifd[0x9003] = m["when_exif"]                    # DateTimeOriginal
            ifd[0x9010] = ifd[0x9011] = m["when_offset"]    # OffsetTime, OffsetTimeOriginal ("-04:00")
        return e

    written = []
    img = Image.open(src)
    img.load()
    if img.mode != "RGB":   # the game's BMPs are RGB already: no second copy of a 255 MB image (measured 2026-10-25)
        img = img.convert("RGB")
    w, h = img.size
    os.makedirs(paths["dir"], exist_ok=True)

    def save(pic, key, fmt, quality):
        path = paths[key]
        if fmt == "webp" and max(pic.size) > WEBP_MAX_PX:
            # libwebp takes 16383 px a side at most (review 2026-10-25: a 5K screen's HighRes failed whole): this one
            # as JPG, its path in `paths` so the record names it
            stem, n = os.path.splitext(path)[0], 2
            path = stem + ".jpg"
            while os.path.exists(path):
                path, n = f"{stem} ({n}).jpg", n + 1
            paths[key], fmt = path, "jpg"
        if fmt == "png":
            info = PngImagePlugin.PngInfo()   # PNG's own keys, XMP, and EXIF in an eXIf chunk
            info.add_itxt("Title", m["title"])
            info.add_itxt("Description", desc)
            if m["cmdr"]:
                info.add_itxt("Author", "CMDR " + m["cmdr"])
            info.add_text("Software", "ED Outrider")
            info.add_text("Source", "Elite Dangerous")
            if m["when_exif"]:
                info.add_text("Creation Time", f"{m['when_exif']} {m['when_offset']}")
            info.add_itxt("XML:com.adobe.xmp", xmp)
            pic.save(path, "PNG", compress_level=PNG_LEVEL, pnginfo=info, exif=exif())
        elif fmt == "webp":   # method 4: Pillow's default speed; ~1 MB for a 3072 x 1728 shot at 90 (measured 2026-10-25)
            pic.save(path, "WEBP", quality=int(quality), method=4, exif=exif(), xmp=xmp.encode())
        else:
            pic.save(path, "JPEG", quality=int(quality), exif=exif(), xmp=xmp.encode())
        written.append(path)

    def fit(pic, px):
        """pic with its long edge at most px (never upscaled); straight to the size (no full-size copy first),
        reducing_gap: a fast box reduction, then LANCZOS for the last steps."""
        pw, ph = pic.size
        k = min(1.0, px / max(pw, ph)) if px else 1.0
        return pic.resize((max(1, round(pw * k)), max(1, round(ph * k))), Image.Resampling.LANCZOS, reducing_gap=3.0) if k < 1 else pic

    if paths.get("full"):
        save(img, "full", cfg.get("format") if cfg.get("format") in FORMATS else "png", cfg.get("quality") or 90)
    cfmt, cq = (cfg.get("copies_format") if cfg.get("copies_format") in COPY_FORMATS else "jpg"), cfg.get("copies_quality") or 85
    for key in ("medium", "small"):
        if paths.get(key):
            os.makedirs(os.path.dirname(paths[key]), exist_ok=True)
            save(fit(img, int(cfg.get(key) or 0)), key, cfmt, cq)
    box = parse_crop(cfg.get("crop"))
    if paths.get("crop") and box:
        os.makedirs(os.path.dirname(paths["crop"]), exist_ok=True)
        save(fit(img.crop(crop_box((w, h), box)), int(cfg.get("crop_px") or 0)), "crop", cfmt, cq)
    img.close()
    for p in written:   # each decoded whole before the original may go (verify() reads a JPG's header only: review 2026-10-25)
        with Image.open(p) as chk:
            chk.load()
    t = when_seconds(shot.get("ts"))
    if t is not None:   # the file's date is the shot's (EDDiscovery's too): a backlog's pictures sort by when they were taken
        for p in written:
            os.utime(p, (t, t))
    return {"width": w, "height": h, "written": written}


def finish_original(src, cfg, full):
    """The original after a good conversion: kept (default), deleted, or moved to move_to (its own name, " (2)"...
    when taken). -> where it is now (None: deleted)."""
    how = cfg.get("original")
    if how == "delete":
        os.remove(src)
        return None
    if how == "move":
        # never silently kept (review 2026-10-25): no folder, or the game's own folder (a rename there, which the next
        # backlog run converts again) is said; the pictures are fine, the caller notes it
        where = os.path.normcase(os.path.abspath(cfg.get("move_to") or ""))
        if not cfg.get("move_to"):
            raise ValueError("'moved to' has no folder: the game's BMP was kept")
        if where == os.path.normcase(os.path.abspath(os.path.dirname(src))):
            raise ValueError("'moved to' is the game's own Pictures folder: the BMP was kept")
        os.makedirs(cfg["move_to"], exist_ok=True)
        dest = free_path(cfg["move_to"], os.path.basename(src))
        shutil.move(src, dest)
        return dest
    return src


def match_backlog(files, events, within=300):
    """The journal's Screenshot event of each file already in the Pictures folder: files [(name, mtime s)], events
    [(ts s, name, event)]: the same name, the nearest in time within `within` s (a reused name is told apart by its
    time; the event comes ~2 s before the file). -> {name: event or None}."""
    out = {}
    for name, mtime in files:
        same = [(abs(mtime - ts), ev) for ts, n, ev in events if n.lower() == name.lower() and abs(mtime - ts) <= within]
        out[name] = min(same, key=lambda x: x[0])[1] if same else None
    return out


def journal_shots(paths):
    """Every Screenshot event in the journal files `paths` (oldest file first), each as a shot {ts, original, system,
    body, lat, lon, heading, width, height, cmdr: the file's commander (its LoadGame or Commander line)}: what
    "convert what is already there" matches the Pictures folder's files to. Reads only the lines that matter."""
    import json
    out, cmdr = [], None
    for p in paths:
        try:
            with open(p, "rb") as f:
                for raw in f:
                    if b'"event":"Screenshot"' not in raw and b'"Commander"' not in raw and b'"Fileheader"' not in raw:
                        continue
                    try:
                        ev = json.loads(raw)
                    except ValueError:
                        continue
                    if ev.get("event") == "Fileheader":
                        # a new session starts a part 1; a long one goes on in part 2, 3... with no LoadGame line, so
                        # it keeps its first part's commander (review 2026-10-25: those shots came out "Unknown")
                        if (ev.get("part") or 1) <= 1:
                            cmdr = None
                    elif ev.get("event") in ("LoadGame", "Commander") and ev.get("Commander" if ev["event"] == "LoadGame" else "Name"):
                        cmdr = ev.get("Commander") if ev["event"] == "LoadGame" else ev.get("Name")
                    elif ev.get("event") == "Screenshot" and ev.get("Filename"):
                        out.append({"ts": ev.get("timestamp"), "original": re.split(r"[\\/]", str(ev["Filename"]))[-1],
                                    "system": ev.get("System"), "body": ev.get("Body"), "lat": ev.get("Latitude"),
                                    "lon": ev.get("Longitude"), "heading": ev.get("Heading"), "width": ev.get("Width"),
                                    "height": ev.get("Height"), "cmdr": cmdr})
        except OSError:
            continue
    return out


FOLDERS_MAX = 1000   # folders one listing names (a huge folder is cut, and says how many more)


def drives(exists=os.path.isdir):
    """Windows' drive roots ("C:\\", "D:\\" ...); none elsewhere."""
    if os.name != "nt":
        return []
    return [f"{c}:\\" for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if exists(f"{c}:\\")]


def list_folders(path, hidden=False):
    """The Settings folder picker (the author, 2026-10-25: a browser cannot hand a page a folder's path, so the game PC
    lists its own): `path`'s subfolders, names only, never a file. "" is the home folder; a path not there yet (a
    folder to be made) starts at its nearest parent that is. hidden: dot-folders too (the Proton prefix is under
    one). {path, parent (None at a root), dirs, hidden (how many were left out), more, drives (Windows), missing,
    error}."""
    want = os.path.abspath(os.path.expanduser(path or "~"))
    p, missing = want, None
    is_file = os.path.exists(want) and not os.path.isdir(want)   # a file, not a folder (fourth in-depth review)
    while not os.path.isdir(p):
        up = os.path.dirname(p)
        if up == p:
            break
        p, missing = up, want
    if is_file:
        missing = None
    parent = os.path.dirname(p)
    out = {"path": p, "parent": None if parent == p else parent, "sep": os.sep, "dirs": [], "hidden": 0, "more": 0,
           "drives": drives(), "missing": missing, "file": want if is_file else None, "error": None}
    try:
        with os.scandir(p) as it:
            names = []
            for e in it:
                try:
                    if not e.is_dir():
                        continue
                except OSError:
                    continue
                if e.name.startswith(".") and not hidden:
                    out["hidden"] += 1
                    continue
                names.append(e.name)
    except OSError as e:
        out["error"] = f"{p} cannot be read ({e.strerror or e})"
        return out
    names.sort(key=lambda n: (n.startswith("."), n.casefold()))
    out["dirs"], out["more"] = names[:FOLDERS_MAX], max(0, len(names) - FOLDERS_MAX)
    return out
