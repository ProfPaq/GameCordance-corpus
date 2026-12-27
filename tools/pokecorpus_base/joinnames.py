"""Multi-word terms counted as one word in all four languages (user, 12-20: "Let's get started on that then.";
chose "Official names", "Type compounds", "No, only the whole", "Names list").

Official names: move, ability, item and Pokémon names from PokeAPI. A name counts as a name in a line only when
the aligned line of at least one other language names the same move, ability, item or Pokémon (so the move Fly
is not taken from the verb "fly"), and at least one language marks it as a name: English or French capitalised
away from a sentence start or in capitals, Japanese in 「」 or 『』. The name's words then no longer count on their own.
Type compounds: "Fire-type move" / "capacité de type Feu" / "Feuer-Attacke" / "ほのおタイプの わざ" -> one word,
and the same for "... Pokémon" and for the bare type ("Fire-type", "de type Feu", "Typ Feuer", "ほのおタイプ").

(new, 12-26) Two gaps closed, found by reading the words used only once in the franchise, where 280 to 367 Pokémon
names per language stood beside the same name joined ("typhlosion" and "typhlosion〈pokémon〉"):
- A Pokémon name that is no ordinary word of the language (all but ORDINARY) counts as the name wherever it is written,
  also at the start of a sentence and when no other language names it ("Typhlosion obscures itself ...", Bulbizarre in a
  French joke); English and German also with a plural or genitive -s (two Bidoofs).
- Any other name needs no mark when its line is the name alone in one language and another language names the same thing
  (item lists), or when it is no word of the language (general corpus and wordfreq) and another language names it.

(new, 12-27) Two more, found the same way:
- The names as the games' own lists write them (name_lists.py): LEVIATOR (Léviator), SOLARBEAM (Solar Beam), FAINT ATTACK (now
  Feint Attack), Rare Candies, Pokébälle count as the name too.
- The name of a move, item or ability that is one ordinary word of the language (at least one use per million words in the general
  corpus) counts as the name only where the Japanese line names the same thing: "Egg" had
  counted as the sandwich topping of Scarlet and Violet (スライスエッグ) in 490 lines about Pokémon Eggs, "Pearl" as the item in
  "Pokémon Pearl". Moves and items in capitals in a line that is not (Don't SURF on your POKéMON) stay names, as the old games mark them
  so, and a move with a capital inside a sentence where the Japanese line has its verb ("even if the foe used Protect": まもっていても).

hits(v) -> {lang: [(start, end, token)]} on freq.clean(text). Tokens carry a kind marker: "hyperstrahl〈move〉".
TOKEN_INFO[token] = (kind, English name) for the lists."""
import csv, re, collections, unicodedata
import os
D = os.path.join(os.environ.get('POKEAPI_CSV', '/home/claude/pokeapi/data/v2/csv'), '')
LID = {'9': 'en', '5': 'fr', '6': 'de', '1': 'ja', '11': 'ja'}
KIND_FILES = {'move': ('move_names.csv', 'move_id'), 'ability': ('ability_names.csv', 'ability_id'),
              'item': ('item_names.csv', 'item_id'), 'pokémon': ('pokemon_species_names.csv', 'pokemon_species_id')}
NAMES = collections.defaultdict(lambda: collections.defaultdict(set))   # (kind, id) -> lang -> {surface}
for kind, (fn, col) in KIND_FILES.items():
    for r in csv.DictReader(open(D + fn, encoding='utf-8')):
        l = LID.get(r['local_language_id'])
        if l and r['name'].strip():
            NAMES[(kind, r[col])][l].add(unicodedata.normalize('NFKC', r['name'].strip()))
EN = {e: sorted(v.get('en', {''}))[0] for e, v in NAMES.items()}
# a few names that are ordinary words in a language and never a name in Pokédex or move text
SKIP = {'ja': {'ポケモン'}, 'en': set(), 'fr': set(), 'de': set()}

