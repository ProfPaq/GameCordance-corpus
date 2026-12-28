"""Other franchises' game text for K2 and L4 (drafts/proposed-method.md, step 3): the story and lore text of the corpus
repository's other games (branch main, corpus/), counted as the PokéCorpus base counts game text.

(new, 12-26) Which text counts follows rulebook 5.9a (story and lore), read from the file names by Claude:
  Dark Souls 1 and III: Conversations, MovieSubtitles and the long descriptions (*Description(s)) of items, armour,
    rings, spells and weapons; Elden Ring: TalkMsg, MovieSubtitle, LoadingText and the long descriptions (*Caption);
  Final Fantasy XIV: the script files (quests, cutscenes, Custom, dungeons, raids and the like: message IDs TEXT_...),
    the talk sheets (DefaultTalk, Balloon, NpcYell and the *Talk sheets, InstanceContentTextData), and the sentences of
    the description sheets (Item, Companion, Mount, Fate, Leve, Adventure and the like);
  Tears of the Kingdom: EventFlowMsg, ChallengeMsg, NpcTerrorMsg, ShoutMsg and the *_Caption labels of ActorMsg;
  World of Warcraft: Quests, and the sentences of Items; Harvest Moon: the *Event files (but SystemEvent,
    TutorialEvent), TV, LocationInteraction, and the sentences of Item; Kingdom Hearts II: the world files (not sys,
    title_titl); Fields of Mistria: Bank, Conversations, Cutscenes, Letters, Quests, and the sentences of Items and
    Museum; Total War: Warhammer I-III: the sentences of Ancillaries, Missions, Diplomacy, Technologies, Character,
    Scripted and Effect.
Counting as the base: Japanese by toklib.toks_ja (UniDic and the kana tagger, katakana runs joined) with kanji compounds
whole (JMdict, as ja_fixes.py); no kana fix, which needs the aligned translations. English, French, German by
toklib.toks_latin, the base's dictionary forms (forms/<lang>/_map.pkl; forms.py for a word form the base lacks), then
spellings.py and signs.py. Markup ([[...]], {{...}}, <...>,
%n, #(...)) taken out first. A text repeated word for word within a franchise and language counts once.
A franchise: Dark Souls (1, III), Elden Ring, Final Fantasy XIV, The Legend of Zelda (Tears of the Kingdom), Warcraft,
Harvest Moon, Kingdom Hearts, Fields of Mistria, Total War: Warhammer (I-III).
Output <BUILD>/others/counts.pkl.gz: {lang: {franchise: (Counter of forms, tokens)}}; <BUILD>/manifest/others.tsv."""
import sys, os, re, gzip, pickle, collections, unicodedata, csv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C, freq as F
from toklib import toks_ja, toks_latin, prenorm, preclean
CORPUS = os.environ.get('OTHERS_CORPUS', '/home/claude/base/mainwt/corpus')
FRANCHISE = {'DarkSouls1': 'Dark Souls', 'DarkSouls3': 'Dark Souls', 'EldenRing': 'Elden Ring',
             'FinalFantasyXIV': 'Final Fantasy XIV', 'TearsOfTheKingdom': 'The Legend of Zelda', 'WorldOfWarcraft': 'Warcraft',
             'HarvestMoonFriendsOfMineralTown': 'Harvest Moon', 'KingdomHearts2FinalMix': 'Kingdom Hearts',
             'FieldsOfMistria': 'Fields of Mistria', 'TotalWarWarhammer': 'Total War: Warhammer',
             'TotalWarWarhammer2': 'Total War: Warhammer', 'TotalWarWarhammer3': 'Total War: Warhammer'}
FF_TALK = {'DefaultTalk', 'Balloon', 'NpcYell', 'InstanceContentTextData'}
FF_DESC = {'Item', 'Companion', 'CompanionTransient', 'Mount', 'MountTransient', 'Fate', 'Leve', 'Adventure',
           'HWDInfoBoardArticle', 'AkatsukiNoteString', 'Orchestrion', 'TripleTriadCard', 'EventItemHelp'}
