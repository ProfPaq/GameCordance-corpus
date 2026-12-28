"""Flagged pairs whose words the new rules file differently: pairshift.py old <lang>; pairshift.py new <lang>"""
import sys,pickle,gzip,json,collections
G='/home/claude/gen/'; mode,lang=sys.argv[1:3]; N=2_500_000
sys.path.insert(0,'/home/claude/old11/tools/keyness' if mode=='old' else '/home/claude/gamecordance-corpus/tools/keyness')
import sentence_forms as SF
R=SF.Reader(lang); form=R.form
def relem(x): return ' '.join((form(p.lower()) or p.lower()) for p in x.split(' '))
if mode=='old':
    F=set()
    for name in ('pairs','pairs2','pairs3'): F|={(relem(a),relem(b)) for a,b in pickle.load(open(f'{G}{name}_{lang}.pkl','rb'))}
    F1={(a.split(' ')[-1],b.split(' ')[0]) for a,b in F}; P=[]
    for part in ('encyclopedia','news','books','web'):
        n=0
        for line in gzip.open(f'{G}clean/{lang}_{part}.jsonl.gz','rt',encoding='utf8'):
            for s in json.loads(line)['s']:
                t=R.read(s); n+=len(t); h=[(x[1],y[1],x[0],y[0]) for x,y in zip(t,t[1:]) if (x[0],y[0]) in F1 and 0<=y[1]-x[2]<=1]
                if h: P.append((s,h))
            if n>N: break
    pickle.dump((F,P),open(f'{G}v14/old_{lang}.pkl','wb')); print(lang,'pairs',len(F),'sentences',len(P))
else:
    F,P=pickle.load(open(f'{G}v14/old_{lang}.pkl','rb')); C=collections.defaultdict(collections.Counter)
    F2={(relem(a),relem(b)) for name in ('pairs','pairs2','pairs3') for a,b in pickle.load(open(f'{G}{name}_{lang}.pkl','rb'))}
    for s,h in P:
        d={x[1]:x[0] for x in R.read(s)}
        for a,b,f,g in h: C[f,g][d.get(a),d.get(b)]+=1
    E1={(a.split(' ')[-1],b.split(' ')[0]) for a,b in F2}
    pickle.dump(dict(C),open(f'{G}v14/shift_{lang}.pkl','wb'))
    rows=[(sum(v for k,v in c.items() if k not in E1),sum(c.values()),p,[(k,v) for k,v in c.most_common(4)]) for p,c in C.items()]
    rows=[r for r in rows if r[0]>=2 and r[0]>=.05*r[1]]; rows.sort(key=lambda r:-r[0])
    print('##',lang,'pairs',len(F2),'seen',len(C),'moved',len(rows)); 
    for r in rows: print(r[0],r[1],r[2],r[3][:3])
