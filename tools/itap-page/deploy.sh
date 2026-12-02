#!/usr/bin/env bash
# Upload the ITAP landing page to the institute web server (www4, same as the group website).
# Uses the "www4" entry in ~/.ssh/config (AD account supas361, group physik_itap_www).
# No -p/-t/-o/-g: existing files may be owned by another group member, and only the
# owner may chmod them or set their times. --chmod still makes every uploaded file
# readable by Apache (needed for .htaccess, see 1 Dec outage); --checksum detects changes.
set -euo pipefail
TARGET="www4:/dpool/www/itap/htdocs/theo-physik/shaldar/"
cd "$(dirname "$0")"
rsync -rlv --checksum --chmod=D755,F644 \
  index.html style.css haldar.jpg hero-spins.svg hero-spins-dark.svg logo-88.png favicon.ico favicon-32.png apple-touch-icon.png fonts \
  "$TARGET"
echo "Done: https://www.itap.uni-kiel.de/theo-physik/shaldar/"
