#!/usr/bin/env python3
"""Link PokéCorpus Pokédex entries and move descriptions to Pokémon types.

Each line gets the type(s) its species/form or move had in that game
(PokeAPI pokemon_types_past / move_changelog). Dual-typed Pokémon count for
both types. Writes a PokéCorpus-format folder per type (qid_text.txt + ja/en/fr/de)
whose message IDs are <subject>.<game>_<n>, so a "text" (dispersion unit)
is one species or one move.
"""
import csv, collections, os, re, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from load import load, unit, CORP

P = '/home/claude/pokeapi/data/v2/csv/'
def rows(f): return list(csv.DictReader(open(P + f, encoding='utf-8')))
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())

TYPE = {int(r['type_id']): r['name'] for r in rows('type_names.csv') if r['local_language_id'] == '9'}
VG_GEN = {int(r['id']): int(r['generation_id']) for r in rows('version_groups.csv')}
VG_ORDER = {int(r['id']): int(r['order']) for r in rows('version_groups.csv')}

# ---- Pokémon types -------------------------------------------------------
pk = rows('pokemon.csv')
DEFAULT = {int(r['species_id']): int(r['id']) for r in pk if r['is_default'] == '1'}
PTYPES = collections.defaultdict(list)
for r in rows('pokemon_types.csv'): PTYPES[int(r['pokemon_id'])].append((int(r['slot']), int(r['type_id'])))
PAST = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows('pokemon_types_past.csv'): PAST[int(r['pokemon_id'])][int(r['generation_id'])].append((int(r['slot']), int(r['type_id'])))
FORMS = rows('pokemon_forms.csv')
FORM_POKEMON = {int(r['id']): int(r['pokemon_id']) for r in FORMS}
FTYPES = collections.defaultdict(list)
for r in rows('pokemon_form_types.csv'): FTYPES[int(r['pokemon_form_id'])].append((int(r['slot']), int(r['type_id'])))
POKEMON_SPECIES = {int(r['id']): int(r['species_id']) for r in pk}
SPECIES_FORMS = collections.defaultdict(list)  # species -> [(form_order, form_id)]
for r in FORMS:
    if r['is_mega'] == '1' and False: continue
    SPECIES_FORMS[POKEMON_SPECIES[int(r['pokemon_id'])]].append((int(r['form_order']), int(r['id'])))
FORM_NAME = collections.defaultdict(dict)  # species -> norm(form name) -> form id
for r in rows('pokemon_form_names.csv'):
    if r['local_language_id'] != '9' or not r['form_name']: continue
    fid = int(r['pokemon_form_id'])
    FORM_NAME[POKEMON_SPECIES[FORM_POKEMON[fid]]][norm(r['form_name'])] = fid
DEFAULT_FORM = {}
for r in FORMS:
    if r['is_default'] == '1' and int(r['pokemon_id']) == DEFAULT.get(POKEMON_SPECIES[int(r['pokemon_id'])]):
        DEFAULT_FORM[POKEMON_SPECIES[int(r['pokemon_id'])]] = int(r['id'])

RETRO = True  # user 12-18: types are retroactively always the newest type
def pokemon_types(pid, gen):
    past = None if RETRO else PAST.get(pid)
    if past:
        later = sorted(g for g in past if g >= gen)
        if later: return [t for _, t in sorted(past[later[0]])]
    return [t for _, t in sorted(PTYPES[pid])]

def form_types(fid, gen):
    if fid in FTYPES: return [t for _, t in sorted(FTYPES[fid])]
    return pokemon_types(FORM_POKEMON[fid], gen)

SPECIES_ID = {norm(r['identifier']): int(r['id']) for r in rows('pokemon_species.csv')}
SPECIES_EN = {}
for r in rows('pokemon_species_names.csv'):
    if r['local_language_id'] == '9': SPECIES_EN[norm(r['name'])] = int(r['pokemon_species_id'])

