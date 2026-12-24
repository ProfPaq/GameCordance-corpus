# English, French, German general corpus, seventh build: lines in another language taken out, repeated and templated text taken out (boiler.py), flagged pairs counted as one word, then in one pass the counts
# per chunk (20 and 200 chunks), neighbour pairs and example sentences.
import gzip,json,random,collections,pickle,sys,re,os
sys.path.insert(0,'/home/claude/gen/src')
import pyarrow.parquet as pq, simplemma
from boiler import find_repeats,find_runs,strip3
R='/home/claude/gen/raw3/'; G='/home/claude/gen/v7/'; G3='/home/claude/gen/v3/'; TARGET=int(os.environ.get('TARGET',20_000_000)); NEX=2
lang,part=sys.argv[1],sys.argv[2]
L=r"[^\W\d_]"
TOK={'en':re.compile(rf"{L}+(?:['’]{L}+)?"),
     'fr':re.compile(rf"(?:\b(?:[cdjlmnst]|qu|jusqu|lorsqu|puisqu|quoiqu)['’])|{L}+(?:-{L}+)*"),
     'de':re.compile(rf"{L}+(?:-{L}+)*")}[lang]
SENT=re.compile(r'(?<=[.!?…])\s+|\n+')
def wiki():
    t=pq.read_table(R+f'wiki_{lang}.parquet',columns=['title','text']); ti=t.column('title').to_pylist(); rows=t.column('text').to_pylist()
    idx=list(range(len(rows))); random.shuffle(idx)
    for i in idx: yield (f'wiki_{lang}.parquet row {i}','Wikipedia: '+ti[i],True),rows[i][:5000]
OTHER={'fr':{'de','at','uk','us'},'en':{'de','at','fr'},'de':{'fr','uk','us'}}[lang]; CAP=500   # news: no site from another language's country; at most CAP documents per site
def site(u):
    u=u or ''; return u.split('/')[2] if u.count('/')>2 else u
def news():
    rows=[]
    if lang=='fr':
        with gzip.open(R+'news_fr.jsonl.gz','rt',encoding='utf8') as g:
            for k,l in enumerate(g):
                r=json.loads(l); t=r.get('maintext') or ''
                if r.get('fasttext_language')=='fr' and len(t)>300: rows.append((('news_fr.jsonl.gz line %d'%k,'',False),t,site(r.get('url'))))
    else:
        tb=pq.read_table(R+f'news_{lang}.parquet',columns=['maintext','url'])
        rows=[((f'news_{lang}.parquet row {k}','',False),t,site(u)) for k,(t,u) in enumerate(zip(tb.column('maintext').to_pylist(),tb.column('url').to_pylist())) if t and len(t)>300]
    rows=[r for r in rows if r[2].rsplit('.',1)[-1] not in OTHER]
    idx=list(range(len(rows))); random.shuffle(idx); seen_site=collections.Counter()
    for i in idx:
        seen_site[rows[i][2]]+=1
        if seen_site[rows[i][2]]<=CAP: yield rows[i][0],rows[i][1][:8000]
def books():
    p=pq.ParquetFile(R+f'books_{lang}.parquet'); gs=list(range(p.metadata.num_row_groups)); random.shuffle(gs)
    for g in gs:
        t=p.read_row_group(g,columns=['id','text']); ids=t.column('id').to_pylist(); rows=t.column('text').to_pylist()
        idx=list(range(len(rows))); random.shuffle(idx)
        for i in idx:
            x=rows[i]; a=int(len(x)*.05); b=min(a+120000,int(len(x)*.85))
            if b-a>5000: yield (f'books_{lang}.parquet row group {g} row {i}','Project Gutenberg: %s'%ids[i],True),x[a:b]
def web():
    with gzip.open(R+f'web_{lang}.gz','rt',encoding='utf8') as g: lines=g.read().split('\n')
    m=(len(lines)+999)//1000; idx=list(range(m)); random.shuffle(idx)
    for i in idx: yield (f'web_{lang}.gz lines {i*1000}-{i*1000+999}','',False),'\n'.join(lines[i*1000:i*1000+1000])
gen={'encyclopedia':wiki,'news':news,'books':books,'web':web}[part]
MINLEN=25 if part=='books' else 1   # short repeated lines are kept in books only (dialogue)
rep=find_repeats(gen,MINLEN,per_doc=part!='web'); stat=[0,0,0,0,0,0,0]
sh=find_runs(gen,int(1.3*pickle.load(open(f'{G3}{lang}_{part}.pkl','rb'))['nd'])); print(lang,part,'repeated lines',len(rep),'repeated runs',len(sh),flush=True)
F=pickle.load(open(f'/home/claude/gen/pairs_{lang}.pkl','rb'))|pickle.load(open(f'/home/claude/gen/pairs2_{lang}.pkl','rb'))|pickle.load(open(f'/home/claude/gen/pairs3_{lang}.pkl','rb')); FL={a for a,b in F}; vl=[]; fused=set(); lemc={}
def LM(i):
    l=lemc.get(i)
    if l is None:
        l=simplemma.lemmatize(vl[i],lang=lang); l=lemc[i]=l if lang=='de' else l.lower()
    return l
