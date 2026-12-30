#!/bin/sh
# Installs Blood for building pdbv on macOS 15 or later, on Apple Silicon. Clang and the rest come
# with Xcode or its command line tools (16.3 or later).
#   ci/setup-macos.sh FOLDER FOR BLOOD
set -eu
blood=$1
. "$(dirname "$0")/versions.sh"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
curl -fsSL --proto '=https' --retry 3 "$BLOOD_URL/blood-$BLOOD_VERSION-macos-arm64.tar.gz" -o "$work/blood.tar.gz"
echo "$BLOOD_MACOS_SHA256  $work/blood.tar.gz" | shasum -a 256 -c -
mkdir -p "$blood"
tar -xzf "$work/blood.tar.gz" -C "$blood"
"$blood/blood" --version
clang --version | head -n 1
