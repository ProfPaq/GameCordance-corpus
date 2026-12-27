"""inputs/fr_verb_forms.tsv: the verb of the first part of French verb + pronoun words (combats-toi: combattre), from Lefff 3.4."""
import pickle,sys,csv,re
sys.argv=['x']; import config_path, fr2, collections
V,CAP=pickle.load(open('fr_vocab.pkl','rb'))[:2]
PR={'je','tu','il','elle','on','nous','vous','ils','elles','moi','toi','lui','leur','le','la','les','y','en','ce','m','t','l','moué','moâ','moa','môa','touer','moiii','toiii','vouiii'}
W=set(open('/home/claude/profpaq/gamecordance-corpus/tools/pokecorpus_base/spellings.py',encoding='utf-8').read().split("_WHOLE_FR = {")[1].split('}')[0].replace("'",'').split(', '))
first=collections.Counter(); bad=collections.Counter()
for w,c in V.items():
    if '-' not in w or w in W: continue
    ps=w.split('-'); k=len(ps)
    while k>1 and ps[k-1] in PR: k-=1
    if k!=1 or len(ps)<2: continue
    first[ps[0]]+=c
T={}
for f,c in first.items():
    cand=[f]+([ 'é'+f[1:]] if f.startswith('e') else [])+([f+'e'] if f.endswith(('er','é')) else [])
    ls=[]
    for x in cand:
        ls=[(l,t) for k,l,t in fr2.LE.get(x,()) if k in('v','auxAvoir','auxEtre') and not t.startswith(('K','G'))]
        if ls: break
    if not ls: bad[f]+=c; continue
    imp=[l for l,t in ls if t.startswith('Y') or 'Y' in t[:2]]; pool=imp or [l for l,t in ls]
    b=max(set(pool),key=lambda x:(fr2.G.get(x,0),x)); T[f]=(b,c)
print(len(T),'without a verb',bad.most_common(80))
HAND={'vis':'vivre','suis':'suivre','sommes':'être','fus':'être','peut':'pouvoir','puis':'pouvoir'}
print({f:T[f] for f in 'suis es est vis puis combats donne montre lis dis vas va as ai sois fais fait prie bats crois plaît'.split() if f in T})
pickle.dump(T,open('fr_verbs.pkl','wb'))
print([ (f,b) for f,(b,c) in sorted(T.items(),key=lambda x:-x[1][1])][:260])
