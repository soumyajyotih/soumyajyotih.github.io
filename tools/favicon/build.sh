#!/bin/sh
# Render the 3D skyrmion favicon and header logo with POV-Ray and composite it onto the navy tile.
# Usage: tools/favicon/build.sh   (needs povray and ImageMagick)
set -e
cd "$(dirname "$0")"
T=$(mktemp -d)
N=1024
povray +Iskyrmion.pov +O"$T/sky.png" +W$N +H$N +UA +A0.05 +AM2 +R3 -D >/dev/null 2>&1
# navy tile with soft highlight and red bottom edge (site palette), skyrmion on top,
# then rounded corners
magick -size ${N}x${N} radial-gradient:'#2c5583'-'#10233a' \
  -fill '#b5383d' -draw "rectangle 0,$((N*585/640)) $N,$N" \
  \( "$T/sky.png" -gravity center -geometry +0-$((N/40)) \) -compose Over -composite \
  \( -size ${N}x${N} xc:none -fill white -draw "roundrectangle 0,0 $((N-1)),$((N-1)) 224,224" \) \
  -compose DstIn -composite "$T/icon.png"
S=../../static
magick "$T/icon.png" -resize 768x768 -strip -depth 8 -define png:compression-level=9 $S/favicon-768.png
magick "$T/icon.png" -resize 176x176 -strip -depth 8 $S/logo.png   # header logo (44px @4x)
magick "$T/icon.png" -resize 192x192 -strip -depth 8 $S/favicon-192.png
magick "$T/icon.png" -resize 32x32 -strip -depth 8 $S/favicon-32.png
# iOS masks its own corners: full-bleed square version
magick -size ${N}x${N} radial-gradient:'#2a5280'-'#10233a' \
  \( "$T/sky.png" -resize 86% -gravity center -background none -extent ${N}x${N} \) -compose Over -composite \
  -resize 180x180 -strip -depth 8 $S/apple-touch-icon.png
magick "$T/icon.png" -define icon:auto-resize=48,32,16 $S/favicon.ico
rm -rf "$T"
