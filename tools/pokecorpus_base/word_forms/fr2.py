"""French: dictionary forms the lemmatizer (forms.py) gets wrong or leaves inflected; proposals for review. Word list: Lefff 3.4."""
import sys, os, pickle, collections, random, csv, gzip, re, functools, unicodedata
sys.path.insert(0,'.'); sys.path.insert(0,'/home/claude/profpaq/gamecordance-corpus/tools/pokecorpus_base')
os.environ.setdefault('BASE_BUILD','/home/claude/base/build2')
from lex import *
import config as C, forms as FM, latin_fixes as LF
LE=pickle.load(open('/home/claude/base/variants/lefff.pkl','rb'))
OPEN={'v','nc','adj','adv','auxAvoir','auxEtre'}
G=gc('fr'); FUNC=set()
for r in csv.DictReader(open('/home/claude/gc/general_corpus_fr.tsv',encoding='utf-8'),delimiter='\t'):
    if r['function_word']=='yes': FUNC.add(r['word'])
V=CAP=F_=None
def fold(w): return ''.join(c for c in unicodedata.normalize('NFD',w.replace('œ','oe').replace('æ','ae')) if not unicodedata.combining(c))
def lig(w): return re.sub(r'oe(?=u|il)','œ',re.sub(r'^foetus','fœtus',w)) if 'oe' in w else w
FOLD=collections.defaultdict(set)
for w,es in LE.items():
    if any(k in OPEN or k in ('prep','csu','det','pro') for k,_,_ in es): FOLD[fold(w)].add(w)
LEMMA={l for es in LE.values() for k,l,t in es if k in OPEN}
def entries(w):
    return [(k,l,t) for k,l,t in LE.get(w,())+() if 1] if False else [x for x in LE.get(w,()) if x[0] in OPEN or x[0] in ('prep','csu','det','pro','pres','cln','cla','cld','coo','pri','prel','np')]
# participles that stay what they are: mainly nouns, or adjectives with a sense of their own (read by hand, 12-26)
KEEP=set("""point partie donnée durée parti passé allié défaite entrée produit surprise tapis sus contenu fumée pointe mort musée sortie
pensée marché étreinte portée revenu employé cliché fait carré gravité rosée volée prise gelée étendue trait issue issu montée entreprise empreinte
découverte nuée fusée contrée mise forfait recrue extrait plongée vue ouïe bus ruée randonnée armée mêlée traversée enceinte rangée tenue atteinte
trouée jetée conduite reprise pincée mépris saillie pâtée procédé défilé cheminée pâté tournée gorgée naufragé adjoint délégué saisie garantie
cité traité privé sacré poli foncé orangé facilité teint raclée poussée féru doué usagé satané invité résumé sablé poignée aperçu arrêté
exposé énoncé accusé député marié fiancé réfugié diplômé retraité immigré handicapé croisée bouchée équipée couvert écrit relevé dégradé
chevalier avancée avenue allée année journée soirée matinée idée épée poupée dragée purée bouée marée vallée""".split())
# abbreviations, titles, feminine nouns and names the list files under another word, and foreign words that look like a French form
STOP=set("""stats stat max labo labos méga mega giga gigas téra tera madame mademoiselle mme mlle psycho synchro pts oups okay yeah expo cata tte intello
intellos taf vivi voui hebdo anniv pdt exam svp algo colo éco rdv oki tjrs cardio clim config dispo dispos mayo prod coloc abdos biblio email mama ondine
ondines alizée palma sainte actrice chanteuse joueuse loucheuses enchanteresse proviseure para dalla eyes seines coraux alias contra biz versus antes malte
leste cuba gemma somalie esta aquitaine baléares padres positivas pâta roba gamina tortilla tortillas larva larvas volta affila rubana ends gaps trails
hadrons leggings faisceaux funérailles crane waters partes campos welches the más está peter unite select musquat alle alles für papé great real here
creates simile senses felicità espera medusa pali bea regis denis executive creative bate genera pecha hábitat rene bee gene genes series thais bälle länge
älteres secreta púas ratón dragón volcán bäume degrees taïs veces emette crea oceane goeun fame chenes ellen ota tape bise ramas annales remords
time times moves move dance dances lose loses punches hype hypé hypés bike late carries freezes searches comes glides pursues fightes streame familia playa
condes decas dèg intér res rég sél nét paride gôda sôma tarô muraï bouès hela soulas impédimenta fames pouilles réput ouis regi hai defens smarte harness partners duits rangers https taos tapas tapa windows tomas ninas minos dallas historias augustine log basta combi intox manip rando msg actus cie compos modifs eur asap okidoki impecc rise silves terces lamasse murai chable impératrice collectionneuses frimeuses traîtresse traîtresses candidate séparatrices abajoues londres wurm koré moué déj opé tél beat edit animat gerais hata negro legat elise carmine pata pati moïra jubilee dina deg epic telemark voltè maturés noches setta lanzé starte winne cobence prospe loup max maxi spéléo méta meta lega habla risa amina bicha bravi roba magneton electrode""".split())
PLUR=set('dodopoints chococœurs chococoeurs hoenngers esports viewers skateurs gamers gnangnans forgeliroues papattes culbutos hashtags handicapants extirpants poutoux décoiffants pikax'.split())
HAND={'ecosse':'écosse','londres':'londres','recompense':'récompense','recompenses':'récompense','clef':'clé','clefs':'clé','ile':'île','iles':'île','îles':'île','ténèbres':'ténèbres','ténèbre':'ténèbres','tenebres':'ténèbres','tenebre':'ténèbres','heroine':'héroïne','hotesse':'hôtesse','rosee':'rosée','plongee':'plongée','resume':'résumé',
 'abime':'abîme','abimes':'abîme','ete':'été','magneton':'magnéton','electrode':'électrode','duree':'durée','fumee':'fumée','donnees':'donnée','donnee':'donnée','portee':'portée','destinee':'destinée','trainee':'traînée','etouffee':'étouffée',
 'remplie':'remplir','remplies':'remplir','rempli':'remplir','remplis':'remplir','remplier':'remplir','vénére':'vénérer','passée':'passé','passées':'passé','évènement':'événement','évènements':'événement','evenement':'événement','evènement':'événement','evénement':'événement',
 'oceane':'océane','elixirs':'élixir','nenuphar':'nénuphar','diese':'dièse','dieses':'dièse','fraiche':'frais','fraiches':'frais','aigüe':'aigu','aigüe':'aigu','aigües':'aigu','maitresse':'maîtresse','maitresses':'maîtresse','pecheur':'pêcheur','pecheurs':'pêcheur','pecheuse':'pêcheur','peche':'pêche','coute':'coûter','couter':'coûter','cout':'coût','gout':'goût','gouts':'goût','gouter':'goûter','sur':None}
