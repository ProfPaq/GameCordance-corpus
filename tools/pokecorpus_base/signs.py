"""Words that only the marks around them show (steps 1.1, 1.7 and 2.2 of drafts/proposed-method.md); (new, 12-27, evening).

Found by reading the short key words of steps 3-5 and every word that mostly stands alone between two marks.

stops        An abbreviation written with full stops was cut into letters, and single letters are no keywords, so French K.O. (2,000 uses)
             could not become a keyword, while KO without stops could. It is one word now, spelled as without the stops where the games write
             that too (KO, OK, QG, AZ), else with them (C.R.I.). Words spelled out with stops (S.E.C.R.E.T.) count under the word. Left as
             letters: abbreviations of grammar and time (z. B., u. a., a.m.) and S.S. (Anne).
short        (new, 12-31) A term of the games shortened with a full stop, where the letters without it are another word: French cap. (capacité, move)
             stood under cap, VIT. (vitesse, Speed) under vivre (to live). Rulebook 5.9a: an in-game abbreviation counts as the name it stands for.
             Short forms that are no word of their own are in inputs/word_forms_<lang>.tsv (BTL, CBT, MONDST.).
degree       °C stood under the letter c, and ºC, which newer games write with another sign, under oc. Both count under Celsius, as F does
             under Fahrenheit in English.
joined       A name with a digit in it (DYN4MO) and English Wi-Fi, e-mail and sci-fi, whose parts are no words, are one word.
placeholder  An ending that is left when the code before it is taken out (I'm the [number]th strongest; [verb]ing) is no word.
printed      Sigh..., Seufz!, Tousse tousse: a sound printed as it is heard, alone between two marks (or with others of its kind). Rulebook
             5.9a: "Interjections and other onomatopoeia are not keywords". Such a use counts as *sigh* and is set aside (sounds.py); a use
             in a sentence (a sigh of relief, er seufzt) stays the word. German forms are the bare stems comics use (seufz, keuch), which had
             been counted under the verb. An exclamation that is a word of its own too (Mist! Mince!) goes the same way.

apply(lang, text, toks, forms, fixes, also, lem) changes forms, fixes and also in place. Used by lemmatize.py and steps35/others.py."""
import re, collections
import sounds as SD, spellings as SP
def _s(x): return frozenset(x.split())
def _r(*ps): return [(re.compile(a), b) for a, b in ps]
STOPS = {
 'en': _r((r'(?<!\w)K\.O\b\.?', 'ko'), (r'(?<!\w)O\.K\b\.?', 'ok'), (r'(?<!\w)A\.K\.A\b\.?', 'aka'), (r'(?<!\w)A\.I\b\.?', 'ai'), (r'(?<!\w)O\.T\b\.?', 'ot')),
 'fr': _r((r'(?<!\w)[Kk]\.\s?[Oo]\b\.?', 'ko'), (r'(?<!\w)O\.K\b\.?', 'ok'), (r'(?<!\w)A\.Z\b\.?', 'az'), (r'(?<!\w)Q\.I\b\.?', 'qi'), (r'(?<!\w)Q\.G\b\.?', 'qg'),
          (r'(?<!\w)S\.O\.S\b\.?', 'sos'), (r'(?<!\w)U\.V\b\.?', 'uv'), (r'(?<!\w)V\.I\.P\b\.?', 'vip'), (r'(?<!\w)I\.A\b\.?', 'ia'), (r'(?<!\w)S\.\s?F\.', 'sf'),
          (r'(?<!\w)[Ss]\.[Vv]\.[Pp]\b\.?', 'svp'), (r'(?<!\w)C\.Q\.F\.D\b\.?', 'cqfd'), (r'(?<!\w)B\.C\.B\.G\b\.?', 'bcbg'), (r'(?<!\w)C\.R\.I\b\.?', 'c.r.i.'),
          (r'(?<!\w)P\.L\.O\.U\.C\b\.?', 'p.l.o.u.c.'), (r'(?<!\w)A\.U\.C\b\.?', 'a.u.c.'), (r'(?<!\w)D\.E\.M\b\.?', 'd.e.m.'), (r'(?<!\w)P\.R\.C\b\.?', 'p.r.c.'),
          (r'(?<!\w)[Bb]\.[Aa]\.-(?:BA|ba)\b', 'b.a.-ba'), (r'(?<!\w)T\.R\.É\.S\.O\.R\.S\b\.?', '=trésor'), (r'(?<!\w)H\.e\.u\.r\.e\.u\.x\b\.?', '=heureux'),
          (r'(?<!\w)S\.E\.C\.R\.E\.T\b\.?', '=secret'), (r'(?<!\w)T\.O\.I\b\.?', '=toi'), (r'(?<!\w)M\.A\.L\b\.?', '=mal')),
 'de': _r((r'(?<!\w)[Kk]\.\s?[Oo]\b\.?', 'ko'), (r'(?<!\w)[Oo]\.[Kk]\b\.?', 'ok'), (r'(?<!\w)J\.F\.I\b\.?', 'j.f.i.'), (r'(?<!\w)E\.P\.K\b\.?', 'e.p.k.'))}
