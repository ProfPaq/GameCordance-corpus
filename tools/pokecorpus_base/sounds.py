"""Interjections, cries and other sound words, set aside from keywords (rulebook 5.9a, 12-08/09: "Interjections and other onomatopoeia
are not keywords"; drafts/proposed-method.md, step 2.2); (new, 12-26).

The general corpus's tables mark some interjections as function words (English hey and wow, not hmm or ouch; no French ones but hé and
eh), and none of the cries a game writes. Steps 3-5 read this list next to that mark (steps35/runs.py). In the first four runs of
steps 3-5 the sounds were still counted: in English about four of every ten rare words.
English, French, German: a dictionary form is a sound when
  list      it is in the hand list INTJ (greetings, answers, exclamations, written-out sounds that a dictionary has);
  pattern   it is spelled like one: no vowel (hmmpf, brzzt), a syllable said three times or more (hahaha, fufufu), laughter (gyahaha),
            or a letter three times in a row where the drawn-out rule of spellings.py found no word behind it (kyuuuh); a hyphenated
            word when its parts are such or repeat each other (krik-krik);
  alone     no word list has it (fewer than 20 uses in the general corpus, not among wordfreq's words; no German compound or hyphenated word
            with a known part) and it is only ever cried out: in at least two of three of
            its uses it stands between two punctuation marks with nothing but such unlisted words and sounds, and an exclamation
            mark, a question mark or three dots follow ("Bwam!", "Pirl pirl!"). A name that is only ever called out is set aside
            with them; a speaker's name before a colon is not.
  read      (12-27) it is in inputs/latin_cries.tsv: words of the word lists too (peli, room, robben) that stand, in at least two of three of
            their uses, in lines whose Japanese version is all cries (sounds_ja.tsv); 493 such words were listed and read, 54 were none.
  printed   (12-27) a sound printed as it is heard, marked by signs.py: *sigh*, *seufz*.
  drawn     (12-27) it is spelled with a letter three times in a row in at least two of three of its uses, stands alone in as many, and is an
            uncommon word (zipf under 3.6 in wordfreq): Phooo, counted under pho (a soup), Armaaa! (Armaldo), Tyrooo! (Tyrunt).
Japanese: a dictionary form that UniDic tags as an interjection, a particle, an auxiliary, a conjunction, a pronoun, an adnominal, an affix or
a symbol in most of its uses (the parts of speech step 2.2 sets aside, for words the general corpus lacks), and the mimetic words of
JMdict (tag on-mim; the mimetic lists of the type pages are made apart).
(12-27) A kana word that no word list has and that stands alone between marks is a cry only when the English word linked to it is one, or a
noise (グロロロ, Grrooooo; ガゴン, clang); without a link, when it is spelled like one (a final small tsu or long mark, a small vowel,
a syllable said twice). Before, every such word was set aside, with 2,500 names and compounds among them (バイトリーダー, シャインピンク).
A compound that begins with a prefix (異次元, 不可能) is a noun.
(12-27) line: the Japanese line is all kana, the English line holds no ordinary word (Paaa, Sprrr, Ali ali), and at least two of three of the
word's uses are in such lines: オハ (Passimian), はんにゃ (Sprigatito; 般若, a mask), 442 words, read; names of people are left out. read: the
cries, noises and exclamations among the rare kana words that no word list has, and those whose English line holds one ordinary word
(inputs/ja_cries.tsv, read one by one: 327 words of the 815 that no word list has, 107 of those
whose English line holds one ordinary word, and 77 of the 445 whose reading is a native word: シッシッ, びたん).
Output <BUILD>/manifest/sounds_<lang>.tsv: word, uses, why, example. Usage: sounds.py [ja en fr de]"""
import os, sys, re, csv, gzip, pickle, collections, unicodedata
import config as C, freq as Fq
from toklib import prenorm, preclean
def _s(x): return set(x.split())
INTJ = {
'en': _s("""ah aha ahem ahh ahhh ahoy alas argh aargh arf arrgh atchoo aw aww awww ay aye ayup aiyah badum bah bam baa bing blah blam blech bleh bling boing boo boohoo boop bop bravo brr brrr bye bzz bzzt cha cheep chirp choo ciao clink clunk cock-a-doodle-doo
 cripes crikey dang darn dee doo dooby drat duh dum eek eep egad eh ek er erm ew eww eyah eyup fie fiddlesticks fizz fwee fwip gah gak gasp gee geez giddyup golly goodbye goodness gosh gr grr grrr grunt gulp ha haa haah hah haha hahah hahaha hahahaha hahahahaha har heave da dadada heck heh hehe
 hee heehee hello hey hi hic hiya hm hmm hmmm hmph hmpf ho hoho hohoho hoo hoorah hooray hoy hoorah howdy huff huh huhu hullo hum humph hup hurrah hurray hush huzzah hyah hyuk hyuck ick ich jeez kaboom kapow kerplunk kay lah la lala las lo lalala mm mmm mhm mmhm m'hm
 mwah mwahaha my-my nah nay neigh nom nope oh ohh ohho oho oi oink ok okay okey ole ooh oof ooo oop oopsie oops ouch ouchie ow oy oww oyez pah pff pfft phew phooey pish plop poof pow pst psst psh pshaw puh purr quack ra rah rawr ribbit roar sh shh shhh shoo sigh sniff sniffle
 snort squee squeak swish ta tada ta-da tch thud thump thwack tic toc tick tock tra tsk tut tweet twang ugh uh uhh uhm uh-huh uh-oh um umm uwah vroom wah waah waaah wahey wahoo whee wheee whew whizz whoa whoo whoop whoops whoopsie whoosh wo woah woe woo woof woohoo woot wow wowee wowie wowza
 yadda yah yahoo yay yeah yech yeehaw yep yes yikes yip yipes yippee yo yoink yoohoo yoo-hoo yow yowch yowza yuck yum yummy yup zap zing zip zoinks zoom zowie zz zzz zzt kerpow kersplash gotcha! tee bada ding dong bong gong gack hoot meow mew moo splat blub bloop glub pop pfah pooh brrring ring-ring hyup hoi ey oo ooh-la-la oh-ho tootle-oo toodle-oo toodles adios au-revoir sayonara merci bonjour salut hola gracias konnichiwa arigato alola? darnit dagnabbit shucks blimey tarnation gadzooks hallelujah hosanna amen""") - {'gotcha!', 'alola?', 'pop', 'ring-ring', 'roar', 'ding', 'gong', 'zip', 'zoom', 'zap', 'tic', 'purr', 'grunt', 'squeak', 'chirp', 'thud', 'thump', 'fizz', 'huff', 'gulp', 'gasp', 'sigh', 'sniff', 'snort', 'hoot', 'plop', 'splat', 'tweet', 'whizz', 'whoosh', 'swish', 'twang', 'thwack', 'heck', 'amen', 'mew', 'goodness', 'las', 'ich', 'tee', 'gee', 'tick', 'toc', 'tock', 'sniffle', 'cock-a-doodle-doo', 'ole', 'quack', 'hush', 'woe', 'la', 'clink', 'clunk', 'hum', 'dum', 'neigh', 'tut', 'ra', 'dee', 'roar', 'yummy', 'yuck', 'bing', 'bop', 'moo', 'ta', 'my-my'},
'fr': _s("""ah ahh wah tadam aaah adieu aglagla aha ahah ahem aïe aïeaïeaïe allô allo argh arf arrgh atchoum au-revoir badaboum bah ben beuh beurk beuark bim bing bip bis bla blabla blablabla bof boing bon-bon bonjour bonsoir boum bouh bravo brr brrr broum bye chiche chut ciao clac clap clic cling clong coin-coin coucou couic crac cric cronch crr
 cui dame da damned diantre ding dong dring eh euh eurêka fi fichtre fiou flap flop flouf floup froush gasp gla glagla glou gloups gloup gniark gnark gnn grr grrr groumpf ha hah haha hahaha hahahaha hahahahaha hé héhé hééé heh hein hélas hem hep heu heuh heeeu hey hi hihi hihihi hihan hin hiii hip ho hoho hohoho hoquet hop hopla holà hou houla houlà houp hourra hou-hou hu hue huhu hum hmm hm hmpf hmph
 kaï kof ladida lalala lala la-la là-là mamma-mia mazette mdr merci meuh miam mince minute miom mm mmh mmm mouais moui mouarf mouahaha mwahaha nan nananère nenni niark nian non nyark oh ohé oho ohh oh-oh ohoh olala ouah ouaf ouais ouaip ouch oui ouille ouf ouh ouhla oulah oulala oula oups oust ouste ouin oust ouïe paf pan pardi patapouf patatras pouah peuh pff pfff pffft pfiou pfiouu pfut pif plaf plic ploc plof plouf pof pom poum pouet pouêt pouic
 psst pst quoi! rah rataplan ron ronflement rrr salut santé! saperlipopette scrontch scratch sapristi slurp smack snif sniff snirf splash splatch splotch squitch stop! tac tada tadaa tagada tatata tchac tchak tchao tchi tchin tchou tic tic-tac toc top! tralala tsé tsk tss tut uh ugh vlan vli vlam voilà voici vroum waouh wahou waouw waou wouah wouaf woua wow yahou yaha yeah yé yep yo youhou youpi youplà youpie youpla zip zou zut zzz ouste gnnn hisse ouhou oh-la-la cocorico meuuuh bêêê oki okay ok okidoki d'accord bonne-nuit""") - {'quoi!', 'santé!', 'stop!', 'top!', 'coin-coin', 'minute', 'mince', 'ronflement', 'patapouf', 'dame', 'da', 'bis', 'clac', 'clic', 'top', 'ding', 'pan', 'ron', 'chiche', 'hoquet', 'clap', 'cric', 'splash', 'scratch', 'tac', 'toc', 'tic', 'tic-tac', 'pif', 'flop', 'couic', 'zip', 'fi', 'tsé', 'hisse', 'cui'},
'de': _s("""ha heh tse aah aaah ach achtung! ah aha ahem ahoi ächz äh ähem ähm argh arrgh arrr atsch ätsch au aua autsch autschi auweia bäh baff bah bäm bitte bla blabla blablabla blubb boah boh bravo brr brrr brumm bumm bums buh buhu buhuhu bussi bzz danke danke-danke dankeschön ding dong doing ey eh ehm ei eieiei eijeijei grr grrr gluck gähn hä hach haha hahaha hahahaha hahahahaha hähä hähähä hallihallo hallo hallöchen halleluja
 hatschi hatschu hau-ruck he hehe hehehe heda heidewitzka hee heia heißa hepp herrje herrjemine hey hi hihi hihihi hii hm hmm hmmm hmpf hmph ho hoch! höhö höhöhö hoho hohoho holla hollahi hollaho hopp hoppla hoppala hops hört-hört hü hü-hott hübsch! huch huhu huhuuu huhuhu hui huiii hups hurra hüstel hust ih igitt iih ja jaa jaaa jaja jawohl jawoll jep jepp jippie jo joa juchhe juchhu juchu juhe juhu juhuu juhuuu juhuhu juchhei klack klaro! klick klirr knall knirsch knurr kicher kikeriki krach krächz
 lalala lala ladida mäh mann-o-mann mhm miau mjam mmh mmm mäuschenstill! moin muh muahaha mwahaha na nä naja nanu näh nana nee nein nö nun! o oh ohh oha ohje oho ohoho oi oink oje ojemine ojeoje oh-oh okay ok okidoki ooh oooh och örks pah papperlapapp patsch peng pff pfff pfft pfui phuh piep piepiep pieps plitsch platsch plopp plumps potz potzblitz prost pst psst puh puuh puuuh pscht quak quiek rätsch rumms rums rumpel schnapp! schnarch schnief schluchz schluck schnauf schnurr schwupp schwuppdiwupp servus seufz sieh-an! so-so soso schwups st stopp! tadaa tada tja tjaja tralala trallala trari trara trippel tröt tschack tschau tschilp tschüs tschüss tschüssi
 tschüssikowski tut tuut uah uaah uff uffz ugh uh uhh uhm ui uiui uiuiui ulala ups urgh urks urgs uups vorsicht! wah waah waaah wau wauwau weh wehe wiehern! willkommen! wow woah wooah whoa wuff wumm wupp wusch wuhu yay yeah yep yo yippie zack zisch zonk zosch zzz grummel ups uiii pardon sorry grüezi servus ciao bon bonjour voilà olé au-weia mist! herrgott donnerwetter gott-o-gott hoi howdy aloha arr hiyah biep happs jippie juchu pika? rawr nom mampf knabber schmatz""") - {'achtung!', 'hoch!', 'hübsch!', 'klaro!', 'mäuschenstill!', 'nun!', 'schnapp!', 'sieh-an!', 'stopp!', 'vorsicht!', 'wiehern!', 'willkommen!', 'mist!', 'pika?', 'au', 'baff', 'bon', 'krach', 'knall', 'hust', 'schluck', 'schnurr', 'rumpel', 'tut', 'st', 'weh', 'ding', 'klick', 'gluck', 'trippel', 'ei', 'heia', 'platsch', 'plumps', 'herrgott', 'donnerwetter', 'dong', 'happs', 'nom', 'bums', 'knurr', 'hach', 'schnauf', 'patsch', 'tröt', 'o', 'ho', 'knabber'}}
