"""Writes inputs/two_forms.tsv: word forms that belong to two dictionary words, for twoforms.py; (new, 12-27).

German (DE): a noun with a capital, a verb or an adjective without: "raw:lower:upper"; "raw+" when the form is an infinitive as well, so
that a capital can be the noun (in Kämpfen, in fights) or the infinitive (beim Kämpfen, while fighting). Taken from the 1,157 word
forms that the counted text has in both spellings and for which HanTa gives two words; all were read, and only forms of a real noun are
listed (not das Gute, Neues: the adjective).
French (FR_AUX): past participles that are nouns or adjectives as well and that the dictionaries of word_forms/fr3.py filed under those:
the verb after a form of avoir or être. All 124 with such a use were read (4 lines each); surfait, féru, orangé, foncées, carrés are
adjectives there too. (FR_ANT): present participles that are adjectives or nouns as well, from Lefff's gerunds: "own" keeps the word of its
own outside en ...-ant; "obj" is the verb before an object or a place too; "verb" is the verb unless an article, être or très stands before
it (the ones the text uses as a verb in at least four of five places).
Usage: two_forms.py (needs the scratch counts fr_ant2.pkl of the run for FR_ANT; the file written is the result)."""
import csv, os, pickle, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DE = """würde:werden:würde macht:machen:macht kämpfe:kämpfen:kampf kämpfen+:kämpfen:kampf frage:fragen:frage fragen+:fragen:frage stärke:stärken:stärke stärken+:stärken:stärke glaube:glauben:glaube
suche:suchen:suche waren:sein:ware bleibe:bleiben:bleibe bleiben+:bleiben:bleibe schau:schauen:schau spielen+:spielen:spiel spiele:spielen:spiel sorgen:sorgen:sorge sorge:sorgen:sorge stellen:stellen:stelle stelle:stellen:stelle
reise:reisen:reise reisen+:reisen:reise versuchen+:versuchen:versuch versuche:versuchen:versuch ruhe:ruhen:ruhe pass:passen:pass bitten+:bitten:bitte reden+:reden:rede rede:reden:rede tausch:tauschen:tausch arbeiten+:arbeiten:arbeit
wünsche:wünschen:wunsch wünschen+:wünschen:wunsch gewinne:gewinnen:gewinn tritt:treten:tritt fallen+:fallen:falle falle:fallen:falle stimme:stimmen:stimme stimmen:stimmen:stimme träume:träumen:traum träumen+:träumen:traum
schätze:schätzen:schatz schätzen+:schätzen:schatz gerät:geraten:gerät schlag:schlagen:schlag tipp:tippen:tipp regeln:regeln:regel tat:tun:tat taten:tun:tat folgen+:folgen:folge teilen+:teilen:teil teile:teilen:teil stand:stehen:stand
fang:fangen:fang berge:bergen:berg bergen:bergen:berg pflanzen:pflanzen:pflanze pflanze:pflanzen:pflanze lüfte:lüften:luft siege:siegen:sieg siegen+:siegen:sieg versteck:verstecken:versteck verstecke:verstecken:versteck stahl:stehlen:stahl
feiern+:feiern:feier feier:feiern:feier krallen:krallen:kralle kralle:krallen:kralle verlass:verlassen:verlass ziele:zielen:ziel zielen:zielen:ziel klang:klingen:klang klinge:klingen:klinge schwächen:schwächen:schwäche rufe:rufen:ruf
kriegen+:kriegen:krieg kriege:kriegen:krieg griff:greifen:griff griffen:greifen:griff berichten+:berichten:bericht brauch:brauchen:brauch wette:wetten:wette schloss:schließen:schloss rate:raten:rate auftritt:auftreten:auftritt besuche:besuchen:besuch
strahlen+:strahlen:strahl blicken+:blicken:blick blicke:blicken:blick blättern:blättern:blatt riss:reißen:riss rissen:reißen:riss antworten+:antworten:antwort probe:proben:probe proben+:proben:probe schrei:schreien:schrei schreie:schreien:schrei
formen:formen:form gestalten:gestalten:gestalt gefahren:fahren:gefahr scheren:scheren:schere schere:scheren:schere wache:wachen:wache wachen+:wachen:wache ehren:ehren:ehre meistern+:meistern:meister weisen:weisen:weise laufe:laufen:lauf
gebieten:gebieten:gebiet befehle:befehlen:befehl befehlen+:befehlen:befehl schnitt:schneiden:schnitt nerven:nerven:nerv schluck:schlucken:schluck angriffen:angreifen:angriff fass:fassen:fass schmerzen:schmerzen:schmerz stürzen+:stürzen:sturz
stürze:stürzen:sturz wolle:wollen:wolle fällen:fällen:fall schreck:schrecken:schreck gründen:gründen:grund gründe:gründen:grund mühen:mühen:mühe grüße:grüßen:gruß bilde:bilden:bild zahlen:zahlen:zahl räumen+:räumen:raum räume:räumen:raum
decke:decken:decke decken:decken:decke jammer:jammern:jammer enden+:enden:ende speisen:speisen:speise blase:blasen:blase pflege:pflegen:pflege wärme:wärmen:wärme eile:eilen:eile schweife:schweifen:schweif verstand:verstehen:verstand
beweise:beweisen:beweis bedarf:bedürfen:bedarf baue:bauen:bau bauten:bauen:bau scharen:scharen:schar begriff:begreifen:begriff begriffen:begreifen:begriff rollen:rollen:rolle verdienst:verdienen:verdienst strecken:strecken:strecke
drang:dringen:drang wundern+:wundern:wunder kreisen+:kreisen:kreis male:malen:mal rast:rasen:rast lehren+:lehren:lehre lehre:lehren:lehre fliege:fliegen:fliege hülle:hüllen:hülle wiesen:weisen:wiese schulen:schulen:schule schultern:schultern:schulter
ernten+:ernten:ernte lumpen:lumpen:lump fischen+:fischen:fisch fische:fischen:fisch streiche:streichen:streich angeboten:anbieten:angebot lande:landen:land lügen+:lügen:lüge lüge:lügen:lüge gaben:geben:gabe bahnen:bahnen:bahn sprachen:sprechen:sprache
hänge:hängen:hang schrauben:schrauben:schraube leiste:leisten:leiste opfern+:opfern:opfer gehör:gehören:gehör spenden:spenden:spende spende:spenden:spende zeugen:zeugen:zeuge vorhersagen:vorhersagen:vorhersage hüte:hüten:hut hüten+:hüten:hut
ringe:ringen:ring ringen+:ringen:ring knöpfe:knöpfen:knopf knöpfen:knöpfen:knopf schwamm:schwimmen:schwamm wiege:wiegen:wiege schwärme:schwärmen:schwarm stoß:stoßen:stoß schienen:scheinen:schiene stürme:stürmen:sturm stürmen+:stürmen:sturm
weide:weiden:weide eintritt:eintreten:eintritt verlaufe:verlaufen:verlauf preisen:preisen:preis backe:backen:backe fackeln:fackeln:fackel strömen:strömen:strom mustern:mustern:muster werten:werten:wert nachkommen:nachkommen:nachkomme
pfeife:pfeifen:pfeife pfeifen+:pfeifen:pfeife blitzen:blitzen:blitz klagen:klagen:klage hinweisen:hinweisen:hinweis reihen:reihen:reihe ahnen:ahnen:ahn betten:betten:bett zwang:zwingen:zwang anstand:anstehen:anstand bestand:bestehen:bestand
fluten:fluten:flut deck:decken:deck braut:brauen:braut streife:streifen:streife rätseln:rätseln:rätsel ausreden:ausreden:ausrede winden:winden:wind wehr:wehren:wehr scherze:scherzen:scherz gesellen:gesellen:geselle spinne:spinnen:spinne
leuchte:leuchten:leuchte schneide:schneiden:schneide zimmern:zimmern:zimmer locke:locken:locke schleifen:schleifen:schleife hecken:hecken:hecke spalten:spalten:spalte trank:trinken:trank schütze:schützen:schütze bremsen+:bremsen:bremse
reizen:reizen:reiz ausdrücke:ausdrücken:ausdruck trieb:treiben:trieb reime:reimen:reim reimen:reimen:reim falten:falten:falte hallen:hallen:halle betrug:betragen:betrug türmen:türmen:turm schildern:schildern:schild sonnen:sonnen:sonne pumpen:pumpen:pumpe
gruben:graben:grube erben:erben:erbe vergleiche:vergleichen:vergleich anrufe:anrufen:anruf genüge:genügen:genüge boten:bieten:bote messe:messen:messe verband:verbinden:verband pauke:pauken:pauke pauken:pauken:pauke rutsche:rutschen:rutsche
schäume:schäumen:schaum peitschen:peitschen:peitsche schminke:schminken:schminke senke:senken:senke streite:streiten:streit trauern:trauern:trauer erfolgen:erfolgen:erfolg häuten:häuten:haut binde:binden:binde kleide:kleiden:kleid
trommeln+:trommeln:trommel verleih:verleihen:verleih strafen:strafen:strafe drucke:drucken:druck küsse:küssen:kuss sperre:sperren:sperre knick:knicken:knick löffeln:löffeln:löffel filtern:filtern:filter splittern:splittern:splitter lotse:lotsen:lotse
hacke:hacken:hacke werft:werfen:werft
runde:rund:runde runden:rund:runde alter:alt:alter jungen:jung:junge ferne:fern:ferne tiefe:tief:tiefe finale:final:finale treue:treu:treue reife:reif:reife stille:still:stille faden:fade:faden wunden:wund:wunde matte:matt:matte matten:matt:matte
moderne:modern:moderne offensive:offensiv:offensive defensive:defensiv:defensive platten:platt:platte strenge:streng:strenge alternative:alternativ:alternative dürre:dürr:dürre weite:weit:weite enge:eng:enge leere:leer:leere frische:frisch:frische
zentrale:zentral:zentrale antike:antik:antike"""
# (12-27, later) found by comparing how a form is translated with and without its capital (variants/decase.py): form, without, with, rule. The rules
# are those of twoforms._de: start-low, a word that begins sentences without being the noun (Wegen des Sturms); start-adjective; name: and
# english:, the English line tells
DE_MORE = r"""krall krallen krall capital
grad gerade grad start-low
schwingen schwingen schwinge infinitive
haut hauen haut start-low
lob loben lob capital
klauen klauen klaue capital
puste pusten puste capital
klingen klingen klinge capital
backen backen backe infinitive
treue treu treue start-adjective
dreh drehen dreh capital
schwärmen schwärmen schwarm capital
schweifen schweifen schweif capital
ranken ranken ranke capital
putz putzen putz start-low
roll rollen roll start-low
all alle all start-low
spitzen spitz spitze adjective
gewissen gewiss gewissen start-low
wegen wegen weg start-low
ruf rufen ruf capital
sage sagen sage capital
sagen sagen sage infinitive
naht nahen naht capital
schlappe schlapp schlappe start-adjective
warte warten warte start-low
sucht suchen sucht start-low
grade gerade grad start-low
fliegen fliegen fliege infinitive-low
leuchten leuchten leuchte infinitive-low
weinen weinen wein infinitive-low
glauben glauben glaube capital
wand winden wand capital
unterschied unterscheiden unterschied capital
wende wenden wende capital
lese lesen lese capital
flossen fließen flosse capital
pack packen pack start-low
biss beißen biss capital
strich streichen strich capital
maß messen maß capital
maßen messen maß capital
weine weinen wein start-low
betrieben betreiben betrieb capital
austritt austreten austritt capital
antritt antreten antritt capital
red reden red capital
aufstand aufstehen aufstand capital
sinnen sinnen sinn capital
sitze sitzen sitz capital
gebot gebieten gebot capital
floh fliehen floh capital
verbündeten verbünden verbündeter capital
platze platzen platz capital
unterschieden unterscheiden unterschied capital
kippe kippen kippe capital
weihe weihen weihe capital
spross sprießen spross capital
schloß schließen schloss capital
riß reißen riss capital
schleppe schleppen schleppe capital
taufe taufen taufe capital
bummel bummeln bummel capital
vertrieb vertreiben vertrieb capital
unterhalt unterhalten unterhalt capital
bremse bremsen bremse capital
grase grasen gras capital
brecht brechen brecht capital
penn pennen penn capital
klatsche klatschen klatsche capital
verbot verbieten verbot capital
predigt predigen predigt capital
ausstieg aussteigen ausstieg capital
blast blasen blast capital
abgaben abgeben abgabe capital
ertrag ertragen ertrag capital
staube stauben staub capital
haft haften haft capital
wachs wachsen wachs capital
aufbauten aufbauen aufbau capital
qualm qualmen qualm capital
schaukel schaukeln schaukel capital
jagst jagen jagst capital
schnalle schnallen schnalle capital
wippe wippen wippe capital
schliche schleichen schlich capital
flick flicken flick capital
wucher wuchern wucher capital
mord morden mord capital
morde morden mord capital
drift driften drift capital
wedel wedeln wedel capital
griffe greifen griff capital
ahn ahnen ahn capital
hänsel hänseln hänsel capital
schützen schützen schütze infinitive
messen messen messe infinitive
hängen hängen hang infinitive
sitzen sitzen sitz infinitive
raten raten rate infinitive
vereinen vereinen verein infinitive
lüften lüften luft infinitive
wetten wetten wette infinitive
wiegen wiegen wiege infinitive
locken locken locke infinitive
lagern lagern lager infinitive
segeln segeln segel infinitive
anrufen anrufen anruf infinitive
irren irren irre infinitive
urteilen urteilen urteil infinitive
binden binden binde infinitive
tönen tönen ton infinitive
steuern steuern steuer infinitive
grüßen grüßen gruß infinitive
aufrufen aufrufen aufruf infinitive
spiegeln spiegeln spiegel infinitive
hacken hacken hacke infinitive
zusammenhängen zusammenhängen zusammenhang infinitive
planen planen plane infinitive
wehen wehen wehe infinitive
fesseln fesseln fessel infinitive
tasten tasten taste infinitive
spinnen spinnen spinne infinitive
zweifeln zweifeln zweifel infinitive
grillen grillen grille infinitive
buchen buchen buche infinitive
küssen küssen kuss infinitive
schlachten schlachten schlacht infinitive
streichen streichen streich infinitive
lasten lasten last infinitive
knien knien knie infinitive
lehnen lehnen lehne infinitive
mieten mieten miete infinitive
listen listen liste infinitive
weiden weiden weide infinitive
spritzen spritzen spritze infinitive
gliedern gliedern glied infinitive
vögeln vögeln vogel infinitive
sperren sperren sperre infinitive
brauen brauen braue infinitive
erwachsene erwachsen erwachsener start-adjective
erwachsenen erwachsen erwachsener start-adjective
dichter dicht dichter start-adjective
taube taub taube start-adjective
toten tot toter start-adjective
freiwillige freiwillig freiwilliger start-adjective
einheimischer einheimisch einheimischer start-adjective
scheuer scheu scheuer start-adjective
vierer vier vierer start-adjective
totem tot totem start-adjective
runde rund runde capital
runden rund runde capital
violette violett violette name:jacinthe
gewohnt gewohnt wohnen english:\bliv(?:e|ed|es|ing)\b|\bhome\b
junge jung junge start-adjective
tiefen tief tiefe start-adjective
folge folgen folge capital
fülle füllen fülle capital
nähten nähen naht capital
rollen rollen rolle infinitive
versuch versuchen versuch capital
verrat verraten verrat capital
lauf laufen lauf capital
spiel spielen spiel capital
schlaf schlafen schlaf capital
besuch besuchen besuch capital
kauf kaufen kauf capital
koch kochen koch capital
bau bauen bau capital
fall fallen fall capital
rolle rollen rolle capital
feuer feuern feuer capital
nerv nerven nerv capital
speicher speichern speicher capital
blick blicken blick capital
regel regeln regel capital
tanz tanzen tanz capital
neige neigen neige capital
futter futtern futter capital
sitz sitzen sitz capital
bild bilden bild capital
platz platzen platz low-only
zauber zaubern zauber capital
wunder wundern wunder capital
zahl zahlen zahl capital
preise preisen preis capital
grab graben grab capital
klaue klauen klaue capital
pumpe pumpen pumpe capital
tische tischen tisch capital
schärfe schärfen schärfe capital
summe summen summe capital
buddel buddeln buddel capital
baller ballern baller capital
berichte berichten bericht capital
abhänge abhängen abhang capital
lichten lichten licht capital
orten orten ort capital
haushalten haushalten haushalt capital
kugeln kugeln kugel capital
schwänzen schwänzen schwanz capital
tagträumen tagträumen tagtraum capital
flöten flöten flöte capital
grenzen grenzen grenze capital
raube rauben raub capital
härte härten härte capital
buche buchen buche capital
style stylen style capital
stocke stocken stock capital
spüle spülen spüle capital
prügel prügeln prügel capital
wirbel wirbeln wirbel capital
trommel trommeln trommel capital
fackel fackeln fackel capital
kick kicken kick capital
box boxen box capital
tau tauen tau capital
floß fließen floß capital
miss messen miss capital
rat raten rat capital
rage ragen rage capital
stillstand stillstehen stillstand capital
teilnahmen teilnehmen teilnahme capital
nachkomme nachkommen nachkomme capital
ansagen ansagen ansage capital
höhlen höhlen höhle capital
schrammen schrammen schramme capital
brettern brettern brett capital
beuteln beuteln beutel capital
mucken mucken mucke capital
rings rings ring start-low
teils teils teil start-low
mittags mittags mittag start-low
schaufeln schaufeln schaufel infinitive
filmen filmen film infinitive
punkten punkten punkt infinitive
hämmern hämmern hammer infinitive
designen designen design infinitive
streamen streamen stream infinitive
ticken ticken tick infinitive
sacken sacken sack infinitive
laichen laichen laich infinitive
coachen coachen coach infinitive
upgraden upgraden upgrade infinitive
neustarten neustarten neustart infinitive
sonnenbaden sonnenbaden sonnenbad infinitive
donnern donnern donner infinitive
rappen rappen rappe infinitive-low
windstille windstill windstille start-adjective
lauer lau lauer start-adjective
einheimische einheimisch einheimischer start-adjective
einheimischen einheimisch einheimischer start-adjective
erwachsener erwachsen erwachsener start-adjective
auserwählte auserwählen auserwählter start-adjective
auserwählten auserwählen auserwählter start-adjective"""
ADJ = set('rund alt jung fern tief final treu reif still fade wund matt modern offensiv defensiv platt streng alternativ dürr weit eng leer frisch zentral antik'.split())
ANT_PREP = set('pendant durant concernant maintenant devant suivant moyennant nonobstant'.split())      # prepositions and adverbs: the verb after en only
ANT_VERB = 'croulant désirant jaillissant renouvelant migrant gardant bruissant résonnant coûtant incombant déclinant altérant dirigeant'.split()
if __name__ == '__main__':
    V = '/home/claude/base/variants/'
    G = pickle.load(open(V + 'fr_ant.pkl', 'rb'))[0]; N, VB, O, EX = pickle.load(open(V + 'fr_ant2.pkl', 'rb'))
    MAP = pickle.load(open(os.path.join(os.environ['BASE_BUILD'], 'forms', 'fr', '_map.pkl'), 'rb'))
    rows = []
    for x in DE.split():
        raw, lo, up = x.split(':'); inf = raw.endswith('+'); raw = raw.rstrip('+'); rows.append(('de', raw, lo, up, 'infinitive' if inf else 'adjective' if lo in ADJ else 'capital'))
    more = {f: (a, b, r) for f, a, b, r in (l.split(' ', 3) for l in DE_MORE.split('\n'))}
    rows = [r for r in rows if r[1] not in more] + [('de', f, *x) for f, x in more.items()]
    for b in sorted(N):
        v = MAP.get(G[b], G[b])
        if v == b: continue
        s = VB[b] / N[b]
        rows.append(('fr', b, v, '', 'ant-own' if b in ANT_PREP else 'ant-verb' if b in ANT_VERB or s >= 0.8 else 'ant-obj' if s >= 0.5 else 'ant-own'))
    assert len({(r[0], r[1]) for r in rows}) == len(rows), [r for r in rows if sum(1 for q in rows if q[:2] == r[:2]) > 1]
    with open(os.path.join(HERE, 'inputs', 'two_forms.tsv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['language', 'form', 'counts_as', 'noun', 'rule']); w.writerows(rows)
    import collections; print(collections.Counter((r[0], r[4]) for r in rows))
