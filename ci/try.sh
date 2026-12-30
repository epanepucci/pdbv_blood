#!/bin/sh
# Tries a built pdbv: it fetches an entry, draws it and its plots to a picture, and opens its
# window for a moment.
#   ci/try.sh PROGRAM FOLDER      The folder gets the entry and screenshot.png.
# On Linux it starts a virtual display, so no window appears.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
program=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
mkdir -p "$2"
cd "$2"
# Settings and maps of the user stay out of it.
XDG_CONFIG_HOME=$PWD/home/config XDG_DATA_HOME=$PWD/home/data XDG_CACHE_HOME=$PWD/home/cache
export XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME

show() { "$@"; }
if [ "$(uname)" = Linux ]; then
    unset WAYLAND_DISPLAY
    show() { xvfb-run -a -s '-screen 0 1600x1000x24' "$@"; }
fi

"$program" --help | grep -q 'Usage: pdbv'
# The Protein Data Bank may be out of reach for a moment.
for n in 1 2 3; do
    rm -f screenshot.png
    if show "$program" --fetch 1CRN --headless --atoms --plots --spin 4 --shot screenshot.png; then break; fi
    [ "$n" -lt 3 ] || exit 1
    sleep 10
done
python3 "$here/look.py" screenshot.png
if [ -z "${NO_WINDOW:-}" ]; then show "$program" --plots --spin 10 1CRN.cif.gz | tail -n 1; fi
