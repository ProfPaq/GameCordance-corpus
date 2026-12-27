"""German, second layer (12-26): de2.best(), then
 1. words both word lists and HanTa take as their own dictionary form or file under the same word, where the lemmatizer disagrees;
 2. participles: under the verb, inflected or not, unless they are adjectives of their own (KEEP_PP, KEEP_END);
 3. HAND3: words read by hand."""
import re
import de2
from de2 import newspell, an, LEMN, LEML, DN, DL, isverb
KEEP_PP=set("""bestimmt gesamt verrückt verwandt ausgezeichnet entschlossen angesagt gewohnt ausgeprägt vernarrt besessen gewandt benommen detailliert verdammt raffiniert ausgewogen ausgelassen verbissen auserkoren abgefahren
 verspielt gleichgesinnt gezackt gestreift gepunktet gemustert bewölkt abgelegen veranlagt geeignet gezielt aufgeschlossen gesinnt versiert routiniert kompliziert verschieden bedingt durchgeknallt geschniegelt verträumt gefiedert geflügelt
 gehörnt angeboren abgeneigt zugeneigt aufgeschmissen verkehrt bekannt beliebt berühmt begabt betagt betucht beleibt beredt renommiert distinguiert kariert liniert meliert zerklüftet verhasst verschollen verwunschen verlogen verwegen
 verflixt besonnen gediegen gedrungen gesittet gewieft gewitzt gestandene wohlgesinnt wohlgesonnen bewandert abgebrüht abgekartet angetrunken ausgefallen ausgekocht aufgewühlt gemasert geschuppt gestromt gesprenkelt getupft gelockt gebräunt
 befreundet benachbart behaart belaubt bemoost bewaldet bemannt bebrillt gestiefelt vollendet untersetzt überdreht vermeintlich sogenannt verklemmt verschroben verdutzt verschmitzt verquer unumwunden getrost gewiss ungewiss imprägniert
 unentschieden unbestimmt interessiert_ zartbesaitet selbstverliebt handgemacht hausgemacht maßgeschneidert spezialisiert_ koordiniert_ geistesgestört beschwingt befugt zugetan bewusst unterbewusst berechtigt teilnahmeberechtigt erbittert vereinzelt begnadet verhasst gespannt""".split())
KEEP_END=set("""während folgend wütend beeindruckend genügend hervorragend anscheinend schillernd spannend anschließend aufregend passend entsprechend faszinierend erfrischend anstrengend überraschend beruhigend ausreichend dringend ätzend
 vorübergehend entscheidend hinreißend bezaubernd überwältigend verheerend reizend umwerfend umgehend blendend laufend zunehmend abwechselnd bedeutend dauernd vorwiegend eingehend überragend andauernd verlockend überzeugend rührend
 erschreckend treffend ergreifend ausdauernd fesselnd annähernd zufriedenstellend umfassend nachtragend ansteckend betreffend anmaßend fortwährend überwiegend auffallend zuvorkommend abschließend beängstigend gebührend mitreißend
 zurückhaltend betörend inspirierend anziehend verblüffend verwirrend enttäuschend entspannend elektrisierend einschläfernd anregend ansprechend packend durchdringend aufbrausend mitfühlend glänzend strahlend leuchtend brennend
 glühend siedend rasend vernichtend lähmend bewegend einladend abstoßend abweisend erhebend berechnend erniedrigend deprimierend demütigend motivierend schonend überlebend reisend vorsitzend alleinstehend gutaussehend wohlriechend
 zwingend stechend schneidend ermüdend erschütternd beunruhigend besänftigend umwerfend sengend tosend abenddämmernd feind legend and jend tausend dutzend jugend tugend gegend abend elend""".split())
HAND3={}
def _w(s):
    for x in s.split():
        a,b=x.split('=') if '=' in x else (x,x); HAND3[a]=b
