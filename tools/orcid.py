#!/usr/bin/env python3
"""Regenerate data/publications.yaml, the chapter list and the journal summary from ORCID (+ Crossref for authors).

    python3 tools/orcid.py                    # fetch ORCID + Crossref (needs internet)
    python3 tools/orcid.py --from-json x.json # offline: rows [year, type, title, journal, doi, "A; B", vol, page]
    python3 tools/orcid.py --summary-only     # after editing data/impact_factors.yaml: rebuild the journal summary only

Only the standard library and PyYAML are needed. Edit the tables below to fix
titles (subscripts), skip duplicates, or rename journals; never edit the
generated YAML by hand, it is overwritten.
"""
import argparse, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

import yaml

ORCID = "0000-0002-3161-4326"
ROOT = Path(__file__).resolve().parent.parent

# ORCID works not shown on the site (cover pictures, duplicate language editions)
SKIP_DOIS = {"10.1002/andp.201870016", "10.1002/ange.202400313"}

# Not on ORCID (or no DOI there) but kept on the site
EXTRA_CHAPTERS = [
    dict(year=2012, authors="S. Haldar, S. Bhandary, P. Chandrachud, et al.",
         title="Ab initio studies on the hydrogenation at the edges and bulk of graphene",
         venue="In: <i>GraphITA 2011</i>, eds. L. Ottaviano and V. Morandi (Springer, 2012), pp. 203–208.",
         url="https://doi.org/10.1007/978-3-642-20644-3_25"),
]
SKIP_TITLES = {"Ab Initio Studies on the Hydrogenation at the Edges and Bulk of Graphene"}  # replaced by EXTRA_CHAPTERS

JOURNALS = {
    "Phys. Rev. B": "Physical Review B",
    "Rsc Advances": "RSC Advances",
    "Journal of Physics-Condensed Matter": "Journal of Physics: Condensed Matter",
    "Physica E: Low-dimensional Systems and Nanostructures": "Physica E",
}
TITLE_FIXES = [
    (r"\bFe([35])GeTe2\b", r"Fe<sub>\1</sub>GeTe<sub>2</sub>"),
    (r"\bMoS2\b", "MoS<sub>2</sub>"),
    (r"\bMX2\b", "MX<sub>2</sub>"),
    (r"^Fe-n \(n=1-6\)", "Fe<sub>n</sub> (n = 1–6)"),
    (r"triple- q state", "triple-<i>q</i> state"),
    (r"C3‐symmetric Ph6−Me", "C<sub>3</sub>-symmetric Ph<sub>6</sub>-Me"),
    (r"OAc3\b", "OAc<sub>3</sub>"),
    (r"‐", "-"),
]
CHAPTER_VENUES = {"10.5772/64297": "In: <i>Recent Advances in Graphene Research</i>, ed. P. K. Nayak (InTech, 2016)."}
AUTHOR_FIXES = {"Soumyajyoti Halder": "Soumyajyoti Haldar"}  # Crossref typo (Physica E 2014)


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "soumyajyoti.com-pubs/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch():
    works = get(f"https://pub.orcid.org/v3.0/{ORCID}/works")
    rows = []
    for g in works["group"]:
        s = g["work-summary"][0]
        ids = (s.get("external-ids") or {}).get("external-id", [])
        doi = next((e["external-id-value"] for e in ids if e["external-id-type"] == "doi"), "")
        doi = doi.split("\n")[0].replace("http://dx.doi.org/", "").replace("https://doi.org/", "")
        row = [int(s["publication-date"]["year"]["value"]), s["type"], s["title"]["title"]["value"],
               (s.get("journal-title") or {}).get("value", ""), doi, "", "", ""]
        if doi and doi not in SKIP_DOIS:
            try:
                m = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))["message"]
                row[5] = "; ".join(" ".join(x for x in (a.get("given"), a.get("family")) if x) for a in m.get("author", []))
                row[6] = m.get("volume", "")
                row[7] = m.get("article-number") or m.get("page", "")
            except Exception as e:  # keep the ORCID entry even if Crossref fails
                print(f"warning: Crossref failed for {doi}: {e}", file=sys.stderr)
        rows.append(row)
    return rows


def initials(name):
    name = AUTHOR_FIXES.get(name, name)
    parts = name.replace("‐", "-").split()
    if len(parts) < 2:
        return name
    # family name: last token, plus lowercase particles ("von Bergmann")
    i = len(parts) - 1
    while i > 0 and parts[i - 1].islower():
        i -= 1
    given, family = parts[:i], " ".join(parts[i:])
    def ini(tok):
        if re.fullmatch(r"[A-Z]\.?", tok):
            return tok[0] + "."
        return "-".join(p[0] + "." for p in tok.split("-") if p)
    return " ".join([*(ini(t) for t in given), family])


