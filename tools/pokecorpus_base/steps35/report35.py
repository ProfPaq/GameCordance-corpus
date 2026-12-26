"""Tables for the research doc from the summaries of steps 3-5 (steps34.json, step51-52.json, step53-54.json)."""
import os, sys, json, collections, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs as R
OUT = R.C.p('steps35')
S = json.load(open(os.path.join(OUT, 'steps34.json'), encoding='utf-8'))
LANGS = ('ja', 'en', 'fr', 'de'); NAME = {'ja': 'Japanese', 'en': 'English', 'fr': 'French', 'de': 'German'}
def n(x): return f'{x:,}'
print('### Text counted\n')
print('| | Messages newly written (story and lore + moves) | Tokens, story and lore | Other franchises (tokens) |\n|---|---|---|---|')
for L in LANGS:
    s = S[L]; m = s['messages counted (newly written)']
    print(f"| {NAME[L]} | {n(sum(m.values()))} (dex {n(m.get('dex',0))}, item {n(m.get('item',0))}, description {n(m.get('description',0))}, dialogue {n(m.get('dialogue',0))}, move {n(m.get('move',0))}) | {n(s['tokens (story and lore)'])} | " +
          '; '.join(f'{k} {n(v)}' for k, v in sorted(s['other franchises'].items(), key=lambda x: -x[1])) + ' |')
print('\n### Step 3\n')
print('| | Words | Franchise lockword | Franchise keyword | Rare | Ordinary | Nominated | Shared by all games | K1 key | K2 key | L3 not / cannot | L4 locked / not / cannot |\n|---|---|---|---|---|---|---|---|---|---|---|---|')
for L in LANGS:
    s = S[L]['step3']; p = s['piles']
    print(f"| {NAME[L]} | {n(s['words'])} | {n(p.get('franchise lockword',0))} | {n(p.get('franchise keyword',0))} | {n(p.get('rare',0))} | {n(p.get('ordinary',0))} | {s['n nominated']} | {s['n shared by all games']} | {n(s['K1'].get('key',0))} | {n(s['K2'].get('key',0))} | {n(s['L3'].get('not',0))} / {n(s['L3'].get('cannot',0))} | {s['L4'].get('locked',0)} / {n(s['L4'].get('not',0))} / {n(s['L4'].get('cannot',0))} |")
for L in LANGS:
    s = S[L]['step3']
    print(f"\n{NAME[L]}: keywords most used: {', '.join(s['franchise keywords, most used'][:20])}")
    print(f"  K2 key, not K1: {', '.join(s['key in K2, not in K1 (most used)'][:20])}")
    print(f"  K1 key, not K2: {', '.join(s['key in K1, not in K2 (most used)'][:20])}")
    print(f"  shared by all games: {', '.join(s['shared by all games'][:20])}")
    print(f"  nominated: {', '.join(s['nominated'][:20])}")
print('\n### Step 4.1\n')
for L in LANGS:
    s = S[L]['step4.1']
    print(f"{NAME[L]}: games {len(s)}, key pairs {n(sum(v['key'] for v in s.values()))}, cannot tell pairs {n(sum(v['cannot tell'] for v in s.values()))}")
    for g in ('RedBlue', 'DiamondPearl', 'BlackWhite', 'SwordShield', 'LegendsArceus', 'ScarletViolet', 'Pokopia'):
        if g in s: print(f"   {g}: {s[g]['key']} key; {', '.join(s[g]['top'][:10])}")
print('\n### Step 4.2\n')
print('| | Kind | Tokens | K4 key | K4 cannot | L2 locked / not / cannot | Style words |\n|---|---|---|---|---|---|---|')
for L in LANGS:
    for k, v in S[L]['step4.2'].items():
        l2 = v['L2'] if isinstance(v['L2'], dict) else {}
        print(f"| {NAME[L]} | {k} | {n(v['tokens'])} | {n(v['K4'].get('key',0))} | {n(v['K4'].get('cannot',0))} | " + (f"{l2.get('locked',0)} / {n(l2.get('not',0))} / {n(l2.get('cannot',0))}" if l2 else 'no types') + f" | {v['style words']}: {', '.join(v['style examples'][:12])} |")