_w("""leider anders fort kosten ranger sticker poster forscher turner kratzer klassiker brenner benutzer fischer musiker knacker schauspieler verteidiger gauner fahrer renner brüller gärtner schneider roller kreuzer handwerker fußballer
 rainer denker brummer blinker träumer romantiker müller keeper genießer dreher schreiber parker mystiker mediziner radler sucher lacher klempner kellner heuler schauer becher leder ferkel fächer glibber leier kleister kerker gliedern=glied
 glieder=glied trampel springer glimmer glaser führer splitter hektiker spritzer
 schale halle falle herde watte göre pumpe schütze spalte spalten=spalte schnauze schranke ritze lakritze muffe rutsche requisite wunde junge jungen=junge jungens=junge göre blase blasen=blase locke
 murmel kuppel bimmel gondel kegel fummel flegel lümmel muffel dusel buddel bügel krempel knebel hobel gabel dübel
 streifen schulden schmelzen schwitzen rauschen platschen schnarchen knurren hopsen golfen schnaufen erröten dolmetschen japsen schmökern piepen schürfen sprinten samen leinen faxen lumpen schrecken buddeln tragen schaudern rülpsen
 beschlagen werkeln barren lappen drachen=drache walzen bettlaken laken klonen toni aserbaidschan funk trümmer trümmern=trümmer graffiti bescheiden wehe golden kürzlich
 typen=typ typs=typ typus=typ stand=stehen entschieden=entscheiden erschienen=erscheinen brach=brechen pokébälle=pokéball hyperbälle=hyperball superbälle=superball drücke=drücken gegn=gegner l=l t=t vs=vs ls=l is=sein ms=ms urs=urs
 wichtigste=wichtig wichtigster=wichtig wichtigstes=wichtig schlimmste=schlimm schlimmstes=schlimm kurzem=kurz kurzes=kurz weitem=weit kurzer=kurz
 weißer=weiß schwarzer=schwarz roter=rot rotes=rot rote=rot roten=rot grüner=grün grünes=grün grüne=grün blauer=blau blaues=blau blaue=blau gelber=gelb gelbes=gelb gelbe=gelb brauner=braun braune=braun braunes=braun weißes=weiß weiße=weiß schwarzes=schwarz schwarze=schwarz
 farbige=farbig farbiger=farbig aktive=aktiv adlige=adlig adligen=adlig sonstige=sonstig sonstiges=sonstig freier=frei fremdes=fremd autonome=autonom
 übertrage=übertragen passanten=passant passant=passant kakteen=kaktus lose=los zwillingen=zwilling zwillinge=zwilling sprinte=sprinten marken=marke verdienste=verdienst zwecken=zweck zwecke=zweck bären=bär basen=basis bossen=boss romanen=roman linden=linde güter=gut gütern=gut
 löchrige=löchrig vertrocknete=vertrocknen kristallisierte=kristallisieren kristallisierten=kristallisieren kristallisierter=kristallisieren kristallisiertes=kristallisieren benötigte=benötigen benötigten=benötigen panische=panisch westliche=westlich ungültige=ungültig regelwidrige=regelwidrig vergilbte=vergilbt
 verlies=verlies unterstand=unterstand zugriffe=zugriff zugriffen=zugriff umtriebe=umtrieb umtrieben=umtrieb nähte=naht hinreise=hinreise hinfahrt=hinfahrt spannst=spannen vertut=vertun klone=klon rochen=rochen
 aufmalen=aufmalen aufbrezeln=aufbrezeln herumgesessen=herumsitzen herumsitze=herumsitzen herumsitz=herumsitzen aufgebrezelt=aufbrezeln aufgemalt=aufmalen editierens=editieren mißbilligen=missbilligen mißfallen=missfallen spaße=spaßen spaßt=spaßen gruße=gruß
 bäumefällens=bäumefällen aufzuhübschen=aufhübschen ebendiese=ebendieser ebendieser=ebendieser ebendiesen=ebendieser ebendiesem=ebendieser ebendieses=ebendieser wiederzuverwenden=wiederverwenden angebeteter=anbeten angebetete=anbeten bestreichen=bestreichen blütenweißesten=blütenweiß blütenweiß=blütenweiß
 erstbeste=erstbester erstbesten=erstbester erstbester=erstbester hinterwälder=hinterwäldler erdrisse=erdriss drachenjunges=drachenjunges drachenjungen=drachenjunges rumtrödeln=rumtrödeln aufmal=aufmalen aufbrezel=aufbrezeln
 verehrtester=verehren verdienteste=verdient raffinierteste=raffiniert verrückteste=verrückt gebildetsten=gebildet begehrteste=begehren motivierteste=motivieren verfluchteste=verfluchen gestählt=stählen gestählte=stählen
 mindere=minder flaue=flau bleiche=bleich esoteriker=esoteriker kreischern=kreischer pirschern=pirscher winterern=winter felsspalter=felsspalter questgiver=questgiver yabusame=yabusame entschleunigen=entschleunigen verunmöglichen=verunmöglichen hauseigen=hauseigen landeseigen=landeseigen
 tuberkulose=tuberkulose werbeanzeige=werbeanzeige kleinanzeige=kleinanzeige kohorte=kohorte zuversicht=zuversicht stewart=stewart""")
