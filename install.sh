#!/bin/sh
# Copies pdbv to ~/.local/bin and adds it and its icon to the applications of the desktop, for
# this user only. Run it again after building to install the new version.
#   ./install.sh [PROGRAM]    if not given, the one beside this script or in build
#   ./install.sh --remove
set -eu
here=$(cd "$(dirname "$0")" && pwd)
data=${XDG_DATA_HOME:-$HOME/.local/share}
bin=$HOME/.local/bin/pdbv
entry=$data/applications/pdbv.desktop
icon=$data/icons/hicolor/scalable/apps/pdbv.svg

# Whether the program in ~/.local/bin was put there by this script: then the entry starts it.
ours() { [ -f "$entry" ] && grep -qxF "Exec=\"$bin\" %f" "$entry"; }

if [ "${1:-}" = --remove ]; then
    if ours; then
        rm -f "$bin"
        echo "Removed $bin"
    fi
    rm -f "$entry" "$icon"
    echo "Removed $entry and $icon"
    exit
fi

built=$here/build/pdbv
# A downloaded release has the program and no source.
if [ ! -d "$here/src" ]; then built=$here/pdbv; fi
program=${1:-$built}
if [ ! -f "$program" ] || [ ! -x "$program" ]; then
    echo "There is no program at $program. Build it first, or name another one." >&2
    exit 1
fi
case $bin in
    *[\"\\\`\$%]*) echo "The path has a character that desktop entries don't allow: $bin" >&2; exit 1 ;;
esac

if { [ -e "$bin" ] || [ -L "$bin" ]; } && ! ours; then
    echo "There is another program at $bin. Move it away first." >&2
    exit 1
fi
if [ $# -eq 0 ] && [ -d "$here/src" ] && [ -n "$(find "$here/src" -name '*.blood' -newer "$program" | head -n 1)" ]; then
    echo "Note: some source files are newer than $program. If they were changed, build and install again." >&2
fi

mkdir -p "$(dirname "$bin")" "$(dirname "$entry")" "$(dirname "$icon")"
# A copy that takes the place of the old one also works while that is running.
new=$bin.new.$$
trap 'rm -f "$new"' EXIT
cp "$program" "$new"
chmod 755 "$new"
mv -f "$new" "$bin"
cp "$here/assets/logo.svg" "$icon"
# The name of the file has to be the one that the window gives itself.
cat > "$entry" <<END
[Desktop Entry]
Type=Application
Name=pdbv
GenericName=Protein structure viewer
Comment=View protein structures in PDB and mmCIF files
Exec="$bin" %f
Icon=pdbv
Terminal=false
Categories=Science;Chemistry;
StartupWMClass=pdbv
END
echo "Wrote $bin, $entry and $icon"
case :$PATH: in
    *:"$(dirname "$bin")":*) ;;
    *) echo "$(dirname "$bin") is not in your PATH, so a shell doesn't find pdbv by its name." ;;
esac
