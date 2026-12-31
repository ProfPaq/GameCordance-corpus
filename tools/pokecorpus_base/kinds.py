"""Kind of text for every PokéCorpus message, and the story-and-lore flag of rulebook 5.9a (12-08: "Dialogue, voice
lines, lore, Pokédex and item descriptions; leave out menus, settings, battle and system messages, stat text").
(new, 12-26) PokéCorpus has no such labels, so they are made here, by Claude:

1. Known lines: Pokédex entries and move descriptions of the type keyness work (inputs/dex_move_lines.tsv) and, (new,
   12-30) those it had left out (inputs/subject_lines.tsv: files whose lines are numbered or named); item descriptions
   whose item the game's own list of names gives (inputs/item_lines.tsv); item and ability descriptions found in
   PokeAPI's flavor texts (any of ja, ja-Hrkt, en, fr, de, spacing and punctuation ignored); and every line that
   repeats such a line: (corrected, 12-30) at least 80 % of its words are the same (reprints.py's measure). Until then
   every line of the known line's reprint group counted as known. A group is a chain of lines that resemble each other
   two by two, so 6,040 lines had got a kind from a line they do not repeat: the battle message "... switched stat
   changes with the target!" was a move description, "You schooled me!" an ability. The line repeated is kept in
   <BUILD>/kinds/sources.pkl.gz, for steps35/load.py: the copy counts under its Pokémon, move or item. In a unit of dialogue,
   battle or system text, items or abilities a repeat keeps the unit's kind (a teacher who quotes a Pokédex entry speaks).
2. Unit names (message ID minus its last part): battle-message, Pokédex, move, ability and item files by name; the
   story-script files (the "script" file of Black/White onward, script.* of the Game Boy Advance games, the map texts of
   the Game Boy games); description files (ribbons, decorations, Berries ...); story names (chapters, side stories,
   trainer messages ...); system names (menus, boxes, bags, settings, names lists ...).
3. Everything else, by a line classifier (logistic regression over English words and word pairs) trained on the lines
   of step 2's units: dialogue, system, battle or description. A unit takes the kind most of its sentence lines get;
   a unit of 500 lines or more where no kind has 70 % keeps the kind of each line ("mixed"). On units held out of
   training, the unit kind was right for 1,554 of 1,593 (97.6 %). (12-30) These decisions, of 12-27, are kept in inputs/unit_kinds.tsv.
4. A unit whose lines are mostly not sentences (under 30 % with four words or more and a sentence end) is a names list.
5. (new, 12-26, found by reading the words used only once in the franchise) A line of a story-and-lore unit that is no text but a label
   is a name: at most four words (Japanese: 14 characters) and no sentence mark in any of its languages. These are the lists that stand inside
   a unit of dialogue: the six nicknames of every trainer's team in Stadium 2 (GOLAGE, REMORADY), menu choices, name choices,
   Pokédex categories (SEED), "no data", N/A.
6. (new, 12-27) Some files of the applications and the Stadium games were read, and their kind set by hand (inputs/kinds_by_hand.tsv): the classifier
   had taken the shop and event messages of UNITE and the data lines of TCG Pocket's cards for dialogue. (corrected, 12-30) These rules go
   before a kind given by a text or a repeat; only the Pokédex entries and move descriptions of the two lists keep theirs.

Kinds: dex, move, item, ability, dialogue, description, names, system, battle. Story and lore: dex, item, dialogue,
description. Output: <BUILD>/kinds/kinds.pkl.gz {uid: kind}; <BUILD>/kinds/sources.pkl.gz {uid: (message ID of the line it repeats, share of words)};
<BUILD>/manifest/kinds.tsv (one row per unit)."""
import gzip, pickle, sys, os, collections, re, csv, unicodedata, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, freq as F
from toklib import preclean
API = C.POKEAPI
LANGID = {1: 'ja-Hrkt', 11: 'ja', 9: 'en', 5: 'fr', 6: 'de'}
def norm(s):
    s = unicodedata.normalize('NFKC', F.clean(preclean(s or ''))).lower()
    return re.sub(r'[\W_]+', '', s)
