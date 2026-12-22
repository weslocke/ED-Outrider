#!/usr/bin/env bash
# One-command check for a change to ED Outrider: unit tests, lint, the page's JavaScript syntax, then the page
# smoke test (tests/page_smoke.js, jsdom) against a scratch server built from the synthetic sample journals in
# tests/fixtures/journals.
#
#   scripts/verify.sh
#   scripts/verify.sh --smoke here,bio   a partial pass while working: only those smoke blocks (labels or their starts;
#                                        node tests/page_smoke.js --list names them), no unit tests or lint. Never a
#                                        verify PASS: a commit still needs the full run. It exits 3 when its blocks
#                                        pass (0 is a full PASS only), 1 when they fail.
#
# Needs: pip install -r requirements.txt -r requirements-dev.txt, and npm install (jsdom) in the repo root.
# Environment: PYTHON (default .venv/bin/python if present, else python3), NODE_MODULES (default ./node_modules),
# PORT (default: a free one picked at random), VERBOSE=1 (print every smoke line and the server log), VERIFY_SERIAL=1
# (the smoke test after the rest, as with fewer than 4 cores; otherwise it runs in the background beside the unit tests
# and is reported in its place, after them).
# ED_JOURNALS is ignored: the scratch server always reads the fixture journals (--journals).
#
# Safe by construction: it never reads or writes your own data/ (ed_outrider.sqlite, ...) or ed_outrider.toml, never uses
# port 8025, never plays audio, never presses keys (auto honk off) or opens input devices (co-pilot off), makes
# no backups, never writes a service (systemd user unit, Startup entry) where yours would go, and stays offline (Spansh,
# EDSM, Inara, GitHub, EDAstro, Canonn and voice downloads are pointed at a closed local port).
# Everything it makes goes in a mktemp folder that is deleted at the end; the server is stopped by its PID.
set -u
cd "$(dirname "$0")/.." || exit 1

# --smoke <labels>: a partial smoke run (the review's #2); otherwise SMOKE_ONLY is cleared, so an exported one can never
# quietly shrink the full verify
PARTIAL=""
if [ "${1:-}" = "--smoke" ]; then
  if [ -z "${2:-}" ]; then echo "usage: scripts/verify.sh --smoke label[,label...]  (node tests/page_smoke.js --list names them)"; exit 2; fi
  PARTIAL=1; export SMOKE_ONLY="$2"
else
  unset SMOKE_ONLY
fi

PY=${PYTHON:-}
if [ -z "$PY" ]; then
  if [ -x .venv/bin/python ]; then PY=.venv/bin/python; else PY=python3; fi
fi
MODS=${NODE_MODULES:-node_modules}
FAIL=0
step() { printf '\n=== %s\n' "$*"; }

# checked before anything runs (complete review 2026-10-30): a full run without the dev tools ended in PASS with lint and
# the EDDN schema tests not run, and an exported PORT another Outrider listens on had the smoke test click on it
if [ -z "$PARTIAL" ]; then
  if ! "$PY" -m pyflakes --version >/dev/null 2>&1 && ! command -v pyflakes >/dev/null 2>&1; then
    echo "FAIL: pyflakes is missing for $PY: pip install -r requirements-dev.txt"; exit 1
  fi
  if ! "$PY" -c 'import jsonschema' >/dev/null 2>&1; then
    echo "FAIL: jsonschema is missing for $PY (the EDDN schema tests need it): pip install -r requirements-dev.txt"; exit 1
  fi
fi
if [ -n "${PORT:-}" ]; then
  if [ "$PORT" = 8025 ]; then echo "refusing port 8025 (the default port of a real Outrider)"; exit 1; fi
  if ! "$PY" -c 'import socket, sys; socket.socket().bind(("127.0.0.1", int(sys.argv[1])))' "$PORT" >/dev/null 2>&1; then
    echo "refusing PORT=$PORT: something already listens on it (another Outrider?); unset PORT and a free one is picked"; exit 1
  fi
fi

