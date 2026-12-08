#!/usr/bin/env python3
"""Build the static keyness site from run_corpus.py output.

Usage: python3 tools/keyness/site.py OUT_DIR NAME=RUN_DIR [NAME=RUN_DIR ...]
  e.g. python3 tools/keyness/site.py site Pokémon=keyness/pokemon FromSoftware=keyness/fromsoft

Writes OUT_DIR/index.html (one summary table per collection) and
OUT_DIR/<collection>/<Game>.html: per language, the keywords against the other
games (Japanese ones with their partners in the other languages, other languages'
with their Japanese partner) and the keywords against general language. Only keywords (key = 1) are listed. Columns: frequency in the
game, Log Ratio against the reference, and the linked word (✓ when it is key too).
"""
import csv, glob, html, os, re, sys, unicodedata

LANG = {"ja": "Japanese", "en": "English", "fr": "French", "de": "German"}
CSS = """body{font-family:system-ui,sans-serif;margin:2rem auto;max-width:72rem;padding:0 1rem;color:#222}
table{border-collapse:collapse;margin:1rem 0 2rem;font-size:.9rem}th,td{padding:.25rem .6rem;border-bottom:1px solid #ddd;text-align:left}
th{cursor:pointer;background:#f4f4f4;position:sticky;top:0}td.n{text-align:right;font-variant-numeric:tabular-nums}
.k{color:#1a7f37}.x{color:#999}a{color:#0b5cad}p.meta{color:#555;font-size:.85rem}"""
JS = """document.querySelectorAll('th').forEach((th,i)=>th.onclick=()=>{const t=th.closest('table'),b=t.tBodies[0],
r=[...b.rows],d=th.dataset.d=th.dataset.d==='a'?'d':'a',num=r.every(x=>!x.cells[i].innerText||!isNaN(parseFloat(x.cells[i].innerText)));
r.sort((p,q)=>{let a=p.cells[i].innerText,c=q.cells[i].innerText;if(num){a=parseFloat(a)||0;c=parseFloat(c)||0}
return (a>c?1:a<c?-1:0)*(d==='a'?1:-1)});r.forEach(x=>b.appendChild(x))});"""


def page(title, body, depth=0):
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' "
            f"content='width=device-width,initial-scale=1'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body>{body}<script>{JS}</script></body></html>")


