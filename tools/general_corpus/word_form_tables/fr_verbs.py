"""tools/keyness/fr_verb_forms.tsv: the verb of the first part of a French verb + pronoun word (est-il: être), from the game text's table and Lefff 3.4"""
import sys,pickle,csv,collections,re
low=collections.Counter(pickle.load(open('/home/claude/gen/stats/fr.pkl','rb'))[0]); M=pickle.load(open('/home/claude/gen/base/M_fr.pkl','rb')); LE=pickle.load(open('/home/claude/base/variants/lefff.pkl','rb'))
B={r['form']:r['verb'] for r in csv.DictReader(open('/home/claude/pb/tools/pokecorpus_base/inputs/fr_verb_forms.tsv',encoding='utf8'),delimiter='\t')}
PR={'je','tu','il','elle','on','nous','vous','ils','elles','moi','toi','lui','leur','le','la','les','y','en','ce','m','t','l'}
W={'rendez-vous','cessez-le-feu','laissez-passer','va-et-vient','couche-toi-là','sot-l-y-laisse','peut-être','suivez-moi-jeune-homme'}
G=collections.Counter()
for w,(f,s) in M.items(): G[f]+=low[w]
first=collections.Counter()
for w,c in low.items():
    if '-' not in w or w in W: continue
    ps=w.split('-'); k=len(ps)
    while k>1 and ps[k-1] in PR: k-=1
    if k==1 and len(ps)>1: first[ps[0]]+=c
HAND={'vis':'vivre','suis':'suivre','sommes':'être','fus':'être','peut':'pouvoir','puis':'pouvoir','est':'être','a':'avoir','ai':'avoir','as':'avoir','eussé':'avoir','puissé':'pouvoir','dussé':'devoir','faîtes':'faire','otez':'ôter','sçait':'savoir','sçavez':'savoir','eust':'avoir','parait':'paraître','estes':'être','aviés':'avoir'}
NOT={'castille','maréchal','chez','pont','paris','bourbon','orient','frère','malgré','ville','fontaine','bordeaux','non','cour','pré','haute','basse','grand','petit','mont','val','saint','sainte','cote','côte','bas','haut','île','puy','châtillon','barre','porte','couvent','bourg','champ','entre','like','contre','sous','sur','moi','toi','lui'}
T={}; bad=collections.Counter()
for f,c in first.items():
    if f in B: T[f]=B[f]; continue
    if f in HAND: T[f]=HAND[f]; continue
    if f in NOT: continue
    ls=[]
    for x in [f]+(['é'+f[1:]] if f.startswith('e') else [])+([f+'e'] if f.endswith(('er','é')) else []):
        ls=[(l,t) for k,l,t in LE.get(x,()) if k in('v','auxAvoir','auxEtre') and not t.startswith(('K','G','W'))]
        if ls: break
    if not ls:
        y=re.sub(r'oi(s|t|ent)$',r'ai\1',f)                      # avoit-il
        ls=[(l,t) for k,l,t in LE.get(y,()) if k in('v','auxAvoir','auxEtre')] if y!=f else []
    if not ls: bad[f]+=c; continue
    imp=[l for l,t in ls if t.startswith('Y') or 'Y' in t[:2]]; pool=imp or [l for l,t in ls]
    T[f]=max(set(pool),key=lambda x:(G.get(x,0),x))
print('verbs',len(T),'of them in the game table',sum(1 for f in T if f in B),'uses',sum(first[f] for f in T),'| without a verb',len(bad),sum(bad.values()))
new=[(f,T[f]) for f,c in first.most_common() if f in T and f not in B]; print('new',len(new)); print(' '.join(f'{a}>{b}' for a,b in new[:420]))
for f,v in B.items(): T.setdefault(f,v)
with open('/home/claude/gamecordance-corpus/tools/keyness/fr_verb_forms.tsv','w',encoding='utf8') as fh:
    fh.write('form\tverb\n')
    for f in sorted(T): fh.write(f'{f}\t{T[f]}\n')
