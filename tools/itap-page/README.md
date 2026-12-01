# ITAP landing page

Single static page for https://www.itap.uni-kiel.de/theo-physik/shaldar/ that points to soumyajyoti.com.
Plain HTML and CSS, no build step, no scripts, no external requests (fonts and images are local).

## Files

| File | Purpose |
|---|---|
| `index.html` | the page |
| `style.css` | styles, light and dark mode (follows the visitor's system setting) |
| `haldar.jpg` | portrait, copy of `static/images/haldar.jpg` |
| `logo-88.png`, `favicon.ico`, `favicon-32.png`, `apple-touch-icon.png` | copies from `static/` |
| `fonts/` | Inter and Source Serif 4 (latin subset) with their OFL licences |
| `deploy.sh` | uploads the site files with rsync to www4.physik.uni-kiel.de (same server as the group website) |

## Update

Edit `index.html`, then run `./deploy.sh`. Change it only if position, office, phone or links change.
