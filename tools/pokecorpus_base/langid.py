"""Which language each line is written in (step 1.1 of drafts/proposed-method.md: mark the original language of every
line). PokéCorpus files hold lines in other languages: foreign visitors who speak another language than the game
(Platinum pt.143.52: English in the Japanese game, French in the English one), the foreign-language Pokédex of
Diamond/Pearl to HeartGold/SoulSilver (the same English, French, German, Italian and Spanish entries in every file),
untranslated Japanese left in a translation's file, and placeholders ("Goal dummy text").
(new, 12-26) Two more passes over texts that stand unchanged in the English, French and German files, where the function
words of a single line often decide nothing (325 of the 493 Italian Pokédex entries had stayed "own", and their words
were counted as English, French and German):
- a text unit (one file of one game) whose lines are the same in all three files is a file in one language: every line
  of it gets the language most of its decided lines have (the foreign-language Pokédex, 18 units);
- any other line that is the same in two of the files, four words or more, gets the language lingua gives with a
  probability of 0.9 or more (the five-language sample entries of Diamond and Pearl, battle greetings in other languages).
Lines that mix languages on purpose (Lt. Surge's French English) differ between the files and stay "own".
Each version of a message gets one status:
  own              written in the file's language
  cjk-script       a translation's file holds Japanese or Chinese text (mostly kana or Chinese characters)
  foreign:<lang>   a Latin-script text in another language than the file's (function words, see detect())
  latin            the Japanese file holds Latin-script text whose language is not clear (names, labels)
  foreign:zh       the Japanese file holds Chinese text (no kana, simplified-only characters: UNITE's China-only lines)
  placeholder      dummy text
The message's original language: ja when the Japanese file's text is Japanese; the detected language when the
Japanese file holds a text in another language (then that text is the original); ja? when the game's Japanese text is
not in the copy used (Stadium, and messages without a Japanese row).
Output build/lang/<Game>.pkl.gz: {uid: (original, {lang: status})}; build/manifest/langid.tsv: counts."""
import os, re, gzip, pickle, collections, csv
import config as C
import freq as F
from toklib import preclean
FW = {'en': set('the and of to is you it that for are with this your its can have my what was will be not do they we he she at by from but or if when there has'.split()),
      'fr': set("les est une et je vous nous pour pas dans avec mais qui sur ce cette sont ont aux tes mes il elle au ne plus très lorsqu".split()),
      'de': set('der die das und ist ein eine nicht ich zu mit auf für von sie wir ihr auch dass wie bei noch kann den dem sich nur'.split()),
      'es': set('el los las y por para con del su pero más muy esta este eres yo'.split()),
      'it': set('gli di è che per non della ma sono questo anche più sei ti mi nel'.split())}
FILE_LANG = {'en': 'en', 'fr': 'fr', 'de': 'de'}
JAS = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')
KANA = re.compile(r'[\u3040-\u30ff]')
HAN = re.compile(r'[\u4e00-\u9fff]')
# simplified-only characters: found in the Simplified Chinese files, with a different traditional form, and never in the
# Japanese text of any game but UNITE (whose Japanese file holds the China-only lines)
def _simplified_only():
    from opencc import OpenCC
    s2t = OpenCC('s2t'); zh, ja = set(), set()
    for g in C.ORDER:
        if not os.path.exists(C.p('messages', f'{g}.pkl.gz')): continue
        for m in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz'))):
            t = m[4]
            for l in ('zh-Hans', 'zh-Hans-CN'):
                if t.get(l): zh.update(HAN.findall(t[l]))
            if g != 'UNITE':
                for l in ('ja', 'ja-Hrkt'):
                    if t.get(l): ja.update(HAN.findall(t[l]))
    return {c for c in zh - ja if s2t.convert(c) != c}
SIMPLIFIED = _simplified_only()
LAT = re.compile(r"[A-Za-zÀ-ÿ]+")
PLACE = re.compile(r'dummy text|ダミーテキスト|ダミー\s*テキスト|^\s*(?:dummy|ダミー)\s*$', re.I)
def detect(text):
    """(language, confident) for a Latin-script text, by function words; None if fewer than 4 words."""
    ws = [w.lower() for w in LAT.findall(text) if len(w) >= 2]   # letters spaced out (SV's AI professor) are not words
    if len(ws) < 4: return None, False
    sc = {l: sum(w in fw for w in ws) for l, fw in FW.items()}
    best = sorted(sc.items(), key=lambda x: -x[1])
    (l1, n1), (l2, n2) = best[0], best[1]
    return l1, (n1 >= 2 and n2 == 0) or (n1 >= 3 and n1 >= 3 * n2)
