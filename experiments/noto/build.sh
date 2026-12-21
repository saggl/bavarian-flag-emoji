#!/bin/bash
# Build in a new directory so an existing source tree is never modified.
set -euo pipefail
kit=$(dirname "$(realpath "$0")")
work=${1:?Supply a new build directory}
mkdir -- "$work"
cd -- "$work"
work=$PWD
url=https://deb.debian.org/debian/pool/main/f/fonts-noto-color-emoji
curl -fsSLo orig.tar.xz "$url/fonts-noto-color-emoji_2.051.orig.tar.xz"
curl -fsSLo debian.tar.xz "$url/fonts-noto-color-emoji_2.051-0+deb13u1.debian.tar.xz"
curl -fsSLo base.deb "$url/fonts-noto-color-emoji_2.051-0+deb13u1_all.deb"
sha256sum --check <<'HASHES'
ca084e447d6154ad807a3765c51cfb02a8e9ad870505fe9a5cb396116f2d39ed  orig.tar.xz
a0a6b888ac823da08b373c6d688225f5bbf0d6a1894b8b61e5cf2560d5058f6d  debian.tar.xz
03141cd51c0e9ff8ad858fcf2d8234f8a00ae4d7a0872df43a71519359c54e8c  base.deb
HASHES
dpkg-deb -x base.deb baseline
cp baseline/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf Debian.ttf
mkdir source
tar -xJf orig.tar.xz --strip-components=1 -C source
tar -xJf debian.tar.xz -C source
cd source
while read -r p; do patch --batch -p1 < "debian/patches/$p"; done < debian/patches/series
base="$work/Debian.ttf"
art="$kit/../../artwork/bavaria.svg"
echo "dac5c27651082d6c53dab5081f50d2022ddf6877d730fa919cf6a4fc2af22de0  $base" | sha256sum --check
test -f debian/patches/build-all-flags.patch
grep -Fqx 'FLAGS = $(ALL_FLAGS)' Makefile
test ! -e build
test ! -e third_party/region-flags/png/DE-BY.png
export VIRTUAL_ENV=true BYPASS_SEQUENCE_CHECK=true LC_ALL=C.UTF-8
export OMP_NUM_THREADS=1 MAGICK_THREAD_LIMIT=1
SOURCE_DATE_EPOCH=$(date -u -d "$(grep -m1 '^ -- ' debian/changelog | cut -d'>' -f2)" +%s)
export SOURCE_DATE_EPOCH
python3 "$kit/reuse.py" "$base"
# Reuse only the PNG cache. The stock Makefile assembles all font tables.
make ALL_COMPRESSED_FILES= FLAG_GLYPH_NAMES= NotoColorEmoji.ttf
cmp "$base" NotoColorEmoji.ttf
echo "Control matches the original font."

rsvg-convert -o third_party/region-flags/png/DE-BY.png "$art"
glyph=$(python3 flag_glyph_name.py DE-BY)
test "$glyph" = u1f3f4_e0064_e0065_e0062_e0079_e007f
make FLAGS=DE-BY FLAG_GLYPH_NAMES="$glyph" "build/compressed_pngs/emoji_$glyph.png"

# Keep the prototype selectable alongside the original font.
sed -i -e 's/^      Noto Color Emoji$/      Bavaria Emoji Pilot/' \
       -e 's/^      NotoColorEmoji$/      BavariaEmojiPilot/' \
       -e '/^      Version 2\.051;/s/$/;local-DE-BY/' \
       -e 's/Color emoji font using CBDT glyph data\./Local DE-BY prototype based on Noto Color Emoji 2.051./' \
       NotoColorEmoji.tmpl.ttx.tmpl
make ALL_COMPRESSED_FILES= FLAG_GLYPH_NAMES= NotoColorEmoji.ttf
mv NotoColorEmoji.ttf "$work/BavariaEmojiPilot.ttf"
cp fonts/LICENSE "$work/OFL.txt"
cp debian/copyright "$work/Debian-copyright"
cp "$kit/../../LICENSE" "$work/Bavaria-LICENSE"
cd "$work"
sha256sum BavariaEmojiPilot.ttf