# ---- Move types ------------------------------------------------------------
MOVES = {int(r['id']): r for r in rows('moves.csv')}
MOVE_ID = {norm(r['identifier']): int(r['id']) for r in MOVES.values()}
for old, new in {'vicegrip': 'vise-grip', 'hijumpkick': 'high-jump-kick', 'smellingsalt': 'smelling-salts',
                 'faintattack': 'feint-attack', 'bubblebeam': 'bubble-beam', 'doubleslap': 'double-slap',
                 'selfdestruct': 'self-destruct', 'solarbeam': 'solar-beam', 'thundershock': 'thunder-shock',
                 'poisonpowder': 'poison-powder', 'dragonbreath': 'dragon-breath', 'extremespeed': 'extreme-speed',
                 'ancientpower': 'ancient-power', 'dynamicpunch': 'dynamic-punch', 'softboiled': 'soft-boiled'}.items():
    if norm(new) in MOVE_ID: MOVE_ID.setdefault(old, MOVE_ID[norm(new)])
MOVE_ID['psychicm'] = MOVE_ID['psychic']
CHANGE = collections.defaultdict(list)
for r in rows('move_changelog.csv'):
    if r['type_id']: CHANGE[int(r['move_id'])].append((VG_ORDER[int(r['changed_in_version_group_id'])], int(r['type_id'])))

def move_type(mid, vg):
    o = VG_ORDER[vg]
    later = [] if RETRO else sorted(c for c in CHANGE.get(mid, []) if c[0] > o)
    if later: return [later[0][1]]
    t = MOVES[mid]['type_id']
    return [int(t)] if t else []

# ---- Games -------------------------------------------------------------------
VG = {'RedBlue': 1, 'Yellow': 2, 'Stadium': 1, 'GoldSilver': 3, 'Crystal': 4, 'Stadium2': 3,
      'RubySapphire': 5, 'Emerald': 6, 'FireRedLeafGreen': 7, 'Colosseum': 12, 'XD': 13,
      'DiamondPearl': 8, 'Platinum': 9, 'HeartGoldSoulSilver': 10, 'Ranch': 8, 'BlackWhite': 11,
      'Black2White2': 14, 'XY': 15, 'OmegaRubyAlphaSapphire': 16, 'SunMoon': 17, 'UltraSunUltraMoon': 18,
      'LetsGoPikachuLetsGoEevee': 19, 'SwordShield': 20, 'BrilliantDiamondShiningPearl': 23,
      'LegendsArceus': 24, 'ScarletViolet': 25, 'LegendsZA': 30, 'Champions': 32, 'Sleep': 30, 'Pokopia': 30}
MAXSP = {1: 151, 2: 251, 3: 386, 4: 493, 5: 649, 6: 721, 7: 809, 8: 905, 9: 1025}

# HOME form names: (species, form) -> form name
HOME = load('HOME')
HOME_FORM = {}
for k, v in HOME.items():
    m = re.match(r'home\.nx\.zkn_form\.ZKN_FORM_(\d+)_(\d+)$', k)
    if m and v['en']: HOME_FORM[(int(m[1]), int(m[2]))] = v['en']
def home_keys(u):
    return [k for k in HOME if unit(k) == u]

unmatched_forms = collections.Counter(); override = collections.Counter()
def species_form_types(sp, f, gen):
    if f == 0 or sp not in SPECIES_FORMS:
        return pokemon_types(DEFAULT[sp], gen)
    # game form number f = PokeAPI form_order f+1; a HOME form name that
    # exactly names a different PokeAPI form overrides it
    name = HOME_FORM.get((sp, f))
    fo = sorted(SPECIES_FORMS[sp])
    cand = fo[f][1] if f < len(fo) else None
    cands = FORM_NAME.get(sp, {})
    if name and norm(name) in cands and cands[norm(name)] != cand:
        override[(sp, f, name)] += 1
        return form_types(cands[norm(name)], gen)
    if cand: return form_types(cand, gen)
    unmatched_forms[(sp, f, name)] += 1
    return pokemon_types(DEFAULT[sp], gen)

# Dex / move sources: (game, unit, kind, keyfn) keyfn(qid, index) -> (subject id, form) or None
def last_int(q, i):
    try: return int(q.rsplit('.', 1)[1])
    except ValueError: return None

