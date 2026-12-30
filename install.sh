#!/bin/sh
# Adds pdbv and its icon to the applications of the desktop, for this user only.
#   ./install.sh [PROGRAM]    PROGRAM is build/pdbv if not given
#   ./install.sh --remove
set -eu
here=$(cd "$(dirname "$0")" && pwd)
data=${XDG_DATA_HOME:-$HOME/.local/share}
entry=$data/applications/pdbv.desktop
icon=$data/icons/hicolor/scalable/apps/pdbv.svg

if [ "${1:-}" = --remove ]; then
    rm -f "$entry" "$icon"
    echo "Removed $entry and $icon"
    exit
fi

program=${1:-$here/build/pdbv}
if [ ! -f "$program" ] || [ ! -x "$program" ]; then
    echo "There is no program at $program. Build it first, or name another one." >&2
    exit 1
fi
program=$(cd "$(dirname "$program")" && pwd)/$(basename "$program")
case $program in
    *[\"\\\`\$%]*) echo "The path has a character that desktop entries don't allow: $program" >&2; exit 1 ;;
esac

mkdir -p "$(dirname "$entry")" "$(dirname "$icon")"
cp "$here/assets/logo.svg" "$icon"
# The name of the file has to be the one that the window gives itself.
cat > "$entry" <<END
[Desktop Entry]
Type=Application
Name=pdbv
GenericName=Protein structure viewer
Comment=View protein structures in PDB and mmCIF files
Exec="$program" --ui %f
Icon=pdbv
Terminal=false
Categories=Science;Chemistry;
StartupWMClass=pdbv
END
echo "Wrote $entry and $icon"