vid={}; c20=[collections.Counter() for _ in range(20)]; s20=[0]*20; seen=[set() for _ in range(200)]; s200=[0]*200
bg=collections.Counter(); exc=collections.Counter(); ex=collections.defaultdict(list); ent=[]; n=0; nd=0
random.seed(1223)
for ref,d in gen():
    d=strip3(d,rep,MINLEN,sh,stat,lang); c=c20[nd%20]; dset=seen[nd%200]; k0=n
    for sn,s in enumerate(SENT.split(d)):
        if not s: continue
        sl=s if lang=='de' else s.lower()
        pe=0; raw=[]; adj=[]
        for m in TOK.finditer(sl):
            w=m.group().replace('’',"'"); i=vid.get(w)
            if i is None: i=vid[w]=len(vid); vl.append(w)
            st=m.start(); adj.append(bool(raw) and (st==pe or sl[pe:st].isspace())); raw.append(i); pe=m.end()
        if len(raw)>1:
            un=[LM(i) for i in raw]
            if any(u in FL for u in un):
                ch=True
                while ch:
                    ch=False; j=0; nu=[]; ni=[]; na=[]; m=len(un)
                    while j<m:
                        if j+1<m and adj[j+1] and un[j] in FL and (un[j],un[j+1]) in F:
                            w=un[j]+' '+un[j+1]; i=vid.get(w)
                            if i is None: i=vid[w]=len(vid); vl.append(w)
                            fused.add(i); nu.append(w); ni.append(i); na.append(adj[j]); j+=2; ch=True
                        else: nu.append(un[j]); ni.append(raw[j]); na.append(adj[j]); j+=1
                    un,raw,adj=nu,ni,na
        ids=raw
        for j in range(1,len(ids)):
            if adj[j]: bg[ids[j-1]<<22|ids[j]]+=1
        c.update(ids); dset.update(ids); n+=len(ids)
        if ids and 40<=len(s)<=240:
            need=[i for i in set(ids) if exc[i]<NEX]
            if need:
                ent.append((ref[0],sn,ref[1],' '.join(s.split()) if ref[2] else ''))
                for i in need: ex[i].append(len(ent)-1); exc[i]+=1
    s20[nd%20]+=n-k0; s200[nd%200]+=n-k0; nd+=1
    if n>=TARGET: break
voc=[None]*len(vid)
for k,i in vid.items(): voc[i]=k
uni=collections.Counter()
for c in c20: uni.update(c)
lem={}
for i,v in uni.items():
    if i in fused: lem[i]=voc[i]
    elif v>=5:
        l=simplemma.lemmatize(voc[i],lang=lang); lem[i]=l if lang=='de' else l.lower()
U=collections.Counter(); T20=collections.defaultdict(lambda:[0]*20); P200=collections.Counter(); B=collections.Counter(); E=collections.defaultdict(list)
for j,c in enumerate(c20):
    for i,v in c.items():
        if i in lem: T20[lem[i]][j]+=v; U[lem[i]]+=v
for s in seen: P200.update({lem[i] for i in s if i in lem})
M=(1<<22)-1
for k,v in bg.items():
    a=lem.get(k>>22); b=lem.get(k&M)
    if a is not None and b is not None: B[(a,b)]+=v
B={k:v for k,v in B.items() if v>=2}
for i in sorted(ex,key=lambda i:-uni[i]):
    if i in lem and len(E[lem[i]])<NEX: E[lem[i]]+=[ent[j] for j in ex[i]][:NEX-len(E[lem[i]])]
pickle.dump(dict(U=dict(U),T20=dict(T20),P200=dict(P200),s20=s20,s200=s200,B=B,E=dict(E),n=n,nd=nd,stat=stat,fused=sorted(voc[i] for i in fused)),open(f'{G}{lang}_{part}.pkl','wb'))
print('DONE',lang,part,'docs',nd,'tokens',n,'lines removed',stat[0],'+',stat[3],'share of characters %.2f + %.2f %%'%(100*stat[1]/max(1,stat[2]),100*stat[4]/max(1,stat[2])),'other language',stat[5],'%.2f %%'%(100*stat[6]/max(1,stat[2])),flush=True)
