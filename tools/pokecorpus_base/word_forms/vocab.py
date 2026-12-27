import sys, gzip, pickle, collections, csv
sys.path.insert(0,'.'); from lex import *
from HanTa import HanoverTagger as ht
T=ht.HanoverTagger('morphmodel_ger.pgz')
base=sys.argv[2]; LL=sys.argv[1]
import os
V=collections.Counter(); CAP=collections.Counter(); FORM={}
for f in os.listdir(base+'/tok'):
    if not f.endswith('.pkl.gz'): continue
    tok=pickle.load(gzip.open(f'{base}/tok/{f}')); fm=pickle.load(gzip.open(f'{base}/forms/{LL}/{f}'))
    for u,r in tok.items():
        if LL not in r or u not in fm: continue
        for (s,raw,pos,fl),l in zip(r[LL], fm[u][0]):
            if pos: continue
            V[raw]+=1; CAP[raw]+=fl&1; FORM.setdefault(raw,collections.Counter())[l]+=1
pickle.dump((V,CAP,FORM), open(f'{LL}_forms.pkl','wb'))
print(len(V))
