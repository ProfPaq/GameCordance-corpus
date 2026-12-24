"""Fixes from the full check of step 1.3 (12-22): corrections with no Korean or Chinese vote, read by Claude (one line per
kind, all lines of nine risky kinds). Two errors found: 滴 (teki, drop, in 一滴) relabelled 敵 (enemy); あつい (atsui) relabelled
暑い (hot weather) where the line is about hot things (breath, flame, lava, a body) -> 熱い. Applied to align/kana_map.json in place."""
import json, pickle, re
A = '/home/claude/types/align/'
km = json.load(open(A + 'kana_map.json')); en = pickle.load(open(A + 'en.pkl', 'rb'))
n = {'滴': 0, '熱い': 0}
for q, ch in km.items():
    e = ' '.join(en.get(q, ()))
    for c in ch:
        if c[1] == '滴' and c[2] == '敵': c[2] = '滴'; n['滴'] += 1
        elif c[2] == '暑い' and not re.search(r'season|weather|climate|summer|place|area|become hot', e) \
                and re.search(r'breath|flame|fire|lava|magma|thing|body|heat', e):
            c[2] = '熱い'; n['熱い'] += 1
json.dump(km, open(A + 'kana_map.json', 'w'), ensure_ascii=False)
print(n)
