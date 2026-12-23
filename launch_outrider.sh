#!/usr/bin/env bash
# Start ED Outrider, setting it up first when needed: makes the virtual environment (.venv) and installs
# requirements.txt on the first run, again whenever requirements.txt has changed (after a git pull), and if the
# environment is broken; otherwise it starts at once. With the in-game overlay on ([overlay] enabled = true), it also
# installs PyQt6 when missing. On a Linux desktop without the clipboard program it needs (xclip with an X display,
# X11 or XWayland; wl-copy under Wayland without one) it says how to install it, at every start until it is there. Any arguments go to Outrider
# (./launch_outrider.sh --port 8026).
# PYTHON=/path/to/python3.x picks the Python that makes the environment (3.11 or newer); otherwise python3 when it can
# install Piper's voices (scripts/python_check.py: 3.11 to 3.14, 64-bit, with venv) or already has them from the system
# (issue #27: Fedora's Python 3.15 packages), else the newest python3.14 ... python3.11 that can, else python3; a Python
# that cannot install Piper is said before the setup (issue #13).
set -euo pipefail
# relative paths in the arguments (--config my.toml, --db, --journals .) are the caller's: Outrider is started from
# the folder this was run in, with the repository's files by their full path
CALLER=$PWD
cd "$(dirname "$0")"
HERE=$PWD

# a header at every start and Settings' Restart (which runs this script again), so each run stands out in the
# terminal and in a service's log (the author, 2026-10-14); the version read from outrider/__init__.py in bash alone
# (no sed or head: the launcher runs where only bash and Python can be counted on)
banner() {
    local version="" line bar="======================================================================"
    if [ -r outrider/__init__.py ]; then
        while IFS= read -r line || [ -n "$line" ]; do
            case $line in
                '__version__ = "'*) version=${line#*\"}; version=${version%%\"*}; break ;;
            esac
        done < outrider/__init__.py
    fi
    echo
    echo "$bar"
    echo "#      ED Outrider v${version:-?}"
    echo "#"
    echo "#                       https://github.com/weslocke/ED-Outrider"
    # round 10's S6: the window is Outrider (not under the start-with-your-computer service, which has no window)
    if [ -z "${OUTRIDER_SERVICE:-}" ]; then
        echo "#"
        echo "#      This window IS Outrider: closing it stops the page."
    fi
    echo "$bar"
}
banner

VENV=.venv
STAMP="$VENV/.requirements.sha256"   # requirements.txt as it was when last installed

# hashed with Python, which this needs anyway: macOS has no sha256sum (only shasum)
# (the same hex sha256sum gave, so an existing stamp still matches); the environment's own Python when it has one
req_hash() {
    "$1" -c 'import hashlib; print(hashlib.sha256(open("requirements.txt", "rb").read()).hexdigest())' 2>/dev/null || true
}
HASHPY="${PYTHON:-python3}"
[ -x "$VENV/bin/python" ] && HASHPY="$VENV/bin/python"
want=$(req_hash "$HASHPY")
have=$(cat "$STAMP" 2>/dev/null || true)

# the environment is still in the folder it was made in. Moved with this folder (renamed: issue #21), a .venv keeps the
# old path in its scripts: its pip runs a Python that is gone (or the old copy's) and activate puts the old bin/ first
# on the PATH, while .venv/bin/python itself still works. pip's script names its Python in one of three ways:
# `#!/path/bin/python3.x`, `'''exec' "/path with spaces/bin/python3.x" ...` or `'''exec' /a/long/path/... "$0" "$@"`.
# Compared by folder (-ef), so the same folder reached through a symlink counts as here. No pip script: taken as here.
venv_here() {
    local line py="" n=0
    [ -r "$VENV/bin/pip" ] || return 0
    while [ $n -lt 2 ] && IFS= read -r line; do
        n=$((n + 1))
        case $line in
            "#!/bin/sh"*) ;;
            "#!"*) py=${line#\#!}; py=${py%% *}; break ;;
            "'''exec' \""*) py=${line#"'''exec' \""}; py=${py%%\"*}; break ;;
            "'''exec' "*) py=${line#"'''exec' "}; py=${py%% *}; break ;;
        esac
    done < "$VENV/bin/pip"
    [ -z "$py" ] || [ "${py%/*}" -ef "$VENV/bin" ]
}

needs_install() {
    [ -n "${OUTRIDER_REINSTALL:-}" ] && return 0   # asked for (an optional package that could not be built before)
    [ ! -x "$VENV/bin/python" ] && return 0
    venv_here || return 0   # moved with the folder: made again
    "$VENV/bin/python" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null || return 0   # too old: made again
    [ "$want" != "$have" ] && return 0
    "$VENV/bin/python" -c "import aiohttp" 2>/dev/null || return 0   # a broken or emptied environment
    return 1
}

