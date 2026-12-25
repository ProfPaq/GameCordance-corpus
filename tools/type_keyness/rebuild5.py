"""Type keyness, rebuild 5 (user 12-20: "Agreed to all" to the six-point plan; tests in
research/type-keyness-shuffle-test.md; "Yes please." to taking the single-type and type-pair lists out).
Lists per type: Pokedex entries (Pokemon with the type vs Pokemon without it) and move descriptions
(moves of the type vs moves of other types; the eight moves that changed type left out).
Counting unit: evolution family (Pokedex) or move; a word counts once per unit.
Text bands: the units of each comparison are sorted into 10 equal-size bands by how many different words they use.
Key: >= 3 units of the type use the word; Mantel-Haenszel rate ratio (type units vs other units of the same band) >= 2;
luck chance < 1/1000 (exact: labels shuffled within bands, hypergeometric per band, summed over bands).
Cautious ratio (printed, ranks the lists): the Mantel-Haenszel ratio at the lowest common odds ratio that still
gives the type this many users in at least 1 of 20 tries (exact conditional bound, Fisher noncentral hypergeometric
per band), as log2."""
import sys, os, csv, json, collections, time
import numpy as np
from scipy.special import gammaln
src = open('/home/claude/types/shuffle_test.py').read().split("tw, tc, wt, proper = prepare(LANG)")[0]
LANG = sys.argv[1]
exec(src.replace("LANG = sys.argv[1]", f"LANG = '{LANG}'").replace("STRAT = len(sys.argv) > 2 and sys.argv[2] == 'strat'", "STRAT = False"))
ALPHA = 1e-3
ALPHA_SHOW = 0.05   # printed cautious ratio: one-sided 1 in 20, so every listed word prints above 0
OUT5 = '/home/claude/types/results5'

def lbin(n, k): return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)

def band_pmf(Nb, Kb, n, logpsi):
    lo, hi = max(0, n - (Nb - Kb)), min(n, Kb)
    ks = np.arange(lo, hi + 1)
    lw = lbin(Kb, ks) + lbin(Nb - Kb, n - ks) + ks * logpsi
    w = np.exp(lw - lw.max()); w /= w.sum()
    pmf = np.zeros(hi + 1); pmf[ks] = w
    return pmf

def dist(per, logpsi):
    d = np.array([1.0])
    for Nb, Kb, n in per:
        if n == 0: continue
        d = np.convolve(d, band_pmf(Nb, Kb, n, logpsi))
    return d

def mh(per, kvec):
    num = sum(k * (Nb - Kb) / Nb for (Nb, Kb, n), k in zip(per, kvec))
    den = sum((n - k) * Kb / Nb for (Nb, Kb, n), k in zip(per, kvec))
    return num / den if den > 0 else float('inf')

def build(name):
    ps, pr, MINT = SETS[name]
    docs = {}
    for q in tw:
        ty = qtypes[q]
        side = 1 if ps(q, ty) else (0 if pr(q, ty) else None)
        if side is None: continue
        docs.setdefault((side, doc(q)), set()).update(tw[q])
    keys = sorted(docs)
    y = np.array([k[0] for k in keys], dtype=np.int8)
    nv = np.array([len(docs[k]) for k in keys])
    band = np.empty(len(keys), int)
    for b, idx in enumerate(np.array_split(np.argsort(nv, kind='stable'), 10)): band[idx] = b
    users = collections.defaultdict(list)
    for i, k in enumerate(keys):
        for w in docs[k]: users[w].append(i)
    return y, band, users, MINT

