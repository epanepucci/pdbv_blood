#!/bin/sh
# Makes dist/pdbv.app from build/pdbv, and packs it into dist/pdbv-VERSION-macos-arm64.zip.
# The application has only an ad hoc signature, so macOS asks before opening it the first time.
#   ci/package-macos.sh FOLDER OF BLOOD
set -eu
cd "$(dirname "$0")/.."
blood=$1
version=$(sed -n 's/^    version: "\(.*\)"$/\1/p' package.blood)
app=dist/pdbv.app
rm -rf "$app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources/licenses"
cp build/pdbv "$app/Contents/MacOS/pdbv"
strip -x "$app/Contents/MacOS/pdbv"
cp assets/pdbv.icns "$app/Contents/Resources/"
cp LICENSE NOTICE.md "$app/Contents/Resources/"
cp "$blood/LICENSE" "$app/Contents/Resources/licenses/Blood.txt"
cp "$blood/THIRD-PARTY-NOTICES.md" "$app/Contents/Resources/licenses/Blood-third-party.md"
cat > "$app/Contents/Info.plist" <<END
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleIdentifier</key><string>io.github.epanepucci.pdbv</string>
    <key>CFBundleName</key><string>pdbv</string>
    <key>CFBundleExecutable</key><string>pdbv</string>
    <key>CFBundleIconFile</key><string>pdbv</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleShortVersionString</key><string>$version</string>
    <key>CFBundleVersion</key><string>$version</string>
    <key>LSMinimumSystemVersion</key><string>15.0</string>
    <key>LSApplicationCategoryType</key><string>public.app-category.education</string>
    <key>NSHighResolutionCapable</key><true/>
    <key>NSHumanReadableCopyright</key><string>Copyright © 1992–2026 Ezequiel Panepucci. GPL 3.0.</string>
</dict>
</plist>
END
plutil -lint "$app/Contents/Info.plist"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
rm -f "dist/pdbv-$version-macos-arm64.zip"
ditto -c -k --keepParent "$app" "dist/pdbv-$version-macos-arm64.zip"
echo "dist/pdbv-$version-macos-arm64.zip"