if needs_install; then
    # a half-made environment (venv failed part way: python but no pip, e.g. before python3-venv was installed) is
    # made again rather than failing on every run
    if [ -x "$VENV/bin/python" ] && ! venv_here; then
        echo "$VENV was made in another folder (this one was moved or renamed): making it again"
        rm -rf "$VENV"
    elif [ -x "$VENV/bin/python" ] && ! "$VENV/bin/python" -m pip --version >/dev/null 2>&1; then
        echo "$VENV is incomplete (no pip): making it again"
        rm -rf "$VENV"
    elif [ -x "$VENV/bin/python" ] && ! "$VENV/bin/python" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then
        # made by a Python older than 3.11 (fourth in-depth review 2026-10-25: it was reused and failed on tomllib)
        echo "$VENV was made by a Python older than 3.11: making it again"
        rm -rf "$VENV"
    elif [ -e "$VENV/pyvenv.cfg" ] && [ ! -x "$VENV/bin/python" ]; then
        # its Python is gone (a dangling link after the system's Python was upgraded): venv would not replace it
        echo "$VENV's Python is gone: making it again"
        rm -rf "$VENV"
    fi
    if [ ! -x "$VENV/bin/python" ]; then
        PY="${PYTHON:-}"
        if [ -z "$PY" ]; then
            # the system's python3 when Piper's voices can be installed into it, else the newest versioned one that can
            # (issue #13: a newest Python without onnxruntime builds); none of them: python3, said below
            for cand in python3 python3.14 python3.13 python3.12 python3.11; do
                if command -v "$cand" >/dev/null 2>&1 && "$cand" scripts/python_check.py --ok >/dev/null 2>&1; then
                    PY=$cand
                    break
                fi
            done
            PY="${PY:-python3}"
        fi
        if ! command -v "$PY" >/dev/null 2>&1; then
            echo "Python not found ($PY). Install Python 3.11 or newer, or set PYTHON=/path/to/python3.x" >&2
            exit 1
        fi
        if ! "$PY" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
            echo "ED Outrider needs Python 3.11 or newer ($("$PY" --version 2>&1) found). Set PYTHON=/path/to/python3.x" >&2
            exit 1
        fi
        "$PY" scripts/python_check.py || true   # one that cannot install Piper's voices: said before the setup
        echo "Setting up ED Outrider: creating $VENV (the first time takes a minute or two: about 100 MB with Piper)"
        # a Python pip cannot install Piper into, whose system has it (issue #27: Fedora 45's Python 3.15 with
        # python3-piper-tts): the environment sees the system's packages, so Piper comes from there
        SITE=""
        "$PY" scripts/python_check.py --system >/dev/null 2>&1 && SITE=--system-site-packages
        if ! "$PY" -m venv ${SITE:+"$SITE"} "$VENV" || ! "$VENV/bin/python" -m pip --version >/dev/null 2>&1; then
            rm -rf "$VENV"   # nothing half-made left behind: the next run starts clean
            echo "Could not create $VENV. On Debian or Ubuntu: sudo apt install python3-venv" >&2
            exit 1
        fi
    fi
    echo "Installing ED Outrider's requirements into $VENV"
    "$VENV/bin/python" -m pip install --quiet --upgrade pip || true   # offline or refused: the installed pip will do
    # one line at a time when all at once fails: an optional package that will not build (evdev without the headers),
    # or no network after a git pull while the environment still works, no longer stops the start (scripts/
    # install_requirements.py: 0 all, 2 optional ones missing, 3 offline with a working environment, 1 cannot run)
    code=0
    "$VENV/bin/python" scripts/install_requirements.py requirements.txt || code=$?
    case $code in
        # hashed again with the environment's own Python: with no `python3` on the PATH (only a python3.14 picked
        # above) the first hash was empty, and the next start installed everything again (in-depth review 2026-10-25)
        0|2) req_hash "$VENV/bin/python" > "$STAMP" ;;
        3) ;;   # the stamp left as it was: the next start tries again
        *) exit 1 ;;
    esac
fi

# certifi (the root certificates every HTTPS request also trusts, outrider/tls.py) upgraded once a week: pip never
# upgrades an installed one that meets requirements.txt's floor (the author, 2026-10-14). The stamp holds the date of
# the last check, compared in Python; written only when pip got through, so an offline start tries again next time.
# Never stops Outrider from starting.
CERTIFI_STAMP="$VENV/.certifi-checked"
if ! "$VENV/bin/python" -c 'import datetime as d, sys; s = open(sys.argv[1]).read().strip(); sys.exit(not 0 <= (d.date.today() - d.date.fromisoformat(s)).days < 7)' "$CERTIFI_STAMP" >/dev/null 2>&1; then
    if "$VENV/bin/python" -m pip install --upgrade --quiet --disable-pip-version-check --retries 1 --timeout 10 certifi >/dev/null 2>&1; then
        "$VENV/bin/python" -c 'import datetime, sys; open(sys.argv[1], "w").write(datetime.date.today().isoformat() + "\n")' "$CERTIFI_STAMP" || true
    else
        echo "certifi: could not check for a newer certificate bundle (offline?); using the installed one"
    fi
