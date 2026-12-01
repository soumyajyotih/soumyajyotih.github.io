#!/usr/bin/env bash
# Upload the ITAP landing page to the institute web server (www4, same as the group website).
# Uses the "haldar-web" entry in ~/.ssh/config (account shaldar).
set -euo pipefail
TARGET="haldar-web:/dpool/www/itap/htdocs/theo-physik/shaldar/"
cd "$(dirname "$0")"
rsync -av --chmod=D755,F644 \
  index.html style.css haldar.jpg hero-spins.svg hero-spins-dark.svg logo-88.png favicon.ico favicon-32.png apple-touch-icon.png fonts \
  "$TARGET"
echo "Done: https://www.itap.uni-kiel.de/theo-physik/shaldar/"
