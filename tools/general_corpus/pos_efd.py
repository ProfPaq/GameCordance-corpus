# Function words by part of speech: tag a sample of each source with spaCy, give every lemma its majority tag class.
import gzip,json,collections,pickle,sys,itertools,random
import pyarrow.parquet as pq, spacy
R='/home/claude/gen/raw3/'; G='/home/claude/gen/'; lang=sys.argv[1]; random.seed(7)
FUNC={'ADP','AUX','CCONJ','SCONJ','DET','PRON','PART','INTJ'}
def sample():
    t=pq.ParquetFile(R+f'wiki_{lang}.parquet').read_row_group(0,columns=['text']).column('text').to_pylist()
    yield from (x[:3000] for x in random.sample(t,900))
    if lang=='fr':
        with gzip.open(R+'news_fr.jsonl.gz','rt',encoding='utf8') as g:
            for l in itertools.islice(g,0,60000,60): yield (json.loads(l).get('maintext') or '')[:3000]
    else:
        t=pq.ParquetFile(R+f'news_{lang}.parquet').read_row_group(0,columns=['maintext']).column('maintext').to_pylist()
        yield from ((x or '')[:3000] for x in random.sample(t,min(1000,len(t))))
    t=pq.ParquetFile(R+f'books_{lang}.parquet').read_row_group(0,columns=['text']).column('text').to_pylist()
    for x in t[:300]:
        a=len(x)//3; yield x[a:a+9000]
    with gzip.open(R+f'web_{lang}.gz','rt',encoding='utf8') as g:
        buf=[]
        for i,l in enumerate(g):
            if i%40<3 and len(l)>80: buf.append(l[:1500])
            if len(buf)>=2500: break
    yield from buf
nlp=spacy.load({'en':'en_core_web_sm','fr':'fr_core_news_sm','de':'de_core_news_sm'}[lang],exclude=['parser','ner','lemmatizer'])
pos=collections.defaultdict(collections.Counter); n=0
for doc in nlp.pipe(sample(),batch_size=64):
    for t in doc:
        if t.is_alpha or "'" in t.text or '-' in t.text:
            w=t.text if lang=='de' else t.text.lower()
            pos[w.replace('’',"'")][t.pos_]+=1; n+=1
lem={}
for p in ('encyclopedia','news','books','web'): lem.update(pickle.load(open(f'{G}{lang}_{p}.pkl','rb'))[3])
agg=collections.defaultdict(collections.Counter)
for w,c in pos.items():
    l=lem.get(w) or lem.get(w.lower())
    if l is None and lang=='fr' and w.endswith("'"): l=w
    if l: agg[l].update(c)
func={l for l,c in agg.items() if sum(v for k,v in c.items() if k in FUNC)>=0.5*sum(c.values())}
if lang=='fr': func|={x+"'" for x in ('c','d','j','l','m','n','s','t','qu','jusqu','lorsqu','puisqu','quoiqu')}
pickle.dump(func,open(f'{G}{lang}_func.pkl','wb'))
print(lang,'tagged tokens',n,'lemmas seen',len(agg),'function lemmas',len(func)); print(' '.join(sorted(func,key=lambda l:-sum(agg[l].values()))[:70]))