def load_flavor(fn, idcol):
    S = {}
    for r in csv.DictReader(open(f'{API}/{fn}', encoding='utf-8')):
        L = LANGID.get(int(r['language_id']))
        if not L: continue
        n = norm(r['flavor_text'])
        if len(n) >= 8: S.setdefault(n, r[idcol])
    return S
ITEMF = load_flavor('item_flavor_text.csv', 'item_id')
ABILF = load_flavor('ability_flavor_text.csv', 'ability_id')
NAMES = set()
for fn in ('pokemon_species_names.csv', 'move_names.csv', 'item_names.csv', 'ability_names.csv', 'location_names.csv', 'nature_names.csv', 'type_names.csv'):
    for r in csv.DictReader(open(f'{API}/{fn}', encoding='utf-8')):
        if int(r['local_language_id']) in (1, 11, 9, 5, 6):
            n = norm(r['name'])
            if n: NAMES.add(n)
INP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs')
DM = {}
for fn in ('dex_move_lines.tsv', 'subject_lines.tsv'):
    for r in csv.DictReader(open(os.path.join(INP, fn), encoding='utf-8'), delimiter='\t'): DM[r['message_id']] = r['kind']
ITEMLINE = {r['message_id'] for r in csv.DictReader(open(os.path.join(INP, 'item_lines.tsv'), encoding='utf-8'), delimiter='\t')}
def norm(s):
    s = unicodedata.normalize('NFKC', F.clean(preclean(s or ''))).lower()
    return re.sub(r'[\W_]+', '', s)
def strip_art(n): return re.sub(r'^(an|a|the|un|une|des|le|la|les|ein|eine|einen|der|die|das)(?=[a-z])', '', n)
SENT = re.compile(r'[.!?。！？…]\s*$|[.!?。！？]\s')
BATTLE = re.compile(r"\b(fainted|used|foe'?s?|opposing|wild|super effective|not very effective|critical hit|HP|damage|rose|fell|sharply|harshly|evasiveness|accuracy|switched|withdrew|paralyzed|poisoned|burned|asleep|frozen|confused|flinched|protected itself|missed|failed|no effect|doesn't affect|exp\. points|grew to|learned|fled|got away|sent out|come back|go!|immobilized|recoil|restored|lowered|raised|boosted)\b", re.I)
SYSTEM = re.compile(r"\b(sav(e|ed|ing)|data|select(ed)?|press|button|wi-?fi|wireless|connection|communicat(e|ion|ing)|nintendo|3ds|ds|switch|touch|screen|menu|settings?|options?|cancel|confirm|error|download|upload|internet|online|server|network|registered|registration|turn off|sd card|game card|cartridge|reset|delete|deleted|overwrite|file|controller|joy-con|input|password|qr|tap|swipe|scroll|toggle|enable|disable|mode|account|purchase|log in|login|update|version|transfer|tutorial)\b", re.I)
SPEECH = re.compile(r"\b(I|I'm|I'll|I've|I'd|me|my|mine|we|we're|we'll|our|us|hey|oh|huh|wow|hmm|ha|yeah|whoa|ugh|heh|thanks|thank you|sorry|let's|you're|you've|ya|gonna|kid)\b")
SYS_NAME = re.compile(r'(?i)(debug|dmy|dummy|test|menu|option|config|setting|save|report|wifi|wi_fi|gts|mystery|gift|error|tutorial|credit|staff|sound|font|keyboard|key_|button|ui_|_ui|hud|layout|system|sys_|title|name|label|record|rank|score|stats?_|status|cmd|command|select|login|account|network|net_|comm|link|ir_|wireless|global|server|news_rankings|calendar|clock|time|date|bag|box|pc_|shop|mart|price|money|mail_|easy_chat|fixed_words|sticker|bgm|music|zukan_(?!comment)|zkn_(?!comment)|pokelist|party|battlebox|battle_box|help|tips|notice|info_(?!item)|setting|photo|camera|album|map(?!_mission)|town_map|region_map|landmark|place|area_name|location)')
BTL_NAME = re.compile(r'(?i)(btl|battle_str|battle_mes|battle_message|battle_strings|\.battle$)')
DEX_NAME = re.compile(r'(?i)(dex_text|dex_entries|pokedex_entries|pokedex_text|zukan_comment|zkn_comment|zukan_text)')
NOT_STORY = re.compile(r'(?i)(quest_log|help_system|help_?text|contest_strings|battle_dome|trainer_eye|match_call_messages|tutorial)')
STORY_NAME = re.compile(r'(?i)(script|talk|event|chap_|sub_|story|ev_|scenario|tv|storyteller|match_call|apprentice|trainers?$|trmsg|poem|diary|journal|note|book|monologue|demo|ending|opening|cutscene|quest|mission_guide|pw$|\.pw\b)')
DESC_NAME = re.compile(r'(?i)(bunpu|berry|iteminfo|item_desc|itemexp|item_info|description|_desc|_info$|_exp$|flavor|explain|ribbon|decoration|accessor|goods|outfit|badge_info|seal|puff)')
G1 = {'RedBlue', 'Yellow', 'GoldSilver', 'Crystal'}; G3 = {'RubySapphire', 'Emerald', 'FireRedLeafGreen'}
SCRIPT_STEM = {'BlackWhite', 'Black2White2', 'XY', 'OmegaRubyAlphaSapphire', 'SunMoon', 'UltraSunUltraMoon',
               'LetsGoPikachuLetsGoEevee', 'SwordShield', 'LegendsArceus', 'ScarletViolet', 'LegendsZA'}