# (new, 12-27, evening) more of them: from a list of every word that mostly stands alone between two marks, read
for _l, _w in (('en', """sheesh yeesh ack heya naw gee welp arg err whoah hoh meh osu ossu howzit aue ehh okeydokey dokey anyhoo fiddlestick heyo noo hmf ach waugh woh grah oogh cheerio eureka
 adieu voilà oui non bueno adiós olé indeedy aiyiyi alack whoopee yodelayhihoo arr ayo mufufu gwack caw kaw maa whoof yas nuh dah sup yoo wassup doh danke hoo gotcha innit bye-bye"""),
 ('fr', """han roh ooh gna teuh aah wouhou peuchère olé yop pffiou pfiouh pfiuu fiouh whaou wouha ouaouh crénom humph tralali youkaïdi youkaïda vindiou taïaut taiaut bigre hom gouah
 dacodac dakodak boudiou yoho gwa cheh bleh boh bipp beurp burp hoo cohf cof rheu-teu beh hello sorry yes gracias hola adiós adios cimer ci-mer tût mouaiche meh raah hof hue oyez clink-clac"""),
 ('de', """hach öh hö dö menno manno mnja schnüff huh mh hah aye ack aw aww pöh pfi hoh bamm boing klong tsching bye bye-bye adieu tach tagchen wohlan sapperlot japp jup heieiei huiuiui mannomann
 supi hossa heureka basta gell halli halli-hallöchen tjoa oui non adios adiós sayonara yes nope hello hipp ding-dong ts ne wa mm boom gosh""")): INTJ[_l] |= _s(_w)