_w("""gefällt=gefallen tränke=trank schwingen=schwinge schwärmen=schwarm pole=pol mais=mais jeans=jeans guts=guts montage=montage auguste=auguste hinzulegen=hinlegen hinzugeben=hinzugeben hinzunehmen=hinzunehmen hinzuziehen=hinzuziehen
 aufwachst=aufwachen wachst=wachen trügen=trügen zugestanden=zugestehen erpicht=erpicht schrammen=schramme mimen=mime ohrfeigen=ohrfeige flößen=floß deutsche=deutsch deutschen=deutsch deutscher=deutsch deutsches=deutsch
 interessierten=interessieren interessierte=interessieren interessiert=interessieren entsetzt=entsetzen geschickter=geschickt geschickte=geschickt geschickten=geschickt geschicktes=geschickt vertraute=vertraut vertrauten=vertraut vertrauter=vertraut vertrautes=vertraut
 vorsitzende=vorsitzender vorsitzenden=vorsitzender vorsitzender=vorsitzender reisende=reisender reisenden=reisender reisender=reisender überlebende=überlebender überlebenden=überlebender überlebender=überlebender überfahrt=überfahrt
 legende=legende legenden=legende inbegriffen=inbegriffen angemessene=angemessen angemessenen=angemessen angemessen=angemessen""")
_w("""gelegen=liegen geborgen=bergen gesonnen=gesonnen gedulden=gedulden geleiten=geleiten gereichen=gereichen gestehen=gestehen borgen=borgen hingehören=hingehören aneinandergeraten=aneinandergeraten nachgesonnen=nachsinnen
 gefährte=gefährte gefährten=gefährte gefährtin=gefährtin gefährt=gefährt gefährts=gefährt fächern=fächer unterentwickelt=unterentwickelt untertrainiert=untertrainiert unterbesetzt=unterbesetzt
 auserwählte=auserwählter auserwählten=auserwählter auserwählter=auserwählter vorgesetzte=vorgesetzter vorgesetzten=vorgesetzter vorgesetzter=vorgesetzter gesandte=gesandter gesandten=gesandter gesandter=gesandter gelehrte=gelehrter gelehrten=gelehrter gelehrter=gelehrter
 angebeteten=anbeten angedenken=angedenken gestaune=gestaune funden=finden garden=garden kleingeist=kleingeist kleingeister=kleingeist geschnetzeltes=geschnetzeltes eingemachte=eingemachtes eingemachtes=eingemachtes erspartes=erspartes
 verbundeter=verbündeter verbündete=verbündeter verbündeten=verbündeter verbündeter=verbündeter verbündetes=verbündeter verbündetem=verbündeter 
 verletzte=verletzen verletzten=verletzen angehörige=angehöriger angehörigen=angehöriger jugendliche=jugendlicher jugendlichen=jugendlicher jugendlicher=jugendlicher untergebene=untergebener untergebenen=untergebener""")
_w("""verlorene=verlieren verlorenen=verlieren verlorener=verlieren verlorenes=verlieren hineingeraten=hineingeraten reingeraten=reingeraten durcheinandergeraten=durcheinandergeraten hinzugelangen=hinzugelangen hierhergelangen=hierhergelangen hierhergelangt=hierhergelangen
 beigemessen=beimessen dynamaximiert=dynamaximieren megaentwickelt=megaentwickeln megaentwickelte=megaentwickeln megaentwickelten=megaentwickeln megaentwickeltes=megaentwickeln megaentwickelter=megaentwickeln terakristallisiert=terakristallisieren terakristallisierte=terakristallisieren terakristallisierten=terakristallisieren
 invertiert=invertieren signiert=signieren parodiert=parodieren platziert=platzieren hinfortgeweht=hinfortwehen abgeschotteten=abschotten kielgeholt=kielholen hinzuzugewinnen=hinzugewinnen""")
