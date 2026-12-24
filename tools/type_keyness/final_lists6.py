"""Type keyness lists, option 3 (12-22; user: "Yes please, do so now." to applying the open decisions to the fixed counts;
on the luck level, 12-20: "It seems like option 3 is working pretty well").
Per type, Pokedex and move lists, per language:
  words  - luck chance below 1 in 1,000 (rebuild-5 key rule), top 20 by the cautious figure, ties at the cut kept;
  second - luck chance from 1 in 1,000 to 1 in 100, same rule otherwise, top 20 by the same figure;
  names  - Pokemon, move, ability and item names below 1 in 1,000, top 20.
Joined type compounds (<type>) and game terms (<term>) are words, shown in each language's own form; joined names
(<pokémon>, <move>, <ability>, <item>) are names. Function-word filter on (rulebook 5.9a)."""
import os, csv, json, collections, sys, io, contextlib
os.chdir('/home/claude/types'); sys.path.insert(0, '/home/claude/types')
_src = open('final_lists5.py').read()
with contextlib.redirect_stdout(io.StringIO()): exec(_src[:_src.index('out={}')])
import funcwords
import joinnames as JN
# 12-22 additions: function words (pronouns, conjunctions, prepositions, determiners, auxiliaries) that reached the lists
FUNC['ja'] |= {'何れ', '毎', '但し', 'もう', 'あらゆる', 'みたい', '無し'}
FUNC['fr'] |= {'celle-ci', 'celui-ci', 'celui', 'quel', 'quelle', 'jusqu', 'afin', 'etc', 'au-dessus'}
FUNC['de'] |= {'ähnlichem', 'ähnliches'}
DROP_JA |= {'ばらばら', 'だらだら', 'ひらひら', 'びりびり', 'ばちばち', 'じっと'}   # mimetic words: the Japanese tab's mimetic list
ARTEFACT_JA |= {'つ'}   # counter fragment (みっつ, しゅつぼつ split by the tokenizer)
ROM_FIX['葉'] = 'ha'
ROM_FIX['大海原'] = 'ōunabara'; ROM_FIX['念波'] = 'nenpa'; ROM_FIX['数匹'] = 'sūhiki'
SHOW = {'en': {'hp': 'HP', 'ºc': '°C', '°c': '°C'}, 'fr': {'pv': 'PV', 'oc': '°C', 'ºc': '°C'}, 'de': {'kp': 'KP'}, 'ja': {}}
SHOW_GLOSS = {'°C': 'degrees Celsius', 'PV': 'HP', 'KP': 'HP'}
# region names count as place names (names list), with their adjectives
PLACES = {'en': {'alola': 'Alola', 'alolan': 'Alolan', 'galar': 'Galar', 'galarian': 'Galarian', 'hisui': 'Hisui', 'hisuian': 'Hisuian',
                 'paldea': 'Paldea', 'paldean': 'Paldean', 'kanto': 'Kanto', 'johto': 'Johto', 'hoenn': 'Hoenn', 'sinnoh': 'Sinnoh',
                 'unova': 'Unova', 'kalos': 'Kalos', 'kalosian': 'Kalosian'},
          'fr': {'alola': 'Alola', 'galar': 'Galar', 'hisui': 'Hisui', 'paldea': 'Paldea', 'kanto': 'Kanto', 'johto': 'Johto', 'hoenn': 'Hoenn',
                 'sinnoh': 'Sinnoh', 'unys': 'Unys', 'kalos': 'Kalos'},
          'de': {'alola': 'Alola', 'galar': 'Galar', 'hisui': 'Hisui', 'paldea': 'Paldea', 'kanto': 'Kanto', 'johto': 'Johto', 'hoenn': 'Hoenn',
                 'sinnoh': 'Sinnoh', 'einall': 'Einall', 'kalos': 'Kalos'},
          'ja': {'アローラ': 'アローラ', 'ガラル': 'ガラル', 'ヒスイ': 'ヒスイ', 'パルデア': 'パルデア', 'カントー': 'カントー', 'ジョウト': 'ジョウト',
                 'ホウエン': 'ホウエン', 'シンオウ': 'シンオウ', 'イッシュ': 'イッシュ', 'カロス': 'カロス'}}
PLACE_EN = {'alola': 'Alola', 'alolan': 'Alola', 'galar': 'Galar', 'galarian': 'Galar', 'hisui': 'Hisui', 'hisuian': 'Hisui', 'paldea': 'Paldea',
            'paldean': 'Paldea', 'kanto': 'Kanto', 'johto': 'Johto', 'hoenn': 'Hoenn', 'sinnoh': 'Sinnoh', 'unova': 'Unova', 'unys': 'Unova',
            'einall': 'Unova', 'kalos': 'Kalos', 'kalosian': 'Kalos', 'アローラ': 'Alola', 'ガラル': 'Galar', 'ヒスイ': 'Hisui', 'パルデア': 'Paldea',
            'カントー': 'Kanto', 'ジョウト': 'Johto', 'ホウエン': 'Hoenn', 'シンオウ': 'Sinnoh', 'イッシュ': 'Unova', 'カロス': 'Kalos'}
