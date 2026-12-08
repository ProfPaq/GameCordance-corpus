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
- texts = number of text units the word occurs in, for the dispersion filter.
  A text unit is the message ID minus its last part: a file for FromSoftware
  games (TalkMsg), a script file for Pokémon (sv.bg_event, dp.196). A game with
  fewer than 10 such units (TCG Pocket, Battle Revolution) is split finer, in
  blocks of 500 consecutive messages.
Works on this repo and on PokéCorpus (abcboy101/poke-corpus) via --corpus.
Japanese falls back to ja-Hrkt for kana-only games; ruby {kanji|reading} and
<kanji:reading> (Pokopia) are reduced to the kanji, and [VAR …], [~ N], \\n, \\r, \\c codes are removed.
Inline control tags (<?...?>) and literal \\n are removed before counting.
Only messages present in LANG and every --require language (default ja,en) are
counted: a message is skipped when any of them is empty or %null% (unused and
developer text),
or when the Japanese is a ローカライズテスト (rōkaraizu tesuto, localization test) row.

--compounds katakana (Japanese only; the default from 2026-12-04, agreed by the
user) joins runs of katakana into one word (メス+メル -> メスメル, ビッ+パ -> ビッパ).
--compounds none counts UniDic short units as they come (<LANG>.split.tsv).
--compounds all keeps all compounds whole: runs of nouns, prefixes and
suffixes (honorifics such as さま excluded), runs of katakana, and a verb stem
followed by a noun become one word, keyed by its written form (黄金律, 褪せ人,
ビッパ). Output goes to <LANG>.cmp.tsv. Tested 2026-12-04 on Elden Ring: it
spreads one name over many compounds and lowers agreement; katakana is better.

