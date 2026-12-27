"""Word lists used to judge dictionary forms: UniMorph (Wiktionary's inflection tables), Lefff (French), spaCy's lookup tables, simplemma.
readings(form) -> {(dictionary form, kind)}, everything lower-cased; kind: V verb, P participle, N noun, A adjective, O other."""
import json,gzip,collections,pickle,os,sys
X='/home/claude/lex/'; SP=X+'pip/spacy_lookups_data/spacy_lookups_data/data/'
def _j(n):
    p=SP+n+'.json.gz'
    return json.load(gzip.open(p,'rt',encoding='utf8')) if os.path.exists(p) else {}
def build(lang):
    R=collections.defaultdict(set)          # form -> {(lemma, kind, list)}
    um={'en':['eng/eng'],'fr':['fra/fra','fra/fra.um4'],'de':['deu/deu']}[lang]
    for fn in um:
        for line in open(X+fn,encoding='utf8'):
            x=line.rstrip('\n').split('\t')
            if len(x)<3: continue
            l,f,t=x[0],x[1],x[2]
            if ' ' in f or ' ' in l or not f or f=='-': continue
            k='P' if 'PTCP' in t else 'V' if t.startswith('V') else 'N' if t.startswith('N') else 'A' if t.startswith('ADJ') else 'O'
            cap = lang=='de' and l[:1].isupper()
            R[f.lower()].add((l.lower(),k,'um')); R[l.lower()].add((l.lower(),'V' if k=='P' else k,'um'))
    if lang=='fr':
        for line in open(X+'pip/spacy_lefff/spacy_lefff/data/lefff-3.4.mlex',encoding='utf8'):
            x=line.rstrip('\n').split('\t')
            if len(x)<4 or ' ' in x[0]: continue
            f,p,l,t=x[0],x[1],x[2],x[3]
            k='P' if p=='v' and t[:1]=='K' or p=='v' and t=='G' else 'V' if p in('v','auxAvoir','auxEtre') else 'N' if p in('nc','np') else 'A' if p=='adj' else 'O'
            R[f.lower()].add((l.lower(),k,'lefff'))
    pk={'noun':'N','verb':'V','adj':'A','adv':'O'}
    exc=_j(lang+'_lemma_exc'); idx=_j(lang+'_lemma_index')
    for p,d in exc.items():
        for f,ls in d.items():
            for l in ls: R[f.lower()].add((l.lower(),pk.get(p.lower(),'O'),'spacy'))
    for p,ls in idx.items():
        for l in ls: R[l.lower()].add((l.lower(),pk.get(p.lower(),'O'),'spacy'))
    for f,l in _j(lang+'_lemma_lookup').items():
        for x in ([l] if isinstance(l,str) else l): R[f.lower()].add((x.lower(),'?','lookup'))
    return {k:frozenset(v) for k,v in R.items()}
def load(lang):
    p=f'/home/claude/gen/base/lex_{lang}.pkl'
    if not os.path.exists(p): pickle.dump(build(lang),open(p,'wb'),protocol=5)
    return pickle.load(open(p,'rb'))
if __name__=='__main__':
    for l in ('en','fr','de'):
        R=load(l); print(l,len(R),{w:sorted(R.get(w,())) for w in {'en':['left','saw','means'],'fr':['parti','porte','cours'],'de':['mit','macht','sicher']}[l]},flush=True)
