#!/bin/sh
# Installs what building pdbv on Ubuntu 22.04 or later takes: Clang, the development packages,
# wgpu-native and Blood. For machines that are thrown away, such as those of GitHub Actions.
# Run it as root:  ci/setup-linux.sh [FOLDER FOR BLOOD]
#
# The program that comes out runs on other distributions too: wgpu-native is linked into it, and
# Ubuntu 22.04 has an old enough C library.
set -eu
blood=${1:-/opt/blood}
. "$(dirname "$0")/versions.sh"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export DEBIAN_FRONTEND=noninteractive

apt-get update -qq
apt-get install -yqq --no-install-recommends ca-certificates curl gpg unzip git xz-utils \
    libx11-dev libgl-dev libfreetype-dev libfontconfig-dev libcurl4-openssl-dev \
    libwayland-dev libxkbcommon-dev libxcb1-dev libxcb-randr0-dev libharfbuzz-dev libdbus-1-dev \
    libvulkan1 mesa-vulkan-drivers libgl1-mesa-dri libglx-mesa0 xvfb xauth fonts-dejavu-core python3 binutils >/dev/null

# Clang 23.1.6 miscompiles loops, and Ubuntu's own Clang is too old for the ui package.
curl -fsSL --proto '=https' https://apt.llvm.org/llvm-snapshot.gpg.key -o "$work/llvm.key"
found=$(gpg --show-keys --with-colons "$work/llvm.key" 2>/dev/null | awk -F: '$1 == "fpr" { print $10; exit }')
[ "$found" = 6084F3CF814B57C1CF12EFD515CF4D18AF4F7421 ] || { echo "The key of apt.llvm.org is another one: $found" >&2; exit 1; }
gpg --dearmor --yes -o /usr/share/keyrings/llvm.gpg "$work/llvm.key"
release=$(. /etc/os-release && echo "$VERSION_CODENAME")
echo "deb [signed-by=/usr/share/keyrings/llvm.gpg] https://apt.llvm.org/$release/ llvm-toolchain-$release-23 main" > /etc/apt/sources.list.d/llvm.list
apt-get update -qq
apt-get install -yqq --no-install-recommends clang-23 lld-23 >/dev/null
dpkg --compare-versions "$(dpkg-query -W -f '${Version}' clang-23)" ge '1:23.1.8~' || { echo "Clang 23.1.8 or later is needed" >&2; exit 1; }
ln -sf /usr/bin/clang-23 /usr/local/bin/clang
ln -sf /usr/bin/ld.lld-23 /usr/local/bin/ld.lld

fetch() { # URL SHA256 FILE
    curl -fsSL --proto '=https' --retry 3 "$1" -o "$3"
    echo "$2  $3" | sha256sum -c --quiet
}
# Only the static library goes to /usr/local/lib, so that the program doesn't need another file.
fetch "$WGPU_URL/wgpu-linux-x86_64-release.zip" "$WGPU_LINUX_SHA256" "$work/wgpu.zip"
unzip -qo "$work/wgpu.zip" -d "$work/wgpu"
mkdir -p /usr/local/include /usr/local/lib
cp -R "$work/wgpu/include/webgpu" /usr/local/include/
cp "$work/wgpu/lib/libwgpu_native.a" /usr/local/lib/
fetch "$WGPU_LICENSE" "$WGPU_LICENSE_SHA256" /usr/local/share/wgpu-native-LICENSE

# Debian and Ubuntu give the functions of libcurl versions, which other distributions don't have:
# there, the program would warn at each start. Linking to this empty copy leaves the versions out.
for f in global_init easy_init easy_cleanup easy_setopt easy_getinfo easy_strerror multi_init multi_cleanup \
    multi_add_handle multi_remove_handle multi_perform multi_poll multi_info_read; do
    echo "void curl_$f(void) {}"
done > "$work/curl.c"
# It is only for linking. In a library folder, programs would find it instead of the real one.
mkdir -p /opt/link-only
clang -shared -nostdlib -Wl,-soname,libcurl.so.4 "$work/curl.c" -o /opt/link-only/libcurl.so
echo 'INPUT(/opt/link-only/libcurl.so)' > /usr/local/lib/libcurl.so

fetch "$BLOOD_URL/blood-$BLOOD_VERSION-linux-x86_64.tar.gz" "$BLOOD_LINUX_SHA256" "$work/blood.tar.gz"
mkdir -p "$blood"
tar -xzf "$work/blood.tar.gz" -C "$blood" --no-same-owner
"$blood/blood" --version