_w("""gefangen=fangen gefangene=fangen gefangenen=fangen gefangener=fangen gefangenes=fangen gefangenem=fangen näher=nah nähere=nah näheren=nah näheres=nah starren=starren schalt=schalten meditieren=meditieren munden=munden widerhallen=widerhallen stressen=stressen
 schleimen=schleimen schnäuzen=schnäuzen kneten=kneten glotzen=glotzen prosten=prosten ratzen=ratzen protzen=protzen prügeln=prügeln zelten=zelten wedeln=wedeln sichten=sichten erbebte=erbeben
 meinesgleichen=seinesgleichen deinesgleichen=seinesgleichen seinesgleichen=seinesgleichen ihresgleichen=seinesgleichen unseresgleichen=seinesgleichen euresgleichen=seinesgleichen""")
_w("""würd=werden hätt=haben möcht=mögen wusst=wissen rangmatches=rangmatch überlass=überlassen platziere=platzieren ruh=ruhen grüß=grüßen biss=beißen furcht=furcht übelst=übel schuppe=schuppe böses=böse nirgends=nirgends samt=samt time=time muckis=mucki sacht=sacht
 leader=leader fache=fach fachen=fach player=player gegenübers=gegenüber glitzernde=glitzern glitzerndes=glitzern glitzernder=glitzern flüster=flüstern host=host kneifer=kneifer draufhaben=draufhaben post=post orangen=orange best=best nutzer=nutzer gesünder=gesund interviewer=interviewer like=like likes=like
 stylishe=stylish ps=ps geheimgewürze=geheimgewürz rocken=rocken schnarcher=schnarcher umschweife=umschweife punker=punker farborden=farborden finstre=finster interviewen=interviewen chillen=chillen indigoblaue=indigoblau urks=urks pokéradare=pokéradar überblicken=überblicken dreier=dreier muse=muse
 cht=cht japs=japs kombus=kombu screen=screen didier=didier fata=fata raues=rau bes=bes et=et kristallene=kristallen kristallenen=kristallen metallene=metallen metallenen=metallen metallener=metallen metallenes=metallen mancherorts=mancherorts begabte=begabt begabten=begabt oranger=orange
 us=us dannen=dannen nimmer=nimmer zücken=zücken dergleichen=dergleichen erweise=erweisen esches=esche haushalten=haushalt hippen=hip hippe=hip vereinzelt=vereinzelt wiederzuerwecken=wiedererwecken blass=blass ehesten=eher flinklinge=flinkling ladies=lady schufte=schuften weltfrieden=weltfrieden
 flower=flower schiefe=schief schwächelnden=schwächeln rocker=rocker stütze=stütze zauberer=zauberer andernfalls=andernfalls anderenfalls=anderenfalls golfer=golfer grafiker=grafiker johannes=johannes superreicher=superreich superreiche=superreich superreichen=superreich türkisgrüne=türkisgrün zerklüfteten=zerklüftet zerklüftete=zerklüftet
 davonzuwehen=davonwehen hochstufen=hochstufen kreativer=kreativ neune=neun number=number verflixte=verflixt äs=äs aut=aut idylle=idylle magenknurrer=magenknurrer bestücke=bestücken cherens=cheren fesches=fesch fescher=fesch fesche=fesch gewahr=gewahr irres=irre rückerstattet=rückerstatten schnipse=schnipsen schäm=schämen tack=tack
 treib=treiben vage=vage vierfachen=vierfach whale=whale wiederaufbauen=wiederaufbauen zocken=zocken öfteren=oft öfters=oft öfter=oft engineer=engineer herzallerliebstes=herzallerliebst herzallerliebsten=herzallerliebst https=https lehn=lehnen markier=markieren naturbelassenen=naturbelassen nova=nova schneelanden=schneeland
 xavier=xavier zugange=zugange zück=zücken asse=ass basketballer=basketballer deliver=deliver eisenbahner=eisenbahner entre=entre extremst=extrem fiepen=fiepen geheuer=geheuer glotzer=glotzer herumzustehen=herumstehen hisse=hissen hyperballs=hyperball kristallklaren=kristallklar kristallklare=kristallklar lei=lei maine=maine
 modetickets=modeticket rückkehrer=rückkehrer seufzer=seufzer signierten=signieren signierter=signieren signierte=signieren spaghetti=spaghetti supergerne=supergern unsereins=unsereiner verlorengegangene=verlorengehen vertikaler=vertikal vergift=vergiften adele=adele alberne=albern alia=alia bestrichenen=bestreichen better=better bleich=bleich
 dang=dang durchdacht=durchdenken einschüchternde=einschüchtern glücksspieler=glücksspieler ishige=ishige kampferprobten=kampferprobt malochen=malochen modebewusste=modebewusst mt=mt phone=phone sander=sander schneebedeckte=schneebedeckt vereinbaren=vereinbaren verhassten=verhasst verhasste=verhasst wohlwollen=wohlwollen wolkenpeilers=wolkenpeiler
 öder=öde aberglauben=aberglaube absperrbögen=absperrbogen almost=almost badeshorts=badeshorts banger=bang beend=beenden blocken=blocken""")
