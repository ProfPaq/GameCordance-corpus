"""French, second layer (12-26): fr2.best() and its tables, then
 1. a form the word list (Lefff) gives to a noun and to a verb (baisse, donne, tenue, arrivée) goes where the text of the
    games uses it more: after an article, a possessive or a preposition it is the noun, after a subject or object pronoun, or
    behind another word, the verb; a participle that is also a noun, by articles against forms of être and avoir;
 2. adjectives are not taken for a rare verb (sombres, sales, violente);
 3. of several verbs or nouns of one form, the one general language uses most (ouvrez: ouvrir);
 4. HAND5: words read by hand."""
import pickle
import fr2
from fr2 import lig
CTX=pickle.load(open('/home/claude/base/variants/fr_ctx.pkl','rb'))
HAND5={}
def _w(s):
    for x in s.split():
        a,b=x.split('=') if '=' in x else (x,x); HAND5[a]=b
_w("""m=m s=s t=t c=c l=l j=j d=d n=n qu=que te=toi i=i yu=yu re=re ny=ny fame=fame chut=chut chu=chu tut=tut lia=lia may=may johan=johan vaux=valoir morgane=morgane grace=grace revenue=revenir revenues=revenir tape=taper tapes=taper traite=traiter traites=traiter
 carmine caroline teinte teintes=teinte carlos blaise drache georges valentine marianne lucas boris partes=partir alias entres=entrer kiffes=kiffer éblouis=éblouir éblouie=éblouir ébloui=éblouir luce bise bises=bise martine bonnie marcos evans bourges blaze brême recluse=reclus tate
 matos gloups rait trade glue null chenes=chêne regis grass come sensass tites=petit plum outside dominant dominants=dominant dominante=dominant dominantes=dominant désolé désolée=désolé désolés=désolé désolées=désolé vit=vivre sommes=être tapis spéciale=spécial spéciales=spécial
 prie=prier pries=prier saurais=savoir sauras=savoir saura=savoir sauraient=savoir saurait=savoir saurez=savoir saurons=savoir hélas empreinte empreintes=empreinte crainte craintes=crainte prise prises=prise mise mises=mise vue vues=vue marie lava serres=serre soldes=solde copieuse=copieux copieuses=copieux
 fausse=faux fausses=faux moyenne=moyen moyennes=moyen copine copines=copine voisine=voisin voisines=voisin normale=normal normales=normal nulle=nul nulles=nul basse=bas basses=bas fine=fin fines=fin folle=fou folles=fou chaude=chaud chaudes=chaud claire=clair claires=clair mignonne=mignon mignonnes=mignon
 violette violettes=violette chère=cher chères=cher amie=ami amies=ami vive=vif vives=vif précieuse=précieux précieuses=précieux dresseuse=dresseur dresseuses=dresseur actrice=acteur actrices=acteur chanteuse=chanteur chanteuses=chanteur joueuse=joueur joueuses=joueur livreuse=livreur livreuses=livreur
 enchanteresse=enchanteur enchanteresses=enchanteur proviseure=proviseur championne=champion championnes=champion blanche=blanc blanches=blanc verte=vert vertes=vert noire=noir noires=noir brute=brut brutes=brut grosse=gros grosses=gros longue=long longues=long royale=royal royales=royal
 violente=violent violentes=violent sombres=sombre sales=sale sables=sable vagues=vague tempêtes=tempête secondes=seconde divise=diviser recouvre=recouvrir recouvrent=recouvrir lasse=las lasses=las serrure=serrure passée=passer passées=passer brillantes=brillant brillante=brillant ouïe aura=avoir auras=avoir
 vs=vs v=v p=p g=g h=h e=e k=k f=f b=b félicitations=félicitations félicitation=félicitations felicitations=félicitations rangers=rangers ranger=ranger os sens=sens fils=fils fil=fil point points=point temps bras corps pas plus tout toute=tout toutes=tout tous=tout
 élevé=élevé élevée=élevé élevés=élevé élevées=élevé sucres=sucre bouère=bouère souris fond tenue tenues=tenue chocolats=chocolat cours fois mille courant arrêt arrêts=arrêt étant=être est=être été=être fait=faire faits=fait nuit mai mars avril juin juillet août montre=montrer montres=montre""")
