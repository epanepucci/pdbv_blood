#!/bin/sh
# Packs build/pdbv with its installer into dist/pdbv-VERSION-linux-x86_64.tar.gz.
# It needs the folder where ci/setup-linux.sh put Blood, for the licenses.
#   ci/package-linux.sh [FOLDER OF BLOOD]
set -eu
cd "$(dirname "$0")/.."
blood=${1:-/opt/blood}
version=$(sed -n 's/^    version: "\(.*\)"$/\1/p' package.blood)
name=pdbv-$version-linux-x86_64
rm -rf "dist/$name"
mkdir -p "dist/$name/assets" "dist/$name/licenses"
cp build/pdbv install.sh README.md LICENSE NOTICE.md "dist/$name/"
cp assets/logo.svg "dist/$name/assets/"
cp "$blood/LICENSE" "dist/$name/licenses/Blood.txt"
cp "$blood/THIRD-PARTY-NOTICES.md" "dist/$name/licenses/Blood-third-party.md"
cp /usr/local/share/wgpu-native-LICENSE "dist/$name/licenses/wgpu-native.txt"
strip "dist/$name/pdbv"
tar -czf "dist/$name.tar.gz" --owner=0 --group=0 -C dist "$name"
rm -rf "dist/$name"
echo "dist/$name.tar.gz"