_w("""dynamaximierte=dynamaximieren dynamaximierten=dynamaximieren dynamaximierter=dynamaximieren dynamaximiertes=dynamaximieren""")
_w("""ausflugsorte=ausflugsort klauenhieben=klauenhieb tschuldige=entschuldigen siten=siten encounter=encounter file=file versuken=versuken dente=dente relaxen=relaxen näschte=näschte möschte=möschte ände=ände gamecenter=gamecenter freshe=freshe erschte=erschte
 dackte=dackte afte=afte lte=lte kennenzuler=kennenzuler kennenzule=kennenzule petite=petite geschrottete=schrotten gechillte=chillen dreinblickten=dreinblicken superselten=superselten supersten=supersten bissspuren=bissspur commandern=commander""")
_w("""achten=achten morgengrauen=morgengrauen morgengrauens=morgengrauen einheimische=einheimischer einheimischen=einheimischer einheimischer=einheimischer erziehungsberechtigte=erziehungsberechtigter erziehungsberechtigten=erziehungsberechtigter erziehungsberechtigter=erziehungsberechtigter
 schmackes=schmackes fremde=fremd fremden=fremd fremder=fremd fremdem=fremd innere=inner inneren=inner innerer=inner inneres=inner innerem=inner streamer=streamer streamern=streamer streamers=streamer teleporter=teleporter teleportern=teleporter teleporters=teleporter programmer=programmer programmers=programmer
 allerletzte=allerletzter allerletzten=allerletzter allerletzter=allerletzter allerletztes=allerletzter vent=vent must=must puppet=puppet market=market wells=wells title=title sacke=sacken summen=summen schleck=schlecken schlecken=schlecken zirpen=zirpen zoomen=zoomen""")
_w("""zugekniffenen=zukneifen missbilligen=missbilligen schnippeln=schnippeln piksen=piksen picknicken=picknicken flashen=flashen flexen=flexen skaten=skaten rollerskaten=rollerskaten shampoonieren=shampoonieren zoffen=zoffen schrotten=schrotten sharen=sharen warpen=warpen
 pinker=pink wippen=wippe kreischer=kreischer seegrasulber=seegrasulber menschenskinder=menschenskind erweichen=erweichen chillax=chillaxen bräucht=brauchen bräuchte=brauchen""")
_w("""oft=oft angehört=angehören quill=quill stählen=stählen kost=kost press=press back=back aeoseinsetzt=einsetzen aeoskostet=kosten ds=ds pcs=pc get=get st=st kt=kt rt=rt pos=pos ags=ags yt=yt ht=ht gesteht=gestehen gesteh=gestehen gedenkt=gedenken eit=eit
 gelegene=liegen gelegenen=liegen gelegener=liegen gelegenem=liegen gelegenes=liegen gemeinen=gemein gemeine=gemein gemeiner=gemein gemeines=gemein gemeinem=gemein geschöpfen=geschöpf faß=fass fasses=fass fässer=fass fässern=fass geschickt=geschickt schicke=schicken
 ergekommen=ergekommen milk=melken brachten=bringen""")
# 'l', 't' and the like: letters of buttons and abbreviations stay what they are
NOTADJ={'gerade','eben'}
def hanta(w,cap):
    h,t=an(w.capitalize() if cap else w); return newspell(h.lower()),t
def _verb_of(p):
    """the verb of the uninflected past participle p"""
    v=de2.pp(p)
    if v and (v in LEML or v.endswith('ieren') or v in de2.V or v in de2.G or any(v.startswith(x) and v[len(x):] in LEML for x in de2.PRESET)): return v
    d=DL.get(p)
    if d and isverb(d) and d!=p: return newspell(d)
    h,t=an(p)
    if t=='VV(PP)' and newspell(h) in LEML and h.endswith('n'): return newspell(h)
    return None
