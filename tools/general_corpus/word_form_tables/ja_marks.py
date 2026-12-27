"""One function-word mark per Japanese spelling (12-27). A spelling is set aside when most of its uses are particles, auxiliaries, conjunctions,
pronouns, adnominals or interjections, or when it is a grammatical affix (hand list); affixes with a meaning of their own (炎, 樹, 店) are content."""
import csv,collections,gzip,glob,pickle,os,sys
G='/home/claude/gen/'
CLOSED={'助詞','助動詞','接続詞','代名詞','連体詞','感動詞'}; AFFIX={'接頭辞','接尾辞'}
# grammatical affixes, and stems UniDic itself calls auxiliary (様 yō, みたい mitai, そう sō)
GRAM=set("""御 さん 様 君 ちゃん 氏 殿 達 等 的 性 化 第 約 各 全 諸 両 某 該 当 不 無 非 未 最 毎 さ つ 個 枚 匹 歳 冊 羽 隻 艘 疋 把 位 易い 難い がる ぽい らしい たらしい
がましい めく めかしい っこい ばむ がかる だらけ 塗れ 尽くめ ぐるみ ごと 等々 がてら 乍ら 同士 っこ っぺ やん ぽっち ずく がり 有余 みたい そう しな 事 つつ きり 否""".split())-{'事'}
# closed-class forms with a meaning of their own (大きな: the other chat's list; the rest read here)
CONTENT=set('大きな 小さな 可笑しな 主な 単なる 更なる 大いなる 名だたる 大それた 確たる 碌な 色んな ひょんな とんだ けしからん 今日は 今晩は くそ しめた どれ さて よし さらば'.split())-{'どれ','さて','よし','さらば','しめた','くそ','今日は','今晩は','けしからん','色んな'}
def table():
    T=collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(G+'out10/general_corpus_ja.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE): T[r['word']][r['part_of_speech']]+=float(r['rate_per_million'] or 0)
    return T
def game():
    p=G+'base/ja_pos_game.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    P=collections.defaultdict(collections.Counter)
    for f in glob.glob('/home/claude/pbdata/build-2026-12-27/tables/*/tokens_ja.tsv.gz'):
        with gzip.open(f,'rt',encoding='utf8') as fh:
            h=next(fh).rstrip('\n').split('\t'); ip,iff=h.index('pos'),h.index('form')
            for line in fh:
                x=line.rstrip('\n').split('\t')
                if len(x)>iff and x[iff]: P[x[iff]][x[ip]]+=1
    P={k:dict(v) for k,v in P.items()}; pickle.dump(P,open(p,'wb')); return P
def share(c,S):
    n=sum(c.values()); return sum(v for k,v in c.items() if k in S)/n if n else 0
def mark(w,c):
    if w in GRAM: return True
    if w in CONTENT: return False
    return share(c,CLOSED)>.5 if sum(c.values()) else any(k in CLOSED for k in c)
if __name__=='__main__':
    T=table(); P=game(); old={}
    for r in csv.DictReader(open(G+'out10/general_corpus_ja.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
        old.setdefault(r['word'],set()).add(r['function_word']=='yes')
    new={w:mark(w,c) for w,c in T.items()}
    print('spellings',len(T),'set aside',sum(new.values()),'| before: only function',sum(1 for v in old.values() if v=={True}),'both',sum(1 for v in old.values() if len(v)>1))
    A=sorted(((sum(T[w].values()),w) for w in T if old[w]=={True} and not new[w]),reverse=True); print('function -> content',len(A),' '.join(w for n,w in A))
    B=sorted(((sum(T[w].values()),w) for w in T if len(old[w])>1 and new[w]),reverse=True); print('both -> function',len(B),' '.join(w for n,w in B))
    C=sorted(((sum(T[w].values()),w) for w in T if old[w]=={False} and new[w]),reverse=True); print('content -> function',len(C),' '.join(w for n,w in C))
    # against the games: what most of the uses are there
    D=[(sum(P[w].values()),w,round(share(P[w],CLOSED|AFFIX),2)) for w in T if w in P and (len(old[w])>1 or True in old[w]) and new[w]!=(share(P[w],CLOSED|AFFIX)>.5)]
    D.sort(reverse=True); print('mark differs from the majority in the games',len(D),' '.join(f'{w}:{n}:{s}' for n,w,s in D[:260]))