# (new, 12-27) ordinary words that mostly stand alone, read from the list of 'alone'
REAL = {'en': _s('nincompoop botheration mildewy moneywise supportively reinitialize phlogiston cheapie whirly lawbreaker fantabulous etcetera droit awkward'),
        'fr': _s('moussaillon ploutocrate pustuleux rougissement sublimissime rancœur anxiogène aide-moi vas-y strike inferno nanard peace'),
        'de': _s('fünfundsiebzig spinnwebe umtaufen schmetterer frohlocket energiefokus uhu awkward panda patina torus')}
VOW = re.compile(r'[aeiouyàâäéèêëîïôöùûüÿæœáíóúãõåøəɑ]'); RUN = re.compile(r'(.)\1\1')
ABBR = _s('mr mrs ms dr jr sr st tv pc cd dvd bbq vip rpg npc pkmn bgm vs lv lvl hp pp pts pt nr str kg km cm mm ml gps dj mc pvp pve sfx vfx rnd xl xxl tm hm cs ds gb gbc gba nds db mb tcg sms dna dns svp rdv nb tjr tjrs slt bcp mdr ptdr gmbh usw bzw ggf ca vgl nr zb tsd mio mrd std min sek')
NOVOWEL = _s('hrm hrmm hrmph hmph hmpf hmpff bzt brzt bzzrt tsk tch psh pfft pft pst ngh nghh fwsh rmm mrr krk zrt zrp zrmm grmbl mpf mhm grm brm krch kch skrk tss pscht schh klk')
LAUGH = re.compile(r'^[bcdfghjklmnpqrstvwxyz]{0,3}(?:[uoiy]?)(?:(?:h?[aeiouäöüéèêâîôû]+h?[aeiouäöüéèêâîôû]*)){1}(?:h+(?:[aeiouäöüéèêâîôû])+){1,}[hrpk]?s?$')
SYLL = re.compile(r'^(\w{1,4}?)\1{2,}\w{0,2}$')
SETASIDE_JA = ('感動詞', '助詞', '助動詞', '接続詞', '代名詞', '連体詞', '接頭辞', '接尾辞', '記号', '補助記号', '空白')
def pattern(w, lang, known):
    if '-' in w:
        ps = [p for p in w.split('-') if p]
        if len(ps) >= 2 and (len(set(ps)) == 1 and len(ps) >= 3 and ps[0] not in known or all(p in INTJ[lang] or pattern(p, lang, known) for p in ps)): return True
        return False
    if not w.isalpha() or w in ABBR: return False
    if not VOW.search(w): return len(w) >= 3 and bool(re.search(r'(.)\1', w) and set(w) <= set('hmngrzsfptkbwxvclj') or w in NOVOWEL)
    if SYLL.match(w) and w not in known: return True
    if LAUGH.match(w) and w not in known and re.search(r'(?:h[aeiouäöüé]){2}|([aeiouäöüé])h\1h?\1?$', w) and len(set(w)) <= 6: return True
    if RUN.search(w):
        if lang != 'de': return True
        m = RUN.search(w).group(1)                # Schifffahrt, Nassschweif: a compound; kreiiisch, hmmmm: a sound
        return bool(VOW.match(m)) or m in 'hz' or not VOW.search(w)
    return False
