"""The list for the check of step 1.3 (drafts/proposed-method.md): the kana corrections that rest on no Korean or
Chinese evidence, one line for each kind of correction, and every line of the kinds where the two words sound the same
and are close in meaning (暑い/熱い atsui). Close in meaning: the two words share a kanji, share a main translation in
one of the four languages (kana_fix.py's evidence tables), or stand together in the list DOKUN of same-reading words
written with different kanji (異字同訓 ijidōkun). Spellings from the hand table (pass 1 of kana_fix.py) are listed apart:
they rest on the table, not on votes.
Output build/check/kana_check.tsv (one line per correction to read) and build/check/kana_check_summary.json."""
import os, gzip, pickle, collections, re, json, unicodedata, csv
import config as C
import freq as F
from toklib import preclean
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
PR = pickle.load(gzip.open(C.p('kana', 'profiles.pkl.gz')))
prof = PR['prof']
KAN = re.compile(r'[\u4e00-\u9fff々]')
DOKUN = [s.split('/') for s in '''暑い/熱い/厚い 早い/速い 温かい/暖かい 硬い/固い/堅い 計る/測る/量る/図る 会う/合う/遭う 上る/登る/昇る
越える/超える 変わる/代わる/替わる/換わる 変える/代える/替える/換える 治る/直る 治す/直す 冷める/覚める 写る/映る 写す/映す
収める/納める/治める/修める 押さえる/抑える 絞る/搾る 柔らかい/軟らかい 鳴く/泣く 作る/造る/創る 表す/現す/著す 表れる/現れる
下りる/降りる 開く/空く/明く 止める/留める/停める 止まる/留まる/停まる 臭い/匂い 着く/付く/就く/突く 付ける/着ける/就ける
取る/採る/捕る/撮る/執る 見る/観る/診る/看る 聞く/聴く/効く/利く 分かる/判る/解る 生む/産む 生まれる/産まれる 足/脚 皮/革 形/型
回り/周り 元/基/本/下 初め/始め 責める/攻める 勧める/薦める/進める 備える/供える 当てる/充てる/宛てる 挙げる/上げる/揚げる
上がる/挙がる/揚がる 移る/写る/映る 送る/贈る 掛ける/懸ける/架ける/賭ける 乾く/渇く 刺す/差す/指す/挿す 静める/鎮める/沈める
浸ける/漬ける 努める/勤める/務める 解く/溶く/説く 溶ける/解ける 飛ぶ/跳ぶ 伸びる/延びる 伸ばす/延ばす 誤る/謝る 荒い/粗い
恐れる/畏れる 返る/帰る 返す/帰す 絶つ/断つ/裁つ 経つ/立つ/建つ 追う/負う 影/陰 堅い/難い 熱/暑 体/身 指す/差す 腕/肢 羽/羽根
牙/歯 爪/鉤 早める/速める 暖める/温める 暖まる/温まる 柔/軟 現/表 収まる/納まる/治まる/修まる 混ざる/交ざる 混じる/交じる
混ぜる/交ぜる 探す/捜す 傷む/痛む/悼む 敗れる/破れる 犯す/侵す/冒す 謹む/慎む 吹く/噴く 噴く/拭く 捕らえる/捉える 会/合
下げる/提げる 外す/離す/放す 離れる/放れる 降る/振る 鳴る/成る 熟す/こなす 嗅ぐ/臭ぐ 澄む/済む/住む 済む/住む 角/隅 型/形
'''.split()]
def close(a, b):
    if set(KAN.findall(a)) & set(KAN.findall(b)): return 'kanji'
    pa, pb = prof.get(a, {}), prof.get(b, {})
    sh = [L for L in ('en', 'fr', 'de', 'ko') if set(pa.get(L, ())) & set(pb.get(L, ()))]
    if sh: return 'translation:' + '+'.join(sh)
    if any(a in grp and b in grp for grp in DOKUN): return 'ijidōkun'
    return ''
FIX = re.compile(r'^kana:(\w+)(\+check13)?(?:\[(.*)\])?$')
def mark(text, toks, i0, i1):
    pos, spans = 0, []
    for s in [x[0] for x in toks]:
        k = text.find(s, pos)
        spans.append((k, k + len(s)) if k >= 0 else None)
        if k >= 0: pos = k + len(s)
    if spans[i0] is None or spans[i1] is None: return '·'.join(x[0] for x in toks[max(0, i0 - 6):i0]) + '【' + ''.join(x[0] for x in toks[i0:i1 + 1]) + '】' + '·'.join(x[0] for x in toks[i1 + 1:i1 + 7])
    a, b = spans[i0][0], spans[i1][1]
    return text[max(0, a - 45):a] + '【' + text[a:b] + '】' + text[b:b + 45]
rows, kinds = [], collections.defaultdict(list)
stats = collections.Counter()
for g in games:
    FM = pickle.load(gzip.open(C.p('forms', 'ja', f'{g}.pkl.gz')))
    tok = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
    JT = pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz')))
    msgs = {m[0]: (m[1], m[4]) for m in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz')))}
    for uid, (forms, fixes, also) in FM.items():
        toks = tok[uid]['ja']
        for i, code in sorted(fixes.items()):
            m = FIX.match(code)
            if not m or not forms[i]: continue
            how, chk, src = m.group(1), m.group(2), (m.group(3) or '').split(',') if m.group(3) else []
            j = i
            while j + 1 < len(toks) and forms[j + 1] == '' and fixes.get(j + 1, '').startswith('kana:join'): j += 1
            frm = '+'.join(x[1] for x in toks[i:j + 1])
            stats[(how, 'all')] += 1
            if how == 'spelling': stats[('spelling', 'hand table')] += 1; continue
            if 'ko' in src or 'zh' in src: stats[(how, 'with ko or zh')] += 1; continue
            stats[(how, 'without ko or zh')] += 1
            text = unicodedata.normalize('NFKC', JT[uid][0]) if uid in JT else ''
            en = F.clean(preclean(msgs[uid][1].get('en', '')))
            kinds[(frm, forms[i], how)].append((g, uid, msgs[uid][0], mark(text, toks, i, j), en[:160], ','.join(src) + (' +check13' if chk else '')))
out = []
for (frm, to, how), occ in sorted(kinds.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    risky = close(frm.split('+')[0] if how == 'homophone' else frm, to) if how == 'homophone' else ''
    take = occ if risky else occ[:1]
    for k, o in enumerate(take):
        out.append([frm, to, how, len(occ), risky, k + 1, *o])
    stats['kinds'] += 1; stats['risky kinds'] += bool(risky); stats['lines to read'] += len(take)
os.makedirs(C.p('check'), exist_ok=True)
with open(C.p('check', 'kana_check.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    w.writerow(['from', 'to', 'how', 'occurrences', 'close in meaning', 'n', 'game', 'uid', 'message_id', 'Japanese', 'English', 'votes'])
    w.writerows(out)
json.dump({' '.join(k) if isinstance(k, tuple) else k: v for k, v in stats.items()}, open(C.p('check', 'kana_check_summary.json'), 'w'), ensure_ascii=False, indent=1)
print({' '.join(k) if isinstance(k, tuple) else k: v for k, v in stats.items()})