# 12-20 (user: "All of them" and "Yes, one term"): hyphenated words count as one word in French and German;
# English hyphenated words stay split; English "Mega" + a capitalised word (Mega Evolution, Mega Evolve, Mega Staraptor) counts as one term.
# The lemma is taken from the last part (sous-fifres -> sous-fifre, Psycho-Kräfte -> psycho-kraft).
import re as _hre
_WORDH = _hre.compile(r"[^\W\d_]+(?:-[^\W\d_]+)+|[^\W\d_]+")
_WORD_EN = _hre.compile(r"Mega-[^\W\d_]+|[^\W\d_]+")
_MEGA_EN = _hre.compile(r"\bMega(?:\s|\\[nrc])+(?=[A-Z])")
_CONJ = r'(?:und|oder|bis|sowie|bzw|als|noch|and|or|to|nor|et|ou|à)\b'
def prenorm(t, lang):
    """12-22: line-break artefacts. Gold/Silver hyphens before @ (be-@gan); French 2⒅ (2e); a hyphen before a space:
    kept when a capital follows (Spezial- Verteidigung -> Spezial-Verteidigung), dropped when a small letter follows
    (German Verteidi- gungswert -> Verteidigungswert; English and French sweet- smelling -> sweet-smelling), left as it is before
    a conjunction (Angriffs- und, zwei- bis)."""
    if lang == 'ja': return t
    t = _hre.sub(r'(\w)-@\s*(\w)', r'\1\2', t).replace('⒅', ' ')
    t = _hre.sub(r'(\w)-\s+(?!' + _CONJ + r')([A-ZÄÖÜÉÈ])', r'\1-\2', t)
    # small letter after the break: German hyphenates words there (Körper- temperatur); English and French break at a compound's own hyphen (sweet- smelling, demi- journée)
    if lang == 'de': t = _hre.sub(r'([a-zäöüß])-\s+(?!' + _CONJ + r')([a-zäöüß])', r'\1\2', t)
    t = _hre.sub(r'([^\W\d_])-\s+(?!' + _CONJ + r')([a-zäöüßéèàâêîôûç])', r'\1-\2', t)
    return t
def hits_input(v):
    return {l: prenorm(F.clean(v[l]), l) for l in ('en', 'fr', 'de', 'ja')}
def toks(text, lang):
    global tagger
    if lang == 'ja':
        if tagger is None:
            import fugashi; tagger = fugashi.Tagger()
        return list(F.tokens_ja(F.clean(text), tagger, 'lemma', 'katakana'))
    t = prenorm(F.clean(text), lang)
    rx = _WORDH
    if lang == 'en': t = _MEGA_EN.sub('Mega-', t); rx = _WORD_EN   # English: only the Mega terms are joined
    out = []
    for m in rx.finditer(t):
        g = m.group()
        # 12-22: German noun Blasen (bubbles) apart from the verb blasen (to blow), unless it opens a sentence
        if lang == 'de' and g == 'Blasen' and t[:m.start()].rstrip()[-1:] not in ('', '.', '!', '?', ':', '»', '«', '"'):
            out.append(('blase', '', 0, True)); continue
        out.append((g.lower(), '', 0, g[0].isupper()))
    return out
# 12-24: dictionary forms from the shared module tools/keyness/forms.py (branch general-corpus, commit 86e46ae), in
# place of lemmatize_freq.lem / defix.de_lem. Pokémon-only fixes passed in as extras; FIX5 stays applied below.
# ING=0 switches off the module's added English -e rule.
import forms as _FM, lemmatize_freq as _LMx, defix as _DFx
def _vocab(lang):
    v = collections.Counter()
    for g in os.listdir('freq'):
        pth = f'freq/{g}/{lang}.tsv'
        if os.path.exists(pth):
            for r in csv.DictReader(open(pth, encoding='utf-8'), delimiter='\t'): v[r['word']] += int(r['freq'])
    return v
_ING_KW = {}
if os.path.exists('/home/claude/gc/word_forms_en.tsv.gz'):
    _iv, _ic = _FM.load_word_forms('/home/claude/gc/word_forms_en.tsv.gz'); _ING_KW['en'] = {'ing_vocab': _iv, 'ing_cap': _ic}
def lemma_fn(lang, gcap):
    if lang == 'ja':
        return lambda w: LM.MERGE_JA.get(w, w)
    xs = {'en': {'leaves': 'leaf', 'minigears': 'minigear'}}.get(lang, {})
    xl = {k: v for k, v in _DFx.POST.items() if k not in _FM.LEMMA_FIX['de']} if lang == 'de' else {}
    f = _FM.Forms(lang, cap_share=gcap, vocab=_vocab(lang), names=_LMx.NAMES[lang], extra_surface=xs,
                  extra_lemma=xl, ing_rule=os.environ.get('ING', '1') == '1', **_ING_KW.get(lang, {}))
    def lem(w):
        if lang == 'de' and w == 'klauen' and gcap.get(w, 0) >= 0.5: return 'klaue'
        r = f.lemma(w)
        return w if r is None else r
    return lem
_lemma_fn_base = lemma_fn
def lemma_fn(lang, gcap):
    base = _lemma_fn_base(lang, gcap)
    def lem(w):
        if '-' not in w: return base(w)
        head, last = w.rsplit('-', 1)
        return head + '-' + base(last)
    return lem