def word_like(w, lang, known, freq):
    """Not in the general corpus, but a word all the same: in wordfreq's list, or put together from known words."""
    if len(w) >= 5 and freq.get(w, 0) >= 1e-7: return True
    if '-' in w: return any(len(p) >= 4 and p in known for p in w.split('-'))
    if lang == 'de' and len(w) >= 8:
        for i in range(4, len(w) - 3):
            a, b = w[:i], w[i:]
            if b in known and len(b) >= 4 and any(x in known and len(x) >= 3 for x in (a, a[:-1] if a[-1] in 'sn' else a, a[:-2] if a.endswith(('es', 'en', 'er')) else a, a + 'e')): return True
    return False
CUT = re.compile(r'[.!?…,;:—–"“”„«»()\[\]♪♥★☆\n]|\s-\s|\\n|\\r|\\c')
CRIES = collections.defaultdict(set)
for _r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'latin_cries.tsv'), encoding='utf-8'), delimiter='\t'): CRIES[_r['language']].add(_r['word'])
def latin(L):
    K = pickle.load(gzip.open(C.p('kinds', 'kinds.pkl.gz'))); CK = {'dex', 'item', 'description', 'dialogue', 'move'}
    known = set()
    with gzip.open(os.path.join(C.GC, f'word_forms_{L}.tsv.gz'), 'rt', encoding='utf-8') as f:
        next(f)
        for line in f:
            w, n, c = line.rstrip('\n').split('\t')
            if int(n) >= 20: known.add(w)
    known |= set(__import__('wordforms').table(L))
    from wordfreq import get_frequency_dict
    freq = get_frequency_dict(L, wordlist='best')
    n = collections.Counter(); alone = collections.Counter(); drawn = collections.Counter(); ex = {}
    uncommon = lambda f, raw: bool(RUN.search(raw)) and freq.get(f, 0) < 10 ** (3.6 - 9)
    for g in C.ORDER:
        if not os.path.exists(C.p('tok', f'{g}.pkl.gz')): continue
        lang = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz'))); FO = pickle.load(gzip.open(C.p('forms', L, f'{g}.pkl.gz')))
        MS = {m[0]: m for m in C.messages(g)}
        for uid, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
            toks = rec.get(L)
            if not toks or K.get(uid) not in CK or not C.tr_usable(lang.get(uid), L): continue
            forms = FO[uid][0]
            un = [bool(f) and not p and '〈' not in f and (f in INTJ[L] or f not in known and raw not in known or pattern(f, L, known) or uncommon(f, raw)) for (s, raw, p, fl), f in zip(toks, forms)]
            if not any(un):
                for f, (s, raw, p, fl) in zip(forms, toks):
                    if f and not p: n[f] += 1
                continue
            m = MS[uid]
            text = unicodedata.normalize('NFKC', prenorm(Fq.clean(preclean(C.restored(m[1], L, m[4].get(L, '')))), L))
            pos, k = [], 0
            for s, raw, p, fl in toks:
                a = text.find(s, k)
                if a < 0: pos.append(None); continue
                pos.append((a, a + len(s))); k = a + len(s)
            def cried(i):      # what follows the segment
                return bool(pos[i] and re.match(r'\s*(?:[!?…~～♪☆]|\.\.|-+[!?…])', text[pos[i][1]:pos[i][1] + 6]))
            segs, cur = [], []
            for i in range(len(toks)):
                if cur and pos[i] and pos[cur[-1]] and CUT.search(text[pos[cur[-1]][1]:pos[i][0]]): segs.append(cur); cur = []
                cur.append(i)
            if cur: segs.append(cur)
            for sg in segs:
                live = [i for i in sg if forms[i]]
                al = all(un[i] for i in live) and cried(sg[-1])
                for i in live:
                    f = forms[i]
                    if toks[i][2]: continue
                    n[f] += 1
                    if un[i] and al: alone[f] += 1
                    if uncommon(f, toks[i][1]): drawn[f] += 1
                    if un[i] and f not in ex: ex[f] = (m[1], ' '.join(toks[j][0] for j in sg)[:60])
    out = []
    for w, c in n.items():
        why = 'printed' if w[:1] == '*' else None if w in REAL[L] else 'read' if w in CRIES[L] else 'list' if w in INTJ[L] else 'pattern' if pattern(w, L, known) else 'alone' if alone[w] >= 2 / 3 * c and w not in known and '〈' not in w and len(w) > 1 and "'" not in w and not word_like(w, L, known, freq) \
            else 'drawn' if drawn[w] >= 2 / 3 * c and alone[w] >= 2 / 3 * c and len(w) > 1 and '〈' not in w else None
        if why: out.append((w, c, why) + ex.get(w, ('', '')))
    return out