def rule(game, f, qids):
    """'all' (every line), 'sent' (sentences only) or None (left out)."""
    base = re.sub(r'_(Patch|dlc\d+|tbc)$', '', f)
    if game in ('DarkSouls1', 'DarkSouls3'):
        return 'all' if base in ('Conversations', 'MovieSubtitles') or base.endswith(('Descriptions', 'Description')) else None
    if game == 'EldenRing':
        return 'all' if base in ('TalkMsg', 'MovieSubtitle', 'LoadingText') or base.endswith('Caption') else None
    if game == 'FinalFantasyXIV':
        if sum(q.startswith('TEXT_') for q in qids[:200]) > 0.5 * min(200, len(qids)): return 'all'
        if base in FF_TALK or base.endswith('Talk'): return 'all'
        return 'sent' if base in FF_DESC else None
    if game == 'TearsOfTheKingdom':
        if base in ('EventFlowMsg', 'ChallengeMsg', 'NpcTerrorMsg', 'ShoutMsg'): return 'all'
        return 'caption' if base == 'ActorMsg' else None
    if game == 'WorldOfWarcraft': return 'all' if base == 'Quests' else ('sent' if base == 'Items' else None)
    if game == 'HarvestMoonFriendsOfMineralTown':
        if base.endswith('Event') and base not in ('SystemEvent', 'TutorialEvent'): return 'all'
        return 'all' if base in ('TV', 'LocationInteraction') else ('sent' if base == 'Item' else None)
    if game == 'KingdomHearts2FinalMix': return None if base in ('sys', 'title_titl') else 'all'
    if game == 'FieldsOfMistria':
        if base in ('Bank', 'Conversations', 'Cutscenes', 'Letters', 'Quests'): return 'all'
        return 'sent' if base in ('Items', 'Museum') else None
    if game.startswith('TotalWarWarhammer'):
        return 'sent' if base in ('Ancillaries', 'Missions', 'Diplomacy', 'Technologies', 'Character', 'Scripted', 'Effect') else None
    return None
MARKUP = re.compile(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|<[^>]*>|%[+]?[a-z]%?|#\([^)]*\)|\\\\n|\\n')
SENT = re.compile(r'[.!?。！？…」]\s*$')
def clean(s): return re.sub(r'\s+', ' ', MARKUP.sub(' ', s or '')).strip()
def is_sent(s, L):
    if L == 'ja': return len(s) >= 8 and bool(SENT.search(s))
    return len(s.split()) >= 4 and bool(SENT.search(s))
LANGS = tuple(sys.argv[1:]) or ('ja', 'en', 'fr', 'de')       # some languages only: the others keep their counts
texts = {L: collections.defaultdict(dict) for L in LANGS}   # L -> franchise -> {text: game}
man = []
for game in sorted(FRANCHISE):
    d = os.path.join(CORPUS, game)
    if not os.path.isdir(d): continue
    fr = FRANCHISE[game]
    for fn in sorted(os.listdir(d)):
        if not fn.startswith('qid_'): continue
        f = fn[4:-4]
        qids = open(os.path.join(d, fn), encoding='utf-8').read().split('\n')
        r = rule(game, f, qids)
        if not r: continue
        for L in LANGS:
            p = os.path.join(d, f'{L}_{f}.txt')
            if not os.path.exists(p): continue
            lines = open(p, encoding='utf-8').read().split('\n'); n = 0
            for q, s in zip(qids, lines):
                if r == 'caption' and not q.endswith('_Caption'): continue
                s = clean(F.clean(s) if L == 'ja' else s)
                if not s or (r == 'sent' and not is_sent(s, L)): continue
                if s not in texts[L][fr]: texts[L][fr][s] = game; n += 1
            man.append((fr, game, f, r, L, n))
    print(game, flush=True)
# ---- tokens and forms ----
from jamdict import Jamdict
import sqlite3
_sql = sqlite3.connect(Jamdict().db_file); HEAD = {r[0] for t in ('Kanji', 'Kana') for r in _sql.execute(f'select text from {t}')}
KANJI = re.compile(r'^[\u4e00-\u9fff々]+$')
LATIN = re.compile(r'[A-Za-zＡ-Ｚａ-ｚÀ-ÿ]'); NOTLATIN = re.compile(r'[\u3041-\u30ff\u4e00-\u9fff]')      # as ja_fixes.py, step 6e
KATA = re.compile(r'^[\u30a1-\u30fa\u30fc]+$'); KAN = re.compile(r'[\u4e00-\u9fff々]')
AS_WRITTEN = {'気高': '気高い', '燃': '燃え尽きる', '河原': '川原'}
WORDFORM, SPELLING = {}, {}
for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'word_forms_ja.tsv'), encoding='utf-8'), delimiter='\t'):
    (SPELLING if r['reason'] == 'spelling' else WORDFORM)[r['form']] = r['counts_as']
def head(s): return s in HEAD
def ja_forms(text):
    toks = toks_ja(text); sf = [t[0] for t in toks]; forms = [t[1] for t in toks]; i = 0
    while i < len(toks):
        hit = False
        for L in (3, 2):
            idx = range(i, i + L)
            if i + L > len(toks) or any(not KANJI.match(sf[j] or '') for j in idx): continue
            s = ''.join(sf[j] for j in idx)
            if head(s):
                forms[i] = s
                for j in idx[1:]: forms[j] = ''
                i += L; hit = True; break
        if not hit: i += 1
    for i, w in enumerate(forms):                    # as ja_fixes.py, steps 6f and 6g
        if w in SPELLING and not (w == '吊る' and '吊' in sf[i]): w = forms[i] = SPELLING[w]
        if w and KATA.match(w) and KAN.search(sf[i]): forms[i] = AS_WRITTEN.get(sf[i], sf[i])
        elif w in WORDFORM and not KAN.search(sf[i]): forms[i] = WORDFORM[w]
        elif w in ('的', '性') and str(toks[i][2]).startswith('名詞'): forms[i] = w + '/noun'      # as ja_fixes.py (new, 12-28)
    return [unicodedata.normalize('NFKC', x).upper() if LATIN.search(x) and not NOTLATIN.search(x) else x for w in forms if w for x in w.split(' ')]
