"""assemble2.py <lang>: inputs/word_forms_<lang>.tsv from the second layers (de3/de_final.pkl, en4.py, fr3.py): every word form of
PokéCorpus whose dictionary form is not the one forms.py (with lemmatize.py's GENERAL table) gives."""
import sys,pickle,collections,csv
LANG=sys.argv[1]; sys.argv=['x']; sys.path.insert(0,'/home/claude/base/variants')
import config_path
import latin_fixes as LF
OUT='/home/claude/profpaq/gamecordance-corpus/tools/pokecorpus_base/inputs/word_forms_%s.tsv'%LANG
V,CAP=pickle.load(open(f'{LANG}_vocab.pkl','rb'))[:2]
if LANG=='de':
    import de2; de2.setup((V,CAP)); F=de2.F_
    R=pickle.load(open('de_final.pkl','rb')); fin=lambda w: R.get(w,(None,None))
elif LANG=='fr':
    import fr2,fr3; fr2.setup((V,CAP)); F=fr2.F_
    fin=lambda w: fr3.final(w,CAP[w]>=.5*V[w])
else:
    import en2,en4; en2.setup((V,CAP)); F=en2.F_
    WF=pickle.load(open('en_wf.pkl','rb')); f=en4.make(WF,F); fin=lambda w:(f(w),(WF[w][2] if w in WF else None))
GEN=LF.GENERAL[LANG]
def pipe(w):
    l=F.lemma(w)
    if l in GEN and w not in LF.GENERAL_NOT_FROM.get((LANG,l),()) and w in LF.GENERAL_ONLY_FROM.get((LANG,l),{w}): return GEN[l],l
    return l,l
rows=[]; conf=[]; miss=0
for w,c in V.items():
    if '-' in w: continue
    n,why=fin(w)
    p,l=pipe(w)
    if n is None: miss+=1; continue
    if p!=l and n==l: conf.append((c,w,l,p,n)); continue       # GENERAL changes it, the second layer does not
    if n!=p: rows.append((c,w,n,l or '',why or ''))
conf.sort(reverse=True); print(LANG,'no decision',miss,'| only GENERAL changes it',len(conf),' ; '.join(f'{w}:{l}→{p} {c}' for c,w,l,p,n in conf))
rows.sort(key=lambda r:(-r[0],r[1]))
with open(OUT,'w',encoding='utf-8',newline='') as fh:
    wr=csv.writer(fh,delimiter='\t',lineterminator='\n'); wr.writerow(['form','counts_as','forms_py','reason','uses'])
    for c,w,n,l,why in rows: wr.writerow([w,n,l,(why or '').split(':')[0].split(' or ')[0],c])
print(LANG,'entries',len(rows),'uses',sum(r[0] for r in rows),collections.Counter((r[4] or 'second reading').split(':')[0].split(' or ')[0] for r in rows).most_common(25))