# (new, 12-26) Pokémon names that are also ordinary words (or first names, surnames, places) of the language: they need
# the marks below. English: from the general corpus's word forms (written without a capital); French, German, Japanese:
# from the general corpus, and for Japanese the JMdict headwords.
ORDINARY = {
    'en': {'aron', 'ditto', 'durant', 'electrode', 'gloom', 'golem', 'haunter', 'kabuto', 'klang', 'mew', 'persian', 'scraggy',
           'slaking', 'seaking', 'abra'},
    'fr': {'abo', 'clic', 'frison', 'mélo', 'spectrum', 'tic', 'électrode'},
    'de': {'ditto', 'griffel', 'endivie', 'eisenhand', 'eisenhals', 'eisenkrieger', 'eisenbündel', 'eisenfalter', 'eisendorn',
           'eisenblatt', 'eisenfels', 'eisenhaupt', 'eisenrad'},
    'ja': {'クラブ', 'コイル', 'ゴースト', 'ゴーリキー', 'サンダー', 'サンダース', 'サンド', 'ストライク', 'スリープ', 'ブルー',
           'ブースター', 'ポリゴン', 'ラッキー', 'ヒトカゲ', 'リザード', 'ゼニガメ', 'コクーン', 'ポッポ', 'ピクシー', 'プリン',
           'ラフレシア', 'パラス', 'ギャロップ', 'カモネギ', 'ドードー', 'ジュゴン', 'ゴース', 'スリーパー', 'タマタマ', 'カラカラ',
           'ガラガラ', 'イーブイ', 'フリーザー', 'ファイヤー', 'ベイリーフ', 'ホーホー', 'アンノーン', 'オクタン', 'ドンファン',
           'バルキー', 'レントラー', 'ゴンベ', 'フェローチェ', 'ソーナノ', 'ソーナンス'}}
_WORDS = {}
def _known(lang):
    """Words of the language: the general corpus's words with a rate, and (not Japanese) wordfreq's."""
    if lang not in _WORDS:
        import config as C
        ws = {r['word'] for r in csv.DictReader(open(os.path.join(C.GC, f'general_corpus_{lang}.tsv'), encoding='utf-8'), delimiter='\t')}
        if lang != 'ja':
            from wordfreq import get_frequency_dict
            ws |= set(get_frequency_dict(lang, wordlist='best'))
        _WORDS[lang] = ws
    return _WORDS[lang]
_NOWORD = {}
def noword(lang, name):
    """Is a one-word name no word of the language? (Names of several words are told by their marks only.)"""
    k = (lang, name)
    if k not in _NOWORD: _NOWORD[k] = bool(re.fullmatch(r"[^\W\d_]+", name)) and name not in _known(lang)
    return _NOWORD[k]

def _canon(kind, e, lang):
    s = sorted(NAMES[(kind, e)][lang])[0] if NAMES[(kind, e)].get(lang) else EN[(kind, e)]
    return s.lower() + '〈' + kind + '〉'

def _flat(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).replace('œ', 'oe').replace('Œ', 'OE')
# (new, 12-27) the names of the games' own lists: {lang: {name in lower case: {(kind, id)}}}
ALIAS = {'en': {}, 'fr': {}, 'de': {}, 'ja': {}}
def _load_aliases():
    import config as C
    f = os.path.join(C.BUILD, 'names', 'game_names.tsv')
    if not os.path.exists(f): return
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        if r['name'].lower() in ('angeln', 'angelns'): continue      # rather fishing than fishing rods
        ALIAS[r['lang']].setdefault(r['name'].lower(), set()).update((r['kind'], e) for e in r['ids'].split(','))