def best(w,cap,old):
    keep=(old,None)
    if w in HAND: return (HAND[w],'by hand') if HAND[w] and HAND[w]!=old else keep
    if old in FUNC or w in FUNC or w in LF.NAMES['fr'] or len(w)<3 or w in STOP or old in STOP: return keep
    if re.search(r'(.)\1\1',w) or re.search(r'[äöüßáíóúñìòãõåøı]',w.replace('aigü','')): return keep
    es=[e for e in entries(w) if e[0]!='np']
    lo=lig(old); sp=(lo,'œ') if lo!=old else keep
    if old in KEEP: return sp
    if es:
        ls={lig(l) for k,l,t in es}
        verbs={lig(l) for k,l,t in es if k in ('v','auxAvoir','auxEtre')}
        ppv={lig(l) for k,l,t in es if k=='v' and t.startswith('K')}
        prs={lig(l) for k,l,t in es if k=='v' and t.startswith('G')}
        non={lig(l) for k,l,t in es if k in ('nc','adv','prep','csu','det','pro','pres')}|{lig(l) for k,l,t in es if k=='adj' and lig(l) not in verbs}
        if lo in ls:
            if ppv and lo not in ppv and lo in non and lo not in KEEP: return max(ppv,key=lambda x:G.get(x,0)),'participle, also a noun or adjective'
            return sp
        if ppv and not non: return max(ppv,key=lambda x:G.get(x,0)),'participle'
        if ppv and non: return (max(non,key=lambda x:G.get(x,0)) if len(non)==1 and not (old in LE and any(t.startswith('K') for k,l,t in LE[old])) else max(ppv,key=lambda x:G.get(x,0))),'participle or '+'/'.join(sorted(non))
        if w.endswith('a') and all(l.endswith('er') for l in ls): return sp      # Rubana, larva: not the past tense of a verb
        if len(ls)==1: return next(iter(ls)),'list, one'
        return max(ls,key=lambda x:(G.get(x,0),x)),'list: '+'/'.join(sorted(ls))
    # the accents written must fit: elevé is élevé, not élève
    f=[x for x in FOLD.get(fold(w),()) if all(c==d or c.isascii() for c,d in zip(lig(w),lig(x))) or w[-1]!='é' and not w.endswith(('és','ée','ées'))]
    if f:
        ls=collections.Counter()
        for x in f:
            for k,l,t in entries(x):
                if k!='np': ls[lig(l)]=max(ls[lig(l)],G.get(lig(l),0))
        if ls:
            n=max(ls,key=lambda x:(ls[x],x))
            if n==lo: return sp
            return n,'accents, one' if len(ls)==1 else 'accents: '+'/'.join(sorted(ls))
    # not in the list: plural or feminine of a word of the text; forms of a verb of the text
    for e,r in (('s',''),('x',''),('es',''),('e','')):
        st=w[:-len(e)]
        if w.endswith(e) and len(st)>=4 and (V[st]>=2 or st in LE) and old==w: 
            if w in PLUR: return lig(st),'plural of an unlisted word'
    m=re.match(r'(.{3,}?)(?:é|ée|és|ées|ant|ait|aient|ais|ez|ons|ent|era|erai|eras|eront|erez|erait|eraient|es|e|a|ai|èrent)$',w)
    if m and (m.group(1)+'er' in LEMMA or V[m.group(1)+'er']>=2) and old!=m.group(1)+'er' and not cap: return lig(m.group(1)+'er'),'verb of the text'
    return sp
def forms():
    cap_share={w:CAP[w]/V[w] for w in V}
    return FM.Forms('fr',cap_share=cap_share,vocab=V,names=LF.NAMES['fr'],ing_rule=True)
def setup(vocab):
    global V,CAP,F_
    V,CAP=vocab[0],vocab[1]; F_=forms()
if __name__=='__main__':
    setup(pickle.load(open(sys.argv[1],'rb'))); rows=[]
    for w,c in V.items():
        if '-' in w: continue
        old=F_.lemma(w)
        if not old: continue
        new,how=best(w,CAP[w]/c>=.5,old)
        if new!=old: rows.append((w,old,new,how.split(':')[0].split(' or ')[0] if how else how,c,round(G.get(old,0),2),round(G.get(new,0),2),how))
    pickle.dump(rows,open('fr_rows.pkl','wb'))
    st=collections.Counter(); su=collections.Counter()
    for r in rows: st[r[3]]+=1; su[r[3]]+=r[4]
    print([(k,v,su[k]) for k,v in st.most_common()])