games = [g for g in C.ORDER if os.path.exists(C.p('messages', f'{g}.pkl.gz'))]
stats = collections.Counter()
_lingua = None
def lingua(text):
    """(language, probability) among English, French, German, Spanish and Italian."""
    global _lingua
    if _lingua is None:
        from lingua import Language as X, LanguageDetectorBuilder
        names = {'en': X.ENGLISH, 'fr': X.FRENCH, 'de': X.GERMAN, 'es': X.SPANISH, 'it': X.ITALIAN}
        _lingua = (LanguageDetectorBuilder.from_languages(*names.values()).with_preloaded_language_models().build(), {v: k for k, v in names.items()})
    det, back = _lingua
    v = det.compute_language_confidence_values(' '.join(LAT.findall(text)))[0]
    return back[v.language], v.value
def same_text_pass(g, out, rows):
    """The two passes of 12-26 over the lines that are the same in several files. rows: (uid, unit, {lang: clean text})."""
    units = collections.defaultdict(list)
    for uid, unit, clean in rows: units[unit].append((uid, clean))
    for unit, us in units.items():
        long_ = [(u, c) for u, c in us if all(c.get(l) for l in ('en', 'fr', 'de')) and len([w for w in LAT.findall(c['en']) if len(w) >= 2]) >= 4]
        same = [(u, c) for u, c in long_ if c['en'] == c['fr'] == c['de']]
        whole = None
        if len(same) >= 50 and len(same) >= 0.8 * len(long_):
            d = collections.Counter(x for x, ok in (detect(c['en']) for u, c in same) if ok)
            if d and sum(d.values()) >= 0.3 * len(same) and d.most_common(1)[0][1] >= 0.8 * sum(d.values()): whole = d.most_common(1)[0][0]
        for uid, c in us:
            ver = out[uid][1]
            for l in ('en', 'fr', 'de'):
                if ver.get(l) not in ('own',) and not (whole and ver.get(l, '').startswith('foreign:')): continue
                if whole:
                    ver[l] = 'own' if whole == l else f'foreign:{whole}'
                    out[uid] = (whole, ver) if 'own' not in (ver.get('ja'), ver.get('ja-Hrkt')) else out[uid]
                    continue
                if not any(c.get(o) == c[l] for o in ('en', 'fr', 'de') if o != l) or len([w for w in LAT.findall(c[l]) if len(w) >= 2]) < 4: continue
                x, p = lingua(c[l])
                if x != l and p >= 0.9: ver[l] = f'foreign:{x}'
for g in games:
    out = {}; rows = []
    for uid, mid, stem, row, t in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz'))):
        ver = {}
        clean = {l: F.clean(preclean(t[l])) for l in ('ja', 'ja-Hrkt', 'en', 'fr', 'de') if t.get(l)}
        jk = 'ja' if 'ja' in clean else ('ja-Hrkt' if 'ja-Hrkt' in clean else None)
        orig = 'ja?'
        for l, x in clean.items():
            if PLACE.search(x): ver[l] = 'placeholder'; continue
            if l in ('ja', 'ja-Hrkt'):
                if not KANA.search(x) and any(c in SIMPLIFIED for c in HAN.findall(x)): ver[l] = 'foreign:zh'
                elif JAS.search(x) or not LAT.search(x): ver[l] = 'own'
                else:
                    d, ok = detect(x)
                    ver[l] = f'foreign:{d}' if ok else 'latin'
            else:
                n_ja = len(JAS.findall(x)); n_lat = sum(len(w) for w in LAT.findall(x))
                if n_ja and n_ja >= n_lat: ver[l] = 'cjk-script'; continue
                d, ok = detect(x)
                ver[l] = f'foreign:{d}' if ok and d != FILE_LANG[l] else 'own'
        if jk:
            s = ver.get(jk, 'own')
            orig = 'ja' if s == 'own' else (s.split(':')[1] if s.startswith('foreign:') else ('ja' if s == 'latin' else 'ja?'))
        out[uid] = (orig, ver)
        rows.append((uid, mid.rsplit('.', 1)[0], clean))
    same_text_pass(g, out, rows)
    for uid, (orig, ver) in out.items():
        stats[(g, 'orig ' + orig)] += 1
        for l, s in ver.items():
            if s != 'own': stats[(g, f'{l} {s}')] += 1
    with gzip.open(C.p('lang', f'{g}.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
with open(C.p('manifest', 'langid.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['game', 'what', 'messages'])
    for (g, what), n in sorted(stats.items()): w.writerow([g, what, n])
tot = collections.Counter()
for (g, what), n in stats.items(): tot[what] += n
for k, n in sorted(tot.items(), key=lambda x: -x[1]): print(k, n)
