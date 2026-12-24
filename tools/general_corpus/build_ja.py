# Japanese general corpus, ninth build (words counted as tools/keyness/freq.py counts game text: katakana runs joined, numbers left out): lines not in Japanese taken out, repeated text taken out (boiler.py), flagged pairs counted as one word, then in one pass the counts per chunk
# (20 chunks of about 1 million words, 200 of about 100,000), neighbour pairs and example sentences.
import gzip,json,random,collections,pickle,sys,os,re,unicodedata
sys.path.insert(0,'/home/claude/gen/src')
import pyarrow.parquet as pq
from fugashi import Tagger
from boiler import find_repeats,strip3
RAW='/home/claude/gen/raw/'; G='/home/claude/gen/v9/'; TARGET=int(os.environ.get('TARGET',20_000_000)); NEX=2
T=Tagger(); part=sys.argv[1]
def docs_wiki():
    t=pq.read_table(RAW+'wiki.parquet',columns=['title','text']); ti=t.column('title').to_pylist(); rows=t.column('text').to_pylist()
    idx=list(range(len(rows))); random.shuffle(idx)
    for i in idx: yield ('wiki.parquet row %d'%i,'Wikipedia: '+ti[i],True),rows[i][:5000]
CAP=int(os.environ.get('CAP',500))   # news: at most CAP documents per site
def site(u):
    u=u or ''; return u.split('/')[2] if u.count('/')>2 else u
NEWS=None
def docs_news():
    # hotchpotch/multilingual_cc_news, ja, all nine files (raw/jn0..jn8.parquet). Rows are chosen from the addresses first
    # (shuffled, at most CAP per site), then only the chosen texts are read.
    global NEWS
    if NEWS is None:
        allr=[]
        for i in range(9):
            for k,u in enumerate(pq.ParquetFile(RAW+f'jn{i}.parquet').read(columns=['url']).column('url').to_pylist()): allr.append((i,k,site(u)))
        random.seed(1223); random.shuffle(allr); seen_site=collections.Counter(); pick=collections.defaultdict(dict)
        for o,(i,k,st) in enumerate(allr):
            seen_site[st]+=1
            if seen_site[st]<=CAP: pick[i][k]=o
        NEWS=[]
        for i in range(9):
            p=pq.ParquetFile(RAW+f'jn{i}.parquet'); base=0
            for g in range(p.metadata.num_row_groups):
                m=p.metadata.row_group(g).num_rows; want=[k for k in range(base,base+m) if k in pick[i]]
                if want:
                    col=p.read_row_group(g,columns=['maintext']).column('maintext').to_pylist()
                    for k in want:
                        t=col[k-base]
                        if t and len(t)>300: NEWS.append((pick[i][k],('jn%d.parquet row %d'%(i,k),'',False),'\n'.join(l for l in t.split('\n') if len(l)>=25 and '。' in l)[:8000]))
                base+=m
        NEWS.sort()
    for o,ref,t in NEWS: yield ref,t
def docs_books():
    rows=[]
    with gzip.open(RAW+'aozora.jsonl.gz','rt',encoding='utf8') as g:
        for ln,line in enumerate(g):
            r=json.loads(line); m=r['meta']
            if m.get('文字遣い種別')=='新字新仮名' and len(r['text'])>2000:
                rows.append((('aozora.jsonl.gz line %d'%ln,'Aozora Bunko: %s%s, %s'%(m.get('姓') or '',m.get('名') or '',m.get('作品名') or ''),m.get('作品著作権フラグ')=='なし'),r['text'][1000:21000]))
    idx=list(range(len(rows))); random.shuffle(idx)
    for i in idx: yield rows[i]
def docs_web():
    p=pq.ParquetFile(RAW+'web.parquet'); gs=list(range(p.metadata.num_row_groups)); random.shuffle(gs)
    for g in gs[:4000]: yield ('web.parquet row group %d'%g,'',False),''.join(p.read_row_group(g,columns=['text']).column('text').to_pylist())
gen={'encyclopedia':docs_wiki,'news':docs_news,'books':docs_books,'web':docs_web}[part]
MINLEN=1 if part=='encyclopedia' else 15
rep=find_repeats(gen,MINLEN,per_doc=part!='web'); stat=[0,0,0,0,0,0,0]; print(part,'repeated lines',len(rep),flush=True)
SKIP=('補助記号','空白','記号'); END=set('。！？!?'); KATA=re.compile(r'[\u30A0-\u30FF]+'); NUM=re.compile(r'[\d０-９.,]+')
vid={}; c20=[collections.Counter() for _ in range(20)]; s20=[0]*20; seen=[set() for _ in range(200)]; s200=[0]*200
bg=collections.Counter(); exc=collections.Counter(); ex=collections.defaultdict(list); ent=[]; n=0; nd=0
def close(ref,sn,ids,surf):
    s=''.join(surf)
    if 15<=len(s)<=120:
        need=[i for i in set(ids) if exc[i]<NEX]
        if need:
            ent.append((ref[0],sn,ref[1],s if ref[2] else ''))
            for i in need: ex[i].append(len(ent)-1); exc[i]+=1