def by_index(q, i): return last_int(q, i)
def new_dex(q, i):
    m = re.search(r'_(\d+)_(\d+)$', q)
    return (int(m[1]), int(m[2])) if m else None
def new_move(q, i):
    m = re.search(r'_(\d+)$', q)
    return int(m[1]) if m else None
def name_dex(q, i):
    k = q.rsplit('.', 1)[1]
    k = re.sub(r'^(gDexDescription_|DexDescription_|g)', '', k)
    k = re.sub(r'(PokedexEntry|DexEntry|PokedexText|_\d)$', '', k)
    return SPECIES_ID.get(norm(k))
def name_move(q, i):
    k = q.rsplit('.', 1)[1]
    k = re.sub(r'^(gMoveDescription_|MoveDescription_|s)', '', k)
    k = re.sub(r'Description$', '', k)
    return MOVE_ID.get(norm(k))

SOURCES = [
 ('RedBlue', 'rb.dex_text', 'dex', name_dex), ('Yellow', 'y.dex_text', 'dex', name_dex),
 ('Stadium', 'stad.10', 'dex', lambda q, i: i + 1),
 ('GoldSilver', 'gs.dex_entries_gold', 'dex', name_dex), ('GoldSilver', 'gs.dex_entries_silver', 'dex', name_dex),
 ('GoldSilver', 'gs.descriptions', 'move', name_move),
 ('Crystal', 'c.dex_entries', 'dex', name_dex), ('Crystal', 'c.descriptions', 'move', name_move),
 ('Stadium2', 'stad2.4', 'dex', lambda q, i: i + 1), ('Stadium2', 'stad2.5', 'dex', lambda q, i: i + 1),
 ('Stadium2', 'stad2.7', 'move', lambda q, i: i + 1),
 ('RubySapphire', 'rs.common.pokedex_entries^R', 'dex', name_dex), ('RubySapphire', 'rs.common.pokedex_entries^S', 'dex', name_dex),
 ('RubySapphire', 'rs.common.move_descriptions', 'move', name_move),
 ('Emerald', 'e.common.pokedex_text', 'dex', name_dex), ('Emerald', 'e.common.move_descriptions', 'move', name_move),
 ('FireRedLeafGreen', 'frlg.common.pokedex_text_fr', 'dex', name_dex), ('FireRedLeafGreen', 'frlg.common.pokedex_text_lg', 'dex', name_dex),
 ('FireRedLeafGreen', 'frlg.common.move_descriptions', 'move', name_move),
 ('Colosseum', 'colo.105', 'move', 'orre'),
 ('XD', 'xd.105', 'move', 'orre'),
 ('DiamondPearl', 'dp.615', 'dex', by_index), ('DiamondPearl', 'dp.616', 'dex', by_index), ('DiamondPearl', 'dp.587', 'move', by_index),
 ('Platinum', 'pt.698', 'dex', by_index), ('Platinum', 'pt.699', 'dex', by_index), ('Platinum', 'pt.706', 'dex', by_index),
 ('Platinum', 'pt.646', 'move', by_index),
 ('HeartGoldSoulSilver', 'hgss.803', 'dex', by_index), ('HeartGoldSoulSilver', 'hgss.804', 'dex', by_index),
 ('HeartGoldSoulSilver', 'hgss.749', 'move', by_index),
 ('Ranch', 'ranch.zkn_comment_diamond', 'dex', lambda q, i: last_int(q, i) - 1), ('Ranch', 'ranch.zkn_comment_pearl', 'dex', lambda q, i: last_int(q, i) - 1),
 ('Ranch', 'ranch.zkn_comment_platinum', 'dex', lambda q, i: last_int(q, i) - 1),
 ('BlackWhite', 'bw.common.235', 'dex', by_index), ('BlackWhite', 'bw.common.236', 'dex', by_index),
 ('BlackWhite', 'bw.common.202', 'move', by_index),
 ('Black2White2', 'b2w2.common.442', 'dex', by_index), ('Black2White2', 'b2w2.common.402', 'move', by_index),
 ('XY', 'xy.common.6', 'dex', by_index), ('XY', 'xy.common.7', 'dex', by_index), ('XY', 'xy.common.15', 'move', by_index),
 ('OmegaRubyAlphaSapphire', 'oras.common.6', 'dex', by_index), ('OmegaRubyAlphaSapphire', 'oras.common.7', 'dex', by_index),
 ('OmegaRubyAlphaSapphire', 'oras.common.16', 'move', by_index),
 ('SunMoon', 'sm.common.119', 'dex', 'home:home.nx.zukan_comment_sun'), ('SunMoon', 'sm.common.120', 'dex', 'home:home.nx.zukan_comment_moon'),
 ('SunMoon', 'sm.common.112', 'move', by_index),
 ('UltraSunUltraMoon', 'usum.common.124', 'dex', 'home:home.nx.zukan_comment_ultrasun'),
 ('UltraSunUltraMoon', 'usum.common.125', 'dex', 'home:home.nx.zukan_comment_ultramoon'),
 ('UltraSunUltraMoon', 'usum.common.117', 'move', by_index),
 ('LetsGoPikachuLetsGoEevee', 'lgpe.zukan_comment_A', 'dex', new_dex), ('LetsGoPikachuLetsGoEevee', 'lgpe.wazainfo', 'move', new_move),
 ('SwordShield', 'swsh.zukan_comment_A', 'dex', new_dex), ('SwordShield', 'swsh.zukan_comment_B', 'dex', new_dex),
 ('SwordShield', 'swsh.wazainfo', 'move', new_move),
 ('BrilliantDiamondShiningPearl', 'bdsp.dp_pokedex_diamond', 'dex', new_move), ('BrilliantDiamondShiningPearl', 'bdsp.dp_pokedex_pearl', 'dex', new_move),
 ('BrilliantDiamondShiningPearl', 'bdsp.ss_wazainfo', 'move', new_move),
 ('LegendsArceus', 'la.zukan_comment_A', 'dex', new_dex), ('LegendsArceus', 'la.zukan_comment_B', 'dex', new_dex),
 ('LegendsArceus', 'la.wazainfo', 'move', new_move),
 ('ScarletViolet', 'sv.zukan_comment_A', 'dex', new_dex), ('ScarletViolet', 'sv.zukan_comment_B', 'dex', new_dex),
 ('ScarletViolet', 'sv.wazainfo', 'move', new_move),
 ('LegendsZA', 'za.zukan_comment_A', 'dex', 'home:home.nx.zukan_comment_za'), ('LegendsZA', 'za.zukan_comment_B', 'dex', 'home:home.nx.zukan_comment_za'),
 ('LegendsZA', 'za.wazainfo', 'move', 'home:home.nx.wazainfo_ZA'),
 ('Champions', 'cmp.wazainfo_syn', 'move', new_move),
 ('Sleep', 'sleep.MD_pokedex_data', 'dex', lambda q, i: (int(q.rsplit('_', 1)[1]) if 'desc_' in q and q.rsplit('_', 1)[1].isdigit() and int(q.rsplit('_', 1)[1]) <= 1025 else None)),
 ('Pokopia', 'pokopia.Pokedex_Entry', 'dex', 'pokopia'),
]

