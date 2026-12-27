"""Paths and fixed lists for the PokéCorpus base (step 1 of drafts/proposed-method.md, run once on all of PokéCorpus).

Environment variables (defaults are the build machine's):
  POKECORPUS   a checkout of abcboy101/poke-corpus at the pinned commit: its corpus/ folder
  POKEAPI_CSV  PokeAPI data/v2/csv at the pinned commit (names, types, species)
  BASE_BUILD   where the build writes its files
  GC_DIR       the general corpus tables (general_corpus/ on branch general-corpus), for word_forms_en.tsv.gz"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools', 'keyness'))   # freq.py (cleaning, Japanese tokens), forms.py (dictionary forms)
sys.path.insert(0, HERE)
PC = os.environ.get('POKECORPUS', '/home/claude/base/src/corpus')
POKEAPI = os.environ.get('POKEAPI_CSV', '/home/claude/pokeapi/data/v2/csv')
BUILD = os.environ.get('BASE_BUILD', '/home/claude/base/build')
GC = os.environ.get('GC_DIR', '/home/claude/gc')
PINNED = {'poke-corpus': '454bdc303e0b10f24035c36fe6b489b53b1f8513', 'pokeapi': 'b5b860c21d16c158c53cf5a26bc576fac17ea1e9'}

# release order (first Japanese release), for "the game that first wrote it" in the reprint groups
ORDER = ['RedBlue', 'Yellow', 'Stadium', 'GoldSilver', 'Stadium2', 'Crystal', 'RubySapphire', 'Box', 'Colosseum',
         'FireRedLeafGreen', 'Emerald', 'XD', 'DiamondPearl', 'BattleRevolution', 'Ranch', 'Platinum',
         'HeartGoldSoulSilver', 'BlackWhite', 'Black2White2', 'DreamRadar', 'XY', 'Bank', 'OmegaRubyAlphaSapphire',
         'SunMoon', 'UltraSunUltraMoon', 'LetsGoPikachuLetsGoEevee', 'SwordShield', 'HOME', 'UNITE',
         'BrilliantDiamondShiningPearl', 'LegendsArceus', 'ScarletViolet', 'Sleep', 'TCGPocket', 'LegendsZA',
         'Champions', 'Pokopia']
# languages kept in the base: the Japanese original, the three translations the keyness work counts, and Korean and
# Chinese as evidence for the kana fix (rulebook 5.9a, 12-21)
LANGS_READ = ['ja', 'ja-Hrkt', 'en', 'fr', 'de', 'ko', 'zh-Hans', 'zh-Hans-CN', 'zh-Hant']
NULL = {'', '%null%', '[NULL]', '~~~~~~~~~~~~~~~'}
def p(*a):
    path = os.path.join(BUILD, *a)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path

def ja_usable(langrec, src):
    """Is a message's Japanese text Japanese (langid.py), so that it can be aligned and corrected as the original?
    langrec = (original, {lang: status}); src = the Japanese source prep_ja.py chose (ja, ja-Hrkt, reprint:<uid>)."""
    if not langrec: return False
    orig, ver = langrec
    return orig == 'ja' and ver.get('ja' if src == 'ja' else 'ja-Hrkt') == 'own'

def tr_usable(langrec, lang):
    """Is a message's English, French or German text written in that language (langid.py)? Korean is not checked."""
    if lang == 'ko': return True
    return bool(langrec) and langrec[1].get(lang) == 'own'

# ---- (new, 12-27) codes that stand for words. The clean-up of freq.py takes every code out, and with these the word went too.
# Red/Blue, Yellow, Gold/Silver, Crystal: one tile prints a whole word or an ending. In the translations # is POKé: #MON, #DEX, #GEAR
# ("mon" stood 6,000 times apart from "pokémon"). In the Japanese games # is ポケモン, and the tiles below print the text beside them:
# そろ<TTE>る is そろってる, not そろ + る.
_G12 = ('rb.', 'y.', 'gs.', 'c.')
_TILES_JA = {'<NO>': 'の\u3000', '<WO>': 'を\u3000', '<NI>': 'に\u3000', '<GA>': 'が\u3000', '<WA>': 'は\u3000', '<TTE>': 'って', '<TA!>': 'た！',
             '<WATASHI>': 'わたし', '<KOUGEKI>': 'こうげき', '<KOKO_WA>': 'ここは\u3000', '<……>': '……', '<DEXEND>': '。', '<ROUTE>': 'ばん\u3000どうろ',
             '<TRAINER>': 'トレーナー', '<ROCKET>': 'ロケットだん', '<TM>': 'わざマシン', '<PC>': 'パソコン', '<zu>': 'ず', '<do>': 'ど', '#': 'ポケモン'}
