"""Word forms of the build that the agreed table does not know (words put together again once the invisible hyphens were out), and what became of them"""
import pickle,collections,sys
G='/home/claude/gen/'; V=sys.argv[1]
for l in sys.argv[2:]:
    M=pickle.load(open(f'{G}base/M_{l}.pkl','rb')); low=pickle.load(open(f'{G}stats/{l}.pkl','rb'))[0]; W=collections.Counter(); F=collections.defaultdict(collections.Counter)
    for p in ('encyclopedia','news','books','web'):
        for (raw,f,up),n in pickle.load(open(f'{G}{V}/{l}_{p}.pkl','rb'))['RW'].items():
            if raw: W[raw]+=n; F[raw][f]+=n
    new=[(n,w) for w,n in W.items() if w not in M]; new.sort(reverse=True)
    print(l,'word forms',len(W),'uses',sum(W.values()),'| not in the table',len(new),'uses',sum(n for n,w in new),'| with 5 uses or more',sum(n>=5 for n,w in new)); print('  ',' '.join(f'{w}({n}):{F[w].most_common(1)[0][0]}' for n,w in new[:60]))
    d=[(low[w]-W[w],w,low[w],W[w]) for w in low if low[w]-W.get(w,0)>=60 and W.get(w,0)<.8*low[w]]; d.sort(reverse=True); print('   lost most (counted before, now part of a longer word)',len(d),' '.join(f'{w}:{a}>{b}' for x,w,a,b in d[:60]))