SHORT = {'en': [], 'fr': _r((r'(?i)(?<=(?:ère|\sla|une|les|tte|\ssa|\sta)\s)cap\.', '=capacité'), (r'(?i)(?<!\w)cap\.(?=\s?sp[ée])', '=capacité'), (r'(?<!\w)VIT\.', '=vitesse'),
                          (r'(?<!\w)INTEL\.', '=intelligence'), (r'(?<!\w)adv\.', '=adversaire'), (r'(?<!\w)résist\.', '=résistance'), (r'(?<!\w)électr\.', '=électrique'),
                          (r'(?<!\w)(?:PUIS|Puis)\.(?=\s?[Cc][Aa][Cc][Hh])', '=puissance'), (r'(?<!\w)puis\.(?=\s(?:des|de)\b)', '=puissance'), (r'(?<!\w)niv\.', '=niveau')),
         'de': _r((r'(?<=(?:bei|rkt)\s)Verwirr\.', '=verwirrung'))}
_STOP = re.compile(r'(?<!\w)[^\W\d_]\.\s?[^\W\d_]\b')
_H = '[-\u2010\u2011]'
JOINED = {L: _r((r'\bDYN4MO\b', 'dyn4mo'), (r'\bZ4P\b', 'z4p'), (r'\bH2O\b', 'h2o'), *(((rf'(?i)\bwi{_H}fi\b', 'wifi'), (rf'(?i)\be{_H}mails?\b', 'email'), (rf'(?i)\bsci{_H}fi\b', 'scifi')) if L == 'en' else ())) for L in ('en', 'fr', 'de')}
_JOIN = re.compile(rf'(?i)[a-z]\d[a-z]|\b(?:wi|e|sci){_H}(?:fi|mail)')
ENDING = {'en': _s('th ing st nd rd'), 'fr': _s('ème'), 'de': _s('te ten ter iger')}
# ---- sounds printed as they are heard: word forms
SOUND = {
 'en': _s('''sigh sniff munch beep ding gasp glug giggle yawn pant gulp sniffle huff cough sob rumble grumble mumble chew puff boom bang snip wheeze splash crackle
  slurp clang crunch chomp click squeak tweet rustle crash swish mutter flap scratching scratch scritch groan gobble hum rub whoosh swoosh moo thump thud snicker
  squirt rattle snort moan gurgle whirr whir fizzle fizz snore shudder shriek bleep twinkle burble purr scrub splish splosh clink clank clunk clack clatter nibble
  rummage hoot sizzle squish squelch whine whimper clap toot chirp chuckle cackle growl roar howl buzz snooze tap knock crack creak screech plop splat bubble bark
  meow whistle jingle jangle tinkle chime honk squawk quack croak hiss hiccup burp snap pop zap zip zoom vroom flutter sparkle wobble wiggle jiggle shiver tremble
  quiver whisper murmur chatter babble sputter crinkle stomp patter drip trickle glitter yodel womp wham chug squeal bawl wail
  tee ta la dun dum bing bop dee ra tick tock tic toc di mi wa pi da ma goodness gracious shucks yuck rats crumbs greetings farewell'''),
 'fr': _s('''soupir soupirs bâille baille renifle tousse chuchote mâche clic clac tic tac toc pouf bang splash glouglou gargouille gargouillis gratte frotte bâillement
  baffre bâfre grogne grognement ronron ronfle ronflement sanglote gémit couic dash burp huff scratch pif paf croque crounch murmure rires fouille vroom frisson
  hoquet claque boom bam ding dring ting tap pan pataclop halète suffoque glousse ricane croâ flap tut pop zap zip puff bloup boup pout gratt cui ron fu na hisse
  mince purée punaise misère stop salutations'''),
 'de': _s('''seufz keuch mampf schnauf gähn schnüff grummel hust schluchz räusper ächz gluck kicher murmel schluck schmatz schnüffel heul rubbel kratz hechel schnarch klick
  platsch boing schlürf röchel schling kreisch stöhn schnipp flüster schnupper schleck bibber klapper zirp kau wusch knusper brumm blubber klatsch tick tack schlurf
  schrubb schlabber hick ratter tsching klopf husch glitzer knurr fauch wimmer schlotter sabber rülps tuschel brüll zitter knirsch krach raschel klong schwabbel
  klick-klack zisch quak knarz knack wühl klingeling bimmel stapf pust britzel wabbel knet würg knister quietsch hämmer schnick schnack ticktack ba-dumm
  ritsch-ratsch bubumm zwitscher gack deng plim plin flupp schepper tatsch tock unz untz mnjam polier reib nuschel knuddel rumpel klirr surr dröhn plumps plitsch
  gurgel glucks paff peng zack zapp schnurr schnief rassel klimper poch hops schnapp bums rums wumm knall trippel tröt tuut glucker hüstel japs schnatter krächz
  trommel prassel plätscher sprudel tropf funkel schimmer flatter schwupp piep ratsch patsch knabber ding dong tut happs heia
  mist verflixt donnerwetter herrgott au ho hu o ta la ma'''),
}
CUT = re.compile(r'[.!?…,;:—–"“”„«»()\[\]♪♥★☆\n~～*]|\s-\s')
stats = collections.Counter()
def _set(i, w, why, forms, fixes, also): forms[i] = w; fixes[i] = why; also.pop(i, None); stats[why] += bool(w)
def _one(rx, w, why, text, pos, toks, forms, fixes, also, lem):
    """the tokens inside each match of rx become one word"""
    for m in rx.finditer(text):
        ins = [i for i, p in enumerate(pos) if p and m.start() <= p[0] and p[1] <= m.end() and not toks[i][2]]
        if not ins: continue
        _set(ins[0], (lem(w[1:]) or w[1:]) if w[0] == '=' else w, why, forms, fixes, also)
        for i in ins[1:]: _set(i, '', why, forms, fixes, also)
