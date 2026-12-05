#!/usr/bin/env python3
"""Tears of the Kingdom: TotkText JSON chunks -> corpus files.

Usage: python3 tools/totk_to_corpus.py OUT_DIR TOTKTEXT_DATA_DIR

Source: sh0wer1ee/TotkText, data/chunks/<Folder>/<File>/<NNNN>.json, rows with
JPja and USen (MSBT text from the game's message archives).

One corpus file set per message folder (EventFlowMsg, ActorMsg ...). Message ID
= <Folder>/<File>.<label>, the MSBT file and its label.

Markup: the Japanese ruby tags <Ruby={N:M}reading> are removed and the kanji kept
(ja_); a copy with readings in brackets after the kanji, 話[はなし], goes to
ruby_<Folder>.txt. Colour, size and unknown control tags are dropped; <PageBreak>
becomes a line break (literal \\n, as in the rest of the corpus).
"""
import glob, json, os, re, sys

RUBY = re.compile(r"<Ruby=\{(\d+):\d+\}([^>]*)>")
DROP = re.compile(r"</?(?:Color=[^>]*|Size=\d+|unk\[[^\]]*\])>")


def strip(s, with_ruby=False):
    s = s or ""
    out, i = [], 0
    for m in RUBY.finditer(s):
        out.append(s[i:m.start()])
        n = int(m.group(1)) // 2  # base length in UTF-16 bytes / 2
        base = s[m.end():m.end() + n]
        out.append(f"{base}[{m.group(2)}]" if with_ruby else base)
        i = m.end() + n
    out.append(s[i:])
    s = "".join(out)
    s = DROP.sub("", s).replace("<PageBreak>", "\n")
    s = re.sub(r"\n{2,}", "\n", s).strip()
    return s.replace("\r", "").replace("\n", "\\n")


def main(out, data):
    rows = {}
    for p in sorted(glob.glob(os.path.join(data, "chunks", "*", "*", "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        for r in d["rows"]:
            rows.setdefault(d["meta"]["folder"], []).append((d["meta"]["file"], r["index"], r))
    os.makedirs(out, exist_ok=True)
    total = 0
    for folder, rs in sorted(rows.items()):
        rs.sort(key=lambda x: (x[0], x[1]))
        q, ja, en, rb = [], [], [], []
        for f, _, r in rs:
            j, e = strip(r.get("JPja")), strip(r.get("USen"))
            if not j and not e:
                continue
            q.append(f"{folder}/{f}.{r['key']}")
            ja.append(j); en.append(e); rb.append(strip(r.get("JPja"), True))
        for pre, col in (("qid", q), ("ja", ja), ("en", en), ("ruby", rb)):
            with open(os.path.join(out, f"{pre}_{folder}.txt"), "w", encoding="utf-8") as fh:
                fh.write("".join(x + "\n" for x in col))
        print(folder, len(q)); total += len(q)
    print("total", total)


if __name__ == "__main__":
    main(*sys.argv[1:3])
