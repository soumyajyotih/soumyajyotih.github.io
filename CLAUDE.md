# soumyajyoti.com (Hugo)

Personal homepage (live at https://soumyajyoti.com). **Read HANDOFF.md first**: status, open items, the two-machine setup (Mac and tp90), hosting/DNS and design notes. README.md explains editing, building and deploying (GitHub Pages via Actions).

Every session: `git pull` first; at the end update "Status" and "Open items" in HANDOFF.md, commit, push (a push to `main` deploys the site).

Rules:
- Content is factual about a real person: never invent publications, dates, positions or links. Leave a `<!-- TODO -->` instead.
- Templates must use `relURL` / `absURL`, no hard-coded root paths.
- Before finishing a change: `hugo --minify --panicOnWarning -d /tmp/site-check` must build cleanly.
- Publications: regenerate with `python3 tools/orcid.py`; never hand-edit `data/publications.yaml`.
- Dark mode colours are defined twice in `assets/css/main.css`; change both blocks.
- External links get `target="_blank" rel="noopener"`.