def participle(w):
    """('pp'|'end', uninflected participle) or None"""
    h,t=hanta(w,False)
    if t=='VV(PP)' and h!=w: return 'pp',w
    c=[]
    if t.startswith('ADJ'): c=[h,w]
    b=de2.base_adj(w)
    if b: c.append(b)
    if w in LEML: c.append(w)
    for x in dict.fromkeys(c):
        if x.endswith('nd') and x[:-1].endswith('n') and (x[:-1] in LEML and an(x[:-1])[1].startswith('VV') or any(x.startswith(q) and x[len(q):-1] in LEML and an(x[len(q):-1])[1].startswith('VV') for q in de2.PRESET)): return 'end',x
        hx,tx=an(x)
        if tx=='VV(PP)' and hx!=x and (x.endswith(('t','n'))): return 'pp',x
    if w.endswith('nd') and w[:-1] in LEML and w[:-1].endswith('n'): return 'end',w
    return None
INSEP=('be','ver','er','ent','zer','miss','über','unter','wider','hinter','um','durch','emp','voll')
def weak_pp(v):
    """the regular participles of the verb v: begeistern -> begeistert, faulenzen -> gefaulenzt, ausbüxen -> ausgebüxt"""
    st=v[:-2] if v.endswith('en') else v[:-1]
    out={st+'t',st+'et','ge'+st+'t','ge'+st+'et'}
    for p in de2.PRESET:
        if v.startswith(p) and len(v)>len(p)+2: out|={p+'ge'+st[len(p):]+'t',p+'ge'+st[len(p):]+'et'}
    if not v.endswith('ieren') and not v.startswith(INSEP): out-={st+'t',st+'et'}
    return out
def list_pp(x):
    """the verb the word list gives for the uninflected participle x, None if x is no participle"""
    d=DL.get(x)
    if not d or d==x or not isverb(d): return None
    d=newspell(d)
    if x in weak_pp(d): return d
    if x.endswith('en') and x!=d and (re.match(r'(?:%s|)ge'%'|'.join(sorted(de2.PRESET,key=len,reverse=True)),x) or x.startswith(INSEP)) and an(x)[1]!='VV(INF)': return d
    return None
SUFA=re.compile(r'(?:ig|lich|isch|bar|sam|haft|los|förmig|artig|farben|ähnlich|end|reich|voll|arm|frei|fähig|mäßig|wertig|fest|hart|weich|stark|schwach|schwer|groß|klein|lang|breit|dick|dünn|tief|hoch|schnell|schön|rot|blau|grün|gelb|weiß|schwarz|braun|grau|lila|rosa|bunt|dunkel|hell|warm|kalt|heiß|klar|frisch|bewusst|bedeckt|erprobt|begeistert|süß|sauer|scharf|spitz|rund|ell|al|iv|är|ös|ant|ent|abel|ibel|iert|elt|ert|tzt|ckt|gt|cht|sicher|bereit|echt|jung|neu|leer|gleich)$')
def triple_compound(w):
    """Biss|spuren, Roll|läden: three equal letters because two words meet"""
    for m in re.finditer(r'(.)\1\1',w):
        for k in (m.start()+1,m.start()+2):
            p,s=w[:k],w[k:]
            if de2.known_first(p) and len(s)>=4 and (s in LEMN or s in DN or s in DL or s in LEML): return True
    return False
# imperatives and the word stems of sound and action words (seufz, kicher) that are no verb forms but words of their own
EXINF=set("""stärke gar deck schade eich tipp bell wach fehl schrei schuld geduld verzehr ausdauer rage scheu stopp munter ausschau wärme sicht angel würze fülle anlass verdächtig kürze rank perl end forsch klappe buh balg quatsch turn trab rauf ausstoß
 reinfall zusammenhalt wett zumute einhalt schläfer belang steig miss heimkehr zuteil umkehr spuk sam speis lot list eintausch nachschlag nachfrage durchreise balz mix geschoss verbleib nachbau geleit unterteil schneid rutsch nachfolge
 nachfahre genüge braus spieß prügel presse les feil schlitz einschlag umkleide wiederkehr vorspiel geheiß fieber betreff abreise web walt wall reim prall nachspiel lehr heimreise gewonn getrag gebor getroff geseh gegeb gefund einlass
 absage weiterreise spott schauder kringel geißel befall anreise abspann zuruf wiedererhalt werbe ohrfeige mops lotse zusage weiterverkauf wat sporn schwank ras heuer bums abwasch andauer münz senke irr gesell tüt hops check""".split())