TMP=$(mktemp -d "${TMPDIR:-/tmp}/outrider-verify.XXXXXX") || exit 1
PID=""         # the scratch server, started by this shell itself: never orphaned, whatever stops the run
SMOKE_JOB=""   # the smoke test running in the background (round 10's S7)
cleanup() {
  if [ -n "$SMOKE_JOB" ] && kill -0 "$SMOKE_JOB" 2>/dev/null; then
    kill "$SMOKE_JOB" 2>/dev/null
    if [ -s "$TMP/smoke.node" ]; then kill "$(cat "$TMP/smoke.node")" 2>/dev/null; fi
  fi
  if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
    kill "$PID" 2>/dev/null
    for _ in $(seq 1 50); do kill -0 "$PID" 2>/dev/null || break; sleep 0.2; done
    kill -9 "$PID" 2>/dev/null
  fi
  rm -rf "$TMP"
}
trap cleanup EXIT
# Ctrl-C or a kill ends the run (the EXIT trap cleans up), never going on to the next step without its server
trap 'exit 130' INT
trap 'exit 143' TERM

# The smoke test in the background beside the unit tests, lint and page unit tests (round 10's S7), unless the machine
# has fewer than 4 cores, VERIFY_SERIAL=1 or a partial --smoke run: then after them, as before. Either way its section
# is printed in the same place, after the page unit tests.
SMOKE_BG=""
if [ -z "$PARTIAL" ] && [ "${VERIFY_SERIAL:-}" != 1 ] && [ "$(nproc 2>/dev/null || echo 1)" -ge 4 ]; then SMOKE_BG=1; fi
SMOKE_SKIP=""   # why the smoke test cannot run, said in its section