GROUPS = pickle.load(gzip.open(C.p('reprints', 'groups.pkl.gz')))
G1_SYS = re.compile(r'(?i)^(text|text_\d+|common_\d+|names|pokemon|overworld_text|credits|name_pointers|trades|battle|std_text|descriptions|landmarks|class_names|parties|mobile|fixed_words|debug|news|classes|dex_entries|dex_text|data|home|engine|items|menu|stats|player|types|moves)')
def clean_en(t): return F.clean(preclean(t.get('en') or ''))
# ---- load ----
UNITS = collections.OrderedDict()
for g in C.ORDER:
    for uid, mid, stem, row, t in C.messages(g):
        UNITS.setdefault((g, stem, mid.rsplit('.', 1)[0]), []).append((uid, mid, t))
# ---- known kinds per line, and propagated through reprint groups ----
known = {}
for key, L in UNITS.items():
    for uid, mid, t in L:
        k = DM.get(mid)
        if not k:
            ns = [norm(t.get(l)) for l in ('en', 'ja', 'ja-Hrkt', 'fr', 'de') if t.get(l)]
            if mid in ITEMLINE or any(n in ITEMF for n in ns): k = 'item'
            elif any(n in ABILF for n in ns): k = 'ability'
        if k: known[uid] = k
def closest():
    """{uid: (kind, uid and message ID of the known line it repeats, share of words)} for the lines of a reprint group that holds a known line: the known line that
    shares most of its words, at least 80 % of the larger set, by the words reprints.py compares (Japanese, else English); under 5 different words the same sequence.
    Lines equally close: the kind most of them have, then the earliest."""
    KG = {GROUPS[u][0] for u in known if u in GROUPS}
    KN = collections.defaultdict(dict); LEFT = []                     # group -> (language, words) -> known lines in release order
    for g in C.ORDER:
        if not os.path.exists(C.p('tok', f'{g}.pkl.gz')): continue
        T = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))); LG = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
        JS = {u: v[1] for u, v in pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz'))).items()}
        for uid, mid, stem, row, t in C.messages(g):
            if uid not in GROUPS or GROUPS[uid][0] not in KG: continue
            r = T.get(uid)
            if not r: continue
            lang = 'ja' if r.get('ja') and C.ja_usable(LG.get(uid), JS.get(uid, '')) else 'en' if r.get('en') else None
            if not lang: continue
            seq = tuple(sys.intern(x[1]) for x in r[lang])
            if not seq: continue                                     # a line without a word (a dash, a question mark) repeats nothing
            if uid in known: KN[GROUPS[uid][0]].setdefault((lang, seq), []).append((uid, mid))
            else: LEFT.append((uid, lang, seq))
        del T
    OUT = {}
    for uid, lang, seq in LEFT:
        D = KN[GROUPS[uid][0]]; s_ = frozenset(seq); best, at = 0.0, []
        if (lang, seq) in D: best, at = 1.0, list(D[(lang, seq)])
        if len(s_) >= 5:
            for (l2, q), us in D.items():
                if l2 != lang or q == seq: continue
                o = frozenset(q); x = len(s_ & o) / max(len(s_), len(o)) if len(o) >= 5 else 0
                if x < 0.8 or x < best: continue
                if x > best: best, at = x, []
                at += us
        if at:
            c = collections.Counter(known[u] for u, m in at); k = c.most_common(1)[0][0]; u, m = next((u, m) for u, m in at if known[u] == k)
            OUT[uid] = (k, u, m, round(best, 3))
    return OUT
REPEATS = closest()
known.update({u: v[0] for u, v in REPEATS.items()})
os.makedirs(C.p('kinds'), exist_ok=True)
with gzip.open(C.p('kinds', 'sources.pkl.gz'), 'wb') as fh: pickle.dump({u: (v[1], v[2], v[3]) for u, v in REPEATS.items()}, fh, protocol=5)
print('repeats of a known line', len(REPEATS), flush=True)
print('known lines', collections.Counter(known.values()), flush=True)
# ---- labels from unit names ----
SYS_TOK = set("""debug dmy dummy test menu option options config setting settings save report wifi gts mystery gift error
tutorial credit credits staff sound font keyboard key button ui hud layout system sys title titles name names label labels
record records rank ranking rankings score stats status cmd command select login account network net communication link
wireless global server calendar clock time date bag box pc shop mart price money mail easy sticker bgm music pokelist party
battlebox help tips notice photo camera album map townmap region landmark landmarks place places area location locations
nickname nicknames trainername classname rule rules regulation regulations option version achievement achievements
filter sort search list lists icon icons tag tags category categories number count pokedex""".split())
def name_tokens(s):
    s = re.sub(r'([a-z])([A-Z])', r'\1 \2', s)
    return [t.lower() for t in re.findall(r'[A-Za-z]+', s)]
BTL_TALK = re.compile(r'(?i)btl_(before|after|win|lose)|_btl_\w*(before|after)')
def name_label(g, stem, unit):
    short = unit.split('.', 1)[1] if '.' in unit else unit
    if BTL_TALK.search(unit): return 'dialogue'
    if BTL_NAME.search(unit): return 'battle'
    if NOT_STORY.search(unit): return 'system'
    if g in SCRIPT_STEM and stem == 'script': return 'dialogue'
    if g in G3 and short.startswith('script.'): return 'dialogue'
    if g in G1 and not G1_SYS.search(short) and re.match(r'[A-Z]', short): return 'dialogue'
    if DESC_NAME.search(unit): return 'description'
    if STORY_NAME.search(short) and g not in G1 and g not in G3 and g not in SCRIPT_STEM: return 'dialogue'
    if g not in G1 and set(name_tokens(short)) & SYS_TOK: return 'system'
    return None
def is_sentence(en): return bool(SENT.search(en)) and len(en.split()) >= 4
X, y, grp = [], [], []
for key, L in UNITS.items():
    lab = name_label(*key)
    for uid, mid, t in L:
        k = known.get(uid); en = clean_en(t)
        if not en or not is_sentence(en): continue
        if k in ('dex', 'move', 'item', 'ability'): X.append(en); y.append('description'); grp.append(key)
        elif lab: X.append(en); y.append(lab); grp.append(key)
print('training lines', collections.Counter(y), flush=True)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
def feat(s):
    s2 = re.sub(r'\s{2,}', ' VARSLOT ', s)
    return s2.lower() + (' ENDEXCL' if s.rstrip().endswith('!') else '') + (' ENDQ' if s.rstrip().endswith('?') else '') + (' HASCOLON' if re.match(r'^[A-Z][\w.\' ]{1,20}:', s) else '')
# unit-level hold-out check
units_l = sorted(set(grp)); random.Random(0).shuffle(units_l); hold = set(units_l[: len(units_l) // 5])
tr = [i for i, gkey in enumerate(grp) if gkey not in hold]; te = [i for i, gkey in enumerate(grp) if gkey in hold]
vec = TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True, token_pattern=r"[a-zé'’]+|[A-Z]{4,}")
Xtr = vec.fit_transform([feat(X[i]) for i in tr])
clf = LogisticRegression(max_iter=2000, C=4, class_weight='balanced')
clf.fit(Xtr, [y[i] for i in tr])
pred = clf.predict(vec.transform([feat(X[i]) for i in te]))
from sklearn.metrics import classification_report
print(classification_report([y[i] for i in te], pred, digits=3), flush=True)
# unit-level accuracy on held-out units (majority of line predictions)
uv = collections.defaultdict(collections.Counter); ut = {}
for i, p in zip(te, pred): uv[grp[i]][p] += 1; ut[grp[i]] = y[i]
ok = sum(uv[u].most_common(1)[0][0] == ut[u] for u in uv); print('held-out units', len(uv), 'unit majority correct', ok, flush=True)
# final model on all labeled lines
vec = TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True, token_pattern=r"[a-zé'’]+|[A-Z]{4,}")
clf = LogisticRegression(max_iter=2000, C=4, class_weight='balanced').fit(vec.fit_transform([feat(s) for s in X]), y)
# ---- assign ----
# (new, 12-30) The classifier's decisions of 12-27 stand (inputs/unit_kinds.tsv; line by line for the 13 mixed units, inputs/unit_line_kinds.tsv): it is trained on the known
# lines, so without this a corrected list of known lines would change the kind of units it has nothing to do with (1,400 lines did). It decides only for units it had not.
PIN = {(r['game'], r['unit']): r['kind'] for r in csv.DictReader(open(os.path.join(INP, 'unit_kinds.tsv'), encoding='utf-8'), delimiter='\t')}
PINLINE = {r['uid']: r['kind'] for r in csv.DictReader(open(os.path.join(INP, 'unit_line_kinds.tsv'), encoding='utf-8'), delimiter='\t')}
KIND = {}; UNITKIND = {}; LINEPRED = {}
for key, L in UNITS.items():
    g, stem, unit = key
    lab = name_label(g, stem, unit)
    ens = [(uid, clean_en(t)) for uid, mid, t in L]
    sent = [(uid, en) for uid, en in ens if en and is_sentence(en)]
    ne = sum(1 for uid, en in ens if en) or 1
    kc = collections.Counter(known.get(uid) for uid, mid, t in L if known.get(uid))
    top = kc.most_common(1)[0] if kc else (None, 0)
    if top[0] and top[1] >= 0.4 * len(L): uk = top[0]
    elif DEX_NAME.search(unit): uk = 'dex'
    elif re.search(r'(?i)wazainfo|waza_info|move_desc', unit): uk = 'move'
    elif re.search(r'(?i)tokuseiinfo|tokusei_info|ability_desc', unit): uk = 'ability'
    elif re.search(r'(?i)iteminfo|item_desc|itemexp|item_info', unit) and len(sent) >= 0.3 * ne: uk = 'item'
    elif len(sent) < 0.3 * ne: uk = 'names'
    elif lab: uk = lab
    elif PIN.get((g, unit), 'mixed') != 'mixed': uk = PIN[(g, unit)]
    else:
        pr = clf.predict(vec.transform([feat(en) for uid, en in sent]))
        pc = collections.Counter(pr); uk = pc.most_common(1)[0][0]
        if sum(bool(BATTLE.search(en)) for uid, en in sent) >= 0.5 * len(sent): uk = 'battle'
        if (g, unit) in PIN or uk != 'battle' and len(L) >= 500 and pc.most_common(1)[0][1] < 0.7 * len(sent):
            uk = 'mixed'; LINEPRED.update({uid: PINLINE.get(uid) or str(p) for (uid, en), p in zip(sent, pr)})
    src = 'known' if (top[0] and top[1] >= 0.4 * len(L)) else ('name' if DEX_NAME.search(unit) else ('short' if len(sent) < 0.3 * ne else ('name' if lab else 'clf')))
    UNITKIND[key] = (str(uk), len(L), len(sent) / ne, src, [e for u, e in sent[:: max(1, len(sent) // 3)][:3]])
    for uid, mid, t in L:
        k = known.get(uid)
        if uid in REPEATS and uk in ('dialogue', 'battle', 'system', 'item', 'ability'): k = None     # (new, 12-30) a teacher who quotes an entry speaks; an HM repeats its move
        if k in ('dex', 'move', 'item', 'ability'): KIND[uid] = k
        elif uk == 'mixed': KIND[uid] = LINEPRED.get(uid, 'names')
        elif uk in ('description', 'names'):
            en = clean_en(t); KIND[uid] = uk if (uk == 'names' or not en or is_sentence(en) or len(en.split()) >= 4) else 'names'
        else: KIND[uid] = str(uk)
print(collections.Counter(KIND.values()), flush=True)

# (new, 12-27) lines whose kind was decided by reading them (inputs/kinds_by_hand.tsv); (corrected, 12-30) only the Pokédex entries and move descriptions of the lists keep theirs
HAND = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs', 'kinds_by_hand.tsv'), encoding='utf-8'), delimiter='\t'):
    HAND[r['game']].append((re.compile(r['messages']), re.compile(r['text']) if r['text'] else None, r['kind']))
nh = collections.Counter()
for key, L in UNITS.items():
    if key[0] not in HAND: continue
    done = 0
    for uid, mid, t in L:
        if mid in DM: continue
        for rx, tx, k in HAND[key[0]]:
            if rx.search(mid) and (tx is None or tx.search(t.get('en') or '')):
                nh[(key[0], KIND[uid], k)] += KIND[uid] != k; KIND[uid] = k; done += 1; break
    if done >= 0.5 * len(L): UNITKIND[key] = (collections.Counter(KIND[uid] for uid, mid, t in L).most_common(1)[0][0], *UNITKIND[key][1:3], 'hand', UNITKIND[key][4])
print('by hand', sorted(nh.items(), key=lambda x: -x[1])[:25], flush=True)
STORY = {'dex', 'item', 'dialogue', 'description'}
MARK = re.compile(r'[.!?…。！？」～~♪:："”»*]')
def label(t):
    seen = False
    for l in ('en', 'fr', 'de', 'ja'):
        x = unicodedata.normalize('NFKC', F.clean(preclean(t.get(l) or ''))).strip()
        if not x: continue
        seen = True
        if MARK.search(x) or len(x.split()) > 4 or l == 'ja' and len(x) > 14: return False
    return seen
nl = collections.Counter()
for key, L in UNITS.items():
    for uid, mid, t in L:
        if KIND[uid] in STORY and mid not in DM and label(t): nl[KIND[uid]] += 1; KIND[uid] = 'names'
print('labels inside story-and-lore units', dict(nl), flush=True)
os.makedirs(C.p('kinds'), exist_ok=True)
with gzip.open(C.p('kinds', 'kinds.pkl.gz'), 'wb') as fh: pickle.dump({u: str(k) for u, k in KIND.items()}, fh, protocol=5)
with open(C.p('manifest', 'kinds.tsv'), 'w', encoding='utf-8') as fh:
    fh.write('game\tunit\tkind\tmessages\tsentence_share\tdecided_by\tstory_lore\n')
    for (g, stem, unit), (uk, n, ss, src, ex) in UNITKIND.items():
        fh.write(f"{g}\t{unit}\t{uk}\t{n}\t{ss:.2f}\t{src}\t{'per line' if uk == 'mixed' else ('yes' if uk in STORY else 'no')}\n")