fi

# the in-game overlay's PyQt6, installed when [overlay] enabled is true in the config and it is missing (never stops
# Outrider from starting). Run in the caller's folder like Outrider, so a relative --config is the same file.
(cd "$CALLER" && PYTHONPATH="$HERE${PYTHONPATH:+:$PYTHONPATH}" "$HERE/$VENV/bin/python" -m outrider.overlay_runner --setup "$@") || true

# Plot Route's clipboard copy (and auto-target's paste) on Linux needs a system program, not pip's: xclip where there is
# an X display (X11, or XWayland beside Wayland: the game reads the X11 clipboard, and on GNOME wl-copy takes the keyboard
# focus to copy), else wl-copy under Wayland (outrider/highway.py Clipboard: xclip when DISPLAY is set, else wl-copy
# when WAYLAND_DISPLAY is). Said in a block at every start while the desktop session has neither it can use, with the command for this
# system's package manager (the author, 2026-10-11). Nothing on macOS or without a desktop session (a server).
clipboard_hint() {
    [ "$(uname)" = "Darwin" ] && return 0
    local session
    if [ -n "${WAYLAND_DISPLAY:-}" ] || [ "${XDG_SESSION_TYPE:-}" = "wayland" ]; then
        session=Wayland
    elif [ -n "${DISPLAY:-}" ] || [ "${XDG_SESSION_TYPE:-}" = "x11" ]; then
        session=X11
    else
        return 0
    fi
    if [ -n "${DISPLAY:-}" ] && command -v xclip >/dev/null 2>&1; then return 0; fi
    local tool pkg pm="" focus=""
    if [ -n "${WAYLAND_DISPLAY:-}" ] && command -v wl-copy >/dev/null 2>&1; then
        # wl-copy does, but for GNOME with an X display: there it takes the keyboard focus from the game to copy
        case "${DISPLAY:+x}${XDG_CURRENT_DESKTOP:-}" in x*GNOME*) focus=1 ;; *) return 0 ;; esac
    fi
    if [ -n "${DISPLAY:-}" ] || [ "$session" = X11 ]; then tool=xclip; pkg=xclip; else tool=wl-copy; pkg=wl-clipboard; fi
    if command -v apt-get >/dev/null 2>&1; then pm="sudo apt install"
    elif command -v dnf >/dev/null 2>&1; then pm="sudo dnf install"
    elif command -v pacman >/dev/null 2>&1; then pm="sudo pacman -S"
    elif command -v zypper >/dev/null 2>&1; then pm="sudo zypper install"
    fi
    local bar="==============================================================================" on="" off=""
    if [ -t 1 ]; then on=$'\033[1;33m'; off=$'\033[0m'; fi
    echo
    echo "${on}${bar}"
    echo "  OPTIONAL: install $tool for Plot Route's clipboard copy (and auto-target's paste)"
    echo "${bar}${off}"
    echo "  Outrider copies with xclip where there is an X display (X11, or XWayland, which the game runs under) and"
    echo "  with wl-copy (the wl-clipboard package) in a Wayland session without one."
    echo "  Your desktop session is $session, and $tool is not installed."
    if [ -n "$focus" ]; then
        echo "  wl-copy is, but on GNOME it takes the keyboard focus from the game for a moment to copy."
    fi
    if [ -n "$pm" ]; then
        echo "  Install it with:"
        echo
        echo "      $pm $pkg"
        echo
        echo "  Or both, if you switch between Wayland and X11 sessions:"
        echo
        echo "      $pm wl-clipboard xclip"
        echo
    else
        echo "  Install the $pkg package with your distribution's package manager (or both: wl-clipboard and xclip)."
    fi
    if [ -n "$focus" ]; then
        echo "  Without it the copy still works, but auto-target may paste an empty system name (by default it types the"
        echo "  name, which still works); everything else works. This note shows at each start until it is installed."
    else
        echo "  Without it nothing is copied, and auto-target cannot paste the system name (by default it types the name,"
        echo "  which still works); everything else works. This note shows at each start until it is installed."
    fi
    echo "${on}${bar}${off}"
    echo
}
clipboard_hint


# shellcheck disable=SC1091
source "$VENV/bin/activate"
# Settings -> Server's Restart starts this script again in Outrider's place (same process, terminal and Ctrl-C; the
# setup above runs again, so requirements changed by a git pull are installed)
export OUTRIDER_LAUNCHER="$HERE/$(basename "$0")"
cd "$CALLER"
# the environment's Python by its full path: never whichever `python` the PATH finds first (issue #21)
exec "$HERE/$VENV/bin/python" "$HERE/ed_outrider.py" "$@"