_load_aliases()
class _Finder:
    """Where the names stand in a text, longest name first, without overlaps. Latin letters: whole words (no letter, digit, hyphen
    or, before the name, apostrophe next to them), any case; plural: a final -s may follow. Japanese: anywhere; apart: not inside a
    longer run of katakana. (The same matches as one regular expression over all names, which is far slower.)"""
    def __init__(self, names, ja, plural=False, apart=False, quote="’'"):
        self.ja, self.plural, self.apart, self.by = ja, plural, apart, {}
        self.before = re.compile(r'[\w\-' + quote + ']')
        for n in names: self.by.setdefault(n[:2] if ja else re.match(r'\w+|\W', n).group(), []).append(n)
        for v in self.by.values(): v.sort(key=len, reverse=True)
    WORD = re.compile(r'\w+|[^\w\s]')
    AFTER = re.compile(r'[\w\-]')
    KATA = re.compile('[\u30a1-\u30fa\u30fc]')
    def __call__(self, text):
        out = []
        if self.ja:
            p, n = 0, len(text)
            while p < n - 1:
                hit = None
                for w in self.by.get(text[p:p + 2], ()):
                    if text.startswith(w, p):
                        e = p + len(w)
                        if self.apart and (p and self.KATA.match(text[p - 1]) or e < n and self.KATA.match(text[e])): continue
                        hit = (p, e, w); break
                if hit: out.append(hit); p = hit[1]
                else: p += 1
            return out
        low = text.lower()
        if len(low) != len(text): low = ''.join(c.lower() if len(c.lower()) == 1 else c for c in text)
        end, n = 0, len(text)
        for m in self.WORD.finditer(low):
            p = m.start()
            t = m.group(); cand = self.by.get(t, ())
            if self.plural and t[-1] == 's' and t[:-1] in self.by: cand = [*cand, *self.by[t[:-1]]]
            if not cand or p < end or p and self.before.match(text[p - 1]): continue
            for w in cand:
                if not low.startswith(w, p): continue
                e = p + len(w)
                if self.plural and e < n and low[e] == 's' and not (e + 1 < n and self.AFTER.match(text[e + 1])): e += 1
                elif e < n and self.AFTER.match(text[e]): continue
                out.append((p, e, w)); end = e; break
        return out
_CUE = re.compile(r'\b(?:moves?|capacit[ée]s?|attaques?|attacken?|abilit(?:y|ies)|talents?|fähigkeit(?:en)?)$', re.I)      # "the move Stockpile", "la capacité Abîme"
_KATA_HIRA = {c: c - 0x60 for c in range(0x30a1, 0x30f7)}
def _hira(s): return s.translate(_KATA_HIRA)
TOKEN_INFO = {}
_find, _lookup = {}, {}
for lang in ('en', 'fr', 'de', 'ja'):
    look = {}
    for (kind, e), v in NAMES.items():
        for s in v.get(lang, ()):
            if s in SKIP[lang] or len(s) < (2 if lang == 'ja' else 3): continue
            key = s if lang == 'ja' else s.lower()
            look.setdefault(key, set()).add((kind, e))
    for k, es in ALIAS[lang].items(): look.setdefault(k, set()).update(es)
    if lang == 'ja':                    # names of kana and kanji mixed, all in hiragana: きずぐすり beside キズぐすり
        for k, es in list(look.items()):
            if len(k) > 3 and _hira(k) != k and re.search('[\u3041-\u3096]', k): look.setdefault(_hira(k), set()).update(es)
    _find[lang] = _Finder(look, lang == 'ja'); _lookup[lang] = look
# (new, 12-26) Pokémon names that are no ordinary words, by themselves enough to count as the name
_SURE, _sure = {}, {}
for lang in ('en', 'fr', 'de', 'ja'):
    sure = {}; ordinary_ = ORDINARY[lang] | {_flat(x) for x in ORDINARY[lang]}
    for (kind, e), v in NAMES.items():
        if kind != 'pokémon': continue
        for s in v.get(lang, ()):
            k = s if lang == 'ja' else s.lower()
            if len(k) >= (2 if lang == 'ja' else 3) and k not in ORDINARY[lang] and not (lang == 'ja' and len(k) < 3): sure[k] = (kind, e)
    for k, es in ALIAS[lang].items():
        if k not in ordinary_ and k not in sure and all(x[0] == 'pokémon' for x in es): sure[k] = sorted(es, key=lambda x: int(x[1]))[0]
    _SURE[lang] = sure
    _sure[lang] = _Finder(sure, lang == 'ja', plural=lang in ('en', 'de'), apart=lang == 'ja', quote='')