def join_authors(names):
    names = [initials(n.strip()) for n in names.split(";") if n.strip()]
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def fix_title(t):
    for pat, rep in TITLE_FIXES:
        t = re.sub(pat, rep, t)
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-json")
    ap.add_argument("--summary-only", action="store_true", help="only rebuild the journal summary from data/publications.yaml")
    a = ap.parse_args()
    if a.summary_only:
        write_summary(yaml.safe_load(open(ROOT / "data" / "publications.yaml")))
        print("journal summary rebuilt")
        return
    rows = json.load(open(a.from_json)) if a.from_json else fetch()

    articles, chapters = [], []
    for year, typ, title, journal, doi, authors, vol, page in rows:
        if doi in SKIP_DOIS or title in SKIP_TITLES:
            continue
        journal = JOURNALS.get(journal, journal)
        page = (page or "").replace("-", "–")
        e = dict(year=year, authors=join_authors(authors) if authors else "", title=fix_title(title))
        if typ == "journal-article":
            venue = journal + (f" <b>{vol}</b>" if vol else "") + (f", {page}" if page else "") + f" ({year})."
            e["venue"] = venue
            e["journal"] = journal
        else:
            e["venue"] = CHAPTER_VENUES.get(doi, f"In: <i>{journal}</i> ({year}).")
        if doi:
            e["url"] = "https://doi.org/" + doi
        (articles if typ == "journal-article" else chapters).append(e)

    articles.sort(key=lambda p: -p["year"])  # stable: keeps ORCID order within a year
    chapters = sorted(chapters + EXTRA_CHAPTERS, key=lambda p: -p["year"])

    dump = lambda obj, f: yaml.safe_dump(obj, open(ROOT / "data" / f, "w"), allow_unicode=True, sort_keys=False, width=1000)
    dump(articles, "publications.yaml")
    other = yaml.safe_load(open(ROOT / "data" / "other_pubs.yaml"))
    other["chapters"] = chapters
    dump(other, "other_pubs.yaml")
    write_summary(articles)
    print(f"{len(articles)} articles, {len(chapters)} chapters written")


def site_author():
    """highlightAuthor from hugo.toml (e.g. "S. Haldar"), used for the first-author count."""
    m = re.search(r'highlightAuthor\s*=\s*"([^"]+)"', (ROOT / "hugo.toml").read_text())
    return m.group(1) if m else "S. Haldar"


def write_summary(articles):
    """Per-journal paper counts + impact factors -> data/journal_summary.yaml (sorted by IF, high to low).
    New journals are appended to data/impact_factors.yaml with null so only the number needs filling in."""
    ifp = ROOT / "data" / "impact_factors.yaml"
    text = ifp.read_text()
    ifs = yaml.safe_load(text) or {}
    table = ifs.get("journals") or {}
    counts = {}
    for a in articles:
        counts[a["journal"]] = counts.get(a["journal"], 0) + 1
    missing = [j for j in counts if j not in table]
    if missing:
        add = "".join(f'  {json.dumps(j, ensure_ascii=False)}: null   # TODO: add impact factor\n' for j in sorted(missing))
        ifp.write_text(text.rstrip("\n") + "\n" + add)
        for j in missing:
            table[j] = None
    unfilled = sorted(j for j in counts if table.get(j) is None)
    if unfilled:
        print("note: no impact factor yet for: " + "; ".join(unfilled) + "  (edit data/impact_factors.yaml)", file=sys.stderr)
    abp = ROOT / "data" / "journal_abbrev.yaml"
    abtext = abp.read_text() if abp.exists() else ""
    abbrev = yaml.safe_load(abtext) or {}
    new_ab = [j for j in counts if j not in abbrev]
    if new_ab:
        abp.write_text(abtext.rstrip("\n") + "\n" + "".join(f"{json.dumps(j, ensure_ascii=False)}: {json.dumps(j, ensure_ascii=False)}\n" for j in sorted(new_ab)))
        for j in new_ab:
            abbrev[j] = j
    rows = [dict(journal=j, abbrev=abbrev.get(j, j), count=n, impact_factor=table.get(j)) for j, n in counts.items()]
    # table (impact factors visible): highest IF first
    rows.sort(key=lambda r: (r["impact_factor"] is None, -(r["impact_factor"] or 0), -r["count"], r["journal"].lower()))
    # chips (no IF shown): most papers first, ties by IF
    chips = sorted(rows, key=lambda r: (-r["count"], r["impact_factor"] is None, -(r["impact_factor"] or 0), r["journal"].lower()))
    first = sum(1 for a in articles if a["authors"].startswith(site_author()))
    out = dict(source=ifs.get("source", ""), total=sum(counts.values()), journals=len(counts),
               first_author=first, since=min(a["year"] for a in articles),
               rows=rows, chips=[dict(journal=r["journal"], abbrev=r["abbrev"], count=r["count"], impact_factor=r["impact_factor"]) for r in chips])
    yaml.safe_dump(out, open(ROOT / "data" / "journal_summary.yaml", "w"), allow_unicode=True, sort_keys=False, width=1000)


if __name__ == "__main__":
    main()
