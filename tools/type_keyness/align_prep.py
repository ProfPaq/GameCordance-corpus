"""Ordered lemma sequences for word alignment (12-21 trial).

Uses rebuild5's own counting rules: the same tokenizer and lemmatizer, joinnames spans in place, then FIX5, REMAP_L and
REMAP_JA token by token. Each line's sequence is reconciled with rebuild5's bag of words (tc), so the aligned tokens are
exactly the tokens the keyness lists count. Output: align/<lang>.pkl = {line id: [lemma, ...]}."""
import sys, os, pickle, collections, re
LANG = sys.argv[1]
sys.argv = ['rebuild5.py', LANG]
os.environ['NO_KANA_MAP'] = '1'   # aligned sequences keep the tokenizer's own words; kana_relabel.py works on them
src = open('/home/claude/types/rebuild5.py').read()
exec(src[:src.find('meta = {}')])          # tw, tc with every rebuild-5 fix applied
import joinnames as JN
gcap = global_cap(LANG) if LANG != 'ja' else {}
lem = lemma_fn(LANG, gcap)
fix = FIX5 if FIX5 else {}
rl = REMAP_L if LANG in ('fr', 'de') else {}
out, stats = {}, collections.Counter()
surf_out = {}
import unicodedata as _ud
def tokens_ja_surf(text):
    # the same tokens as F.tokens_ja(text, tagger, 'lemma', 'katakana'), with each token's surface form
    global tagger
    if tagger is None:
        import fugashi; tagger = fugashi.Tagger()
    words = [w for w in tagger(text) if w.feature.pos1 not in F.SKIP_POS_JA or F.KATAKANA.fullmatch(w.surface)]
    i = 0
    while i < len(words):
        w = words[i]; f = w.feature; j = i + 1
        while j < len(words):
            g, prev = words[j], words[j - 1]
            if g.white_space: break
            if F.KATAKANA.fullmatch(prev.surface) and F.KATAKANA.fullmatch(g.surface): j += 1; continue
            break
        if j - i > 1:
            sf = _ud.normalize('NFKC', ''.join(x.surface for x in words[i:j])); yield sf, sf; i = j; continue
        i = j
        if f.pos1 in F.SKIP_POS_JA: continue
        lemma = (f.lemma or w.surface).split('-')[0]
        if re.fullmatch(r'[\d０-９.,]+', lemma): continue
        yield lemma, w.surface
for q in tc:
    v = lines[q]
    h, txt = JN.hits(hits_input(v), move=q.startswith('move-'))
    t = txt[LANG]
    seq, i, surf = [], 0, []
    for a, b, tok in h[LANG]:
        seq += [lem(w) for (w, pos, pr, cap) in toks(t[i:a], LANG)]
        if LANG == 'ja': surf += [x[1] for x in tokens_ja_surf(F.clean(t[i:a]))]
        seq.append(tok); surf.append(t[a:b]); i = b
    seq += [lem(w) for (w, pos, pr, cap) in toks(t[i:], LANG)]
    if LANG == 'ja':
        surf += [x[1] for x in tokens_ja_surf(F.clean(t[i:]))]
        if len(surf) != len(seq): stats['surface_mismatch'] += 1; surf = [''] * len(seq)
    if LANG == 'ja':
        tr = ' '.join(v[l] for l in ('en', 'fr', 'de'))
        seq = [REMAP_JA[w][0] if w in REMAP_JA and re.search(REMAP_JA[w][1], tr, re.I) else w for w in seq]
    elif rl:
        def _r(w):
            if w in rl:
                nw, fld, rx = rl[w]
                if re.search(rx, v[fld], re.I if fld == 'en' else 0): return nw
            return w
        seq = [_r(w) for w in seq]
    seq = [fix.get(w, w) for w in seq]
    bag = tc[q]
    extra = collections.Counter(seq) - bag
    missing = bag - collections.Counter(seq)
    if not extra and not missing:
        stats['exact'] += 1
    else:
        stats['fixed'] += 1
        miss = list(missing.elements())
        new, nsurf = [], []
        for w, sf in zip(seq, surf if LANG == 'ja' else [''] * len(seq)):
            if extra[w] > 0:
                extra[w] -= 1
                if miss: new.append(miss.pop(0)); nsurf.append(sf)
            else:
                new.append(w); nsurf.append(sf)
        surf = nsurf + [''] * len(miss)
        new += miss
        if miss: stats['appended'] += 1
        seq = new
        assert collections.Counter(seq) == bag, q
    out[q] = seq
    if LANG == 'ja': surf_out[q] = surf
os.makedirs('/home/claude/types/align', exist_ok=True)
pickle.dump(out, open(f'/home/claude/types/align/{LANG}.pkl', 'wb'))
if LANG == 'ja': pickle.dump(surf_out, open('/home/claude/types/align/ja_surf.pkl', 'wb'))
print(LANG, len(out), dict(stats))
