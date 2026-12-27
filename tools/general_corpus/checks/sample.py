"""Random sentences of the general corpus with a spelling the neighbour rules decide: python3 sample.py <lang> <n> <seed> [form ...]
Equal numbers from the four sources, one sentence a document. Prints: number, form -> dictionary form, the words around it."""
import sys,gzip,json,random
sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness')
import sentence_forms as SF, twoforms as TF
lang,N,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); only=set(sys.argv[4:])
R=SF.Reader(lang); two=only or TF.FORMS[lang]; rnd=random.Random(seed); out=[]
for part in ('encyclopedia','news','books','web'):
    res=[]; k=0
    for di,line in enumerate(gzip.open(f'/home/claude/gen/clean/{lang}_{part}.jsonl.gz','rt',encoding='utf8')):
        d=json.loads(line); ss=d['s']; c=[]
        if part in('books','web'): ss=rnd.sample(ss,min(len(ss),60 if not only else 400))
        for s in ss:
            if len(s)>600: s=s[:600]
            l=s.lower()
            if only and not any(x in l for x in only): continue
            for f,a,b,raw,up,how in R.read(s):
                if raw in two: c.append((raw,f,how,s,a,b))
        if not c: continue
        x=rnd.choice(c); k+=1
        if len(res)<N//4: res.append(x)
        else:
            j=rnd.randrange(k)
            if j<N//4: res[j]=x
    out+=[(part,)+x for x in res]
rnd.shuffle(out)
for i,(p,raw,f,how,s,a,b) in enumerate(out,1):
    print(f"{i} {raw}→{f}{'' if how=='two' else ' (usual)'} | {s[max(0,a-70):a].strip()} [{s[a:b]}] {s[b:b+60].strip()}".replace('\n',' '))