# The scratch server, started by this shell (so $PID is the trap's to stop); SMOKE_SKIP says why it cannot be.
start_server() {
  if ! command -v node >/dev/null 2>&1; then SMOKE_SKIP="skipped: no node"; return; fi
  if [ ! -d "$MODS/jsdom" ]; then SMOKE_SKIP="jsdom not found in $MODS: run npm install (or set NODE_MODULES)"; FAIL=1; return; fi
  PORT=${PORT:-$("$PY" -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')}
  if [ "$PORT" = 8025 ]; then echo "refusing port 8025 (the default port of a real Outrider)"; exit 1; fi
  mkdir -p "$TMP/journals" "$TMP/backups"
  cp tests/fixtures/journals/* "$TMP/journals/"
  cp resources/speech.json "$TMP/speech.json"   # a 👎 ban writes speech_banned.json beside it: keep that out of the repo
  # a fresh database, built from the sample journals at start (never ed_outrider.sqlite)
  cat > "$TMP/scratch.toml" <<EOF
# scratch config written by scripts/verify.sh
[journals]
live = ["$TMP/journals"]
legacy = []

[server]
host = "127.0.0.1"
port = $PORT
password = "smoke"   # the page still loads from this PC (loopback needs no sign-in)
db = "$TMP/scratch.sqlite"
backup_dir = "$TMP/backups"
backup_every_days = 0
speech_file = "$TMP/speech.json"
open_browser = false   # never a browser opened by the scratch server's fresh database

[spansh]
watch_firsts = false

[speech]
server_player = "off"

[autohonk]
enabled = false

[copilot]
enabled = false
EOF
  # Offline: every outside service goes to a closed local port, the bio-rules check keeps the shipped copy
  # (it would otherwise rewrite resources/bio_rules.json) and a missing Piper voice is not downloaded.
  # --journals: the fixture copy, whatever ED_JOURNALS says (the flag beats the environment, which beats the config)
  # OUTRIDER_NO_OVERLAY_WINDOW: never the overlay window on this machine's screen (Outrider runs it on a game PC)
  OUTRIDER_NO_OVERLAY_WINDOW=1 "$PY" - --config "$TMP/scratch.toml" --db "$TMP/scratch.sqlite" --port "$PORT" --host 127.0.0.1 --journals "$TMP/journals" \
      >"$TMP/server.log" 2>&1 <<'EOF' &
import os, sys
sys.path.insert(0, ".")
import ed_outrider, outrider.tts
OFF = "http://127.0.0.1:9/offline"
for k in ("SPANSH_SEARCH", "SPANSH_BODY_SEARCH", "SPANSH_STATION_SEARCH", "EDSM_SYSTEM", "EDSM_SPHERE", "EDSM_BODIES",
          "SPANSH_ROUTE", "SPANSH_GENERIC_ROUTE", "SPANSH_SYSTEM_NAMES", "SPANSH_SYSTEM_SEARCH", "SPANSH_RICHES",
          "SPANSH_EXO", "SPANSH_COMMODITIES", "SPANSH_TRADE", "SPANSH_TOURIST", "SPANSH_FC", "SPANSH_STATION"):
    setattr(ed_outrider, k, OFF)
ed_outrider.SPANSH_DUMP = OFF + "/{id64}"
ed_outrider.SPANSH_RESULTS = OFF + "/{job}"
ed_outrider.RELEASES_LATEST = OFF   # the update check never asks GitHub from here
import outrider.eddn
outrider.eddn.UPLOAD_URL = OFF        # nor EDDN (uploads are off there anyway)
outrider.edsm.UPLOAD_URL = outrider.edsm.DISCARD_URL = OFF   # nor EDSM's journal upload
import outrider.inara, outrider.readclient, outrider.codex_images
outrider.inara.URL = OFF             # nor Inara (its upload and the key Check)
import outrider.eddb2
outrider.eddb2.BASE_URL = OFF        # nor EDDB2 (its reports, live link, flight plans and the key Check)
for k in outrider.readclient.URLS:   # nor EDSM's account reads (the key Check, its flight log)
    setattr(outrider.readclient, k, OFF)
outrider.codex_images.REF = OFF      # nor Canonn for the checklists' pictures (the shipped list stays)
import outrider.canonn_sites         # nor for a body's known sites (the body panel's Pins)
outrider.canonn_sites.SETTLEMENT_URL = outrider.canonn_sites.POI_URL = OFF
ed_outrider.DSSA_URL = OFF          # nor EDAstro for the DSSA list
ed_outrider.GEC_URL = OFF           # nor for its catalogued sights
ed_outrider.Clipboard.TOOLS = ()   # the desktop clipboard is never touched by the smoke test
ed_outrider.Clipboard.READ_TOOLS = ()   # nor read (the 📋 buttons)
import outrider.service   # nor your own ~/.config/systemd/user or Startup folder, nor systemctl (S70's service)
outrider.service.TARGET_DIR = os.path.join(os.path.dirname(sys.argv[sys.argv.index("--db") + 1]), "service")
def _no_systemctl(cmd, **kw):
    raise OSError("verify.sh never runs systemctl")
outrider.service.RUNNER = _no_systemctl
if outrider.bio:
    outrider.bio.update_if_newer = lambda path=None, log=print: None
    outrider.bio.EXPLODATA = OFF   # S7's Retry fails here, never writing resources/bio_colours.json
outrider.tts.Speaker._download = lambda self, name, status=None: False
# your own pronunciations (data/pronounce.json) are never read or written from here: a scratch file beside the database
outrider.tts.PRONOUNCE.own = os.path.join(os.path.dirname(sys.argv[sys.argv.index("--db") + 1]), "pronounce.json")
ed_outrider.main(sys.argv[1:])
EOF
  PID=$!
}

# Waits for the scratch server, then runs the smoke test; everything it learns goes into files (it may run in a
# background subshell, whose variables never come back): smoke.up (1 once the server was ready), smoke.log, smoke.rc
# (the smoke test's exit code), smoke.node (its PID, for the cleanup trap).
smoke_job() {
  local up=0
  for _ in $(seq 1 60); do
    if ! kill -0 "$PID" 2>/dev/null; then break; fi
    # ready = the real page is served: while it starts, a starting page answers on the port (S9) and /api/starting
    # says what it is doing; the real app answers "ready"
    if "$PY" -c "import json,urllib.request,sys; sys.exit(json.load(urllib.request.urlopen('http://127.0.0.1:$PORT/api/starting', timeout=2)).get('phase') != 'ready')" 2>/dev/null; then up=1; break; fi
    sleep 1
  done
  echo "$up" >"$TMP/smoke.up"
  if [ "$up" != 1 ]; then return; fi
  sleep 2
  node tests/page_smoke.js "$PORT" "$MODS" >"$TMP/smoke.log" 2>&1 &
  echo $! >"$TMP/smoke.node"
  wait $!
  echo $? >"$TMP/smoke.rc"
}

if [ -n "$SMOKE_BG" ]; then
  start_server
  if [ -n "$PID" ]; then smoke_job & SMOKE_JOB=$!; fi
fi

if [ -z "$PARTIAL" ]; then
step "unit tests ($PY)"
# ResourceWarnings shown (they are raised in finalizers, so -W error would not fail the run): any in the log fails it
if "$PY" -W always::ResourceWarning -m unittest discover tests 2>"$TMP/unit.log"; then tail -3 "$TMP/unit.log"; else tail -40 "$TMP/unit.log"; FAIL=1; fi
if grep -q "ResourceWarning" "$TMP/unit.log"; then
  echo "the tests leak resources (close every database and file a test opens):"; grep -m 10 -A1 "ResourceWarning" "$TMP/unit.log"; FAIL=1
fi

step "pyflakes (any warning fails)"
if "$PY" -m pyflakes --version >/dev/null 2>&1; then
  if "$PY" -m pyflakes ed_outrider.py outrider/*.py tests/*.py; then echo "no warnings"; else FAIL=1; fi
elif command -v pyflakes >/dev/null 2>&1; then
  if pyflakes ed_outrider.py outrider/*.py tests/*.py; then echo "no warnings"; else FAIL=1; fi
else
  echo "pyflakes not installed (pip install -r requirements-dev.txt)"; FAIL=1
fi
fi

step "node --check static/page.js static/obs.js"
if ! command -v node >/dev/null 2>&1; then echo "node not found (Node.js 22 or newer is needed)"; FAIL=1
elif node --check static/page.js && node --check static/obs.js; then echo "ok"; else FAIL=1; fi

step "page unit tests (page.js's own functions, jsdom from disk, no server)"
if ! command -v node >/dev/null 2>&1; then
  echo "skipped: no node"
elif [ ! -d "$MODS/jsdom" ]; then
  echo "jsdom not found in $MODS: run npm install (or set NODE_MODULES)"; FAIL=1
elif ! "$PY" -c 'import json, ed_outrider; print(json.dumps(dict(ed_outrider.SEARCH_OPTIONS, mining=[])))' >"$TMP/search_options.json"; then
  echo "could not write the search options for it"; FAIL=1
# a fixed locale: numbers are formatted by toLocaleString
elif LC_ALL=en_US.UTF-8 node tests/page_unit.js "$TMP/search_options.json" "$MODS" >"$TMP/page_unit.log" 2>&1; then
  tail -1 "$TMP/page_unit.log"
else
  grep -v "^OK" "$TMP/page_unit.log" | head -30; FAIL=1
fi

step "page smoke test on a scratch server"
if [ -n "$SMOKE_BG" ]; then
  if [ -n "$SMOKE_JOB" ]; then wait "$SMOKE_JOB"; SMOKE_JOB=""; fi
else
  start_server
  if [ -n "$PID" ]; then smoke_job; fi
fi
if [ -n "$SMOKE_SKIP" ]; then
  echo "$SMOKE_SKIP"
elif [ "$(cat "$TMP/smoke.up" 2>/dev/null)" != 1 ]; then
  echo "scratch server did not start:"; tail -30 "$TMP/server.log"; FAIL=1
else
  smoke_rc=$(cat "$TMP/smoke.rc" 2>/dev/null || echo "none")   # the exit code, through its file
  if [ -n "${VERBOSE:-}" ]; then cat "$TMP/smoke.log"; else grep -v '^OK' "$TMP/smoke.log"; fi
  ok=$(grep -c '^OK' "$TMP/smoke.log"); bad=$(grep -c '^FAIL' "$TMP/smoke.log")
  echo "smoke: $ok OK, $bad FAIL ($(grep -m1 '^ran ' "$TMP/smoke.log" | sed 's/^ran //'))"
  if [ "$bad" != 0 ] || [ "$ok" = 0 ] || [ "$smoke_rc" != 0 ]; then FAIL=1; fi
  if [ -n "${VERBOSE:-}" ]; then echo "--- server log"; cat "$TMP/server.log"; fi
  # SIGTERM (docker stop, systemd) stops it as Ctrl-C does: its cleanup runs and it exits 0
  kill -TERM "$PID" 2>/dev/null; wait "$PID"; rc=$?; PID=""
  if [ "$rc" != 0 ] || ! grep -q "stopped cleanly" "$TMP/server.log"; then
    echo "the scratch server did not stop cleanly on SIGTERM (exit $rc):"; tail -15 "$TMP/server.log"; FAIL=1
  fi
  if grep -q "Traceback" "$TMP/server.log"; then
    echo "server log has a traceback:"; grep -n -A12 "Traceback" "$TMP/server.log" | head -40; FAIL=1
  fi
fi

step "result"
if [ -n "$PARTIAL" ]; then
  if [ "$FAIL" = 0 ]; then echo "SMOKE PASS (partial: $SMOKE_ONLY; not a verify PASS)"; else echo "FAILED (partial: $SMOKE_ONLY)"; fi
  # never 0 (review 8): "commit on exit 0" must not take a run that skipped the unit tests, lint and most of the smoke
  if [ "$FAIL" = 0 ]; then exit 3; fi
elif [ "$FAIL" = 0 ]; then echo "PASS"; else echo "FAILED"; fi
exit "$FAIL"