print('\n### Step 4.3\n')
print("| | K5 key (Pokédex / moves) | Type's words | Spread | Not spread | Cannot tell | Dropped by the general-language test |\n|---|---|---|---|---|---|---|")
for L in LANGS:
    s = S[L]['step4.3']; tot = collections.Counter(); l1 = collections.Counter(); dr = 0; k5d = k5m = 0
    for key, v in s.items():
        tot['tw'] += v["type's words"]; l1.update(v['L1']); dr += len(v['dropped by the general-language test'])
        if key.startswith('dex'): k5d += v['K5 key']
        else: k5m += v['K5 key']
    print(f"| {NAME[L]} | {k5d} / {k5m} | {tot['tw']} | {l1.get('spread',0)} | {l1.get('not spread',0)} | {l1.get('cannot tell',0)} | {dr} |")
for L in LANGS:
    s = S[L]['step4.3']
    for key in ('dex Water', 'dex Fire', 'dex Psychic', 'dex Dark', 'move Water'):
        v = s[key]; print(f"{NAME[L]} {key}: K5 {v['K5 key']}, words {v["type's words"]}; {', '.join(v['words'][:12])}; dropped by GC: {', '.join(v['dropped by the general-language test'][:6])}")
print('\n### Step 4.4\n')
for L in LANGS:
    s = S[L]['step4.4']; mem = sum(v['members'] for v in s.values()); wk = sum(v['members with a key word'] for v in s.values()); av = sum(v['avoided type words (pairs)'] for v in s.values())
    print(f"{NAME[L]}: member-type pairs {n(mem)}, with a key word {n(wk)}, avoided type-word pairs {n(av)}; Water examples {s['dex Water']['examples'][:3]}; avoided {s['dex Water']['avoided examples'][:3]}")
if os.path.exists(os.path.join(OUT, 'step51-52.json')):
    M = json.load(open(os.path.join(OUT, 'step51-52.json'), encoding='utf-8'))
    print('\n### Step 5.1-5.2\n')
    print('| | Lines | Candidates (seen often / confirmed) | Full / partial | ja content words: mirrored / split / no mirror / cannot tell | Uses: mirrored / lumped / other rendering / dropped | Added |\n|---|---|---|---|---|---|---|')
    for L in ('en', 'fr', 'de'):
        m = M[L]; r = m['routes']; mb = m['members']; w = m['ja content words']; lb = m['labels on ja content-word uses']
        print(f"| {NAME[L]} | {n(m['lines'])} | {n(m['candidates'])} ({n(r.get('seen often',0))} / {n(r.get('confirmed',0))}) | {n(mb.get('full',0))} / {n(mb.get('partial',0))} | {n(w.get('mirrored',0))} / {n(w.get('split',0))} / {n(w.get('no mirror',0))} / {n(w.get('cannot tell',0))} | {n(lb.get('mirrored',0))} / {n(lb.get('lumped',0))} / {n(lb.get('other rendering',0))} / {n(lb.get('dropped',0))} | {n(m['added (translated content-word uses)'])} |")
    for L in ('en', 'fr', 'de'): print(NAME[L], 'split:', M[L]['split, most units'][:8]); print('   no mirror:', M[L]['no mirror, most units'][:20])
if os.path.exists(os.path.join(OUT, 'step53-54.json')):
    J = json.load(open(os.path.join(OUT, 'step53-54.json'), encoding='utf-8'))
    print('\n### Step 5.3\n')
    print('| Level | Language | Groups with a word that fell short | Passed | every word fell short / fell short and failed / a word passes alone | Passed, full and partial | Words left after 5.3 | No subject | Subject groups tested | Passed |\n|---|---|---|---|---|---|---|---|---|---|')
    for lv in ('3', '4.1', '4.2', '4.3'):
        for L in LANGS:
            d = J[f'{lv} {L}']; f = d.get('full', {}); p = d.get('full+partial', {}); s = J['5.4'].get(f'{lv} {L}', {})
            print(f"| {lv} | {NAME[L]} | {n(f.get('tested',0))} | {n(f.get('passed',0))} | {n(f.get('every word fell short',0))} / {n(f.get('words that fell short and words that failed',0))} / {n(f.get('a word of the group passes alone',0))} | {n(p.get('passed',0)) if L != 'ja' else '-'} | {n(s.get('words left after 5.3',0))} | {n(s.get('with no subject',0))} | {n(s.get('subject groups tested',0))} | {s.get('passed',0)} |")
    print('\n### Rare words\n')
    for L in LANGS: print(NAME[L], json.dumps(J['rare words'][L], ensure_ascii=False))