# (new, 12-27) names of one ordinary word; toppings and ingredients of Scarlet and Violet's sandwiches and Sword and Shield's curries
_ORD2 = {'en': {'black belt'}, 'fr': set(), 'de': set()}      # Black Belt: also a class of Trainers
INGREDIENT = {('item', r['id']) for r in csv.DictReader(open(D + 'items.csv', encoding='utf-8')) if r['category_id'] in ('51', '53')}
_CAPS_NOT = set('ruby sapphire pearl pearls journal journals rubis saphir perle perles journaux rubin perlen the carte cartes karte karten'.split())   # versions, a magazine, maps
_JA_KEYS = {}
def _ja_names(e):
    """The Japanese names of a thing in hiragana (the games write きずぐすり and キズぐすり), and the stems of names that are verbs."""
    if e not in _JA_KEYS:
        ns = {_hira(n) for n in NAMES[e].get('ja', ()) if len(n) > 2}
        _JA_KEYS[e] = ns, {n[:-1] for n in ns if n[-1] in 'うくぐすつぬぶむる'}
    return _JA_KEYS[e]
_FORMS = {}
def is_ordinary(lang, s):
    """Is a name one ordinary word of the language: at least one use per million words in the general corpus?"""
    s = s.lower()
    if s in _ORD2[lang]: return True
    if not re.fullmatch(r"[^\W\d_]+", s): return False
    if lang not in _FORMS:
        import config as C, gzip
        with gzip.open(os.path.join(C.GC, f'word_forms_{lang}.tsv.gz'), 'rt', encoding='utf-8') as f:
            next(f); n = {w: int(k) for w, k, _ in (x.rstrip('\n').split('\t') for x in f)}
        t = sum(n.values()); _FORMS[lang] = {w for w, k in n.items() if k * 1e6 >= t}
    return s in _FORMS[lang]

# ---- type compounds
TYPES = {}
for r in csv.DictReader(open(D + 'type_names.csv', encoding='utf-8')):
    l = LID.get(r['local_language_id'])
    if l and int(r['type_id']) <= 18: TYPES.setdefault(int(r['type_id']), {}).setdefault(l, set()).add(r['name'])
TYPE_EN = {t: sorted(v['en'])[0] for t, v in TYPES.items()}
JA_KANJI = {1: '', 2: '格闘', 3: '飛行', 4: '毒', 5: '地面', 6: '岩', 7: '虫', 8: '', 9: '鋼', 10: '炎', 11: '水', 12: '草',
            13: '電気', 14: 'エスパー', 15: '氷', 16: '', 17: '悪', 18: ''}   # newer games write the type in kanji
for t, k in JA_KANJI.items():
    if k: TYPES[t]['ja'].add(k)