def final(w,cap):
    """(dictionary form, reason) of the raw word form w; reason None: as the lemmatizer has it"""
    old=de2.F_.lemma(w)
    if not old: return old,None
    if re.search(r'(.)\1\1',w) and w not in HAND3 and not triple_compound(w): return w,(None if old==w else 'drawn out')      # daaanke: spellings.py finds the word
    n,why=_final(w,cap,old)
    if n!=old and why is None: why='list'
    return (n,why if n!=old else None)
def _final(w,cap,old):
    if w in HAND3: return HAND3[w],'by hand'
    n,why=de2.best(w,cap,old)
    if why=='by hand' or w in de2.HAND: return n,why
    if n in de2.FUNC or w in de2.FUNC or w in de2.LF.NAMES['de'] or w in de2.ADV or len(w)<3 or re.search(r'(.)\1\1',w): return n,why
    for x in (w,de2.base_adj(w)):
        if x and x in KEEP_PP: return newspell(x),'participle as adjective'
    r=participle(w)
    if r and cap:
        dn=DN.get(w) or (w if w in LEMN else None)
        # a noun that only looks like a participle: Gerichten, Gefühlen, Überfahrt
        if dn and r[1]==w and (dn!=w or not w.endswith(('t','nd'))) or dn and r[1]!=w and not w.startswith(r[1]): r=None
        elif w=='überfahrt': r=None
    if r:
        k,p=r
        if k=='end': 
            if p in KEEP_END or p.startswith('un') and not p.startswith('unter'): return newspell(p),'participle as adjective'
            return newspell(p[:-1]),'participle'
        elif not (cap and w in LEMN and DN.get(w,w)==w and not w.endswith(('t','te','ten','ter','tes'))) and not an(w)[1]=='VV(INF)':
            if p in KEEP_PP or p.startswith('un') and not p.startswith('unter'): return newspell(p),'participle as adjective'
            v=_verb_of(p)
            if v and v!='stehlen' or v=='stehlen' and p=='gestohlen': return v,'participle'
    if not isverb(n):
        for x in dict.fromkeys((w,de2.base_adj(w) or w,DL.get(w) or w)):
            if cap and x!=w and w in LEMN and DN.get(w)==w and not w.endswith(('te','ten','ter','tes')): continue
            v=list_pp(x) if x not in KEEP_PP else None
            if v and not (cap and w in LEMN and not w.endswith(('t','te','ten','ter','tes'))): return v,'participle'
    d=(DN if cap else DL).get(w) or (w if w in (LEMN if cap else LEML) else None)
    d=newspell(d) if d else None
    h,t=hanta(w,cap)
    if d and d==h and d!=n:
        if d+'r'==n or d==n+'e': return n,why                                     # Fremder, Toter; schwarz (not schwarze)
        if cap and d==w and w.endswith('n') and n in LEMN: return n,why           # Schrammen: Schramme, not the verb
        if d!=w and not d.endswith('n') and isverb(n) and an(n)[1]=='VV(INF)' and d not in KEEP_PP and d not in KEEP_END:
            return n,why                                                          # überfüllten: überfüllen
        if d!=w:
            q=participle(d)
            if q and q[0]=='pp' and q[1] not in KEEP_PP and not q[1].startswith('un'):
                v=_verb_of(q[1])
                if v: return v,'participle'
        return d,'word list'
    if cap and n==w[:-2] and w.endswith('er') and d is None and h==w and not SUFA.search(w[:-2]) and not any(DN.get(s,s)!=s for p,s in de2.splits(w) if de2.known_first(p)): return w,'noun'   # Kneifer, Golfer
    if n==w and w not in LEMN and w not in LEML and w not in de2.LF.NAMES['de']:
        for v in ((w+'en',w+'n') if w.endswith(('el','er','e')) else (w+'en',)):
            if v in LEML and isverb(v) and w not in EXINF: return v,'imperative or stem'
        if not cap and t.startswith('ADJ') and h!=w and w.startswith(h) and w[len(h):] in ('e','en','er','es','em','ere','eren','erer','eres','ste','sten','ster','stes','este','esten','ester','estes') and (SUFA.search(h) or h in de2.V): return h,'adjective'
    return n,why