_w("""subit=subir dispose=disposer sauve=sauver tienne=tenir mate=mater infecte=infecter infuse=infuser réactive=réactiver repus=repu mois durent=durer loris virent=virer mirent=mettre surfait=surfer mesdemoiselles=mademoiselle rêvasse=rêvasser ouvrez=ouvrir ouvrent=ouvrir ouvres=ouvrir ouvrons=ouvrir ouvriez=ouvrir
 ouvrant=ouvrir ouvrir saurai=savoir sauriez=savoir alliez=aller allions=aller rentrait=rentrer rentrais=rentrer parais=paraître fol=fou préféré=préféré préférée=préféré préférés=préféré préférées=préféré chéri=chéri chérie=chéri chéris=chéri chéries=chéri gérée=gérer intéressée=intéresser bichonne=bichonner enlèves=enlever
 remise=remise remises=remise feinte=feinte feintes=feinte recontacte=recontacter recontacterai=recontacter lamia toastée=toaster epices=épice epice=épice success heross=héros collectionneuses=collectionneur collectionneuse=collectionneur frimeuses=frimeur frimeuse=frimeur loucheuses=loucheur loucheuse=loucheur traîtresse=traître traîtresses=traître
 caméramans=cameraman caméraman=cameraman etais=être ames=âme élie archie milos envie=envie envies=envie hâte=hâte rose=rose roses=rose grave=grave graves=grave calme=calme calmes=calme content=content plante=plante plantes=plante taille=taille avions=avion passions=passion office=office sèche=sec sèches=sec louche=louche louches=louche
 batte=batte battes=batte serre=serrer rit=rire dingue=dingue dingues=dingue sublime=sublime sublimes=sublime lâche=lâcher lâches=lâcher rebelle=rebelle rebelles=rebelle aveugle=aveugle aveugles=aveugle parade=parade gaffe=gaffe gaffes=gaffe dame=dame dames=dame meuble=meuble meubles=meuble couture=couture braise=braise
 seconde=second mortes=mort morte=mort foncée=foncé""")
_w("""tiens=tenir dure=durer dures=dur active=activer actives=actif repasse=repasser repasses=repasser vis=vivre gîte gîtes=gîte gite=gîte gargouille gargouilles=gargouille toilette toilettes=toilette dialogue dialogues=dialogue biche biches=biche calque calques=calque
 jusqu=jusque puisqu=puisque lorsqu=lorsque quoiqu=quoique quelqu=quelque presqu=presque élève élèves=élève""")
_w("""tit=petit tits=petit tite=petit tites=petit cheloue=chelou cheloues=chelou streameuse=streameur streameuses=streameur topdresseuse=topdresseur topdresseuses=topdresseur influenceuse=influenceur influenceuses=influenceur
 extradimensionnelle=extradimensionnel extradimensionnelles=extradimensionnel ultrasoniques=ultrasonique immobilisante=immobilisant renforçante=renforçant renforçantes=renforçant spé=spécial spéciaux=spécial
 ecaillecoeur=écaillecœur ecaillecoeurs=écaillecœur ecaillecœur=écaillecœur permucoeur=permucœur brilloeil=brillœil biscoteaux=biscoteau""")
STAY=set("rire sourire dîner déjeuner souvenir devoir pouvoir être savoir coucher lever dire".split())
def cls(w):
    N=[];A=[];K=[];P=[];F=[]
    for k,l,t in fr2.LE.get(w,()):
        l=lig(l)
        if k=='nc': N.append(l)
        elif k in('v','auxAvoir','auxEtre'):
            (K if t.startswith('K') else P if t.startswith('G') else F).append(l)
        elif k=='adj': A.append(l)
    A=[a for a in A if a not in K+P+F]
    return [list(dict.fromkeys(x)) for x in (N,A,K,P,F)]
