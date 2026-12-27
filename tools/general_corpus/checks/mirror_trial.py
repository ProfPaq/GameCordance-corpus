"""Trial (12-27): can the translations decide which word a spelling is? For every use of a doubtful spelling in the games, look at the words
linked to it in the other languages. A language votes for word A or B
 1 by the mirrors: the linked word is one that the clear forms of A (shots) or of B (shoot, shooting) are linked to, at least three times as often as the other's;
 2 else, for a noun/verb pair, by the kind of the linked word: German capital or Japanese noun = noun; German small letter or Japanese verb = verb.
Decided when two languages agree and none disagrees (method, step 1.3: 'at least two translations show')."""
import gzip,glob,collections,pickle,sys,os,random
T='/home/claude/pbdata/build-2026-12-27/tables/'
P={'en':{'shot':('shot','noun','shots','shoot','verb','shoot shoots shooting'),'building':('building','noun','buildings','build','verb','build builds built'),
 'lay':('lay','','lays laid laying','lie','','lie lies lying lain'),'bound':('bound','','bounds','bind','','bind binds binding'),'wound':('wound','','wounds wounded','wind','','winding'),
 'bore':('bore','','bored boring bores','bear','','bearing borne bears'),'halves':('halve','verb','halve halved halving','half','noun','half'),'thought':('think','verb','think thinks thinking','thought','noun','thoughts'),
 'dove':('dove','noun','doves','dive','verb','dive dives diving'),'bit':('bit','noun','bits','bite','verb','bite bites biting bitten')},
 'fr':{'presse':('presser','verb','presser pressez pressé pressent pressant','presse','noun',''),'charge':('charger','verb','charger chargez chargé chargent chargeant chargée','charge','noun',''),
 'compte':('compter','verb','compter comptez comptent compté comptait comptais','compte','noun',''),'reste':('rester','verb','rester restez restent resté restait restée','reste','noun','restes'),
 'demande':('demander','verb','demander demandez demandent demandé demandait demandais','demande','noun',''),'risque':('risquer','verb','risquer risquez risquent risquait','risque','noun',''),
 'manque':('manquer','verb','manquer manquez manquent manqué manquait','manque','noun',''),'marche':('marcher','verb','marcher marchez marchent marché marchait marchant','marche','noun',''),
 'offre':('offrir','verb','offrir offrez offrent offert offrait','offre','noun',''),'sort':('sortir','verb','sortir sortez sortent sortait sorti sors','sort','noun','')},
 'de':{'heißen':('heiß','adj','heiß heißer heißes heißem','heißen','verb','heißt hieß heiße'),'reiche':('reichen','verb','reicht reichen reichte','reich','adj','reich reicher reiches reichen'),
 'wende':('wenden','verb','wenden wendet wendete','wende','noun',''),'weine':('weinen','verb','weint weinen weinte','wein','noun','wein'),'austritt':('austreten','verb','austreten austrat','austritt','noun',''),'dichter':('dicht','adj','dicht dichte dichten dichtes','dichter','noun','')}}
AL={('en','de'):('en-de',0),('en','fr'):('en-fr',0),('en','ja'):('ja-en',1),('fr','de'):('fr-de',0),('fr','en'):('en-fr',1),('fr','ja'):('ja-fr',1),('de','en'):('en-de',1),('de','fr'):('fr-de',1),('de','ja'):('ja-de',1)}
L=sys.argv[1]; W=P[L]; OTH=[x for x in('ja','de','fr','en') if x!=L]
clear={}                                                     # clear form -> [(spelling, 'A' or 'B')]
for w,(a,ka,fa,b,kb,fb) in W.items():
    for f in fa.split():
        if f not in W: clear.setdefault(f,[]).append((w,'A'))
    for f in fb.split():
        if f not in W: clear.setdefault(f,[]).append((w,'B'))
rel=set(W)|set(clear); N=collections.defaultdict(collections.Counter); occ=[]     # N[w,side,lang][linked form]
def toks(g,l,keep=None):
    p=f'{T}{g}/tokens_{l}.tsv.gz'; D=collections.defaultdict(list)
    if not os.path.exists(p): return D
    with gzip.open(p,'rt',encoding='utf8') as f:
        h=next(f).rstrip('\n').split('\t'); k=h.index('pos') if 'pos' in h else h.index('capital'); q=h.index('form')
        for line in f:
            x=line.rstrip('\n').split('\t')
            if keep is None or x[0] in keep: D[x[0]].append((x[2],x[3],x[k],x[q]))
    return D
for g in sorted(os.listdir(T)):
    if not os.path.isdir(T+g): continue
    full=toks(g,L); mine={u:v for u,v in full.items() if any(t[1] in rel for t in v)}; del full
    if not mine: continue
    O={x:toks(g,x,mine) for x in OTH}; K={}
    for x in OTH:
        n,rev=AL[L,x]; p=f'{T}{g}/align_{n}.tsv.gz'; K[x]=collections.defaultdict(lambda: collections.defaultdict(list))
        if not os.path.exists(p): continue
        with gzip.open(p,'rt',encoding='utf8') as f:
            next(f)
            for line in f:
                u,l=line.rstrip('\n').split('\t')
                if u in mine:
                    for ij in l.split():
                        i,j=map(int,ij.split('-')); K[x][u][j if rev else i].append(i if rev else j)
    for u,v in mine.items():
        for i,t in enumerate(v):
            if t[1] not in rel: continue
            ln={x:[(O[x][u][j],j) for j in K[x][u].get(i,()) if j<len(O[x][u])] for x in OTH}
            if t[1] in W: occ.append((t[1],g,u,i,[y[0] for y in v],ln,{x:u in O[x] for x in OTH}))
            else:
                for w,s in clear[t[1]]:
                    for x in OTH:
                        for (sf,raw,k,f),j in ln[x]:
                            if f: N[w,s,x][f]+=1
    print(g,len(occ),file=sys.stderr,flush=True)
pickle.dump((dict(N),occ),open(f'/home/claude/gen/mir/{L}.pkl','wb')); print(L,len(occ))
