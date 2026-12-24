# English, French, German general corpus, tenth build: dictionary forms from tools/keyness/forms.py, the module shared with the type keyness builders; lines in another language taken out, repeated and templated text taken out (boiler.py), flagged pairs counted as one word, then in one pass the counts
# per chunk (20 and 200 chunks), neighbour pairs and example sentences.
import gzip,json,random,collections,pickle,sys,re,os
sys.path.insert(0,'/home/claude/gen/src')
import pyarrow.parquet as pq, simplemma
from boiler import find_repeats,find_runs,strip3
R='/home/claude/gen/raw3/'; G='/home/claude/gen/v10/'; G3='/home/claude/gen/v3/'; TARGET=int(os.environ.get('TARGET',20_000_000)); NEX=2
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
sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness')
import forms
low,capc=pickle.load(open(f'/home/claude/gen/stats/{lang}.pkl','rb'))          # stats_efd.py: uses and capitals per word form, all four sources
FORMS=forms.Forms(lang,cap_share={w:capc.get(w,0)/c for w,c in low.items()},vocab=low)
WRE=forms.word_re(lang); LEM=FORMS.lemma
def relem(x): return ' '.join((LEM(p.lower()) or p.lower()) for p in x.split(' '))
F=set()
for name in ('pairs','pairs2','pairs3'):                                         # pairs of earlier builds, put under the new forms
    F|={(relem(a),relem(b)) for a,b in pickle.load(open(f'/home/claude/gen/{name}_{lang}.pkl','rb'))}
if os.path.exists(f'/home/claude/gen/pairs7_{lang}.pkl'): F|=pickle.load(open(f'/home/claude/gen/pairs7_{lang}.pkl','rb'))
FL={a for a,b in F}
MINLEN=25 if part=='books' else 1
rep=find_repeats(gen,MINLEN,per_doc=part!='web'); stat=[0,0,0,0,0,0,0]
sh=find_runs(gen,int(1.3*pickle.load(open(f'/home/claude/gen/v3/{lang}_{part}.pkl','rb'))['nd'])); print(lang,part,'repeated lines',len(rep),'repeated runs',len(sh),flush=True)
vid={}; vl=[]; fused=set()
c20=[collections.Counter() for _ in range(20)]; s20=[0]*20; seen=[set() for _ in range(200)]; s200=[0]*200
bg=collections.Counter(); exc=collections.Counter(); ex=collections.defaultdict(list); ent=[]; n=0; nd=0
random.seed(1223)
for ref,d in gen():
    d=strip3(d,rep,MINLEN,sh,stat,lang); c=c20[nd%20]; dset=seen[nd%200]; k0=n
    for sn,s in enumerate(SENT.split(d)):
        if not s: continue
        pe=0; un=[]; adj=[]
        for m in WRE.finditer(s):
            w=LEM(m.group().lower()); st=m.start()
            if w is None: pe=-9; continue
            adj.append(bool(un) and pe>=0 and (st==pe or s[pe:st].isspace() or s[pe:st] in ("'","’"))); un.append(w); pe=m.end()
        if len(un)>1 and any(u in FL for u in un):
            ch=True
            while ch:
                ch=False; j=0; nu=[]; na=[]; m_=len(un)
                while j<m_:
                    if j+1<m_ and adj[j+1] and un[j] in FL and (un[j],un[j+1]) in F:
                        nu.append(un[j]+' '+un[j+1]); na.append(adj[j]); j+=2; ch=True
                    else: nu.append(un[j]); na.append(adj[j]); j+=1
                un,adj=nu,na
        ids=[]
        for u in un:
            i=vid.get(u)
            if i is None:
                i=vid[u]=len(vid); vl.append(u)
                if ' ' in u: fused.add(i)
            ids.append(i)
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
assert len(vid)<1<<22
uni=collections.Counter()
for c in c20: uni.update(c)
keep={i for i,v in uni.items() if v>=5 or i in fused}
p200=collections.Counter()
for s in seen: p200.update(s)
M=(1<<22)-1
pickle.dump(dict(U={vl[i]:uni[i] for i in keep},T20={vl[i]:[c[i] for c in c20] for i in keep},P200={vl[i]:p200[i] for i in keep},s20=s20,s200=s200,
    B={(vl[k>>22],vl[k&M]):v for k,v in bg.items() if v>=2 and (k>>22) in keep and (k&M) in keep},
    E={vl[i]:[ent[j] for j in v][:NEX] for i,v in ex.items() if i in keep},n=n,nd=nd,stat=stat,fused=sorted(vl[i] for i in fused)),open(f'{G}{lang}_{part}.pkl','wb'))
print('DONE',lang,part,'docs',nd,'tokens',n,'lines removed',stat[0],'+',stat[3],'other language',stat[5],flush=True)