_TILES_LAT = {'<WBR>': '', '<SHY>': '', '<DEXEND>': '.', '<PKMN>': 'POKéMON', '<PK><MN>': 'POKéMON', '<PK> <MN>': 'POKéMON'}
_rx_ja = _rx_lat = None
# Ruby, Sapphire, Emerald, FireRed, LeafGreen: the word POKéBLOCK is one sign
_POKEBLOCK = {'en': 'POKéBLOCK', 'fr': 'POKéBLOC', 'de': 'POKéRIEGEL', 'ja': 'ポロック'}
# Brilliant Diamond/Shining Pearl, Champions, UNITE, Sleep, TCG Pocket and Pokopia: the text for a boy or a girl, for one or several, stands
# inside the code ([FR:Gen Ref="255" M="r" F="se" ], [EN:Qty S="Candy" P="Candies" ], <genqty;0(é,ée,és,ées)>). The first text is kept (boy,
# singular), as toklib.BRANCH keeps it for the other games: Dresseu|r|se, Rare |Candy|Candies|.
_ALT = re.compile(r'\[(?:EN|FR|DE|Grm|Gr):(Gen|Qty|GenQty|QtyZero|Count|Elision)((?:\s+\w+="[^"]*")*)\s*\]')
_ATTR = re.compile(r'(\w+)="([^"]*)"')
_FIRST = {'Gen': ('M',), 'Qty': ('S',), 'GenQty': ('MS',), 'QtyZero': ('S',), 'Count': ('s', 'one'), 'Elision': ('N',)}
_ALT_POKOPIA = re.compile(r'<(?:qty|genqty|gen);\d+\(([^(),<>]*),[^()<>]*\)>')
# Diamond/Pearl to Black 2/White 2: PKMN is written with two signs, which NFKC turns into (19)(20). PKMN is Pokémon (rulebook 5.9a, 12-08:
# abbreviations of the games count as the name they stand for). Endings in brackets, un(e), Set(s), BOX(en), Attacke/n: the word without them.
_PKMN = re.compile(r'(?<![^\W\d_])P[Kk]M[Nn](?![^\W\d_])')
_ENDING = re.compile(r'(?<=[^\W\d_])\((?:s|e|x|n|es|en|er|nt|le|ne|te|tte|in|se|sse|trice)\)', re.I)
_ENDING_DE = re.compile(r'(?<=[^\W\d_]{3})/(?:n|en|e|er|in|innen)(?![^\W\d_])', re.I)
def codes(mid, lang, t):
    """The words a text holds as codes, written out."""
    global _rx_ja, _rx_lat
    if not t: return t
    if mid.startswith(_G12):
        if _rx_ja is None:
            _rx_ja = re.compile('|'.join(map(re.escape, sorted(_TILES_JA, key=len, reverse=True))))
            _rx_lat = re.compile('|'.join(map(re.escape, sorted(_TILES_LAT, key=len, reverse=True))))
        if re.search('[\u3041-\u30fa]', t): t = _rx_ja.sub(lambda m: _TILES_JA[m.group()], t)
        elif not lang.startswith('ja'):
            t = _rx_lat.sub(lambda m: _TILES_LAT[m.group()], t)
            t = re.sub(r'#-?(?:<[A-Z_]+>|@)?(?=MON|DEX)', 'POKé', t)                    # #-<LINE>MON: a word cut at the end of the line
            t = re.sub(r'#(?=[^\W\d_]|-)', 'POKé', t); t = re.sub(r'#(?=\s|<)', 'POKé', t)  # # BALL, #<LINE>BALLs
    if '="' in t:
        def first(m):
            a = dict(_ATTR.findall(m.group(2)))
            return next((a[k] for k in _FIRST[m.group(1)] if k in a), '')
        t = _ALT.sub(first, t)
    if '(' in t and mid.startswith('pokopia.'): t = _ALT_POKOPIA.sub(r'\1', t)
    if '[POKEBLOCK]' in t: t = t.replace('[POKEBLOCK]', _POKEBLOCK.get('ja' if lang.startswith('ja') else lang, ''))
    if lang in ('en', 'fr', 'de'):
        t = _PKMN.sub('POKéMON', t.replace('⒆⒇', 'PKMN'))
        if '(' in t: t = _ENDING.sub('', t)
        if lang == 'de' and '/' in t: t = _ENDING_DE.sub('', t)
    return t
def messages(g):
    """[(uid, message ID, file, row, {lang: text})] of one game, with the codes that stand for words written out. (The files of
    read_corpus.py hold the text as PokéCorpus has it.)"""
    import gzip, pickle
    return [(uid, mid, stem, row, {l: codes(mid, l, x) for l, x in t.items()})
            for uid, mid, stem, row, t in pickle.load(gzip.open(p('messages', f'{g}.pkl.gz')))]
_RESTORED = None
def restored(mid, lang, text):
    """The text a message is counted from: the words a deliberately garbled line stands for (new, 12-26: Scarlet and Violet's AI
    professor, the page of the Scarlet/Violet Book with blots; inputs/restored_lines.tsv), or the line with its codes written out."""
    global _RESTORED
    if _RESTORED is None:
        import csv
        _RESTORED = {(r['message_id'], r['lang']): r['text'] for r in
                     csv.DictReader(open(os.path.join(HERE, 'inputs', 'restored_lines.tsv'), encoding='utf-8'), delimiter='\t')}
    t = _RESTORED.get((mid, 'ja' if lang.startswith('ja') else lang))
    return t if t is not None else codes(mid, lang, text)