def _sound(lang, raw):
    """the sound a word form writes, also drawn out (gääähn), or None"""
    if raw in SOUND[lang]: return raw
    if SP.RUN.search(raw): return next((c for c in SP.candidates(raw) if c in SOUND[lang]), None)
    return None
def apply(lang, text, toks, forms, fixes, also, lem):
    pos = None
    if _STOP.search(text):
        pos = SP.positions(text, toks)
        for rx, w in STOPS[lang]: _one(rx, w, 'stops', text, pos, toks, forms, fixes, also, lem)
    for rx, w in SHORT[lang]:
        if rx.search(text): pos = pos or SP.positions(text, toks); _one(rx, w, 'short', text, pos, toks, forms, fixes, also, lem)
    if _JOIN.search(text):
        pos = pos or SP.positions(text, toks)
        for rx, w in JOINED[lang]: _one(rx, w, 'joined', text, pos, toks, forms, fixes, also, lem)
    for i, t in enumerate(toks):
        if t[2]: continue
        if t[0] == 'oC': _set(i, 'celsius', 'degree', forms, fixes, also)
        elif t[0] == 'C' and '°' in text:
            pos = pos or SP.positions(text, toks)
            if pos[i] and text[:pos[i][0]].rstrip().endswith('°'): _set(i, 'celsius', 'degree', forms, fixes, also)
        elif t[1] in ENDING[lang] and t[0] == t[1] and forms[i] and i not in fixes: _set(i, '', 'placeholder', forms, fixes, also)
    hit = [None if t[2] or fixes.get(i) not in (None, 'drawn-out', 'plural', 'line') else _sound(lang, t[1]) for i, t in enumerate(toks)]
    if not any(hit): return
    pos = pos or SP.positions(text, toks)
    segs, cur = [], []
    for i in range(len(toks)):
        if cur and pos[i] and pos[cur[-1]] and CUT.search(text[pos[cur[-1]][1]:pos[i][0]]): segs.append(cur); cur = []
        cur.append(i)
    if cur: segs.append(cur)
    for sg in segs:
        if not any(hit[i] for i in sg) or any(toks[i][2] for i in sg): continue
        e = pos[sg[-1]]
        if e and re.match(r'\s*:', text[e[1]:e[1] + 3]): continue                       # Mist: ..., a speaker's name or a label
        if all(hit[i] or not forms[i] or forms[i] in SD.INTJ[lang] or toks[i][1] in SD.INTJ[lang] or SD.pattern(toks[i][1], lang, ()) for i in sg):
            for i in sg:
                if hit[i] and forms[i] and forms[i] not in SD.INTJ[lang]: _set(i, '*' + hit[i] + '*', 'printed', forms, fixes, also)
