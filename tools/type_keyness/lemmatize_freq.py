import csv, os, sys, simplemma, collections, json
NAMES={l:set() for l in ('en','fr','de')}
LID={'9':'en','5':'fr','6':'de'}
for r in csv.DictReader(open('/home/claude/pokeapi/data/v2/csv/pokemon_species_names.csv',encoding='utf-8')):
    l=LID.get(r['local_language_id'])
    if l: NAMES[l].add(r['name'].lower())
FIX={'en':{'singing':'sing','leaves':'leaf','unguarded':'unguarded','drenched':'drench','attached':'attach','minigears':'minigear','eaves':'eaves','guarded':'guard','singed':'singe','attaches':'attach','drenches':'drench','guarding':'guard'},'de':{'urzeitlichen':'urzeitlich','urzeitliche':'urzeitlich','urzeitlicher':'urzeitlich','jene':'jener','jenen':'jener','jenem':'jener','jenes':'jener','dehn':'dehnen','dehnen':'dehnen','dehnt':'dehnen','jener':'jener'}}
cache={}
def lem(w,l,cap):
    if w in NAMES[l]: return w
    if l in ('de','en') and w.endswith('s') and w[:-1] in NAMES[l]: return w[:-1]
    if w in FIX.get(l,{}): return FIX[l][w]
    k=(w,l,cap)
    if k not in cache:
        src=w.capitalize() if (l=='de' and cap) else w
        r=simplemma.lemmatize(src,lang=l).lower()
        if l=='de' and r in ('jen','dehn'): r={'jen':'jener','dehn':'dehnen'}[r]
        if l in ('de','fr') and r==w and VOCAB.get(l):
            for suf in (('en','em','er','es') if l=='de' else ('es','s')):
                st=w[:-len(suf)]
                if w.endswith(suf) and len(st)>=4 and VOCAB[l].get(st,0)>=max(3,0.1*VOCAB[l].get(w,0)):
                    r=st; break
            if l=='de' and r==w:
                for suf,rep in (('et','en'),('t','en')):
                    if w.endswith(suf) and (w[:-len(suf)]+rep) in VOCAB[l]: r=w[:-len(suf)]+rep; break
        cache[k]=r
    return cache[k]
VOCAB={}
def load_vocab():
    import glob
    for l in ('de','fr'):
        v=collections.Counter()
        for p in glob.glob(f'freq/*/{l}.tsv'):
            for r in csv.DictReader(open(p,encoding='utf-8'),delimiter='\t'): v[r['word']]+=int(r['freq'])
        VOCAB[l]=v
load_vocab()
def convert(src,dst,l):
    rows=list(csv.DictReader(open(src,encoding='utf-8'),delimiter='\t'))
    agg={}
    for r in rows:
        cap=float(r['cap_share'] or 0)>=0.5
        L=lem(r['word'],l,cap)
        a=agg.setdefault(L,{'word':L,'pos':'','proper':r['proper'],'freq':0,'texts':0,'cap_share':0.0,'_w':0})
        f=int(r['freq']); a['freq']+=f; a['texts']=max(a['texts'],int(r['texts']))
        a['cap_share']+=float(r['cap_share'] or 0)*f; a['_w']+=f
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    with open(dst,'w',encoding='utf-8',newline='') as fh:
        w=csv.writer(fh,delimiter='\t',lineterminator='\n'); w.writerow(['word','pos','proper','freq','texts','cap_share'])
        for a in sorted(agg.values(),key=lambda a:-a['freq']):
            w.writerow([a['word'],'',a['proper'],a['freq'],a['texts'],round(a['cap_share']/max(1,a['_w']),2)])
MERGE_JA={'詰め':'爪','略':'ほぼ','梁':'針','釜':'鎌','枉げて':'曲げる','玉玉':'タマタマ'}
def convert_ja(src,dst):
    rows=list(csv.DictReader(open(src,encoding='utf-8'),delimiter='\t'))
    agg={}
    for r in rows:
        w=MERGE_JA.get(r['word'],r['word'])
        a=agg.setdefault(w,dict(r,word=w,freq=0,texts=0))
        a['freq']+=int(r['freq']); a['texts']=max(int(a['texts']),int(r['texts']))
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    with open(dst,'w',encoding='utf-8',newline='') as fh:
        w=csv.writer(fh,delimiter='\t',lineterminator='\n'); w.writerow(['word','pos','proper','freq','texts','cap_share'])
        for a in sorted(agg.values(),key=lambda a:-a['freq']): w.writerow([a['word'],a['pos'],a['proper'],a['freq'],a['texts'],a['cap_share']])
if __name__=='__main__':
 for base,out in [('freq','freq_lem'),('freq_types','freq_types_lem')]:
  for g in os.listdir(base):
        for l in ('en','fr','de'):
            p=f'{base}/{g}/{l}.tsv'
            if os.path.exists(p): convert(p,f'{out}/{g}/{l}.tsv',l)
        p=f'{base}/{g}/ja.tsv'
        if os.path.exists(p): convert_ja(p,f'{out}/{g}/ja.tsv')