# 12-20 (rulebook 5.9a, multi-word terms joined in all four languages): official names and type compounds count as
# one word; their own words no longer count. See joinnames.py.
import joinnames as JN
_prepare_base = prepare
def prepare(lang):
    cp = f'{OUT}/tok_{lang}.pkl'
    if os.path.exists(cp): return pickle.load(open(cp, 'rb'))
    gcap = global_cap(lang) if lang != 'ja' else {}
    lem = lemma_fn(lang, gcap)
    tw, tc, proper = {}, {}, {}
    for q, v in lines.items():
        if v[lang] in NULL: continue
        h, txt = JN.hits(hits_input(v), move=q.startswith('move-'))
        c = collections.Counter()
        for (w, pos, pr, cap) in toks(JN.strip(txt[lang], h[lang]), lang):
            L = lem(w); c[L] += 1
            if pr: proper[L] = 1
        for a, b, t in h[lang]: c[t] += 1
        tc[q] = c; tw[q] = set(c)
    by_unit = collections.defaultdict(list)
    for q in tw:
        if is_dex(q): by_unit[unit(q)].append(q)
    wt = {q: 1.0 for q in tw}   # reprint weights are not used by rebuild 5 (family counting)
    pickle.dump((tw, tc, wt, proper), open(cp, 'wb'))
    json.dump(JN.TOKEN_INFO, open(f'{OUT}/tokinfo_{lang}.json', 'w'), ensure_ascii=False)
    return tw, tc, wt, proper

tw, tc, wt, proper = prepare(LANG)
_stale = [q for q in tc if q not in lines]
assert not _stale, f'token cache is stale ({len(_stale)} lines): delete shuffle_out/tok_{LANG}.pkl'   # line ids hash all four languages' text
# lemma fixes found in the rebuild-5 lists (12-20): lemmatizer stems, participles, abbreviations counted under the word
FIX5 = {'en': {'atk': 'attack', 'gan': 'go', 'st': None, 'nd': None, 'rd': None, 'thinke': 'think', 'springe': 'spring', 'spcl': 'special', 'def': 'defense', 'sp': 'special', 'f': 'fahrenheit',
               'ski': 'sky', 'rug': 'rugged'},
        'fr': {'porte': 'porter', 'rate': 'rater', 'fine': 'fin', 'monte': 'monter', 'déclenche': 'déclencher', 'asperge': 'asperger', 'coule': 'couler', 'conserve': 'conserver',
               'avalant': 'avaler', 'atq': 'attaque', 'er': None, 'e': None, 'ème': None, 'nd': None, 'donne': 'donner', 'tenu': 'tenir', 'relève': 'relever', 'touchant': 'toucher', 'spéciale': 'spécial', 'spé': 'spécial',
               'spe': 'spécial', 'def': 'défense', 'déf': 'défense', 'v': 'volt', 'consume': 'consumer', 'généré': 'générer',
               'erre': 'errer', 'plane': 'planer', 'tenebres': 'ténèbres', 'fifre': 'sous-fifre', 'electrik': 'électrik',
               'régénéré': 'régénérer', 'ruser': 'rusé', 'orne': 'orner', 'sucrer': 'sucré'},
        'de': {'spez-ver': 'spezial-verteidigung〈term〉', 'spez-vert': 'spezial-verteidigung〈term〉', 'sp-vert': 'spezial-verteidigung〈term〉',
               'spez-ang': 'spezial-angriff〈term〉', 'spez-angr': 'spezial-angriff〈term〉', 'sp-ang': 'spezial-angriff〈term〉', 'alolas': 'alola', 'hisuis': 'hisui', 'galars': 'galar', 'paldeas': 'paldea', 'kantos': 'kanto', 'johtos': 'johto',
               'hoenns': 'hoenn', 'sinnohs': 'sinnoh', 'einalls': 'einall', 'kalos’': 'kalos', 'angr': 'angriff', 'riech': 'riechen', 'reib': 'reiben', 'beiß': 'beißen', 'liebst': 'lieben', 'weißer': 'weiß',
               'verlorene': 'verloren', 'legendäre': 'legendär', 'mögliche': 'möglich', 'telekinetischer': 'telekinetisch', 'damien': 'damit', 'rank': 'ranke', 'ang': 'angriff', 'geg': 'gegner', 'gegn': 'gegner', 'evtl': 'eventuell',
               'anw': 'anwender', 'iger': None, 'd': None, 'glaub': 'glauben', 'lach': 'lachen', 'trink': 'trinken', 'getroffene': 'treffen', 'getroffen': 'treffen',
               'zugefügt': 'zufügen', 'sp': 'spezial', 'spez': 'spezial', 'vert': 'verteidigung', 'ver': 'verteidigung', 'v': 'volt',
               'wettereffekten': 'wettereffekt', 'statusprobleme': 'statusproblem', 'photosynthese': 'fotosynthese',
               'mio': 'million', 'zerschmettert': 'zerschmettern', 'drachen': 'drache', 'raub': 'rauben'},
        'ja': {}}[LANG]