def table(head, rows, num=()):
    h = "".join(f"<th>{html.escape(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(
        f"<td class='n'>{c}</td>" if i in num else f"<td>{c}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


def read(path):
    with open(path, encoding="utf-8") as fh:
        meta = []
        pos = fh.tell()
        line = fh.readline()
        while line.startswith("#"):
            meta.append(line.strip("# \n"))
            pos = fh.tell()
            line = fh.readline()
        fh.seek(pos)
        return meta, list(csv.DictReader(fh, delimiter="\t"))


def partner(r):
    if not r or not r.get("partner"):
        return ""
    cls = "k" if r["partner_key"] == "1" else "x"
    mark = " ✓" if r["partner_key"] == "1" else ""
    return f"<span class='{cls}'>{html.escape(r['partner'])}{mark}</span>"


GENERAL = {"bccwj": "BCCWJ", "opensubtitles": "OpenSubtitles 2018"}


def result_files(run, game):
    """{lang: {"games": path, "general": (label, path)}} for one game."""
    out = {}
    for p in glob.glob(os.path.join(run, "results", game, "*__vs__*.tsv")):
        lang, ref = os.path.basename(p)[:-4].split("__vs__", 1)
        d = out.setdefault(lang, {})
        if ref.startswith("games"):
            d["games"] = p
        elif ref in GENERAL:
            d["general"] = (GENERAL[ref], p)
    return out


def game_page(name, run, game):
    res = result_files(run, game)
    agr = {}
    for p in glob.glob(os.path.join(run, "agreement", game, "ja-*__games-*.tsv")):
        t = os.path.basename(p).split("-", 1)[1].split("__")[0]
        agr[t] = read(p)[1]
    body = [f"<p><a href='../index.html'>← all games</a></p><h1>{html.escape(game)}</h1>"]
    for lang in ("ja", "en", "fr", "de"):
        d = res.get(lang, {})
        if "games" in d:
            meta, rows = read(d["games"])
            keys = [r for r in rows if r["key"] == "1"]
            if lang == "ja":
                others = [t for t in ("en", "fr", "de") if t in agr]
                link = {t: {r["word"]: r for r in agr[t] if r["lang"] == "ja"} for t in others}
                head = ["Japanese", "Frequency", "Log Ratio"] + [LANG[t] for t in others]
                body_rows = [[html.escape(r["word"]), r["f1"], r["LogRatio"]] +
                             [partner(link[t].get(r["word"])) for t in others] for r in keys]
            else:
                link = {r["word"]: r for r in agr.get(lang, []) if r["lang"] == lang}
                head = [LANG[lang], "Frequency", "Log Ratio", "Japanese"]
                body_rows = [[html.escape(r["word"]), r["f1"], r["LogRatio"], partner(link.get(r["word"]))] for r in keys]
            body.append(f"<h2>{LANG[lang]} keywords against the other games ({len(keys)})</h2>"
                        f"<p class='meta'>{html.escape(meta[0]) if meta else ''}</p>")
            body.append(table(head, body_rows, num=(1, 2)))
        if "general" in d:
            label, path = d["general"]
            meta, rows = read(path)
            keys = [r for r in rows if r["key"] == "1"]
            body.append(f"<h2>{LANG[lang]} keywords against general language: {label} ({len(keys)})</h2>"
                        f"<p class='meta'>{html.escape(meta[0]) if meta else ''}</p>")
            body.append(table([LANG[lang], "Frequency", "Log Ratio"],
                              [[html.escape(r["word"]), r["f1"], r["LogRatio"]] for r in keys], num=(1, 2)))
    return page(f"{game} keywords", "".join(body))


def count_keys(path):
    return sum(r["key"] == "1" for r in read(path)[1])


def main():
    out, runs = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
    os.makedirs(out, exist_ok=True)
    index = ["<h1>GameCordance keyness</h1>",
             "<p>Words that are key to each game, in two comparisons: against the other games of its collection, and "
             "against general language (BCCWJ for Japanese; OpenSubtitles 2018 frequency lists for English, French and "
             "German). Key means Log Ratio ≥ 1, log-likelihood ≥ 15.13, at least 10 occurrences in at least 3 text units. "
             "In the comparison with the other games, each Japanese keyword is linked to the word it shares the most "
             "aligned lines with in each translation; ✓ marks a linked word that is key too. <em>Linked keywords key</em> "
             "is the share of Japanese keywords whose linked word is key; <em>rank agreement</em> is the Spearman "
             "correlation of Log Ratio over linked pairs. A collection of one game has only the general-language "
             "comparison; rows starting with _ are a whole collection added together.</p>",
             "<p class='meta'>Pokémon text: <a href='https://github.com/abcboy101/poke-corpus'>PokéCorpus</a>. "
             "Other games: <a href='https://github.com/ProfPaq/GameCordance-corpus'>GameCordance-corpus</a> (sources in its README). "
             "Tools: <code>tools/keyness</code> in that repository.</p>"]
    for name, run in runs:
        slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", name.lower()).encode("ascii", "ignore").decode()).strip("-")
        os.makedirs(os.path.join(out, slug), exist_ok=True)
        spath = os.path.join(run, "summary.tsv")
        summ = read(spath)[1] if os.path.exists(spath) else []
        bygame = {r["game"]: r for r in summ}
        games = sorted(set(bygame) | {os.path.basename(p.rstrip("/")) for p in glob.glob(os.path.join(run, "results", "*/"))})
        langs = [t for t in ("en", "fr", "de") if summ and f"ja-{t}_spearman" in summ[0]]
        allres = {g: result_files(run, g) for g in games}
        present = [l for l in ("ja", "en", "fr", "de") if any(l in r for r in allres.values())]
        rows = []
        for g in games:
            with open(os.path.join(out, slug, g + ".html"), "w", encoding="utf-8") as fh:
                fh.write(game_page(name, run, g))
            res, r = allres[g], bygame.get(g, {})
            cells = [f"<a href='{slug}/{html.escape(g)}.html'>{html.escape(g)}</a>"]
            for l in present:
                d = res.get(l, {})
                cells.append(str(count_keys(d["games"])) if "games" in d else "")
                cells.append(str(count_keys(d["general"][1])) if "general" in d else "")
            cells += [r.get(f"ja-{t}_{k}", "") for t in langs for k in ("partner_key", "spearman")]
            rows.append(cells)
        head = ["Game"] + [f"{LANG[l]}: {k}" for l in present for k in ("vs games", "vs general")] + \
               [f"{LANG[t]}: {k}" for t in langs for k in ("linked keywords key", "rank agreement")]
        index.append(f"<h2>{html.escape(name)}</h2>")
        index.append(table(head, rows, num=tuple(range(1, len(head)))))
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page("GameCordance keyness", "".join(index)))
    print(f"{out}/index.html")


if __name__ == "__main__":
    main()
