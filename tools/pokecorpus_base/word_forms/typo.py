"""typo.py <lang>: unlisted word forms of PokéCorpus one letter away from a listed word that the games or general language use much more."""
import pickle,re,collections,sys,csv,gzip
LANG=sys.argv[1]; MAXC=int(sys.argv[2]) if len(sys.argv)>2 else 8; sys.argv=['x']; import config_path, config as C, latin_fixes as LF
V,CAP=pickle.load(open(f'{LANG}_vocab.pkl','rb'))[:2]
G={}
with gzip.open(C.GC+f'/word_forms_{LANG}.tsv.gz','rt',encoding='utf-8') as f:
    next(f)
    for l in f:
        w,n,c=l.rstrip('\n').split('\t'); G[w]=int(n)
if LANG=='en':
    import en2; en2.setup((V,CAP)); IX=en2.IX; listed=set().union(*IX.values()); F=en2.F_
    from lemminflect import getAllLemmas
    known=lambda w:w in listed or bool(getAllLemmas(w))
elif LANG=='fr':
    import fr2; fr2.setup((V,CAP)); known=lambda w:w in fr2.LE; F=fr2.F_
else:
    import de2; de2.setup((V,CAP)); F=de2.F_
    R=pickle.load(open('de_final.pkl','rb'))
    known=lambda w: G.get(w,0)>=30
AL='abcdefghijklmnopqrstuvwxyz'+{'en':'','fr':'éèêëàâçîïôûùœ','de':'äöüß'}[LANG]
def edits(w):
    s=[(w[:i],w[i:]) for i in range(len(w)+1)]
    for a,b in s:
        if b: yield a+b[1:],'del'
        if len(b)>1 and b[0]!=b[1]: yield a+b[1]+b[0]+b[2:],'swap'
        for c in AL:
            if b and c!=b[0]: yield a+c+b[1:],'sub'
            yield a+c+b,'ins'
rows=[]
for w,c in V.items():
    if c>MAXC or len(w)<5 or '-' in w or w in LF.NAMES[LANG] or known(w) or re.search(r'(.)\1\1',w) or G.get(w,0)>=60: continue
    if CAP[w]>=.5*c and LANG!='de': continue
    best=None
    for x,k in edits(w):
        n=V.get(x,0)+G.get(x,0)/20
        if n>=max(20,30*c) and known(x) and (best is None or n>best[0]): best=(n,x,k)
    if best: rows.append((best[0],w,best[1],best[2],c))
rows.sort(key=lambda r:(r[1]))
print(LANG,len(rows)); print(' ; '.join(f'{w}→{x} {c}' for n,w,x,k,c in rows))
pickle.dump(rows,open(f'{LANG}_typo.pkl','wb'))
