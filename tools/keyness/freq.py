#!/usr/bin/env python3
"""Count word frequencies in one game's text, per language.

Usage: python3 tools/keyness/freq.py GAME LANG [--out keyness/freq]

Writes keyness/freq/<GAME>/<LANG>.tsv with one row per word:
  word  pos  proper  freq  texts  cap_share
- Japanese: UniDic lemmas (fugashi), so kana and kanji spellings of one word
  count together. pos = UniDic pos1; proper = 1 for 固有名詞 (proper noun).
- English (and other Latin-script languages): lower-case word forms, split on
  anything that is not a letter (the tokenisation the OpenSubtitles lists use).
  cap_share = share of occurrences written with a capital letter, as a hint
  for names.
- texts = number of corpus files (qid_<File>) the word occurs in, for the
  dispersion filter. Base-game and DLC files count as separate texts.
Inline control tags (<?...?>) and literal \\n are removed before counting.
Only messages that ship in every language of the set are counted: a message is
skipped when any language has it empty or as %null% (unused and developer text),
or when the Japanese is a ローカライズテスト (rōkaraizu tesuto, localization test) row.

--key orth (Japanese only) counts UniDic's written dictionary form (orthBase,
e.g. この) instead of the lemma (此の); use it with references keyed by written
form, such as wordfreq. Output then goes to <LANG>.orth.tsv.
"""
import argparse, collections, csv, os, re, sys, unicodedata

TAG = re.compile(r"<\?[^>]*\?>|<[^>]+>")
SKIP_POS_JA = {"補助記号", "記号", "空白"}


def clean(line):
    return TAG.sub(" ", line.replace("\\n", " ")).strip()


def tokens_ja(text, tagger, key="lemma"):
    for w in tagger(text):
        f = w.feature
        pos = f.pos1
        if pos in SKIP_POS_JA:
            continue
        if key == "orth":
            lemma = unicodedata.normalize("NFKC", f.orthBase or w.surface).lower()
        else:
            lemma = (f.lemma or w.surface).split("-")[0]  # "ゴールデン-golden" -> "ゴールデン"
        if re.fullmatch(r"[\d０-９.,]+", lemma):
            continue
        yield lemma, pos, int(f.pos2 == "固有名詞"), False


WORD = re.compile(r"[^\W\d_]+")


def tokens_latin(text):
    for m in WORD.finditer(text):
        s = m.group()
        yield s.lower(), "", 0, s[0].isupper()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("game")
    ap.add_argument("lang")
    ap.add_argument("--corpus", default="corpus")
    ap.add_argument("--out", default="keyness/freq")
    ap.add_argument("--key", choices=["lemma", "orth"], default="lemma")
    a = ap.parse_args()

    gdir = os.path.join(a.corpus, a.game)
    files = sorted(f for f in os.listdir(gdir) if f.startswith(a.lang + "_"))
    if not files:
        sys.exit(f"no {a.lang}_*.txt files in {gdir}")

    if a.lang == "ja":
        import fugashi
        tagger = fugashi.Tagger()
        tok = lambda t: tokens_ja(t, tagger, a.key)
    else:
        tok = tokens_latin

    freq = collections.Counter()
    caps = collections.Counter()
    texts = collections.defaultdict(set)
    meta = {}
    for fn in files:
        name = fn[len(a.lang) + 1:-4]
        langs = sorted({f.split("_", 1)[0] for f in os.listdir(gdir)
                        if f.endswith("_" + name + ".txt") and f.split("_", 1)[1] == name + ".txt"} - {"qid"})
        cols = [open(os.path.join(gdir, f"{l}_{name}.txt"), encoding="utf-8").read().split("\n") for l in langs]
        mine = cols[langs.index(a.lang)]
        for i, line in enumerate(mine):
            msgs = [c[i].strip() if i < len(c) else "" for c in cols]
            if any(m in ("", "%null%") for m in msgs):
                continue
            if "ja" in langs and "ローカライズテスト" in msgs[langs.index("ja")]:
                continue
            for word, pos, proper, cap in tok(clean(line)):
                freq[word] += 1
                caps[word] += cap
                texts[word].add(name)
                if word not in meta or proper:
                    meta[word] = (pos, proper)

    os.makedirs(os.path.join(a.out, a.game), exist_ok=True)
    path = os.path.join(a.out, a.game, a.lang + (".orth" if a.key == "orth" else "") + ".tsv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["word", "pos", "proper", "freq", "texts", "cap_share"])
        for word, n in freq.most_common():
            pos, proper = meta[word]
            w.writerow([word, pos, proper, n, len(texts[word]),
                        round(caps[word] / n, 3)])
    print(f"{path}: {sum(freq.values())} tokens, {len(freq)} types, {len(files)} texts")


if __name__ == "__main__":
    main()
