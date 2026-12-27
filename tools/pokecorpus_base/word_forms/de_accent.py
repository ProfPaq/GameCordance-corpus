import pickle,re,itertools,sys,gzip
sys.argv=['x']; import config_path, config as C
rows,unk=pickle.load(open('de_unk.pkl','rb')); R=pickle.load(open('de_final.pkl','rb')); V=pickle.load(open('de_vocab.pkl','rb'))[0]
S,CP,EX=pickle.load(open('story_vocab.pkl','rb')); EX=EX['de']; S=S['de']
G={}
with gzip.open(C.GC+'/word_forms_de.tsv.gz','rt',encoding='utf-8') as f:
    next(f)
    for l in f:
        w,n,c=l.rstrip('\n').split('\t'); G[w]=int(n)
SUB={'ä':['e','a','i','ä'],'ö':['e','ö','o'],'ü':['u','ü','i'],'sch':['ch','sch','st'],'ck':['ch','ck'],'z':['s','z'],'f':['s','f'],'dd':['tt','dd']}
rx=re.compile('sch|ck|dd|ä|ö|ü')
out=[]
for w in {r[0] for r in rows}|{u[1] for u in unk}:
    ps=[m for m in rx.finditer(w)]
    if not ps or len(ps)>5: continue
    best=None
    for ch in itertools.product(*[SUB[m.group()] for m in ps]):
        x='';p=0
        for m,c in zip(ps,ch): x+=w[p:m.start()]+c; p=m.end()
        x+=w[p:]
        if x==w: continue
        for y in (x,'h'+x):
            n=V.get(y,0)+G.get(y,0)/20
            if n>=max(20,20*S.get(w,0)) and (best is None or n>best[0]): best=(n,y)
    if best: out.append((w,best[1],S.get(w,0)))
out.sort(); print(len(out)); print(' ; '.join(f'{w}→{x} {c}' for w,x,c in out))
pickle.dump(out,open('de_accent.pkl','wb'))
