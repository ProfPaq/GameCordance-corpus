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
Counting as the base: Japanese by toklib.toks_ja (UniDic, katakana runs joined) with kanji compounds whole (JMdict, as
ja_fixes.py); no kana fix, which needs the aligned translations. English, French, German by toklib.toks_latin and
forms.py (form counts and capital shares from these texts), then spellings.py. Markup ([[...]], {{...}}, <...>,
%n, #(...)) taken out first. A text repeated word for word within a franchise and language counts once.
A franchise: Dark Souls (1, III), Elden Ring, Final Fantasy XIV, The Legend of Zelda (Tears of the Kingdom), Warcraft,
Harvest Moon, Kingdom Hearts, Fields of Mistria, Total War: Warhammer (I-III).
Output <BUILD>/others/counts.pkl.gz: {lang: {franchise: (Counter of forms, tokens)}}; <BUILD>/manifest/others.tsv."""
import sys, os, re, gzip, pickle, collections, unicodedata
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
LANGS = ('ja', 'en', 'fr', 'de')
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
jd = Jamdict(); JCACHE = C.p('kana', 'jmdict_cache.pkl')
jcache = pickle.load(open(JCACHE, 'rb')) if os.path.exists(JCACHE) else {}
KANJI = re.compile(r'^[\u4e00-\u9fff々]+$')
def head(s):
    if s not in jcache: jcache[s] = bool(jd.lookup(s, strict_lookup=True).entries)
    return jcache[s]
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
    return [w for w in forms if w]
import forms as FM, latin_fixes as LF, spellings as SP
OUT = {}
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
    REF = SP.reference(L, vocab)
    for fr, TT in tok.items():
        c = collections.Counter()
        for s, ts in TT:
            forms = []
            for sfc, raw, pos, flag in ts:
                lm = Fm.lemma(raw); forms.append(raw if lm is None else lm)
            fixes, also = {}, {}
            SP.apply(L, unicodedata.normalize('NFKC', prenorm(s, L)), ts, forms, fixes, also, Fm.lemma, REF)
            c.update(w for w in forms if w)
            for ws in also.values(): c.update(ws if isinstance(ws, (list, tuple)) else [ws])
        OUT[L][fr] = (c, sum(c.values())); print(L, fr, len(TT), sum(c.values()), flush=True)
pickle.dump(jcache, open(JCACHE, 'wb'))
os.makedirs(C.p('others'), exist_ok=True)
with gzip.open(C.p('others', 'counts.pkl.gz'), 'wb') as fh: pickle.dump(OUT, fh, protocol=5)
with open(C.p('manifest', 'others.tsv'), 'w', encoding='utf-8') as fh:
    fh.write('franchise\tgame\tfile\trule\tlanguage\tdistinct_texts_added\n')
    for row in man: fh.write('\t'.join(map(str, row)) + '\n')
    for L in LANGS:
        for fr, (c, n) in OUT[L].items(): fh.write(f'{fr}\t(all)\t(all)\ttokens\t{L}\t{n}\n')
