#!/usr/bin/env python3
"""Build the static keyness site from run_corpus.py output.

Usage: python3 tools/keyness/site.py OUT_DIR NAME=RUN_DIR [NAME=RUN_DIR ...]
  e.g. python3 tools/keyness/site.py site Pokémon=keyness/pokemon FromSoftware=keyness/fromsoft

Writes OUT_DIR/index.html (one summary table per collection) and
OUT_DIR/<collection>/<Game>.html (each game's Japanese keywords with their
partners in the other languages, then each other language's keywords with their
Japanese partner). Only keywords (key = 1) are listed. Columns: frequency in the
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


def game_page(name, run, game):
    res = {os.path.basename(p).split("__vs__")[0]: p for p in glob.glob(os.path.join(run, "results", game, "*__vs__games-*.tsv"))}
    agr = {}
    for p in glob.glob(os.path.join(run, "agreement", game, "ja-*__games-*.tsv")):
        t = os.path.basename(p).split("-", 1)[1].split("__")[0]
        agr[t] = read(p)[1]
    body = [f"<p><a href='../index.html'>← all games</a></p><h1>{html.escape(game)}</h1>"]
    if "ja" in res:
        meta, rows = read(res["ja"])
        body.append(f"<p class='meta'>{html.escape(meta[0]) if meta else ''}</p>")
        others = [t for t in ("en", "fr", "de") if t in agr]
        link = {t: {r["word"]: r for r in agr[t] if r["lang"] == "ja"} for t in others}
        keys = [r for r in rows if r["key"] == "1"]
        body.append(f"<h2>Japanese keywords ({len(keys)})</h2>")
        body.append(table(["Japanese", "Frequency", "Log Ratio"] + [LANG[t] for t in others],
                          [[html.escape(r["word"]), r["f1"], r["LogRatio"]] + [partner(link[t].get(r["word"])) for t in others]
                           for r in keys], num=(1, 2)))
    for t in ("en", "fr", "de"):
        if t not in res:
            continue
        meta, rows = read(res[t])
        keys = [r for r in rows if r["key"] == "1"]
        link = {r["word"]: r for r in agr.get(t, []) if r["lang"] == t}
        body.append(f"<h2>{LANG[t]} keywords ({len(keys)})</h2><p class='meta'>{html.escape(meta[0]) if meta else ''}</p>")
        body.append(table([LANG[t], "Frequency", "Log Ratio", "Japanese"],
                          [[html.escape(r["word"]), r["f1"], r["LogRatio"], partner(link.get(r["word"]))] for r in keys],
                          num=(1, 2)))
    return page(f"{game} keywords", "".join(body))


def main():
    out, runs = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
    os.makedirs(out, exist_ok=True)
    index = ["<h1>GameCordance keyness</h1>",
             "<p>Words that are key to each game: much more frequent in the game than in the other games of its "
             "collection (Log Ratio ≥ 1, log-likelihood ≥ 15.13, at least 10 occurrences in at least 3 script files). "
             "Each Japanese keyword is linked to the word it shares the most aligned lines with in each translation; "
             "✓ marks a linked word that is key too. <em>Linked keywords key</em> is the share of Japanese keywords "
             "whose linked word is key; <em>rank agreement</em> is the Spearman correlation of Log Ratio over linked pairs.</p>",
             "<p class='meta'>Pokémon text: <a href='https://github.com/abcboy101/poke-corpus'>PokéCorpus</a>. "
             "FromSoftware text: <a href='https://github.com/ProfPaq/GameCordance-corpus'>GameCordance-corpus</a>. "
             "Tools: <code>tools/keyness</code> in that repository.</p>"]
    for name, run in runs:
        slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", name.lower()).encode("ascii", "ignore").decode()).strip("-")
        os.makedirs(os.path.join(out, slug), exist_ok=True)
        _, summ = read(os.path.join(run, "summary.tsv"))
        langs = [t for t in ("en", "fr", "de") if summ and f"ja-{t}_spearman" in summ[0]]
        rows = []
        for r in summ:
            g = r["game"]
            with open(os.path.join(out, slug, g + ".html"), "w", encoding="utf-8") as fh:
                fh.write(game_page(name, run, g))
            rows.append([f"<a href='{slug}/{html.escape(g)}.html'>{html.escape(g)}</a>", r.get("ja_keywords", "")]
                        + [r.get(f"ja-{t}_{k}", "") for t in langs for k in ("partner_key", "spearman")])
        index.append(f"<h2>{html.escape(name)}</h2>")
        index.append(table(["Game", "Japanese keywords"] +
                           [f"{LANG[t]}: {k}" for t in langs for k in ("linked keywords key", "rank agreement")],
                           rows, num=tuple(range(1, 2 + 2 * len(langs)))))
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page("GameCordance keyness", "".join(index)))
    print(f"{out}/index.html")


if __name__ == "__main__":
    main()