from gloss_band5 import FR as GB_FR, DE as GB_DE, JA as GB_JA
TYPEN = {'Normal': ('ノーマル', 'nōmaru', 'Normal', 'Normal'), 'Fire': ('ほのお', 'honō', 'Feu', 'Feuer'), 'Water': ('みず', 'mizu', 'Eau', 'Wasser'),
         'Grass': ('くさ', 'kusa', 'Plante', 'Pflanze'), 'Electric': ('でんき', 'denki', 'Électrik', 'Elektro'), 'Ice': ('こおり', 'kōri', 'Glace', 'Eis'),
         'Fighting': ('かくとう', 'kakutō', 'Combat', 'Kampf'), 'Poison': ('どく', 'doku', 'Poison', 'Gift'), 'Ground': ('じめん', 'jimen', 'Sol', 'Boden'),
         'Flying': ('ひこう', 'hikō', 'Vol', 'Flug'), 'Psychic': ('エスパー', 'esupā', 'Psy', 'Psycho'), 'Bug': ('むし', 'mushi', 'Insecte', 'Käfer'),
         'Rock': ('いわ', 'iwa', 'Roche', 'Gestein'), 'Ghost': ('ゴースト', 'gōsuto', 'Spectre', 'Geist'), 'Dragon': ('ドラゴン', 'doragon', 'Dragon', 'Drache'),
         'Dark': ('あく', 'aku', 'Ténèbres', 'Unlicht'), 'Steel': ('はがね', 'hagane', 'Acier', 'Stahl'), 'Fairy': ('フェアリー', 'fearī', 'Fée', 'Fee')}
DE_STEM = {'Pflanze': 'Pflanzen', 'Drache': 'Drachen', 'Gestein': 'Gesteins', 'Geist': 'Geister', 'Fee': 'Feen'}   # the forms the German text uses most
TERM_ROM = {'メガシンカ': 'mega shinka', 'Zパワー': 'Z pawā', '急所': 'kyūsho', '状態異常': 'jōtai ijō', '特攻': 'tokkō', '特防': 'tokubō',
            '能力変化': 'nōryoku henka', 'ウルトラビースト': 'urutora bīsuto', 'ウルトラホール': 'urutora hōru', 'キョダイマックス': 'kyodai makkusu',
            'テラスタイプ': 'terasu taipu'}
PROPER_NAME = collections.defaultdict(dict)   # lang -> lower surface -> surface as PokeAPI writes it
for (kind, e), v in JN.NAMES.items():
    for l, ss in v.items():
        for s in ss: PROPER_NAME[l].setdefault(s.lower(), s)

def marker(w):
    return w[w.index('〈') + 1:-1] if w.endswith('〉') and '〈' in w else None

def type_display(w, L):
    base = w[:w.index('〈')]               # 'fire-type move'
    t = base.split('-type')[0].capitalize()
    kind = 'move' if base.endswith(' move') else ('pokémon' if base.endswith(' pokémon') else 'type')
    en = {'move': f'{t}-type move', 'pokémon': f'{t}-type Pokémon', 'type': f'{t}-type'}[kind]
    ja, rom, fr, de = TYPEN[t]
    disp = {'en': en, 'fr': {'move': f'capacité de type {fr}', 'pokémon': f'Pokémon de type {fr}', 'type': f'type {fr}'}[kind],
            'de': {'move': f'{DE_STEM.get(de, de)}-Attacke', 'pokémon': f'{DE_STEM.get(de, de)}-Pokémon', 'type': f'Typ {de}'}[kind],
            'ja': {'move': f'{ja}タイプのわざ', 'pokémon': f'{ja}タイプのポケモン', 'type': f'{ja}タイプ'}[kind]}[L]
    rj = {'move': f'{rom} taipu no waza', 'pokémon': f'{rom} taipu no pokemon', 'type': f'{rom} taipu'}[kind]
    return disp, en, rj

def classify(L, w, pos):
    if w in PLACES[L]: return 'name'
    m = marker(w)
    if m in ('pokémon', 'move', 'ability', 'item', '名'): return 'name'
    if m in ('type', 'term'): return 'word'
    if (w.lower() in NAME2EN[L] and w not in NOT_NAME) or w in ('タマタマ', 'ポケモンレアコイル'): return 'name'
    if L == 'ja' and w in ARTEFACT_JA: return None
    if w in ARTEFACT.get(L, ()): return None
    if L == 'ja' and w in DROP_JA: return 'mimetic'
    if w in FUNC.get(L, ()) or w in {'en': funcwords.EN, 'fr': funcwords.FR, 'de': funcwords.DE}.get(L, ()) or (L == 'ja' and pos in ('助詞', '助動詞')):
        return 'func'
    return 'word'

