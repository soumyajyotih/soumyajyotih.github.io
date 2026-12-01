#!/usr/bin/env bash
# Upload the ITAP landing page to the institute web server (same setup as the group website).
# Check the account name once Patrick has sent the details.
set -euo pipefail

TARGET="haldar@www4.physik.uni-kiel.de:/dpool/www/itap/htdocs/theo-physik/haldar/"

cd "$(dirname "$0")"
# Only the site files; scripts and notes stay local.
rsync -av --chmod=D755,F644 \
  index.html style.css haldar.jpg logo-88.png favicon.ico favicon-32.png apple-touch-icon.png fonts \
  "$TARGET"

echo "Done: https://www.itap.uni-kiel.de/theo-physik/haldar/"
