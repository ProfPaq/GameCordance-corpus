"""Hand rules for kana misreadings left after kana_relabel.py (12-22), appended to align/kana_map.json.
厠 read from かわや (川や, rivers and) -> 川; 堪る read from たまり/たまる/たまっ (accumulate) -> 溜まる (たまらず stays 堪る);
竜 read from りゅう inside a current word (かいりゅう, きゅうりゅう, じょうしょうきりゅう) -> 流 when the English names a current;
糞 + か read from ふんか (eruption) -> 噴火; 空く + て read from あいて followed by a particle -> 相手;
放る read from ほって/ほり (dig) -> 掘る; かた + な (katana) -> 刀; ほう + しゃせん (radiation) -> 放射線; そう + げん (grassland) -> 草原;
かい + そう (seaweed) -> 海藻; は + かい (destruction) -> 破壊."""
import json, pickle, re, collections
A = '/home/claude/types/align/'
ja = pickle.load(open(A + 'ja.pkl', 'rb')); surf = pickle.load(open(A + 'ja_surf.pkl', 'rb')); en = pickle.load(open(A + 'en.pkl', 'rb'))
km = json.load(open(A + 'kana_map.json'))
JT = pickle.load(open(A + 'ja_text.pkl', 'rb'))
KAN = re.compile(r'[\u4e00-\u9fff々]')
PART = {'の', 'に', 'を', 'が', 'は', 'と', 'も', 'へ', 'より', 'から', 'で', 'や'}
n = collections.Counter()
for q, seq in ja.items():
    sf = surf.get(q) or [''] * len(seq)
    taken = {c[0] for c in km.get(q, ())}
    add = []
    for i, (w, s) in enumerate(zip(seq, sf)):
        if i in taken or not s or KAN.search(s): continue
        nxt = seq[i + 1] if i + 1 < len(seq) else None; ns = sf[i + 1] if i + 1 < len(seq) else ''
        if w == '厠' and s == 'かわや': add.append([i, w, '川']); n['厠→川'] += 1
        elif w == '堪る' and s[:3] in ('たまり', 'たまる', 'たまっ', 'たまれ'): add.append([i, w, '溜まる']); n['堪る→溜まる'] += 1
        elif w == '竜' and s == 'りゅう' and re.search(r'current|stream|flow|rapid|torrent|updraft|draft|tide|whirlpool', ' '.join(en.get(q, ())), re.I):
            add.append([i, w, '流']); n['竜→流'] += 1
        elif w == '糞' and s == 'ふん' and ns == 'か' and i + 1 not in taken:
            add += [[i, w, '噴火'], [i + 1, nxt, None]]; taken.add(i + 1); n['糞+か→噴火'] += 1
        elif w == '放る' and s[:2] in ('ほっ', 'ほり', 'ほる', 'ほら', 'ほれ'): add.append([i, w, '掘る']); n['放る→掘る'] += 1
        elif w == '方' and s == 'かた' and ns == 'な' and i + 1 not in taken:
            add += [[i, w, '刀'], [i + 1, nxt, None]]; taken.add(i + 1); n['方+な→刀'] += 1
        elif w == '方' and s == 'ほう' and ns.startswith('しゃせん') and i + 1 not in taken:
            add += [[i, w, '放射線'], [i + 1, nxt, None]]; taken.add(i + 1); n['方+しゃせん→放射線'] += 1
        elif nxt == '弦' and ns == 'げん' and s == 'そう' and i + 1 not in taken:
            add += [[i, w, '草原'], [i + 1, nxt, None]]; taken.add(i + 1); n['そう+弦→草原'] += 1
        elif w == '買う' and s == 'かい' and ns == 'そう' and i + 1 not in taken:
            add += [[i, w, '海藻'], [i + 1, nxt, None]]; taken.add(i + 1); n['かい+そう→海藻'] += 1
        elif nxt == '買う' and ns == 'かい' and s == 'は' and 'はかい' in JT.get(q, '') and i + 1 not in taken:
            add += [[i, w, '破壊'], [i + 1, nxt, None]]; taken.add(i + 1); n['は+かい→破壊'] += 1
        elif w == '空く' and s == 'あい' and ns == 'て' and i + 1 not in taken:
            after = seq[i + 2] if i + 2 < len(seq) else None
            if after is None or after in PART:
                add += [[i, w, '相手'], [i + 1, nxt, None]]; taken.add(i + 1); n['空く+て→相手'] += 1
        taken.add(i)
    if add: km.setdefault(q, []).extend(add)
json.dump(km, open(A + 'kana_map.json', 'w'), ensure_ascii=False)
print(dict(n))
