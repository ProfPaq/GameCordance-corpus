import pickle,collections,sys,random,csv
sys.path.insert(0,'/home/claude/gen/src'); from importlib import util
G='/home/claude/gen/'; L=sys.argv[1]; nsam=int(sys.argv[2]); only=sys.argv[3:]
src=open(G+'src/mirror_trial.py',encoding='utf8').read(); a=src.index("P={"); b=src.index("AL={"); exec(src[a:b])
FW=collections.defaultdict(set)
for r in csv.DictReader(open('/home/claude/gamecordance-corpus/tools/keyness/function_words.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE): FW[r['language']].add(r['word'])
LE=pickle.load(open('/home/claude/base/variants/lefff.pkl','rb'))
N,occ=pickle.load(open(f'{G}mir/{L}.pkl','rb')); W=P[L]
VERBISH={'為る','出来る'}
def kind(x,lst,toks=None):
    if x=='ja':
        ps=[k for (sf,raw,k,f),j in lst if f not in FW['ja'] or f in VERBISH]
        if '動詞' in ps: return 'verb'
        if any(p in('名詞','複合') for p in ps): return 'noun'
    if x=='de':
        for (sf,raw,k,f),j in lst:
            if f in FW['de'] or not f: continue
            if k=='1' and j>0: return 'noun'
            if k=='0' and f.endswith('n'): return 'verb'
    if x=='fr':
        for (sf,raw,k,f),j in lst:
            if f in FW['fr'] or not f: continue
            ks={y for y,l,t in LE.get(raw,())}
            if 'v' in ks and not ks&{'nc','adj'}: return 'verb'
            if 'nc' in ks and 'v' not in ks: return 'noun'
    return None
res=collections.defaultdict(collections.Counter); S=collections.defaultdict(list)
for w,g,u,i,text,ln,has in occ:
    a,ka,fa,b,kb,fb=W[w]; V={}; how={}
    for x,lst in ln.items():
        va=vb=0
        for (sf,raw,k,f),j in lst:
            if not f or f in FW[x]: continue
            na,nb=N.get((w,'A',x),{}).get(f,0),N.get((w,'B',x),{}).get(f,0); ta,tb=sum(N.get((w,'A',x),{}).values()) or 1,sum(N.get((w,'B',x),{}).values()) or 1
            pa,pb=na/ta,nb/tb
            if na>=2 and pa>=3*pb: va+=pa
            elif nb>=2 and pb>=3*pa: vb+=pb
        if va!=vb: V[x]='A' if va>vb else 'B'; how[x]='m'; continue
        if ka and kb and ka!=kb and lst:
            k=kind(x,lst)
            if k==ka: V[x]='A'; how[x]='k'
            elif k==kb: V[x]='B'; how[x]='k'
    c=collections.Counter(V.values()); n=sum(has.values())
    d='none' if not c else 'one' if sum(c.values())==1 else 'agree' if len(c)==1 else ('two to one' if abs(c['A']-c['B'])>=1 else 'split')
    m='A' if c['A']>c['B'] else 'B' if c['B']>c['A'] else '-'
    res[w][d,m]+=1; res[w]['n']+=1; S[w].append((d,m,V,' '.join(text[max(0,i-9):i])+' ['+text[i]+'] '+' '.join(text[i+1:i+8]),{x:[y[0][0] for y in l] for x,l in ln.items()}))
for w in W:
    r=res[w]; n=r['n']; 
    if not n: continue
    two=sum(v for k,v in r.items() if k!='n' and k[0]=='agree'); t21=sum(v for k,v in r.items() if k!='n' and k[0]=='two to one'); one=sum(v for k,v in r.items() if k!='n' and k[0]=='one')
    print(f"{w} ({n}): two or more agree {100*two//n} %, two against one {100*t21//n} %, one language only {100*one//n} %, nothing or split {100*(n-two-t21-one)//n} % | counts under {W[w][0]} now; translations say {W[w][3]} for {100*(r['agree','B']+r['two to one','B'])//max(two+t21,1)} % of the decided")
rnd=random.Random(5)
for w in only:
    seen=set(); pool=[]
    for x in S[w]:
        if x[0] in('agree','two to one') and x[3] not in seen: seen.add(x[3]); pool.append(x)
    print(f'== {w}: {W[w][0]} (A) or {W[w][3]} (B); {len(pool)} different decided lines')
    for k,(d,m,V,t,l) in enumerate(rnd.sample(pool,min(nsam,len(pool))),1): print(k,m,'!' if d!='agree' else '',t[-105:],'|',' / '.join(x+':'+' '.join(y) for x,y in l.items() if y)[:80])