import forms as FM, latin_fixes as LF, spellings as SP, hyphens, twoforms as TF, signs as SG
OUT = pickle.load(gzip.open(C.p('others', 'counts.pkl.gz'))) if len(LANGS) < 4 else {}
for L in LANGS:
    OUT[L] = {}
    if L == 'ja':
        for fr, T in texts[L].items():
            c = collections.Counter()
            for s in T: c.update(ja_forms(s))
            OUT[L][fr] = (c, sum(c.values())); print(L, fr, len(T), sum(c.values()), flush=True)
        continue
    tok = {fr: [(s, toks_latin(s, L)) for s in T] for fr, T in texts[L].items()}
    vocab, capn = collections.Counter(), collections.Counter()
    for fr, TT in tok.items():
        for s, ts in TT:
            for sfc, raw, pos, flag in ts: vocab[raw] += 1; capn[raw] += flag & 1
    cap = {w: capn[w] / n for w, n in vocab.items()}
    kw = {}
    if L == 'en':
        iv, ic = FM.load_word_forms(os.path.join(C.GC, 'word_forms_en.tsv.gz')); kw = {'ing_vocab': iv, 'ing_cap': ic}
    xl = {k: v for k, v in LF.POST.items() if k not in FM.LEMMA_FIX['de']} if L == 'de' else {}
    Fm = FM.Forms(L, cap_share=cap, vocab=vocab, names=set(), extra_surface=LF.EXTRA_SURFACE.get(L, {}), extra_lemma=xl, ing_rule=True, **kw)
    MAP = pickle.load(open(C.p('forms', L, '_map.pkl'), 'rb')); memo = {}; HY = hyphens.reps(MAP, L)
    def lem(raw):
        """(new, 12-26) the base's dictionary form of the word form; for a word form the base does not have, the base's
        form of what forms.py gives (as general_rates.py), so that every count files a word the same way"""
        if raw not in memo:
            if raw in MAP: x = MAP[raw]
            elif L != 'en' and '-' in raw: a, b = raw.rsplit('-', 1); x = a + '-' + (MAP.get(b) or Fm.lemma(b) or b)
            else: o = Fm.lemma(raw) or raw; x = MAP.get(o, o)
            memo[raw] = HY.get(x.replace('-', ''), x) if x else x
        return memo[raw]
    REF = SP.reference(L, vocab)
    for fr, TT in tok.items():
        c = collections.Counter()
        for s, ts in TT:
            forms = []; two = any(t[1] in TF.FORMS[L] for t in ts)
            start = TF.marks(L, unicodedata.normalize('NFKC', prenorm(s, L)), ts) if two else None
            for i, (sfc, raw, pos, flag) in enumerate(ts):        # word forms of two words by the words beside them, as lemmatize.py
                forms.append((TF.decide(L, ts, i, start) if two else None) or lem(raw))
            fixes, also = {}, {}
            SP.apply(L, unicodedata.normalize('NFKC', prenorm(s, L)), ts, forms, fixes, also, lem, REF)
            SG.apply(L, unicodedata.normalize('NFKC', prenorm(s, L)), ts, forms, fixes, also, lem)
            c.update(w for w in forms if w)
            for ws in also.values(): c.update(ws.split())
        OUT[L][fr] = (c, sum(c.values())); print(L, fr, len(TT), sum(c.values()), flush=True)
    del tok, TT, vocab, capn, cap, Fm, REF; texts[L].clear()
os.makedirs(C.p('others'), exist_ok=True)
with gzip.open(C.p('others', 'counts.pkl.gz'), 'wb') as fh: pickle.dump(OUT, fh, protocol=5)
MF = C.p('manifest', 'others.tsv')
kept = [l for l in open(MF, encoding='utf-8') if l.split('\t')[0] != 'franchise' and l.split('\t')[4] not in LANGS and l.split('\t')[1] != '(all)'] if len(LANGS) < 4 and os.path.exists(MF) else []
with open(MF, 'w', encoding='utf-8') as fh:
    fh.write('franchise\tgame\tfile\trule\tlanguage\tdistinct_texts_added\n'); fh.writelines(kept)
    for row in man: fh.write('\t'.join(map(str, row)) + '\n')
    for L in OUT:
        for fr, (c, n) in OUT[L].items(): fh.write(f'{fr}\t(all)\t(all)\ttokens\t{L}\t{n}\n')