DE_ADJ = {'Normal': ['normale', 'normalen', 'normaler'], 'Psychic': ['psycho']}   # "NORMALE Attacke"
DE_FUGE = {'Grass': ['Pflanzen'], 'Dragon': ['Drachen'], 'Rock': ['Gesteins'], 'Ghost': ['Geister'], 'Fairy': ['Feen']}   # 12-22: Pflanzen-Attacke, Geister-Pokémon
def _alt(ws): return '(?:' + '|'.join(re.escape(w) for w in sorted(ws, key=len, reverse=True)) + ')'
TYPE_RX = {'en': [], 'fr': [], 'de': [], 'ja': []}
for t, v in TYPES.items():
    E = TYPE_EN[t]
    tok = {'move': f'{E.lower()}-type move〈type〉', 'pokémon': f'{E.lower()}-type pokémon〈type〉', 'type': f'{E.lower()}-type〈type〉'}
    for k, s in tok.items(): TOKEN_INFO[s] = ('type', s[:-6])
    en, fr, de, ja = _alt(v['en']), _alt(v['fr'] | {_flat(x) for x in v['fr']}), _alt(v['de'] | set(DE_ADJ.get(E, [])) | set(DE_FUGE.get(E, []))), _alt(v['ja'])
    MV_EN = r'(?:moves?|attacks?|attack\s+moves?|techniques?)'
    TYPE_RX['en'] += [(re.compile(rf'(?<![\w\-]){en}[\-\s]type\s+{MV_EN}\b', re.I), tok['move']),
                      (re.compile(rf'(?<![\w\-]){en}[\-\s]type\s+Pok[eé]mon\b', re.I), tok['pokémon']),
                      (re.compile(rf'(?<![\w\-]){en}[\-\s]type\b', re.I), tok['type'])]
    TYPE_RX['fr'] += [(re.compile(rf'\b(?:attaques?|capacit[ée]s?)\s+(?:de\s+)?type\s+{fr}\b', re.I), tok['move']),
                      (re.compile(rf'\bPok[eé]mon\s+(?:de\s+)?type\s+{fr}\b', re.I), tok['pokémon']),
                      (re.compile(rf'\b(?:de\s+)?type\s+{fr}\b', re.I), tok['type'])]
    TYPE_RX['de'] += [(re.compile(rf'(?<![\w\-]){de}[\-\s]?Attacke(?:n)?\b', re.I), tok['move']),
                      (re.compile(rf'\bAttacken?\s+vom\s+Typ\s+{de}\b', re.I), tok['move']),
                      (re.compile(rf'(?<![\w\-]){de}-Pok[eé]mon\b', re.I), tok['pokémon']),
                      (re.compile(rf'\bPok[eé]mon\s+vom\s+Typ\s+{de}\b', re.I), tok['pokémon']),
                      (re.compile(rf'(?:\bTyps?\s+{de}\b|(?<![\w\-]){de}-Typs?\b)', re.I), tok['type'])]
    TYPE_RX['ja'] += [(re.compile(rf'{ja}\s?タイプ\s?の\s?(?:こうげき|攻撃)?(?:わざ|技)|{ja}\s?タイプ\s?の\s?攻撃'), tok['move']),
                      (re.compile(rf'{ja}\s?タイプ\s?の\s?ポケモン'), tok['pokémon']),
                      (re.compile(rf'{ja}\s?タイプ'), tok['type'])]

