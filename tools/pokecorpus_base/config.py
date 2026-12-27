"""Paths and fixed lists for the PokéCorpus base (step 1 of drafts/proposed-method.md, run once on all of PokéCorpus).

Environment variables (defaults are the build machine's):
  POKECORPUS   a checkout of abcboy101/poke-corpus at the pinned commit: its corpus/ folder
  POKEAPI_CSV  PokeAPI data/v2/csv at the pinned commit (names, types, species)
  BASE_BUILD   where the build writes its files
  GC_DIR       the general corpus tables (general_corpus/ on branch general-corpus), for word_forms_en.tsv.gz"""
import os, sys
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

_RESTORED = None
def restored(mid, lang, text):
    """(new, 12-26) The words a deliberately garbled line stands for (Scarlet and Violet's AI professor, the page of the
    Scarlet/Violet Book with blots), from inputs/restored_lines.tsv; any other line unchanged."""
    global _RESTORED
    if _RESTORED is None:
        import csv
        _RESTORED = {(r['message_id'], r['lang']): r['text'] for r in
                     csv.DictReader(open(os.path.join(HERE, 'inputs', 'restored_lines.tsv'), encoding='utf-8'), delimiter='\t')}
    return _RESTORED.get((mid, 'ja' if lang.startswith('ja') else lang), text)