--key orth (Japanese only) counts UniDic's written dictionary form (orthBase,
e.g. この) instead of the lemma (此の); use it with references keyed by written
form, such as wordfreq. Output then goes to <LANG>.orth.tsv.
"""
import argparse, collections, csv, os, re, sys, unicodedata

TAG = re.compile(r"<\?[^>]*\?>|<[^>]+>|\[[^\]]*\]|\{[^{}|]*\}|\U000F1000[^\U000F1001]*\U000F1001")  # markup: <..>, any [..] tag ([Name:..], [speechbubble], [VAR ..]), leftover {code} braces after ruby, Colosseum/XD file-name segments
RUBY = re.compile(r"\{([^|{}]*)\|[^{}]*\}")  # PokéCorpus ruby {kanji|reading}
RUBY_ANGLE = re.compile(r"<([^<>:$;/=]+):[^<>]*>")  # Pokopia ruby <kanji:reading>
SKIP_POS_JA = {"補助記号", "記号", "空白"}


NUMBRNCH = re.compile(r"\[VAR NUMBRNCH\([0-9A-Fa-f]{4},([0-9A-Fa-f]{2})([0-9A-Fa-f]{2})\)\]")


def _numbrnch(line):
    """Keep the singular of a PokéCorpus number branch: [VAR NUMBRNCH(n,PPSS)] + SS singular chars + PP plural chars."""
    out, pos = [], 0
    for m in NUMBRNCH.finditer(line):
        if m.start() < pos:
            continue
        plural, singular = int(m.group(1), 16), int(m.group(2), 16)
        out.append(line[pos:m.start()])
        out.append(line[m.end():m.end() + singular])
        pos = m.end() + singular + plural
    out.append(line[pos:])
    return "".join(out)


def clean(line):
    if line.startswith("Text File :") or set(line.strip()) <= {"~"}:
        return ""
    line = _numbrnch(line)
    line = RUBY_ANGLE.sub(r"\1", RUBY.sub(r"\1", line))
    for code in ("\\n", "\\r", "\\c"):
        line = line.replace(code, " ")
    return TAG.sub(" ", line).replace("\u3000", " ").strip()


KATAKANA = re.compile(r"[\u30A0-\u30FF]+")
HONORIFICS = {"さま", "様", "さん", "くん", "君", "ちゃん", "殿", "どの"}


def _joins(f, surface):
    """Can this token be part of a compound (--compounds)?"""
    if f.pos1 == "名詞" and f.pos2 != "数詞":
        return True
    if f.pos1 == "接頭辞":
        return True
    if f.pos1 == "接尾辞" and surface not in HONORIFICS:
        return True
    return False


def tokens_ja(text, tagger, key="lemma", compounds=False):
    words = [w for w in tagger(text) if w.feature.pos1 not in SKIP_POS_JA or KATAKANA.fullmatch(w.surface)]
    i = 0
    while i < len(words):
        w = words[i]
        f = w.feature
        j = i + 1
        if compounds:
            # join runs of nouns / prefixes / suffixes (黄金+律, 王都+ローデイル),
            # runs of katakana whatever their tagged part of speech (ビッ+パ, メス+メル),
            # and a verb stem directly followed by a noun (褪せ+人)
            while j < len(words):
                g, prev = words[j], words[j - 1]
                if g.white_space:  # never join across a space (kana-only games space their words)
                    break
                kata = KATAKANA.fullmatch(prev.surface) and KATAKANA.fullmatch(g.surface)
                if compounds == "katakana":
                    if kata:
                        j += 1
                        continue
                    break
                noun_run = _joins(prev.feature, prev.surface) and _joins(g.feature, g.surface) \
                    and g.feature.pos1 != "接頭辞"
                stem = prev.feature.pos1 == "動詞" and (prev.feature.cForm or "").startswith("連用形") \
                    and g.feature.pos1 == "名詞" and g.feature.pos2 != "数詞" and j - 1 == i
                if kata or noun_run or stem:
                    j += 1
                else:
                    break
        if j - i > 1:
            part = words[i:j]
            lemma = unicodedata.normalize("NFKC", "".join(x.surface for x in part))
            if key == "orth":
                lemma = lemma.lower()
            yield lemma, "複合", int(any(x.feature.pos2 == "固有名詞" for x in part)), False
            i = j
            continue
        i = j
        if f.pos1 in SKIP_POS_JA:
            continue
        if key == "orth":
            lemma = unicodedata.normalize("NFKC", f.orthBase or w.surface).lower()
        else:
            lemma = (f.lemma or w.surface).split("-")[0]  # "ゴールデン-golden" -> "ゴールデン"
        if re.fullmatch(r"[\d０-９.,]+", lemma):
            continue
        yield lemma, f.pos1, int(f.pos2 == "固有名詞"), False


WORD = re.compile(r"[^\W\d_]+")


def tokens_latin(text):
    for m in WORD.finditer(text):
        s = m.group()
        yield s.lower(), "", 0, s[0].isupper()


def resolve(gdir, lang):
    """'ja' falls back to 'ja-Hrkt' (kana-only Pokémon games)."""
    have = {f.split("_", 1)[0] for f in os.listdir(gdir) if f.endswith(".txt")}
    if lang in have:
        return lang
    if lang == "ja" and "ja-Hrkt" in have:
        return "ja-Hrkt"
    return None


def coarse_unit(qid, name):
    return qid.rsplit(".", 1)[0] if "." in qid else name


def fine_unit(qid, name, i):
    """Finer unit for games with few script files: blocks of 500 consecutive
    messages within a file (pbr.1.2 -> pbr.1#0)."""
    return f"{coarse_unit(qid, name)}#{i // 500}"


def messages(gdir, langs, fine=None):
    """Yield (text_unit, [message per language]) for messages present in every
    language of langs. text_unit = the message ID without its last part
    (TalkMsg.1000 -> TalkMsg; sv.bg_event.x -> sv.bg_event; dp.196.3 -> dp.196).
    Games with fewer than 10 such units use fine_unit instead (fine=None: decide
    automatically)."""
    if fine is None:
        units = {u for u, _ in messages(gdir, langs, fine=False)}
        fine = len(units) < 10
    names = sorted(f[len(langs[0]) + 1:-4] for f in os.listdir(gdir) if f.startswith(langs[0] + "_"))
    for name in names:
        paths = [os.path.join(gdir, f"{l}_{name}.txt") for l in langs]
        if not all(os.path.exists(p) for p in paths):
            continue
        cols = [open(p, encoding="utf-8").read().split("\n") for p in paths]
        qpath = os.path.join(gdir, f"qid_{name}.txt")
        qids = open(qpath, encoding="utf-8").read().split("\n") if os.path.exists(qpath) else None
        for i in range(min(len(c) for c in cols)):
            msgs = [c[i].strip() for c in cols]
            qid = qids[i].strip() if qids and i < len(qids) else ""
            if qid.startswith("~~~") or any(m in ("", "%null%", "~~~~~~~~~~~~~~~") for m in msgs):
                continue
            if any("ローカライズテスト" in m for m in msgs):
                continue
            yield (fine_unit(qid, name, i) if fine else coarse_unit(qid, name)), msgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("game")
    ap.add_argument("lang")
    ap.add_argument("--corpus", default="corpus")
    ap.add_argument("--out", default="keyness/freq")
    ap.add_argument("--key", choices=["lemma", "orth"], default="lemma")
    ap.add_argument("--compounds", choices=["none", "katakana", "all"], default="katakana",
                    help="Japanese: katakana runs joined (default, <LANG>.tsv), none (<LANG>.split.tsv) "
                         "or all compounds (<LANG>.cmp.tsv)")
    ap.add_argument("--require", default="ja,en",
                    help="languages a message must have to be counted (default ja,en)")
    a = ap.parse_args()

    gdir = os.path.join(a.corpus, a.game)
    lang = resolve(gdir, a.lang)
    if not lang:
        sys.exit(f"no {a.lang} text in {gdir}")
    req = [r for r in (resolve(gdir, x) for x in a.require.split(",")) if r and r != lang]
    langs = [lang] + req

    if a.lang == "ja":
        import fugashi
        tagger = fugashi.Tagger()
        tok = lambda t: tokens_ja(t, tagger, a.key, None if a.compounds == "none" else a.compounds)
    else:
        tok = tokens_latin

    freq = collections.Counter()
    caps = collections.Counter()
    texts = collections.defaultdict(set)
    meta = {}
    units = set()
    for unit, msgs in messages(gdir, langs):
        units.add(unit)
        for word, pos, proper, cap in tok(clean(msgs[0])):
            freq[word] += 1
            caps[word] += cap
            texts[word].add(unit)
            if word not in meta or proper:
                meta[word] = (pos, proper)

    os.makedirs(os.path.join(a.out, a.game), exist_ok=True)
    path = os.path.join(a.out, a.game, a.lang + (".orth" if a.key == "orth" else "")
                        + {"none": ".split", "katakana": "", "all": ".cmp"}[a.compounds] + ".tsv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["word", "pos", "proper", "freq", "texts", "cap_share"])
        for word, n in freq.most_common():
            pos, proper = meta[word]
            w.writerow([word, pos, proper, n, len(texts[word]),
                        round(caps[word] / n, 3)])
    print(f"{path}: {lang}, {sum(freq.values())} tokens, {len(freq)} types, {len(units)} texts")


if __name__ == "__main__":
    main()
