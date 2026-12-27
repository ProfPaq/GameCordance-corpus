"""The names of moves, abilities, items and Pokémon as the games' own lists give them ((new, 12-27); step 1.5).

PokeAPI, from which joinnames.py takes the official names, has each name once, as the newest game writes it. The games themselves
write the same names in other ways, and those stood in the counts as words of their own:
- in capitals without accents (LEVIATOR for Léviator, MELOFEE for Mélofée: 7,800 uses in the French games up to HeartGold/SoulSilver);
- in an older spelling or under an older name (SOLARBEAM, now Solar Beam; FAINT ATTACK, now Feint Attack; German Staffette, now
  Stafette);
- in the plural (Rare Candies, Poké Balls, Pokébälle, Baies Oran), which only the singular's list left out.
Every game holds its own lists of names, line by line in all languages, and the newer ones also lists of the plurals and of the German
accusative (itemname_plural, itemname_acc). The Japanese name, which hardly ever changes, says which move or item a line is.

A file counts as a list of one kind when at least 60 % of its lines are Japanese names of that kind. Left out: the lists with a measure
word (bag of ..., itemname_classified) and the easy-chat words. German adds the endings the lists do not have: -s and -es for the
genitive of the singular, -n for the dative of a plural; English -s for old spellings, whose plural no list has.
Output <BUILD>/names/game_names.tsv: kind, ids (PokeAPI), lang, name, the first game that writes it so, number of games."""
import collections, csv, os, re, unicodedata
import config as C
import freq as F
from toklib import preclean
D = C.POKEAPI
KIND_FILES = {'move': ('move_names.csv', 'move_id'), 'ability': ('ability_names.csv', 'ability_id'),
              'item': ('item_names.csv', 'item_id'), 'pokémon': ('pokemon_species_names.csv', 'pokemon_species_id')}
LID = {'9': 'en', '5': 'fr', '6': 'de', '1': 'ja', '11': 'ja'}
SKIP_FILE = re.compile(r'(?i)easy_?chat|classified')
def clean(s):
    s = unicodedata.normalize('NFKC', F.clean(preclean(s or ''))).replace('\u200b', '').replace('@', ' ')
    return re.sub(r'\s+', ' ', s).strip()
def main():
    JA = collections.defaultdict(lambda: collections.defaultdict(set)); API = collections.defaultdict(set)
    for kind, (fn, col) in KIND_FILES.items():
        for r in csv.DictReader(open(os.path.join(D, fn), encoding='utf-8')):
            l = LID.get(r['local_language_id']); n = unicodedata.normalize('NFKC', r['name'].strip())
            if not l or not n: continue
            if l == 'ja': JA[kind][n.replace(' ', '')].add(r[col])
            else: API[(kind, r[col], l)].add(n.lower())
    out, games, files = {}, collections.defaultdict(list), []
    for g in C.ORDER:
        if not os.path.exists(C.p('messages', f'{g}.pkl.gz')): continue
        by = collections.defaultdict(list)
        for uid, mid, stem, row, t in C.messages(g):
            ja = {clean(t.get(l)).replace(' ', '') for l in ('ja', 'ja-Hrkt') if t.get(l)} - {''}
            if ja: by[(stem, mid.rsplit('.', 1)[0])].append((ja, t))
        for (stem, sec), ms in by.items():
            if len(ms) < 20 or SKIP_FILE.search(sec) or SKIP_FILE.search(stem): continue
            for kind in JA:
                hit = [(set().union(*(JA[kind].get(j, ()) for j in ja)), t) for ja, t in ms]
                hit = [h for h in hit if h[0]]
                if len(hit) < 20 or len(hit) < .6 * len(ms): continue
                files.append((g, sec, kind, len(ms), len(hit)))
                plural = 'plural' in sec
                for ids, t in hit:
                    for l in ('en', 'fr', 'de'):
                        s = clean(t.get(l))
                        if len(s) < 3 or not re.match(r'[^\W\d_]', s) or 'missingno' in s.lower(): continue
                        fs = [s]; low = s.isupper(); cur = any(s.lower() in API[(kind, e, l)] for e in ids)
                        if kind == 'item' and s[-1].isalpha():
                            e_ = s[-1].lower()
                            if l == 'de' and cur and e_ not in 'sxzß': fs += [s + 's'] + ([s + 'es'] if e_ not in 'aeiouyäöü' else [])
                            if l == 'de' and not cur and e_ in 'erl': fs.append(s + 'n')
                            if l == 'en' and not cur and not plural and e_ != 's': fs.append(s + 's')
                        for x in fs:
                            if low: x = x.upper()
                            k = (kind, tuple(sorted(ids, key=int)), l, x.lower())
                            if all(x.lower() in API[(kind, e, l)] for e in ids): continue
                            out.setdefault(k, x)
                            if g not in games[k]: games[k].append(g)
    with open(C.p('names', 'game_names.tsv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['kind', 'ids', 'lang', 'name', 'first_game', 'games'])
        for k, x in sorted(out.items(), key=lambda kv: (kv[0][0], kv[0][2], kv[0][3])): w.writerow([k[0], ','.join(k[1]), k[2], x, games[k][0], len(games[k])])
    print('lists of names', len(files), '| names PokeAPI does not have', collections.Counter((k[0], k[2]) for k in out), flush=True)
if __name__ == '__main__': main()
