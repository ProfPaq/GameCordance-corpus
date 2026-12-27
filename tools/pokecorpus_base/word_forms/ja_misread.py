"""Rare Japanese words that are misreadings of kana (new, 12-27): writes inputs/ja_misread.tsv, read by ja_fixes.py (step 6i).

Listed: every word that is rare in the franchise, is counted as a word with kanji, stands in kana in the text, and has no dictionary meaning
that the English line holds (728 lines). All were read by Claude; 281 were no such word: a word cut in the wrong place (わしのま|ごは, my grandson:
語派, a branch of languages), a cry (ぎえーん: 義捐, a donation), speech with a cold or in dialect, or another word of the same reading (しもん,
fingerprint: 諮問, inquiry). FIX: number in the list > the word it counts under, '-' = not counted. The table keeps the word before and after, so
that the same line in a sister version or a reprint is put right too. Usage: ja_misread.py <list> (ja_rare_kana_u.pkl), once."""
import csv, os, pickle, sys
FIX = dict(x.split('>') for x in """15>行く 16>一心 17>一文 20>上々 21>- 22>- 24>不動 28>- 29>- 30>よたつく 38>- 41>欲しい 42>良い 44>- 48>休航 49>為る 53>為る 56>- 61>作る 63>仮令 64>- 68>弁当 76>- 78>持つ 83>-
85>- 96>リベンジ 104>- 106>不可能 107>- 111>私 119>- 120>- 122>然り 123>- 124>- 125>河童 126>メーク 131>分かる 132>- 137>言う 138>全財産 150>- 151>行く 152>- 153>為さる 154>違う 155>小さい 161>熟れる
162>- 166>房 168>立つ 169>立つ 170>- 173>大抵 175>願う 177>- 178>- 180>聞く 181>聞く 182>写真 183>ダッシュ 184>- 185>- 189>仕様 191>- 192>- 194>見る 195>- 196>- 199>為る 200>済む 201>大概 202>- 203>-
204>修学 205>甘い 206>姉 207>- 210>ヤマブキ 212>為る 219>為る 220>石筍 221>- 222>基準 226>排気 227>灰 228>色々 237>登り 241>- 244>当然 250>- 253>- 258>- 263>- 265>肝要 270>怪獣 272>千里眼 274>ライセンス
279>出す 280>出す 281>- 283>こう 285>押さえる 289>行く 291>- 296>- 301>済む 305>大胆 307>- 312>- 313>- 314>- 315>栞 322>快晴 323>会心 324>為る 325>正拳 326>今日 330>進級 331>為る 333>姿勢 335>後 336>-
337>イメージ 340>安心 346>- 347>優秀 353>見通す 354>真っ白 355>- 357>過ぎる 359>鼠 360>- 361>食う 362>- 367>謙虚 369>牢 371>- 380>- 381>無愛想 382>伊賀 384>- 391>- 394>ハロー 395>用品 397>漁る 398>- 399>見る
400>項 401>子 403>言う 404>終了 410>- 418>可愛い 419>恥ずかしい 424>- 430>- 433>固める 434>しょっぱい 437>- 442>- 443>- 444>健全 446>タマムシ 448>オリジナリティ 449>好く 453>涼しい 454>賛成 455>- 457>- 458>-
459>行く 460>- 464>来週 467>当番 469>伯仲 473>- 474>どう 478>- 479>圏外 481>未だ 482>気 483>姉御 485>飄々 487>- 488>位相 489>- 490>- 491>- 504>- 505>嫌 507>揉む 509>四面楚歌 512>シオン 513>厳しい 515>-
517>内 518>絶好 522>そう 524>占める 528>首っ丈 532>- 534>- 536>- 539>- 542>御包み 544>格好 545>- 546>幅 547>陣 548>為る 550>味噌 551>舌 552>爺 553>仕方 554>- 555>後攻 558>- 560>- 561>聞く 568>-
569>上流 570>出る 572>傾く 577>八 578>御邪魔虫 579>言う 586>所為 588>- 596>- 597>出来る 598>- 600>孫 602>丁度 604>指紋 605>無意味 607>汁 608>- 609>三 610>- 613>水道 618>- 619>旅 621>父 623>駆け出し
624>名所 626>何 629>金字塔 632>痛い 636>- 639>友情 643>花瓶 644>満ちる 645>- 646>火達磨 649>為る 650>餞別 651>剪定 653>痛い 654>行く 655>- 656>- 657>抉る 658>鳥 661>周 663>伸びる 664>- 666>十 667>曲がる
668>- 671>快勝 672>旱魃 673>活火山 674>無防備 680>- 682>有る 683>何時 684>センチ 685>運 687>遣る 689>- 692>両雄 696>- 697>ビーチ 698>頑張る 702>こう 703>行く 710>- 717>味 720>有り難う 721>潔い""".split())
def main(p):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import config as C, gzip
    no = sorted(pickle.load(open(p, 'rb')), key=lambda x: x[0])
    game = {}
    for g in C.ORDER:
        if os.path.exists(C.p('tok', f'{g}.pkl.gz')): game[g[:5]] = game.get(g[:5], []) + [g]
    rows, by = [], {}
    for k, right in FIX.items(): by.setdefault(no[int(k)][4], []).append((k, right))
    for g5, ks in by.items():
        T = {}
        for g in game[g5]: T.update({u: r['ja'] for u, r in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items() if r.get('ja')})
        for k, right in ks:
            w, ctx, en, gl, _, fx, uid, i, s = no[int(k)]; t = T[uid]
            assert t[i][0] == s, (w, s, t[i][0])
            rows.append((s, w, t[i - 1][0] if i else '^', t[i + 1][0] if i + 1 < len(t) else '$', right, uid, en))
    rows.sort(key=lambda r: (r[1], r[0]))
    with open(os.path.join(C.HERE, 'inputs', 'ja_misread.tsv'), 'w', encoding='utf-8', newline='') as fh:
        x = csv.writer(fh, delimiter='\t', lineterminator='\n'); x.writerow(['written', 'read_as', 'before', 'after', 'counts_as', 'message', 'english']); x.writerows(rows)
    print(len(rows), 'rows', sum(r[4] == '-' for r in rows), 'not counted')
if __name__ == '__main__': main(sys.argv[1])
