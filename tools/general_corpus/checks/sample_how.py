"""Random lines where the reader used one of its own rules: python3 sample_how.py <lang> <n> <seed> <how>"""
import sys,gzip,json,random
sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness'); import sentence_forms as SF
lang,N,seed,how=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; R=SF.Reader(lang); rnd=random.Random(seed); out=[]
for part in ('encyclopedia','news','books','web'):
    k=0; res=[]
    for di,line in enumerate(gzip.open(f'/home/claude/gen/clean/{lang}_{part}.jsonl.gz','rt',encoding='utf8')):
        if part in ('encyclopedia','news') and rnd.random()>.25: continue
        if di>40000: break
        ss=json.loads(line)['s']
        for s in (rnd.sample(ss,min(len(ss),400)) if len(ss)>400 else ss):
            if len(s)>900: continue
            for f,a,b,raw,up,h in R.read(s):
                if h!=how: continue
                k+=1; x=(f,s[max(0,a-38):a],s[a:b],s[b:b+30])
                if len(res)<N//4: res.append(x)
                elif rnd.randrange(k)<N//4: res[rnd.randrange(N//4)]=x
    out+=res
for i,(f,a,w,b) in enumerate(out,1): print(i,f,'|',(a+'['+w+']'+b).replace('\n',' '))
