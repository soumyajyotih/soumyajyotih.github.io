# soumyajyoti.com (Hugo)

Personal homepage. README.md explains editing, building and deploying (GitHub Pages via Actions).

Rules:
- Content is factual about a real person: never invent publications, dates, positions or links. Leave a `<!-- TODO -->` instead.
- Templates must use `relURL` / `absURL`, no hard-coded root paths.
- Before finishing a change: `hugo --minify --panicOnWarning -d /tmp/site-check` must build cleanly.
