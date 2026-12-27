"""Words written all in capitals inside sentences that are not: abbreviations that share a spelling with a word of another dictionary form (US, AIDS, LED)."""
import gzip,json,re,sys,collections,pickle
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness'); import forms as FM
G='/home/claude/gen/'
def one(a):
    l,p=a; wre=FM.word_re(l); c=collections.Counter(); fil=0
    for i,line in enumerate(gzip.open(f'{G}clean/{l}_{p}.jsonl.gz','rt',encoding='utf8')):
        for s in json.loads(line)['s']:
            ws=wre.findall(s); up=[w for w in ws if len(w)>1 and w.isupper()]
            if not up: continue
            if len(up)*2>len([w for w in ws if len(w)>1]): continue
            for w in up: c[w.lower()]+=1
    return l,p,c
if __name__=='__main__':
    J=[(l,p) for l in ('en','fr','de') for p in ('encyclopedia','news','books','web')]
    R=collections.defaultdict(collections.Counter); S=collections.defaultdict(dict)
    with ProcessPoolExecutor(2) as e:
        for l,p,c in e.map(one,J): R[l].update(c); S[l][p]=c
    pickle.dump((dict(R),dict(S)),open(G+'base/abbr.pkl','wb'))
    for l in R:
        M=pickle.load(open(f'{G}base/M_{l}.pkl','rb')); low=pickle.load(open(f'{G}stats/{l}.pkl','rb'))[0]
        rows=[(n,w,M[w][0],low.get(w,0)) for w,n in R[l].items() if w in M and M[w][0]!=w and n>=100]
        rows.sort(reverse=True); print('==',l,len(rows)); print(' '.join(f'{w}:{n}/{t}->{f}' for n,w,f,t in rows[:170]))