F=pickle.load(open('/home/claude/gen/pairs_ja.pkl','rb'))|pickle.load(open('/home/claude/gen/pairs2_ja.pkl','rb'))|pickle.load(open('/home/claude/gen/pairs3_ja.pkl','rb'))|pickle.load(open('/home/claude/gen/pairs4_ja.pkl','rb'))|(pickle.load(open('/home/claude/gen/pairs5_ja.pkl','rb')) if os.path.exists('/home/claude/gen/pairs5_ja.pkl') else set()); FL={a for a,b in F}; vl=[]; fused=set()
def flush(seg,c,dset,ids):
    global n
    if len(seg)>1:
        un=[vl[i] for i in seg]
        if any(u in FL for u in un):
            ch=True
            while ch:
                ch=False; j=0; nu=[]; m=len(un)
                while j<m:
                    if j+1<m and un[j] in FL and (un[j],un[j+1]) in F:
                        kk=(un[j][0]+un[j+1][0],'連語')
                        if kk not in vid: vid[kk]=len(vid); vl.append(kk)
                        fused.add(vid[kk]); nu.append(kk); j+=2; ch=True
                    else: nu.append(un[j]); j+=1
                un=nu
            seg[:]=[vid[u] for u in un]
    prev=-1
    for i in seg:
        c[i]+=1; n+=1; dset.add(i)
        if prev>=0: bg[prev<<22|i]+=1
        prev=i; ids.append(i)
    del seg[:]
random.seed(1223)
for ref,d in gen():
    d=strip3(d,rep,MINLEN,None,stat,'ja'); sn=0; c=c20[nd%20]; k0=n; dset=seen[nd%200]
    for line in d.split('\n'):
        line=line.strip()
        if not line: continue
        ids=[]; surf=[]; seg=[]; ws=list(T(line)); x=0; nw=len(ws)
        while x<nw:
            w=ws[x]; f=w.feature
            if KATA.fullmatch(w.surface):
                y=x+1
                while y<nw and KATA.fullmatch(ws[y].surface) and not ws[y].white_space: y+=1
                if y-x>1:                                   # a run of katakana is one word, as in freq.py --compounds katakana
                    sf=''.join(t.surface for t in ws[x:y]); k=(unicodedata.normalize('NFKC',sf),'複合'); i=vid.get(k)
                    if i is None: i=vid[k]=len(vid); vl.append(k)
                    seg.append(i); surf.append(sf); x=y; continue
            x+=1
            if f.pos1 in SKIP:
                flush(seg,c,dset,ids); surf.append(w.surface)
                if w.surface in END:
                    close(ref,sn,ids,surf); sn+=1; ids=[]; surf=[]
                continue
            lm=(f.lemma or w.surface).split('-')[0]
            if NUM.fullmatch(lm):                           # numbers are not counted, as in freq.py
                flush(seg,c,dset,ids); surf.append(w.surface); continue
            k=(lm,f.pos1); i=vid.get(k)
            if i is None: i=vid[k]=len(vid); vl.append(k)
            seg.append(i); surf.append(w.surface)
        flush(seg,c,dset,ids)
        if surf: close(ref,sn,ids,surf); sn+=1
    s20[nd%20]+=n-k0; s200[nd%200]+=n-k0; nd+=1
    if nd%2000==0: print(part,nd,n,flush=True)
    if n>=TARGET: break
voc=[None]*len(vid)
for k,i in vid.items(): voc[i]=k
uni=collections.Counter()
for c in c20: uni.update(c)
p200=collections.Counter()
for s in seen: p200.update(s)
T20={voc[i]:[c[i] for c in c20] for i,v in uni.items() if v>=5}
P200={voc[i]:p200[i] for i,v in uni.items() if v>=5}
U={voc[i]:v for i,v in uni.items()}
B={(voc[k>>22],voc[k&((1<<22)-1)]):v for k,v in bg.items() if v>=2}
E={voc[i]:[ent[j] for j in v] for i,v in ex.items() if uni[i]>=5}
pickle.dump(dict(U=U,T20=T20,P200=P200,s20=s20,s200=s200,B=B,E=E,n=n,nd=nd,stat=stat,fused=sorted(voc[i] for i in fused)),open(f'{G}ja_{part}.pkl','wb'))
print('DONE ja',part,'docs',nd,'tokens',n,'lines removed',stat[0],'share of characters %.2f %%'%(100*stat[1]/max(1,stat[2])),'other language',stat[5],'%.2f %%'%(100*stat[6]/max(1,stat[2])),flush=True)
