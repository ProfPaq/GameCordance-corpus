"""English, French, German general corpus, thirteenth build (2026-12-28, evening): python3 build13_efd.py <en|fr|de> <encyclopedia|news|books|web>
Reads the cleaned text of clean_efd.py. Every sentence goes through tools/keyness/sentence_forms.py: one agreed dictionary form per spelling
(word_forms_<lang>.tsv), spellings with two forms by the words beside them (twoforms.py), French verb + pronoun and noun + -ci/-là, words cut at
an apostrophe. Flagged pairs count as one word. Then in one pass: uses per 20 and 200 chunks, neighbour pairs, example sentences, and the uses
of every word form under every dictionary form."""
import gzip,json,collections,pickle,sys,os,re,unicodedata
sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness')
import sentence_forms as SF
G='/home/claude/gen/'; TARGET=int(os.environ.get('TARGET',20_000_000)); NEX=2; OUT=os.environ.get('OUT','v15')
lang,part=sys.argv[1],sys.argv[2]
R=SF.Reader(lang); form=R.form; read=R.read; APOS=set(SF.APOS)|{'-'}
INV=re.compile('[\u00ad\u200b-\u200f\u2060\ufeff\u202a-\u202e\u2066-\u2069]'); COMB=re.compile('[\u0300-\u036f]'); TWOW=re.compile('(?<=[^\\W\\d_]{3})[\u200b-\u200f\u2060\ufeff]+(?=[A-ZÄÖÜ][a-zäöüß])')
def tidy(s):
    """invisible hyphens and zero-width characters out of the words (wirt|schafts|prüfung); loose accents joined to their letter"""
    if INV.search(s):
        if part=='books' and lang=='fr': s=s.replace('\u00ad','-')              # one book writes est-ce, dit-il with them
        s=INV.sub('',TWOW.sub(' ',s))
    if COMB.search(s): s=unicodedata.normalize('NFC',s)
    return s
def relem(x): return ' '.join((form(p.lower()) or p.lower()) for p in x.split(' '))
F=set()
for name in ('pairs','pairs2','pairs3'): F|={(relem(a),relem(b)) for a,b in pickle.load(open(f'{G}{name}_{lang}.pkl','rb'))}
ALT={'en':{'unite':'united','we':'us','aid':'aids','lead':'led'},'fr':{'unir':'uni'},'de':{'vereinigen':'vereinigt','vereinen':'vereint'}}[lang]   # the same pair with a name's own form
F|={(ALT.get(a,a),ALT.get(b,b)) for a,b in F}
# pairs whose words the neighbour rules file in two ways (Freiwillige Feuerwehr: freiwillig, freiwilliger): one name for the pair
SAME={'fr':{('continuer','reading'):'continu reading',('femme','marié'):'femme marié',('femme','marier'):'femme marié',('census-designated','placer'):'census-designated place',
            ('presse','progouvernemental'):'presse progouvernemental',('presser','progouvernemental'):'presse progouvernemental',('lire','mezzanine'):'lit mezzanine',
            ('holotype','mesurer'):'holotype mesure',('kif','traiter'):'kif traité',('damer','hansen'):'dame hansen',('rencontrer','sally'):'rencontre sally',
            ('porter','blinder'):'porte blinder',('porter','fenêtre'):'porte fenêtre',('starstruck','rencontrer'):'starstruck rencontre'},
      'de':{('freiwilliger','feuerwehr'):'freiwillig feuerwehr',('job','vertrieb'):'job vertrieb',('job','vertreiben'):'job vertrieb',('amazon','boxen'):'amazon box'}}.get(lang,{})
F|=set(SAME)
FL={a for a,b in F}
vid={}; vl=[]; fused=set(); spell=collections.defaultdict(collections.Counter)
c20=[collections.Counter() for _ in range(20)]; s20=[0]*20; seen=[set() for _ in range(200)]; s200=[0]*200
bg=collections.Counter(); exc=collections.Counter(); ex=collections.defaultdict(list); ent=[]; n=nd=0
RW=collections.Counter(); HOW=collections.Counter()              # (word form, dictionary form, capital) -> uses; how a form was decided
for line in gzip.open(f'{G}clean/{lang}_{part}.jsonl.gz','rt',encoding='utf8'):
    d=json.loads(line); c=c20[nd%20]; dset=seen[nd%200]; k0=n
    for sn,s in enumerate(d['s']):
        s=tidy(s); toks=read(s)
        if not toks: continue
        pe=-9; un=[]; adj=[]; sp=[]
        for f,a,b,raw,up,how in toks:
            if f is None: pe=-9; continue
            if raw: RW[raw,f,up]+=1
            if how: HOW[how]+=1
            adj.append(bool(un) and pe>=0 and (a==pe or s[pe:a].isspace() or (a==pe+1 and s[pe] in APOS))); un.append(f); sp.append(raw); pe=b
        if len(un)>1 and any(u in FL for u in un):
            ch=True
            while ch:
                ch=False; j=0; nu=[]; na=[]; ns=[]; m_=len(un)
                while j<m_:
                    if j+1<m_ and adj[j+1] and un[j] in FL and (un[j],un[j+1]) in F:
                        nu.append(SAME.get((un[j],un[j+1])) or un[j]+' '+un[j+1]); na.append(adj[j]); ns.append(sp[j]+' '+sp[j+1]); j+=2; ch=True
                    else: nu.append(un[j]); na.append(adj[j]); ns.append(sp[j]); j+=1
                un,adj,sp=nu,na,ns
        ids=[]
        for u,x in zip(un,sp):
            i=vid.get(u)
            if i is None:
                i=vid[u]=len(vid); vl.append(u)
                if ' ' in u: fused.add(i)
            if i in fused: spell[u][x]+=1
            ids.append(i)
        for j in range(1,len(ids)):
            if adj[j]: bg[ids[j-1]<<22|ids[j]]+=1
        c.update(ids); dset.update(ids); n+=len(ids)
        if ids and 40<=len(s)<=240:
            need=[i for i in set(ids) if exc[i]<NEX]
            if need:
                ent.append((d['r'],sn,d['c'],' '.join(s.split()) if d['c'] else ''))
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
stat=pickle.load(open(f'{G}clean/{lang}_{part}.stat.pkl','rb'))
pickle.dump(dict(U={vl[i]:uni[i] for i in keep},T20={vl[i]:[c[i] for c in c20] for i in keep},P200={vl[i]:p200[i] for i in keep},s20=s20,s200=s200,
    B={(vl[k>>22],vl[k&M]):v for k,v in bg.items() if v>=2 and (k>>22) in keep and (k&M) in keep},
    E={vl[i]:[ent[j] for j in v][:NEX] for i,v in ex.items() if i in keep},n=n,nd=nd,stat=stat,fused=sorted(vl[i] for i in fused),
    spell={u:c.most_common(1)[0][0] for u,c in spell.items()},RW=dict(RW),HOW=dict(HOW)),open(f'{G}{OUT}/{lang}_{part}.pkl','wb'),protocol=5)
print('DONE',lang,part,'docs',nd,'words',n,'word forms',len(RW),'decided',dict(HOW),'unread word forms',sum(1 for (r,f,u) in RW if r and form(r) is None),flush=True)
