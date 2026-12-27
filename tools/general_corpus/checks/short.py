"""Short lines for a list of spellings: python3 short.py <lang> <lines per word> <seed> word ... (equal numbers from the four sources)"""
import sys,gzip,json,random,re,collections
lang,N,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); W=sys.argv[4:]; rnd=random.Random(seed)
rx=re.compile(r'(?<![^\W\d_])('+'|'.join(W)+r')(?![^\W\d_])',re.I); res={w:[] for w in W}; cnt=collections.Counter()
for part in ('encyclopedia','news','books','web'):
    k=collections.Counter(); r={w:[] for w in W}
    for di,line in enumerate(gzip.open(f'/home/claude/gen/clean/{lang}_{part}.jsonl.gz','rt',encoding='utf8')):
        got=set()
        for s in json.loads(line)['s']:
            for m in rx.finditer(s):
                w=m.group().lower()
                if w not in r: continue
                cnt[w]+=1
                if (w,di) in got and part in('encyclopedia','news'): continue
                got.add((w,di)); k[w]+=1; x=(s[max(0,m.start()-42):m.start()],m.group(),s[m.end():m.end()+34])
                if len(r[w])<N//4: r[w].append(x)
                else:
                    j=rnd.randrange(k[w])
                    if j<N//4: r[w][j]=x
    for w in W: res[w]+=r[w]
for w in W:
    print(f'== {w} ({cnt[w]})'); rnd.shuffle(res[w])
    for i,(a,b,c) in enumerate(res[w],1): print(i,(a+'['+b+']'+c).replace('\n',' '))