def entry(r, L, isname):
    w = r['word']; m = marker(w)
    e = {'raw': w, 'lrc': float(r['LRC'] or -99), 'luck': float(r['luck']), 'f': int(r['f1']), 'f2': int(r['f2']), 'cap': float(r['cap_share'] or 0)}
    if m == 'type':
        e['w'], e['gloss'], rj = type_display(w, L)
        if L == 'ja': e['rom'] = rj
    elif m == 'term':
        e['w'] = JN.TERM_DISPLAY[w]; e['gloss'] = JN.TOKEN_INFO[w][1]
        if L == 'ja': e['rom'] = TERM_ROM[e['w']]
    elif m in ('pokémon', 'move', 'ability', 'item'):
        base = w[:w.index('〈')]
        e['w'] = PROPER_NAME[L].get(base, base); e['en'] = JN.TOKEN_INFO.get(w, (m, base))[1] if w in JN.TOKEN_INFO else None; e['kind'] = m
    elif m == '名':
        e['w'] = 'ゴースト'; e['en'] = 'Haunter'; e['kind'] = 'pokémon'
    elif w in PLACES[L]:
        e['w'] = PLACES[L][w]; e['en'] = PLACE_EN[w]; e['kind'] = 'place'
    elif w in SHOW[L]:
        e['w'] = SHOW[L][w]
        if L != 'en': e['gloss'] = SHOW_GLOSS.get(e['w'], e['w'])
    else:
        e['w'] = DISP.get(w, w) if L in ('ja', 'de') else w
        if isname: e['en'] = NAME2EN[L].get(w.lower(), {'タマタマ': 'Exeggcute', 'ポケモンレアコイル': 'Magneton'}.get(w)); e['kind'] = 'pokémon'
    if L == 'ja' and 'rom' not in e: e['rom'] = romaji(e['w'])
    return e

def topn(lst, n=20):
    lst = sorted(lst, key=lambda r: -float(r['LRC'] or -99))
    if len(lst) <= n: return lst
    cut = round(float(lst[n - 1]['LRC'] or -99), 1)
    return [r for i, r in enumerate(lst) if i < n or round(float(r['LRC'] or -99), 1) == cut]

if __name__ == '__main__':
    tokinfo = {L: json.load(open(f'shuffle_out/tokinfo_{L}.json', encoding='utf-8')) for L in ('ja', 'en', 'fr', 'de')}
    for L in tokinfo:
        for k, v in tokinfo[L].items(): JN.TOKEN_INFO.setdefault(k, tuple(v))
    out = {}; mimetic = collections.defaultdict(list); funcout = collections.defaultdict(list); stats = collections.Counter()
    for t in order:
        out[t] = {}
        for kind, pre in (('dex', 'DEX'), ('move', 'MOVE')):
            out[t][kind] = {}
            for L in ('ja', 'en', 'fr', 'de'):
                rows = list(csv.DictReader(open(f'results5/{pre}_{t}/{L}.tsv', encoding='utf-8').readlines()[1:], delimiter='\t'))
                words, second, names, mims = [], [], [], []
                for r in rows:
                    p = float(r['luck'])
                    if p >= 1e-2: continue
                    c = classify(L, r['word'], r.get('pos', ''))
                    if c == 'name':
                        if p < 1e-3: names.append(r)
                    elif c == 'word':
                        (words if p < 1e-3 else second).append(r)
                    elif c == 'mimetic':
                        mimetic[(t, kind)].append((r['word'], p))
                        if p < 1e-3: mims.append(r)
                    elif c == 'func': funcout[(t, kind, L)].append((r['word'], p))
                stats['main'] += len(words); stats['second'] += len(second)
                out[t][kind][L] = {'words': [entry(r, L, False) for r in topn(words)], 'second': [entry(r, L, False) for r in topn(second)],
                                   'names': [entry(r, L, True) for r in topn(names)], 'mimetic': [entry(r, L, False) for r in topn(mims)],
                                   'n_words': len(words), 'n_second': len(second)}
    json.dump(out, open('final_lists6.json', 'w'), ensure_ascii=False)
    json.dump({f'{a}|{b}': v for (a, b), v in mimetic.items()}, open('mimetics6.json', 'w'), ensure_ascii=False)
    json.dump({f'{a}|{b}|{c}': v for (a, b, c), v in funcout.items()}, open('function_words_out6.json', 'w'), ensure_ascii=False)
    # glosses: the gloss files, then the 12-20 glosses for the 1/1000 to 1/100 words
    G = {L: dict(l.split('|', 1) for l in open(f'gloss_{L}.txt', encoding='utf-8').read().strip().split('\n')) for L in ('ja', 'fr', 'de')}
    for L, d in (('fr', GB_FR), ('de', GB_DE), ('ja', GB_JA)):
        for k, v in d.items(): G[L].setdefault(k, v)
    miss = collections.defaultdict(set)
    for t in order:
        for kind in ('dex', 'move'):
            for L in ('ja', 'fr', 'de'):
                for part in ('words', 'second', 'mimetic'):
                    for e in out[t][kind][L][part]:
                        if 'gloss' not in e and e['w'] not in G[L] and e['raw'] not in G[L]: miss[L].add((e['w'], e.get('rom', '')))
    json.dump({L: sorted(v) for L, v in miss.items()}, open('gloss_missing6.json', 'w'), ensure_ascii=False, indent=0)
    print(dict(stats), {L: len(v) for L, v in miss.items()})