# Japanese (12-20): one kana spelling read as the wrong word; the aligned translations of the same line decide
REMAP_JA = {'差す': ('刺す', r'sting|stab|pierc|jab|prick|piqu|stech|stach|stich'), '犯す': ('侵す', r'.'),
            '陰': ('影', r'shadow|ombre|schatten'), '跳ね': ('羽根', r'wing|feather|plum|aile|flügel|feder|schwinge'),
            '表わす': ('現す', r'appear|emerg|show|reveal|appar|surg|erschein|zeig|auftauch|manifest'),
            '触覚': ('触角', r'antenna|feeler|antenne|fühler'), '発破': ('葉っぱ', r'lea[fv]|feuill|blatt|blätt|laub|foliage'),
            'ゴースト': ('ゴースト〈名〉', r'haunter|spectrum|alpollo')}   # ゴースト is also Haunter's Japanese name
# surface decides: UniDic files 刺す, 挿す, 射す under 差す, and reads hiragana たま (ball) as 魂
SURF_JA = {'差す': lambda s, t: {'刺': '刺す', '挿': '挿す', '射': '射す', '指': '指す'}.get(s[:1]) or
                                ('刺す' if _re.search(r'sting|stab|pierc|jab|prick|piqu|stech|stach|stich', t, _re.I) and s[:1] in 'さ' else '差す'),
           '魂': lambda s, t: '玉' if s == 'たま' and _re.search(r'ball|sphere|orb|globe|boule|sphère|kugel', t, _re.I) else '魂'}
if LANG == 'ja':
    import re as _re
    for q in list(tc):
        hit = [w for w in tc[q] if w in REMAP_JA]
        if not hit: continue
        t = ' '.join(lines[q][l] for l in ('en', 'fr', 'de'))
        c = collections.Counter()
        for w, k in tc[q].items():
            nw, rx = REMAP_JA.get(w, (w, None))
            c[nw if rx and _re.search(rx, t, _re.I) else w] += k
        tc[q] = c; tw[q] = set(c)
    _tg = None
    for q in list(tc):
        if not any(w in SURF_JA for w in tc[q]): continue
        if _tg is None:
            import fugashi; _tg = fugashi.Tagger()
        t = ' '.join(lines[q][l] for l in ('en', 'fr', 'de'))
        c = collections.Counter(tc[q])
        for tok in _tg(F.clean(lines[q]['ja'])):
            lem = (getattr(tok.feature, 'lemma', None) or '').split('-')[0]
            if lem in SURF_JA and c[lem] > 0:
                nw = SURF_JA[lem](tok.surface, t)
                if nw != lem: c[lem] -= 1; c[nw] += 1
        c = +c; tc[q] = c; tw[q] = set(c)
# one spelling, two words: the English line (or the line itself) decides
REMAP_L = {'fr': {'fils': ('fil', 'en', r'thread|silk|string|web|wire|filament'), 'gelée': ('gelé', 'en', r'froz|freez|frost|\bice|icy')},
           'de': {'schwamm': ('schwimmen', 'en', r'swam|swim'), 'belieben': ('beliebt', 'en', r'popular|loved|favou?rite|well.liked|beloved|adored|prized'),
                  'mann': ('man', 'de', r'Mann(?:\s|\\[nrc])+kann'),
                  'o': ('k.o.', 'de', r'K\.\s?O\.'), 'k': ('k.o.', 'de', r'K\.\s?O\.')}}.get(LANG, {})
if REMAP_L:
    import re as _re
    for q in list(tc):
        if not any(w in REMAP_L for w in tc[q]): continue
        c = collections.Counter()
        for w, k in tc[q].items():
            if w in REMAP_L:
                nw, fld, rx = REMAP_L[w]
                if _re.search(rx, lines[q][fld], _re.I if fld == 'en' else 0): w = nw
            c[w] += k
        tc[q] = c; tw[q] = set(c)
if FIX5:
    for q in list(tc):
        c = collections.Counter()
        for w, k in tc[q].items():
            nw = FIX5.get(w, w)
            if nw is None: continue   # 12-22: abbreviation fragments (German d. = des/der, 10%iger)
            c[nw] += k
        tc[q] = c; tw[q] = set(c)
