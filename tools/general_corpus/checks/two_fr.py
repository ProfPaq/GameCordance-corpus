"""French spellings that are a noun (or adjective) and a verb form with different dictionary forms: how often each, by the word before them
(after an article, possessive or preposition: noun; after a subject or object pronoun: verb), in the general corpus and in the games."""
import sys,pickle,collections,gzip,os,glob
sys.path.insert(0,'/home/claude/gen/src'); sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness')
import twoforms as TF
from mkform import G
low=collections.Counter(pickle.load(open(G+'stats/fr.pkl','rb'))[0]); M=pickle.load(open(G+'base/M_fr.pkl','rb')); LE=pickle.load(open('/home/claude/base/variants/lefff.pkl','rb')); CT=pickle.load(open('/home/claude/base/variants/fr_ctx.pkl','rb'))
C,_,_=pickle.load(open(G+'base/fr.pkl','rb')); game={w:sum(d.values()) for w,d in C.items()}
src=open('/home/claude/pb/tools/pokecorpus_base/word_forms/fr_ctx.py',encoding='utf8').read(); a=src.index('DET='); b=src.index('CT='); exec(src[a:b])
p=G+'base/ctx_fr_game.pkl'
if not os.path.exists(p):
    GC=collections.defaultdict(lambda: dict(D=0,P=0,A=0,o=0)); GC0=collections.Counter()
    for f in glob.glob('/home/claude/pbdata/**/tokens_fr.tsv.gz',recursive=True):
        with gzip.open(f,'rt',encoding='utf8') as fh:
            h=next(fh).rstrip('\n').split('\t'); iu,ir=h.index('uid'),h.index('raw'); prev=(None,None)
            for line in fh:
                x=line.rstrip('\n').split('\t'); u,r=x[iu],x[ir]; q=prev[1] if prev[0]==u else None
                if '〈' not in r:
                    if q is None: GC0[r]+=1
                    else: GC[r]['D' if q in DET else 'P' if q in PRON else 'A' if q in AUX else 'o']+=1
                prev=(u,r)
    pickle.dump(({k:v for k,v in GC.items()},GC0),open(p,'wb'))
GC,GC0=pickle.load(open(p,'rb'))
rows=[]
for w,(f,s) in M.items():
    n=low[w]
    if n<300 or w in TF.FORMS['fr'] or '-' in w or len(w)<3: continue
    es=LE.get(w,()); V={l for k,l,t in es if k in('v','auxAvoir','auxEtre') and t[:1] not in('K','G')}; N={l for k,l,t in es if k in('nc','adj')}
    V-=N
    if not V or not N: continue
    c=CT.get(w,{}); g=GC.get(w,{}); q=lambda d: (d.get('D',0),d.get('P',0),d.get('A',0),d.get('o',0))
    rows.append((n,w,f,sorted(N),sorted(V),q(c),q(g),game.get(w,0)))
rows.sort(reverse=True); pickle.dump(rows,open(G+'base/two_fr.pkl','wb')); print(len(rows),sum(r[0] for r in rows))
def sh(q):
    d,p,a_,o=q; t=d+p+a_+o; return f'{100*d//max(t,1)}/{100*p//max(t,1)}'
print('w(uses):filed as|noun|verb general det/pron % game det/pron % (game uses)'); print(' '.join(f"{w}({n}):{f}|{'/'.join(N)}|{'/'.join(V)}{sh(c)},{sh(g)}g{b}" for n,w,f,N,V,c,g,b in rows[:330]))
