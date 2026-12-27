"""The hand tables of the kana tagger (tables/), for make_dict.py and ja_fixes.py."""
import os, re
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tables')
def lines(f): return [l.rstrip('\n') for l in open(os.path.join(T, f), encoding='utf-8') if l.strip() and l[0] != '#']
def hira(x): return ''.join(chr(ord(c) - 96) if '\u30a1' <= c <= '\u30f6' else c for c in x)
CUT, GLOSS, WRONG = {}, {}, {}
for l in lines('cut_words.txt'): r = l.split(' ', 2); CUT[r[0]] = (r[1], re.compile(r[2]) if len(r) > 2 else None)
for l in lines('gloss_words.tsv'): r = l.split('\t'); GLOSS.setdefault((r[0], r[1]), []).append((r[2], re.compile(r[3])))
for l in lines('other_kata.txt'): p, t = l.split(); s, w = p.split(':'); WRONG[(s, w)] = None if t == '?' else s if t == '=' else t
LONGCUT = max(map(len, CUT))
def homophone(surface, form, english):
    """the right word where the English line says which one it is, else None"""
    for w, rx in GLOSS.get((hira(surface), form), ()):
        if rx.search(english): return w
def cutword(kana, english):
    c = CUT.get(kana)
    return c[0] if c and (c[1] is None or c[1].search(english)) else None
