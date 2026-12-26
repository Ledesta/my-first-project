#!/bin/sh
# Builds amharic-academy.zip for WordPress: Plugins > Add New > Upload Plugin.
# Usage: wordpress/build.sh [output folder]
set -e
here=$(cd "$(dirname "$0")/.." && pwd); out=$(cd "${1:-.}" && pwd); tmp=$(mktemp -d)
mkdir -p "$tmp/amharic-academy/app"
cp "$here/wordpress/amharic-academy.php" "$tmp/amharic-academy/"
cp -r "$here/index.html" "$here/studio.html" "$here/css" "$here/js" "$here/fonts" "$tmp/amharic-academy/app/"
rm -f "$out/amharic-academy.zip"
(cd "$tmp" && zip -qr "$out/amharic-academy.zip" amharic-academy)
rm -r "$tmp"
echo "$out/amharic-academy.zip"