# Japanese (12-21): words the tokenizer got wrong in kana: kana spellings, split compounds, homophones (kana_relabel.py;
# align/kana_map.json, position by position in the aligned sequences). align_prep.py sets NO_KANA_MAP to get the raw tokens.
if LANG == 'ja' and not os.environ.get('NO_KANA_MAP'):
    _km = json.load(open('/home/claude/types/align/kana_map.json', encoding='utf-8'))
    _kn = collections.Counter()
    for q, ch in _km.items():
        if q not in tc: _kn['missing line'] += 1; continue
        c = collections.Counter(tc[q])
        for i, a, b in ch:
            if c[a] > 0:
                c[a] -= 1
                if b: c[b] += 1
                _kn['applied'] += 1
            else: _kn['not found'] += 1
        c = +c; tc[q] = c; tw[q] = set(c)
    print('kana map', dict(_kn), flush=True)
    # 12-22 (steps 1.5, 1.6): kanji compounds counted whole (compound_join.py); split readings counted under both words
    for _f in ('compound_map', 'both_map'):
        _m = json.load(open(f'/home/claude/types/align/{_f}.json', encoding='utf-8')); _n = collections.Counter()
        for q, ch in _m.items():
            if q not in tc: continue
            c = collections.Counter(tc[q])
            for i, a, b in ch:
                if _f == 'both_map': c[b] += 1; _n['added'] += 1; continue
                if c[a] > 0:
                    c[a] -= 1
                    if b: c[b] += 1
                    _n['applied'] += 1
                else: _n['not found'] += 1
            c = +c; tc[q] = c; tw[q] = set(c)
        print(_f, dict(_n), flush=True)
meta = {}
for name in [f'DEX_{T}' for T in TYPES] + [f'MOVE_{T}' for T in TYPES]:
    p4 = f'/home/claude/types/results4/{name}/{LANG}.tsv'
    for r in list(csv.reader(open(p4, encoding='utf-8'), delimiter='\t'))[2:]:
        meta.setdefault(r[0], (r[1], r[2], r[13]))
t0 = time.time(); report = {}
for kind in ('DEX', 'MOVE'):
    for T in TYPES:
        name = f'{kind}_{T}'
        y, band, users, MINT = build(name)
        NB = [(int((band == b).sum()), int(y[band == b].sum())) for b in range(10)]
        rows = []
        for w, idx in users.items():
            idx = np.array(idx); f1 = int(y[idx].sum())
            if f1 < MINT: continue
            nb = np.bincount(band[idx], minlength=10); kb = np.bincount(band[idx][y[idx] == 1], minlength=10)
            per = [(NB[b][0], NB[b][1], int(nb[b])) for b in range(10)]
            ratio = mh(per, kb)
            if ratio < 2: continue
            p = float(dist(per, 0.0)[f1:].sum())
            key = int(p < ALPHA)
            lrc = ''
            if p < 1e-2:   # option 3 (12-22): the second list (1 in 1,000 to 1 in 100) is ranked by the same figure
                lo, hi = 0.0, 40.0
                for _ in range(48):
                    mid = (lo + hi) / 2
                    if dist(per, mid)[f1:].sum() < ALPHA_SHOW: lo = mid
                    else: hi = mid
                E = [float((band_pmf(Nb, Kb, n, lo) * np.arange(min(n, Kb) + 1)).sum()) if n else 0.0 for Nb, Kb, n in per]
                lrc = round(float(np.log2(mh(per, E))), 3)
            pos, prop, cap = meta.get(w, ('', '0', '0'))
            rows.append([w, pos, prop, f1, f1, len(idx) - f1, round(np.log2(ratio), 3) if np.isfinite(ratio) else 'inf', lrc, p, key, cap])
        rows.sort(key=lambda r: (-r[9], -(r[7] if r[7] != '' else -99), r[8]))
        os.makedirs(f'{OUT5}/{name}', exist_ok=True)
        with open(f'{OUT5}/{name}/{LANG}.tsv', 'w', encoding='utf-8', newline='') as fh:
            wr = csv.writer(fh, delimiter='\t', lineterminator='\n')
            wr.writerow([f'# {name}/{LANG} units type={int(y.sum())} other={int((y == 0).sum())} min={MINT} luck<{ALPHA} ratio>=2 (text-matched, 10 bands)'])
            wr.writerow(['word', 'pos', 'proper', 'f1', 'texts', 'f2', 'LogRatio', 'LRC', 'luck', 'key', 'cap_share'])
            wr.writerows(rows)
        report[name] = sum(r[9] for r in rows)
        print(LANG, name, report[name], f'{time.time() - t0:.0f}s', flush=True)
json.dump(report, open(f'{OUT5}/report_{LANG}.json', 'w'))
print('DONE', LANG)