# ---- game terms (user, 12-22: "Yes please, do so now.", to the 11 game terms Claude proposed 12-20 for approval).
# Forms found in the type lines of each language. A form that the localizations used for both status conditions and
# stat changes (en "status changes", fr "changement de statut", de "Statusveränderung") is decided by the Japanese line.
_I = re.I
_STATUS_JA = re.compile(r'状態\s?異常|じょうたい\s?いじょう')
_STAT_JA = re.compile(r'能力\s?変化|のうりょく\s?(?:の\s?)?へんか')
def _is_status(ja): return bool(_STATUS_JA.search(ja)) and not _STAT_JA.search(ja)
def _is_stat(ja): return bool(_STAT_JA.search(ja)) and not _STATUS_JA.search(ja)
GAME_TERMS = {   # English key: ({lang: display form}, {lang: [(pattern, flags, condition)]}); condition None, 'move' or f(ja text)
    'Mega Evolution': ({'en': 'Mega Evolution', 'fr': 'Méga-Évolution', 'de': 'Mega-Entwicklung', 'ja': 'メガシンカ'},
        {'en': [(r'\bMega[\s-]+Evol\w*', _I, None)], 'fr': [(r'\bméga-évol\w*', _I, None)],
         'de': [(r'\bmega-entwick\w*', _I, None)], 'ja': [(r'メガシンカ', 0, None)]}),
    'Z-Power': ({'en': 'Z-Power', 'fr': 'Force Z', 'de': 'Z-Kraft', 'ja': 'Zパワー'},
        {'en': [(r'\bZ-Power\b', _I, None)], 'fr': [(r'\bForce Z\b', 0, None)], 'de': [(r'\bZ-Kraft\b', _I, None)],
         'ja': [(r'Zパワー', 0, None)]}),
    'critical hit': ({'en': 'critical hit', 'fr': 'coup critique', 'de': 'Volltreffer', 'ja': '急所'},
        {'en': [(r'\bcritical[\s-]+hits?\b', _I, None)],
         'fr': [(r'\bcoups?\s+critiques?\b', _I, None), (r'\bcritiques?\b', _I, 'move')],
         'de': [(r'\bVolltreffer\w*', _I, None)],
         'ja': [(r'(?:急所|きゅうしょ)(?=\s?に\s?(?:当|あ)[たて])', 0, None), (r'急所|きゅうしょ', 0, 'move')]}),
    'status condition': ({'en': 'status condition', 'fr': 'altération de statut', 'de': 'Statusproblem', 'ja': '状態異常'},
        {'en': [(r'\bstatus\s+(?:conditions?|problems?|abnormalit(?:y|ies)|ailments?)\b', _I, None),
                (r'\bstatus\s+changes?\b', _I, _is_status)],
         'fr': [(r"\b(?:probl[èe]mes?|alt[ée]rations?)\s+(?:de\s+statut|d['’][ée]tat)\b", _I, None),
                (r'\b(?:changements?|chgts)\s+de\s+statut\b', _I, _is_status)],
         'de': [(r'\bStatusprobl\w*\.?', _I, None), (r'\bStatus-?(?:ver)?änder\w*\.?', _I, _is_status)],
         'ja': [(r'状態\s?異常|じょうたい\s?いじょう', 0, None)]}),
    'Special Attack': ({'en': 'Special Attack', 'fr': 'Attaque Spéciale', 'de': 'Spezial-Angriff', 'ja': '特攻'},
        {'en': [(r'\bSp(?:\.|cl\.?)\s*(?:Atk|Attack)\b\.?', _I, None), (r'\b(?:Special Attack|SPECIAL ATTACK)\b', 0, None)],
         'fr': [(r'\b(?:Attaque Spéciale|ATTAQUE SPECIALE)\b', 0, None), (r'\bA(?:tq|tt)\.?\s?Sp[ée]\b\.?', _I, None)],
         'de': [(r'\bSpezial-Angriff\w*', _I, None), (r'\bSPEZIAL ?ANGRIFF\b', 0, None), (r'\bSp(?:ez)?\.?[\s-]{0,2}Ang(?:r(?:iff)?)?\b\.?', _I, None)],
         'ja': [(r'特攻|とくこう', 0, None)]}),
    'Special Defense': ({'en': 'Special Defense', 'fr': 'Défense Spéciale', 'de': 'Spezial-Verteidigung', 'ja': '特防'},
        {'en': [(r'\bSp(?:\.|cl\.?)\s*(?:Def|Defen[cs]e)\b\.?', _I, None), (r'\b(?:Special Defen[cs]e|SPECIAL DEFENSE)\b', 0, None)],
         'fr': [(r'\b(?:Défense Spéciale|DEFENSE SPECIALE|DEFENSE SPEC\b\.?)', 0, None), (r'\bD[ée]f\.?\s?Sp[ée]\b\.?', _I, None)],
         'de': [(r'\bSpezial-Verteidigung\w*', _I, None), (r'\bSPEZIAL ?VERTEIDIGUNG\b', 0, None), (r'\bSp(?:ez)?\.?[\s-]{0,2}Ver(?:t(?:eidigung)?)?\b\.?', _I, None)],
         'ja': [(r'特防|とくぼう', 0, None)]}),
    'stat change': ({'en': 'stat change', 'fr': 'changement de stats', 'de': 'Statusveränderung', 'ja': '能力変化'},
        {'en': [(r'\bstats?\s+changes?\b', _I, None), (r'\bstatus\s+changes?\b', _I, _is_stat)],
         'fr': [(r'\bchangements?\s+de\s+stats?\b', _I, None), (r'\b(?:changements?|chgts)\s+de\s+statut\b', _I, _is_stat)],
         'de': [(r'\bStatuswerte?(?:ver)?änd\w*', _I, None), (r'\bStatus-?(?:ver)?änder\w*\.?', _I, _is_stat)],
         'ja': [(r'能力\s?変化|のうりょく\s?(?:の\s?)?へんか', 0, None)]}),
    'Ultra Beast': ({'en': 'Ultra Beast', 'fr': 'Ultra-Chimère', 'de': 'Ultrabestie', 'ja': 'ウルトラビースト'},
        {'en': [(r'\bUltra Beasts?\b', _I, None), (r'(?<![A-Za-z])UBs?(?![A-Za-z])', 0, None)],          # with its abbreviation (the user, 12-22)
         'fr': [(r'\bUltra-Chimères?\b', _I, None), (r'(?<![A-Za-z-])UC(?![A-Za-z]|-[A-Za-zÀ-ÿ])', 0, None)],
         'de': [(r'\bUltrabestie\w*', _I, None), (r'(?<![A-Za-z-])UBs?(?![A-Za-z]|-[A-Za-zÀ-ÿ])', 0, None)], 'ja': [(r'ウルトラビースト|(?<![A-Za-z])UB(?![A-Za-z])', 0, None)]}),
    'Ultra Wormhole': ({'en': 'Ultra Wormhole', 'fr': 'Ultra-Brèche', 'de': 'Ultrapforte', 'ja': 'ウルトラホール'},
        {'en': [(r'\bUltra Wormholes?\b', _I, None)], 'fr': [(r'\bUltra-Brèches?\b', _I, None)],
         'de': [(r'\bUltrapforte\w*', _I, None)], 'ja': [(r'ウルトラホール', 0, None)]}),
    'Gigantamax': ({'en': 'Gigantamax', 'fr': 'Gigamax', 'de': 'Gigadynamax', 'ja': 'キョダイマックス'},
        {'en': [(r'\bGigantamax\w*', _I, None)], 'fr': [(r'\bGigamax\w*', _I, None)],
         'de': [(r'\bGigadynamax\w*', _I, None)], 'ja': [(r'キョダイマックス', 0, None)]}),
    'Tera Type': ({'en': 'Tera Type', 'fr': 'type Téracristal', 'de': 'Tera-Typ', 'ja': 'テラスタイプ'},
        {'en': [(r'\bTera\s?Types?\b', _I, None)], 'fr': [(r'\btype\s+Téracristal\b', _I, None)],
         'de': [(r'\bTera-Typ\w*', _I, None)], 'ja': [(r'テラスタイプ', 0, None)]}),
}
TERM_RX = {l: [] for l in ('en', 'fr', 'de', 'ja')}
TERM_DISPLAY = {}
for key, (disp, pats) in GAME_TERMS.items():
    for l, ps in pats.items():
        tok = (disp[l] if l == 'ja' else disp[l].lower()) + '〈term〉'
        TOKEN_INFO[tok] = ('term', key); TERM_DISPLAY[tok] = disp[l]
        for pat, fl, cond in ps: TERM_RX[l].append((re.compile(pat, fl), tok, cond))