LANGS = ('ja', 'en', 'fr', 'de')
TEXT2SP = {}
def tnorm(t): return re.sub(r'(\\n|<br>|\s)+', ' ', t or '').strip().lower()
SKIP = re.compile(r'^\s*$|^\[~ \d+\]$|^\[NULL\]$|^%null%$|^None$|only just been documented|^This move can.t be used|^This is a newly discovered')

def main(out):
    by_type = collections.defaultdict(list)  # type -> [(subject, game, langs)]
    report = []
    cache = {}
    for game, u, kind, kf in SOURCES:
        if game not in cache: cache[game] = load(game, LANGS)
        d = cache[game]
        keys = [k for k in d if unit(k) == u]
        gen = VG_GEN[VG[game]]
        if isinstance(kf, str) and kf.startswith('home:'):
            hk = home_keys(kf[5:])
            # align by position; check English agreement rate
            same = sum(1 for a, b in zip(keys, hk) if d[a]['en'] and d[a]['en'] == HOME[b]['en'])
            nz = sum(1 for a in keys if d[a]['en'] and not SKIP.match(d[a]['en']))
            if len(hk) < len(keys) and 'za.zukan_comment_B' == u: hk = hk + [None] * (len(keys) - len(hk))
            keymap = dict(zip(keys, hk))
            def kf2(q, i, keymap=keymap, kind=kind):
                h = keymap.get(q)
                if not h: return None
                return new_dex(h, i) if kind == 'dex' else new_move(h, i)
            note = f'HOME-aligned, en identical {same}/{nz}'
            fn = kf2
        elif kf == 'pokopia':
            def fn(q, i, d=d):
                return TEXT2SP.get(tnorm(d[q]['en']))
            note = 'by identical English text in another game'
        elif kf == 'orre':
            def fn(q, i):
                n = last_int(q, i) - 10500
                return n if n <= 354 else ('shadow' if n != 356 else None)
            note = '355 and 357+ = Shadow moves'
        else:
            fn, note = kf, ''
        ok = miss = 0; missed = []
        for i, q in enumerate(keys):
            v = d[q]
            if not v['en'] or SKIP.search(v['en']) or 'only just been documented' in (v['en'] or '') and False: continue
            try: key = fn(q, i)
            except Exception: key = None
            if kind == 'dex':
                sp, f = (key if isinstance(key, tuple) else (key, 0)) if key is not None else (None, 0)
                if not sp or sp < 1 or sp > 1025: miss += 1; missed.append(q); continue
                types = species_form_types(sp, f, gen)
                subj = f'dex-{sp:04d}'
                TEXT2SP.setdefault(tnorm(v['en']), (sp, f))
            else:
                mid = key
                if mid == 'shadow':
                    ok += 1
                    by_type['Shadow'].append((f'move-shadow-{last_int(q, i) - 10500}', game, kind, q, v)); continue
                if mid is None or mid not in MOVES or mid == 0: miss += 1; missed.append(q); continue
                types = move_type(mid, VG[game])
                subj = f'move-{mid:05d}'
            ok += 1
            for t in types:
                by_type[TYPE[t]].append((subj, game, kind, q, v))
        report.append((game, u, kind, ok, miss, note, missed[:5]))
    for r in report: print(*r, sep='\t')
    print('form overrides by HOME name:', dict(override))
    print('forms beyond PokeAPI list (default form used):', len(unmatched_forms))
    for k, n in list(unmatched_forms.items())[:40]: print('   ', k, n)
    os.makedirs(out, exist_ok=True)
    summary = []
    for t, items in sorted(by_type.items()):
        tdir = os.path.join(out, t.replace('?', 'Q'))
        os.makedirs(tdir, exist_ok=True)
        fh = {l: open(os.path.join(tdir, f'{l}_text.txt'), 'w', encoding='utf-8') for l in ('qid',) + LANGS}
        cnt = collections.Counter()
        for n, (subj, game, kind, q, v) in enumerate(items):
            fh['qid'].write(f'{subj}.{game}_{n}\n')
            for l in LANGS: fh[l].write((v.get(l) or '').replace('\r', '') + '\n')
            cnt[kind] += 1
        for f in fh.values(): f.close()
        summary.append((t, cnt['dex'], cnt['move'], len({s for s, *_ in items})))
    with open(os.path.join(out, 'mapping_summary.tsv'), 'w') as fh:
        fh.write('type\tdex_lines\tmove_lines\tspecies_and_moves\n')
        for s in summary: fh.write('\t'.join(map(str, s)) + '\n')
    for s in summary: print(*s, sep='\t')
    # line list for checking
    with open(os.path.join(out, 'line_types.tsv'), 'w') as fh:
        fh.write('type\tsubject\tgame\tkind\tmessage_id\ten\n')
        for t, items in sorted(by_type.items()):
            for subj, game, kind, q, v in items:
                fh.write(f"{t}\t{subj}\t{game}\t{kind}\t{q}\t{(v['en'] or '')[:200]}\n")

if __name__ == '__main__':
    main(sys.argv[1])