# English words for noises: a kana word linked to one is a noise
NOISE = _s("""clang clank clink clunk flap flutter whoosh whir whirr hack cough gasp beep bleep bloop bop thud thump crash smash splash clap click clack snap pop bang boom buzz hum rumble growl
grumble snore snort sniff sniffle sigh gulp slurp munch chomp crunch nom swish whip zoom vroom ring jingle ding dong tick tock creak squeak screech roar howl bark woof meow mew purr hiss chirp tweet
caw croak ribbit moo neigh baa oink quack cluck giggle chuckle cackle hiccup burp sneeze achoo choo pant wheeze puff huff scratch rustle crackle sizzle fizz bubble gurgle glug drip plop splish
squish squelch swoosh whack wham slam thwack thwap bam pow blam twang strum chime toot honk beat drumroll blare feedback riff tap rattle clatter patter stomp swoop shiver tremble twinkle sparkle
chatter mumble murmur mutter grunt groan moan whine whimper sob wail squeal shriek scream yelp yip yap chitter trill hoot coo cry lick swallow burble crinkle rip tear squeeze swipe wobble boing""")
INTJ_JA = _s('ようこそ おはよう こんにちは こんばんは さようなら さよなら さらば おめでとう ありがとう 御早う 今日は 今晩は 有り難う 初めまして どす ハッ')      # greetings, as INTJ has them for the other languages
CRYLIKE = re.compile(r'[ッー]$|[ァィゥェォ]|^[ンッー]|(.{1,3})\1')
def japanese():
    """by part of speech and JMdict's tag; then, as for the other languages, by spelling and by standing alone"""
    import sqlite3
    from jamdict import Jamdict
    con = sqlite3.connect(Jamdict().db_file); mim, dic = set(), set()
    for table in ('Kanji', 'Kana'):
        mim |= {r[0] for r in con.execute(f"SELECT DISTINCT k.text FROM {table} k JOIN Sense s ON s.idseq = k.idseq JOIN misc m ON m.sid = s.ID WHERE m.text LIKE '%onomatopoeic%'")}
        dic |= {r[0] for r in con.execute(f'SELECT text FROM {table}')}
    mim -= {'数', '数々', '多々', '転', '熟'}          # kanji of other words as well: 数 number, しばしば often
    kata = lambda x: ''.join(chr(ord(c) + 96) if '\u3041' <= c <= '\u3096' else c for c in x)
    names = {r['word'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_katakana_names.tsv'), encoding='utf-8'), delimiter='\t')}
    gen = {r['word'] for r in csv.DictReader(open(os.path.join(C.GC, 'general_corpus_ja.tsv'), encoding='utf-8'), delimiter='\t')}
    known = {kata(x) for x in dic | gen} | names
    REP = re.compile(r'(.{1,3}?)\1\1+.?[ッー]*$|(.)\2\2'); KANA = re.compile(r'[\u3041-\u3096\u30a1-\u30fa\u30fc]+')
    P = collections.defaultdict(collections.Counter); PC = collections.defaultdict(collections.Counter); ex = {}; alone = collections.Counter(); n = collections.Counter(); memo = {}
    def odd(f):                                      # kana that no word list has
        if f not in memo: memo[f] = bool(KANA.fullmatch(f)) and kata(f) not in known and kata(f).rstrip('ッー') not in known
        return memo[f]
    SE = {r['word'] for r in csv.DictReader(open(C.p('manifest', 'sounds_en.tsv'), encoding='utf-8'), delimiter='\t')} | NOISE
    AL = pickle.load(gzip.open(C.p('align', 'ja-en.pkl.gz'))); VOTE = collections.defaultdict(collections.Counter)
    kw = {x for x in known if re.fullmatch('[\u30a1-\u30fa\u30fc]+', x)}
    def compound(w):                                 # スペシャル + セット: a row of known words of two letters or more, one of them longer
        k = kata(w); dp = [None] * (len(k) + 1); dp[0] = 0
        for i in range(2, len(k) + 1):
            for j in range(max(0, i - 14), i - 1):
                if dp[j] is not None and k[j:i] in kw and k[j] not in 'ーッャュョァィゥェォン': dp[i] = max(dp[i] or 0, dp[j], i - j)
        return (dp[len(k)] or 0) >= 3 and len(k) >= 5
    CUTS = re.compile(r'[^\u3041-\u3096\u30a1-\u30fa\u30fc\u4e00-\u9fff々A-Za-z0-9]+')
    from wordfreq import get_frequency_dict
    ORD = {w for w, x in get_frequency_dict('en', wordlist='best').items() if x >= 10 ** (2.5 - 9)}          # ordinary English words
    KIND = pickle.load(gzip.open(C.p('kinds', 'kinds.pkl.gz'))); CK = {'dex', 'item', 'description', 'dialogue'}; ALLKANA = re.compile(r'[\u3041-\u3096\u30a1-\u30fa\u30fc゛゜~]+')
    LINE, TOLD = collections.Counter(), collections.Counter()
    SEEN = set()
    READ = {r['word'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_cries.tsv'), encoding='utf-8'), delimiter='\t')}
    MEANT = {r['word'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_content_words.tsv'), encoding='utf-8'), delimiter='\t')}    # 大きな, big: an adnominal word with a meaning
    NOCRY = _s('ファイヤー ボマー シビルドンナイト ゲイン ナーコ 鰐 ネイチャー')
    for g in C.ORDER:
        if not os.path.exists(C.p('tok', f'{g}.pkl.gz')): continue
        FO = pickle.load(gzip.open(C.p('forms', 'ja', f'{g}.pkl.gz'))); JT = pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz')))
        FE = pickle.load(gzip.open(C.p('forms', 'en', f'{g}.pkl.gz'))); got = {}
        def links(u):
            if u not in got:
                got[u] = collections.defaultdict(list)
                for a_, b_ in AL.get(u, ()): got[u][int(a_)].append(int(b_))
            return got[u]
        for uid, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
            if uid not in FO or not rec.get('ja'): continue
            forms = FO[uid][0]; toks = rec['ja']; text = JT[uid][0]; pos = []; k = 0
            if KIND.get(uid) in CK:
                en = rec.get('en'); TOLD.update(f for f in forms if f)
                if en and all(ALLKANA.fullmatch(t[0]) for t in toks) and \
                        all(not t[2] and (t[1] in SE or t[1] not in ORD or pattern(t[1], 'en', ())) for t in en): LINE.update(f for f in forms if f)
            new = KIND.get(uid) in CK and tuple(forms) not in SEEN
            if new: SEEN.add(tuple(forms))
            for i, ((s, raw, p, fl), f) in enumerate(zip(toks, forms)):
                a = text.find(s, k); pos.append(a); k = a + len(s) if a >= 0 else k
                if f and '〈' not in f:
                    p = p.split('-')[0]
                    if p == '接頭辞' and i + 1 < len(forms) and not forms[i + 1]: p = '名詞'      # a compound that begins with a prefix: 異次元, 不可能
                    P[f][p] += 1; n[f] += 1; ex.setdefault(f, (uid, s))
                    if new: PC[f][p] += 1        # (12-27) the part of speech in the texts counted, each line once: 本 is a book there, a counting suffix in menus and reprinted Pokédex entries
            for i, f in enumerate(forms):
                if not f or not odd(f) or pos[i] < 0: continue
                a, b = pos[i], pos[i] + len(toks[i][0])          # the stretch between the marks around it holds nothing else
                l = CUTS.split(text[max(0, a - 12):a])[-1]; r = CUTS.split(text[b:b + 12])[0]
                if not l and not r: alone[f] += 1
                js = links(uid).get(i, ())
                for j in js:
                    if j < len(rec.get('en', ())):
                        w = rec['en'][j][1]; fe = FE[uid][0][j] if uid in FE else ''
                        VOTE[f]['cry' if w in SE or fe in SE or pattern(w, 'en', ()) else 'word'] += 1
    def cried(w):
        v = VOTE[w]
        if compound(w): return False
        return v['cry'] >= v['word'] if v else bool(CRYLIKE.search(kata(w)))
    out = []
    for w, c in P.items():
        t = sum(c.values()); q = PC.get(w) or c; fw = w not in MEANT and 2 * sum(v for k, v in q.items() if k in SETASIDE_JA) > sum(q.values())
        why = 'list' if w in INTJ_JA else 'read' if w in READ else 'part of speech' if fw else 'mimetic' if w in mim or kata(w) in mim or w.rstrip('ッっー') in mim \
            else 'pattern' if odd(w) and REP.match(kata(w)) else 'alone' if odd(w) and alone[w] >= 2 / 3 * t and len(w) > 1 and cried(w) \
            else 'line' if LINE[w] and LINE[w] >= 2 / 3 * TOLD[w] and w not in names and w not in NOCRY and '〈' not in w else None
        if why: out.append((w, t, why) + ex[w])
    return out
if __name__ == '__main__':
    for L in sys.argv[1:] or ['ja', 'en', 'fr', 'de']:
        rows = japanese() if L == 'ja' else latin(L)
        rows.sort(key=lambda r: (-r[1], r[0]))
        with open(C.p('manifest', f'sounds_{L}.tsv'), 'w', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['word', 'uses', 'why', 'message', 'example']); w.writerows(rows)
        print(L, len(rows), collections.Counter(r[2] for r in rows), 'uses', sum(r[1] for r in rows), flush=True)