def _clean(s): return unicodedata.normalize('NFKC', s)
_JA = re.compile('[\u3041-\u30fa\u4e00-\u9fff]')
_TYPE_WORD = {'en': ('type',), 'fr': ('type',), 'de': ('typ', 'attacke', 'pok'), 'ja': ('タイプ',)}      # what every pattern of TYPE_RX holds

def hits(v, move=False):
    """v: {lang: cleaned text}; move: the line is a move description. Returns {lang: [(start, end, token)]},
    non-overlapping, on the NFKC text. Game terms first, then type compounds, then names."""
    txt = {l: _clean(v[l]) for l in ('en', 'fr', 'de', 'ja')}
    found = {}
    for l in txt: found[l] = [(a, b, _lookup[l][w]) for a, b, w in _find[l](txt[l])]
    # (new, 12-27) one ordinary word is the name only where the Japanese line names the same thing
    ja_ents = {e for _, _, es in found['ja'] for e in es}; ja_line = bool(_JA.search(txt['ja'])); ja_hira = _hira(txt['ja'])
    for l in ('en', 'fr', 'de'):
        ms = []
        for a, b, es in found[l]:
            s = txt[l][a:b]
            if is_ordinary(l, s):
                if ja_line:
                    caps = len(s) > 2 and s.isupper() and not txt[l].isupper() and s.lower() not in _CAPS_NOT
                    before = txt[l][:a].rstrip()
                    inside = l != 'de' and s[:1].isupper() and bool(before) and before[-1] not in '.!?…:"“«»('
                    if s[:1].isupper() and _CUE.search(before): ms.append((a, b, {e for e in es if e[0] in ('move', 'ability')} or es)); continue
                    es = {e for e in es if e in ja_ents or e[0] == 'pokémon' or not NAMES[e].get('ja') or caps and e[0] in ('move', 'item') and e not in INGREDIENT
                          or any(n in ja_hira for n in _ja_names(e)[0]) or inside and e[0] == 'move' and any(n in ja_hira for n in _ja_names(e)[1])}
                else: es = es - INGREDIENT
            if es: ms.append((a, b, es))
        found[l] = ms
    # an entity counts as named in the line when some language marks the match as a name: English or French
    # capitalised away from a sentence start (or in capitals, as the old games print names), Japanese in 「」 or 『』
    strong = set()
    en_ents = {e for _, _, es in found['en'] for e in es} | {e for _, _, es in found['ja'] for e in es}
    for l in ('en', 'fr', 'ja'):
        for a, b, es in found[l]:
            s = txt[l][a:b]
            if l == 'ja':
                ok = txt[l][a - 1:a] in '「『' and a > 0 or txt[l][b:b + 1] in ('」', '』')
            else:
                before = txt[l][:a].rstrip()
                start = not before or before[-1] in '.!?…:"“«»('
                ok = (s[:1].isupper() and not start) or (len(s) > 2 and s.isupper() and s != s.lower())
            if ok: strong |= es if l != 'fr' else {e for e in es if e in en_ents}
    # (new, 12-26) the line is the name alone; or the name is no word of the language (with another language naming the
    # same thing, asked below for every name)
    for l in ('en', 'fr', 'de', 'ja'):
        for a, b, es in found[l]:
            s = txt[l][a:b]
            if not re.search(r'\w', txt[l][:a] + txt[l][b:]) or noword(l, s if l == 'ja' else s.lower()): strong |= es
    ents = {l: {e for _, _, es in found[l] for e in es} & strong for l in txt}
    out = {}
    for l in txt:
        spans = []
        taken = []
        for rx, tok, cond in TERM_RX[l]:
            if cond == 'move' and not move: continue
            if callable(cond) and not cond(txt['ja']): continue
            for m in rx.finditer(txt[l]):
                if any(m.start() < b and a < m.end() for a, b, _ in taken): continue
                taken.append((m.start(), m.end(), tok))
        # type compounds (longest patterns first in each type's list)
        low = txt[l].lower()
        for rx, tok in (TYPE_RX[l] if any(x in low for x in _TYPE_WORD[l]) else ()):
            for m in rx.finditer(txt[l]):
                if any(m.start() < b and a < m.end() for a, b, _ in taken): continue
                taken.append((m.start(), m.end(), tok))
        for a, b, es in found[l]:
            if any(a < y and x < b for x, y, _ in taken): continue
            ok = [e for e in es if e in ents[l] and any(e in ents[o] for o in txt if o != l)]
            if not ok: continue
            kind, e = sorted(ok)[0]
            tok = _canon(kind, e, l)
            TOKEN_INFO[tok] = (kind, EN[(kind, e)])
            taken.append((a, b, tok))
        for a, b, w in _sure[l](txt[l]):   # (new, 12-26)
            if any(a < y and x < b for x, y, _ in taken): continue
            kind, e = _SURE[l][w]
            tok = _canon(kind, e, l)
            TOKEN_INFO[tok] = (kind, EN[(kind, e)])
            taken.append((a, b, tok))
        out[l] = sorted(taken)
    return out, txt

def strip(text, spans):
    """Text with the joined spans blanked out (a space keeps Japanese compounds from joining across them)."""
    parts, i = [], 0
    for a, b, _ in spans:
        parts.append(text[i:a]); parts.append(' '); i = b
    parts.append(text[i:])
    return ''.join(parts)