def pick(ls,w,old):
    if not ls: return None
    if len(ls)==1: return ls[0]
    G=fr2.G
    return max(ls,key=lambda x:(G.get(x,0),x==old,x))
def pickn(ls,w,old):
    """of several nouns, the one nearest to the form itself"""
    if not ls: return None
    c=[x for x in ls if w in (x,x+'s',x+'x')]
    return pick(c or ls,w,old)
def final(w,cap):
    if w in HAND5: return HAND5[w],'by hand'
    old=fr2.F_.lemma(w)
    if not old: return old,None
    n,why=fr2.best(w,cap,old)
    if w in fr2.HAND or w in fr2.FUNC or old in fr2.FUNC or w in fr2.LF.NAMES['fr'] or w in fr2.STOP or len(w)<3: return n,why
    es=fr2.LE.get(w,())
    if es and all(k=='np' for k,_,_ in es) and cap and w.isascii()==False or es and all(k=='np' for k,_,_ in es) and cap and fr2.V[w]>=3 and n!=w and fr2.fold(n)!=fr2.fold(w): return w,'name'
    N,A,K,P,F=cls(w)
    if n in fr2.KEEP and w.startswith(n[:-1]) and n not in F: return n,why
    if w in STAY: return w,None
    c=CTX.get(w,{}); D,Pn,o,Au,z=(c.get(x,0) for x in ('D','P','o','A','0')); tot=D+Pn+o+Au
    if F and N and not K:
        nn=pickn(N,w,old); vv=pick(F,w,old)
        if nn==vv: return nn,why
        if A and not Pn and o+D: return (nn if D>=o else pick(A,w,old)),'context: noun or adjective'
        if tot<5: return n,why
        return (vv,'context: verb') if (Pn>.4*tot if A else Pn>=.12*tot and Pn+.5*o>D) else (nn if D or not A else n,'context: noun')
    if F and A and not K and not N and n in F and w in ADJ: return pick(A,w,old),'adjective'
    if K and N and w.endswith(('e','es')) and not F:
        nn=pickn(N,w,old)
        if tot>=5 and (D>Au or z>tot): return nn,'context: noun'
        if tot>=5: return pick(K,w,old),'context: participle'
        return n,why
    return n,why
FEM=(('euses','eur'),('euse','eur'),('elles','el'),('elle','el'),('antes','ant'),('ante','ant'),('ants','ant'),('entes','ent'),('ente','ent'),('ives','if'),('ive','if'),('ifs','if'),('ères','er'),('ère','er'),('iennes','ien'),('ienne','ien'),
 ('istes','iste'),('ismes','isme'),('iques','ique'),('ables','able'),('ibles','ible'),('eurs','eur'),('iens','ien'),('ites','ite'),('oires','oire'),('eaux','eau'),('aux','al'),('ales','al'),('ale','al'),('els','el'),('ées','é'),('ée','é'),('és','é'),('ions','ion'),('euses','eux'),('euse','eux'))
def unlisted(w,n,cap):
    """a word the list does not have, left as written: feminine and plural endings, when the form without them is used or listed"""
    if n!=w or w in fr2.LE or w in HAND5 or len(w)<6: return n
    for a,b in FEM:
        if w.endswith(a):
            x=w[:-len(a)]+b
            if x!=w and (fr2.V.get(x,0)>=1 or x in fr2.LE): return x
    return n
ADJ=set('prête prêtes précise précises valides grise grises fréquente fréquentes floue floues désertes fécondes objective objectives'.split())
_final=final
def final(w,cap):
    n,why=_final(w,cap)
    if n==w and not cap:
        x=unlisted(w,n,cap)
        if x!=n: return x,'feminine or plural'
    if n and n!=w and w not in HAND5 and why and why.startswith('accents'):       # epicé: épicé, so épicer
        m,_=_final(n,cap)
        if m and m!=n: return m,why
    return n,why
