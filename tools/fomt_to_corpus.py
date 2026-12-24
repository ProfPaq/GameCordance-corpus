#!/usr/bin/env python3
"""Harvest Moon: Friends of Mineral Town (GBA) -> corpus files.

Usage: python3 tools/fomt_to_corpus.py OUT_DIR FOMT_CHECKOUT

Source: mineraltown/fomt, a matching decompilation (its build reproduces the
Japanese, US, European and German cartridges byte for byte). Reads text/jp,
text/us and text/de.

text/texts.xlsx in the source is NOT used: it holds the project's corrected
spellings. Here the build switches BUGFIX and UNIFY_REGIONS are off, so the text
is what the cartridges print, misspellings included.

Message ID = <File>.<source text name without gText_>, with [n] for members of a
list. Scripts are grouped by event kind (NPCEvent, LoveEvent, TV ...); items are
in Item, the library books in ReferenceGuide, everything else in Interface.
Dropped: {Press} (wait for a button), debug, save-system and keyboard strings,
and rows without a letter in any language. The game's line breaks are kept (literal \\n).
\\xF0 to \\xFF are the game's fill-in slots (player, item, winner) and are kept.
"""
import os, re, sys

LANGS = {"ja": "jp", "en": "us", "de": "de"}
DEFINES = {"ja": {"REGION_JP"}, "en": {"REGION_US"}, "de": {"REGION_DE"}}
SKIP = {"sram_image.cc", "gamecube_link_save.cc", "name_keyboard.h", "intro_scene_factory.cc"}
TOK = re.compile(r'//[^\n]*|/\*.*?\*/|"((?:\\.|[^"\\])*)"|([A-Za-z_]\w*)|([{};=,\[\]()])', re.S)
ESC = {"r": "", "n": "\n", "p": "\n", "t": "\t", '"': '"', "\\": "\\", "0": ""}


def preprocess(src, defs, path):
    out, stack = [], [True]
    for line in src.split("\n"):
        s = line.strip()
        if s.startswith("#"):
            m = re.match(r"#\s*(\w+)\s*(.*)", s)
            d, arg = m.group(1), m.group(2)
            if d == "ifdef": stack.append(arg.split()[0] in defs)
            elif d == "ifndef": stack.append(arg.split()[0] not in defs)
            elif d == "if":
                e = re.sub(r"defined\s*\(?\s*(\w+)\s*\)?", lambda k: str(k.group(1) in defs), arg)
                e = e.replace("||", " or ").replace("&&", " and ").replace("!", " not ")
                if not re.fullmatch(r"[\s()]*((True|False|or|and|not)[\s()]*)+", e):
                    raise SystemExit(f"{path}: unknown condition {s}")
                stack.append(eval(e))
            elif d == "else": stack[-1] = not stack[-1]
            elif d == "endif": stack.pop()
            elif d == "elif": raise SystemExit(f"{path}: #elif")
            out.append(""); continue
        out.append(line if all(stack) else "")
    assert len(stack) == 1, path
    return "\n".join(out)


def unescape(s):
    s = s.replace("\\x81\\x4C", "´").replace("\\x3F", "?").replace("\\x20", " ")
    s = re.sub(r"\\x0[5D]", "", s)
    return re.sub(r"\\(x[0-9A-Fa-f]{2}|.)", lambda m: ESC.get(m.group(1), m.group(0)), s, flags=re.S)


def parse(src, guide):
    """Yield (name, text). Adjacent literals join; members of a list are numbered."""
    name, in_val, depth, buf, items, listed = None, False, 0, [], [], False
    for m in TOK.finditer(src):
        lit, word, p = m.groups()
        if lit is not None:
            if in_val: buf.append(unescape(lit))
        elif word:
            if not in_val and re.match(r"(s?g[A-Z]|s[A-Z])", word): name = word
        elif p is None: continue
        elif p == "=" and not in_val: in_val, buf, items, listed, depth = True, [], [], False, 0
        elif p == "{" and in_val: depth += 1; listed = True
        elif p in ",}" and in_val and depth:
            if buf: items.append("".join(buf)); buf = []
            if p == "}": depth -= 1
        elif p == ";" and in_val:
            if buf: items.append("".join(buf))
            if name and items:
                if guide: yield name, "\n".join(items)
                elif listed: yield from ((f"{name}[{i}]", t) for i, t in enumerate(items))
                else: yield name, items[0]
            in_val, name, buf = False, None, []


def clean(s):
    s = s.replace("{Press}", "")
    s = "\n".join(l.strip(" \u3000") for l in s.split("\n"))
    return re.sub(r"\n{2,}", "\n", s).strip()


def group(rel):
    b = os.path.basename(rel)
    if rel.startswith("script/"): return re.match(r"EventScript_\d+_([A-Za-z]+)_", b).group(1)
    if rel.startswith("reference_guide/"): return "ReferenceGuide"
    if re.match(r"item_\d", b): return "Item"
    return "Interface"


def main(out, repo):
    data, order = {}, []
    for lang, reg in LANGS.items():
        root = os.path.join(repo, "text", reg)
        for d, _, fs in sorted(os.walk(root)):
            for f in sorted(fs):
                rel = os.path.relpath(os.path.join(d, f), root)
                if f in SKIP or not f.endswith((".cc", ".h")): continue
                g = group(rel)
                if g == "DebugEvent": continue
                src = preprocess(open(os.path.join(d, f), encoding="utf-8").read(), DEFINES[lang], rel)
                for n, t in parse(src, g == "ReferenceGuide"):
                    if n.startswith("gCppRuntimeError"): continue
                    k = (g, re.sub(r"^g(Text_|ReferenceGuide_)?", "", n))
                    if k not in data: data[k] = {}; order.append(k)
                    if lang in data[k]: raise SystemExit(f"duplicate {k} {lang} {rel}")
                    data[k][lang] = clean(t)
    order.sort(key=lambda k: k[0])
    os.makedirs(out, exist_ok=True)
    files = {}
    for k in order:
        if any(re.search(r"[^\W\d_]", re.sub(r"\{\w+\}|%\w", "", t)) for t in data[k].values()):
            files.setdefault(k[0], []).append(k)
    total = 0
    for g, ks in files.items():
        cols = {"qid": [f"{g}.{k[1]}" for k in ks]}
        for lang in LANGS: cols[lang] = [data[k].get(lang, "").replace("\n", "\\n") for k in ks]
        for pre, col in cols.items():
            with open(os.path.join(out, f"{pre}_{g}.txt"), "w", encoding="utf-8") as fh:
                fh.write("".join(x + "\n" for x in col))
        print(g, len(ks), {l: sum(1 for x in cols[l] if x) for l in LANGS}); total += len(ks)
    print("total", total)


if __name__ == "__main__":
    main(*sys.argv[1:3])
