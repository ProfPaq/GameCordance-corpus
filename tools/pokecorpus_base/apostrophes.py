"""Words written with an apostrophe (step 1.4 and 1.7; (new, 12-26)). The tokenizer ends a word at an apostrophe, so
"p'têt", "l'aut'", "steh'n", "y'know" and "ma'am" arrive as two tokens. Here a run of tokens joined by apostrophes (and a word
with an apostrophe before or after it) is put back under the word or words it stands for:
- elided function words of French under their full form (l' le, j' je, qu' que, s'il si il), German 's under es;
- dialect and child's speech under the standard spelling (rulebook 5.9a, 12-08): p'têt peut-être, r'garder regarder, z'avez avez,
  steh'n stehen, 'ier hier, y'know you know, ol' old, 'bout about;
- words that are one word with their apostrophe stay one word: aujourd'hui, presqu'île, chef-d'œuvre, o'clock, ma'am;
- names (Tranch'Herbe, Cramois'Île, Hau'oli, Hapu'u) are one name: the official name's token where PokeAPI has it, else the name
  as written. Rulebook 5.9a: fragments of names split at an apostrophe go in neither list.
resolve(lang, run, lead, trail, lem, known, name) -> [(form, further words, code)] for the tokens of the run, None for a token to be
left to the other rules. lem(w): dictionary form; known(w): is w a word of the language; name(w): official-name token or None."""
import re
def _t(s):
    d = {}
    for x in s.split(';'):
        x = x.strip()
        if x: a, b = x.split('='); d.update({w.strip(): b.strip() for w in a.split(',')})
    return d
# ---- French
FR_ELIDED = {'l': 'le', 'd': 'de', 'j': 'je', 'm': 'me', 't': 'te', 's': 'se', 'c': 'ce', 'n': 'ne', 'qu': 'que', 'jusqu': 'jusque', 'lorsqu': 'lorsque',
             'puisqu': 'puisque', 'quoiqu': 'quoique', 'quelqu': 'quelque', 'presqu': 'presque', 'ç': 'ce'}
FR_WHOLE = _t("""aujourd'hui,aufourd'hui,aujourd'huiii=aujourd'hui; presqu'île,presqu'ile=presqu'île; presqu'îles=presqu'île; chef-d'œuvre,chef-d'oeuvre,chefs-d'œuvre,chefs-d'oeuvre=chef-d'œuvre;
 hors-d'œuvre,hors-d'oeuvre=hors-d'œuvre; main-d'œuvre,main-d'oeuvre=main-d'œuvre; tire-d'aile=tire-d'aile; tape-à-l'œil,tape-à-l'oeil=tape-à-l'œil; vau-l'eau=vau-l'eau; tête-en-l'air=tête-en-l'air;
 rock'n'roll,rock'n'roooll,rooock'n'roooll=rock'n'roll; pin's=pin's; preum's=preum's; djeun's=djeun's; cht'i=ch'ti; comd'hab=comme d'habitude; cap'taine=capitaine; mam'zelle,mad'moiselle=mademoiselle;
 gard'vous=garde-à-vous; import'quoi=importer quoi; quess'tu,kess'tu=que être ce que tu""")
FR_WORDS = _t("""m'sieur,m'sieurs=monsieur; m'dame=madame; m'zelle,m'moiselle=mademoiselle; m'man=maman; c'te=cette; c't=cette; s'rait,s'ra,s'ras,s'rais,s'raient,s'rai,s'rez,s'rons,s'ront=être; d'mander,d'mande,d'mandez,d'mandé,d'mandes,d'mandais=demander;
 d'venir=devenir; d'vant=devant; d'vrait,d'vez,d'vais,d'vait=devoir; d'jà=déjà; d'dans=dedans; d'bout=debout; d'puis=depuis; s'cuse,s'cusez=excuser; s'conde,s'condes=seconde; s'cours=secours; s'maine=semaine; d'moiselle=demoiselle; t'jours=toujours; d'solé,d'solée=désolé; s'lut=salut; c'pendant=cependant; c'lui=celui;
 p'têt,p'tet,p'têtre,p't'être=peut-être; v'là,v'la=voilà; b'jour=bonjour; b'soir=bonsoir; quequ'chose,quéqu'chose,quequ'choz=quelque chose; quequ'part,quéqu'part=quelque part; que'que,que'ques=quelque;
 pass'que,pas'que,passqu'il,pa'ce=parce que; f'oid=froid; st'u'y=si tu y; p'tiiiiit=petit; pt'it=petit; sh'en,ch'en=je en; ch'uis=je être; ol'te=ohé; p'ein=plein; ch'ti=ch'ti; keul'tien=que le tien; tesh'niques=technique; r'mèdes=remède""")
FR_BEFORE = {'y': None, 'z': '', 'ch': 'je', 'sh': 'je', 'not': 'notre', 'vot': 'votre', 'aut': 'autre', 'eul': 'le', 'sul': 'sur', 'cett': 'cette', 'jeun': 'jeune', 'tit': 'petit',
             'quat': 'quatre', 'êt': 'être', 'eud': 'de', 'b': None}
FR_AFTER = {'têt': 'peut-être', 'aut': 'autre', 'not': 'notre', 'vot': 'votre', 'eud': 'de', 'eul': 'le', 'quat': 'quatre', 'pauv': 'pauvre', 'terrib': 'terrible', 'possib': 'possible', 'enco': 'encore', 'jusht': 'juste', 'pov': 'pauvre',
            'jusqu': 'jusque', 'lorsqu': 'lorsque', 'quelqu': 'quelque', 'grand': 'grand', 'minab': 'minable', 'nett': 'net', 'motiv': 'motivé', 'trov': 'trop'}
FR_NAME = {"cramois'ile": "cramois'île", "tourb'iles": "tourb'îles", "attrap'disqu": "attrap'disques", "bel'ecaille": "bel'écaille"}     # capitals without accents
FR_LEAD = {'scuse': 'excuser', 'scusez': 'excuser', 'scuuuse': 'excuser', 'lut': 'salut', 'tit': 'petit', 'fin': 'enfin', 'achement': 'vachement', 'spiègle': 'espiègle'}
# ---- German
DE_WHOLE = _t("käpt'n,capt'n=käpt'n; rock'n'roll,rock'n'roller=rock'n'roll; kost'n'günstig=kostengünstig; n'abend=guten abend; nach'm=nach dem; mit'm=mit dem; zerriss'ne=zerrissen; gebor'n=geboren; gefund'n=gefunden; verlor'n=verloren; getroff'n=treffen; be'altän=behalten; sä'än=sehen; üngewö'nlisch=ungewöhnlich; obärr'and=oberhand; ew'ger=ewig")
DE_LEAD = _t("""ne,n,nen,nem,ner,nes=ein; tschuldige,tschuldigen=entschuldigen; tschuldigung=entschuldigung; ier=hier; ast=haben; abe,ab,aben,abö,abön,abt,at=haben; ätte=haben; erausfordern,erausfordörn,erausfördärn=herausfordern; eraus=heraus;
 erausforderung,erausforderüng=herausforderung; ängen,änge=hängen; offe=hoffen; ält=halten; ilf=helfen; ergekommen=herkommen; ervorragönd=hervorragend; erausgepützt=herausputzen; üften=hüfte; ände=hand; eute=heute; äufisch=häufig; öschst=höchst; m=dem; art=hart; solang=solange""")
DE_AFTER = _t("jetz=jetzt; ma=mal; sin=sein; un=und; heut=heute; ham=haben; diesma=diesmal; stund=stunde; geschicht=geschichte")
DE_DENN = set('bist hast geht kommt machst kommst läuft wieso was du ist wo wer wird warum weshalb'.split())
DE_EIN = set('so wie für ich is irgend auf in noch nur er sie es'.split())
# ---- English
EN_FIRST = set('i you we they he she it that there what who don isn can won aren doesn didn wouldn couldn shouldn hasn haven wasn weren ain'.split())
EN_CLITIC = {'s', 't', 're', 've', 'll', 'd', 'm'}
EN_WHOLE = _t("""li'l=little; ma'am=ma'am; o'clock=o'clock; s'pose,s'ppose=suppose; s'posed,s'pposed=suppose; young'un,young'uns,young'ns=young one; tough'un=tough one; big'un=big one; cap'n=captain; c'mere=come here; c'mooon,c'monnn=come on; g'wan=go on;
 g'night=good night; g'morning,g'mornin=good morning; g'day=good day; g'way=go away; ne'er=never; o'er=over; prob'ly=probably; m'self=myself; m'lady=my lady; m'm=ma'am; m'kay=okay; n'more=no more; c'n=can; gen'rous=generous; diff'rent=different; guv'nor=governor;
 tryin'a=try to; kind'a=kind of; o'th=of the; s'long=so long; s'more=s'more; com'st=come; electrifyin'ly=electrifyingly; kapow'ed=kapow; hao'oli=hau'oli; i'unno=i do not know; i'mma=i be go to; rock'n'roll=rock'n'roll; m'hm=m'hm; d'oh=d'oh; hors d'oeuvres=hors d'oeuvre""")
EN_NAMES = set("ula'ula hau'oli o'nare pa'u kala'e o'neill shin'ichi o'leary o'hare laule'a farfetch'd sirfetch'd ke'oke'o po'u lili'i ho'ohale pe'a".split())
# (12-27) the word before n't: won't is will, not win. Found by the chat that builds the general corpus, for won't; the others stood as pieces of
# their own (haven, hasn, shouldn) or under another word (wouldn't under will, though would counts as would)
EN_NT = {'don': 'do', 'won': 'will', 'shan': 'shall', 'can': 'can', 'doesn': 'do', 'didn': 'do', 'isn': 'be', 'aren': 'be', 'wasn': 'be', 'weren': 'be', 'hasn': 'have',
         'haven': 'have', 'hadn': 'have', 'wouldn': 'would', 'couldn': 'could', 'shouldn': 'should', 'mustn': 'must', 'mightn': 'might', 'needn': 'need', 'daren': 'dare',
         'oughtn': 'ought'}
EN_YOU = {'know', 'see', 'hear', 'think', 'need', 'like', 'have', 'ask', 'already', 'all', 'knooow', 'unnerstand', 'aaaaaall', 'mean', 'want', 'got'}
EN_LEAD = _t("""n=and; bout=about; kay,k=okay; round=around; ello=hello; til=until; scuse,scuze=excuse; un,uns=one; tis,twas=it be; twould=it would; ere=here; er=her; im=him; fraid=afraid; fore=before; unno=do not know; preciate=appreciate; nough=enough; cos,cuz,cauzzze=because;
 stead=instead; ave=have; aven=have not; specially=especially; shrooms=mushroom; magination=imagination; pologize=apologize; tude=attitude; volve=evolve""")
EN_AFTER = _t("ol=old; n=and; o=of; an=and; th=the; fo=for; wit=with; sho=sure; mo=more; lil=little; wan=want; nuttin=nothing; sumpthin=something; jus=just; yo=your")
def _fr(run, lead, trail, lem, known, name):
    n = len(run); out = [None] * n; i = 0
    w = "'".join(run)
    while True:   # elided words in front (l'aut' jour, s'il, qu'aujourd'hui)
        w = "'".join(run[i:])
        if i < n - 1 and run[i] in FR_ELIDED and w not in FR_WHOLE and w not in FR_WORDS:
            if run[i] == 's' and run[i + 1] in ('il', 'ils'): out[i] = ('si', '', 'elided')
            else: out[i] = (lem(FR_ELIDED[run[i]]) or FR_ELIDED[run[i]], '', 'elided')
            i += 1
        else: break
    rest = run[i:]; m = len(rest)
    def words(s, code):
        ws = s.split(); f = [lem(x) or x for x in ws] if code != 'whole' else ws
        out[i] = (f[0], ' '.join(f[1:]), code)
        for k in range(i + 1, n): out[k] = ('', '', code)
    if m == 1:
        if trail and rest[0] in FR_ELIDED and i == n - 1: out[i] = (lem(FR_ELIDED[rest[0]]) or FR_ELIDED[rest[0]], '', 'elided')
        elif trail and rest[0] in FR_AFTER: out[i] = (lem(FR_AFTER[rest[0]]) or FR_AFTER[rest[0]], '', 'dialect')
        elif lead and i == 0 and rest[0] in FR_LEAD: out[i] = (lem(FR_LEAD[rest[0]]) or FR_LEAD[rest[0]], '', 'dialect')
        return out
    if w in FR_WHOLE: words(FR_WHOLE[w], 'whole' if "'" in FR_WHOLE[w] or '-' in FR_WHOLE[w] else 'dialect'); return out
    if w in FR_WORDS: words(FR_WORDS[w], 'dialect'); return out
    a, b = rest[0], rest[1]
    if '-' in a and not name(w): return out        # va-t'en, dites-m'en: a verb with its pronoun
    if b in ('s', 't', 've', 'll', 're', 'd', 'm') and m == 2: return out     # English words: let's, player's
    if m == 2 and a not in ('z', 'ch', 'sh', 'y', 'tranch', 'bomb'):
        for k in ('e', 'eu', 'a', 'i', 'ai'):   # r'garder, cap'taine, maint'nant, déj'ner, b'soin
            x = a + k + b
            if known(x) and not name(w): out[i] = (lem(x) or x, '', 'dialect'); out[i + 1] = ('', '', 'dialect'); return out
    if a in FR_BEFORE and not name(w):
        f = FR_BEFORE[a]
        if a in ('ch', 'sh') and b.startswith(('est', 'étai')): f = 'ce'
        if a == 'z' and b == 'est': f = 'ce'
        if a == 'b' and not known(b): f = None
        out[i] = None if f is None else ((lem(f) or f) if f else '', '', 'dialect')
        if m > 2: out[i + 1:] = _fr(rest[1:], False, trail, lem, known, name)
        return out
    x = name(w) or re.sub(r'oe(?=u|il)', 'œ', FR_NAME.get(w, w))
    out[i] = (x, '', 'name')
    for k in range(i + 1, n): out[k] = ('', '', 'name')
    return out
def _de(run, lead, trail, lem, known, name):
    n = len(run); out = [None] * n; w = "'".join(run)
    def put(i, s, code='dialect', to=None):
        ws = s.split(); f = [lem(x) or x for x in ws]
        out[i] = (f[0], ' '.join(f[1:]), code)
        for k in range(i + 1, (to or i) + 1): out[k] = ('', '', code)
    if n == 1:
        if lead and w in DE_LEAD: put(0, DE_LEAD[w])
        elif trail and w in DE_AFTER: put(0, DE_AFTER[w])
        return out
    if w in DE_WHOLE:
        v = DE_WHOLE[w]
        if "'" in v: out[:] = [(v, '', 'whole')] + [('', '', 'whole')] * (n - 1)
        else: put(0, v, 'dialect', n - 1)
        return out
    if n >= 3 or name(w) or w in EN_NAMES or w in ("hapu'u", "hapu'us"):
        if w == "hapu'us": w = "hapu'u"
        if all(len(x) <= 2 for x in run) and len(set(run)) <= 2: return out        # o'o'o'o
        out[:] = [(name(w) or w, '', 'name')] + [('', '', 'name')] * (n - 1); return out
    a, b = run
    if b == 's': out[1] = ('es', '', 'elided'); return out
    if b in ('t', 'd', 'll', 've', 're', 'm') and a in EN_FIRST or a in ('c', 'd', 'l', 'm', 't', 'n', 'qu'): return out     # English and French phrases
    if b == 'n':
        if a in DE_DENN: out[1] = ('denn', '', 'elided'); return out
        if a in DE_EIN: out[1] = ('ein', '', 'elided'); return out
        for x in (a + 'en', a + 'n', a + 'e'):
            if known(x): put(0, x, 'dialect', 1); return out
        return out
    if b in ('ne', 'nen', 'nem', 'ner') and not known(a + 'h' + b): out[1] = ('ein', '', 'elided'); return out
    for k in ('e', 'i', 'h', 'ie'):
        if known(a + k + b): put(0, a + k + b, 'dialect', 1); return out
    y = (a + 'h' + b).replace('ä', 'e').replace('ö', 'e')
    if known(y): put(0, y, 'dialect', 1)
    return out
def _en(run, lead, trail, lem, known, name):
    n = len(run); out = [None] * n
    def put(i, s, code='dialect', to=None):
        ws = s.split(); f = [lem(x) or x for x in ws]
        out[i] = (f[0], ' '.join(f[1:]), code)
        for k in range(i + 1, (to if to is not None else i) + 1): out[k] = ('', '', code)
    m = n
    while m > 1 and (run[m - 1] in EN_CLITIC or re.fullmatch('z+h?|sh', run[m - 1])) and "'".join(run[:m]) not in EN_NAMES and "'".join(run[:m]) not in EN_WHOLE:
        if run[m - 1] not in EN_CLITIC: out[m - 1] = ('s', '', 'dialect')      # it'zzz
        m -= 1
    core = "'".join(run[:m])
    if m == 1:
        if n == 1 and lead and core in EN_LEAD: put(0, EN_LEAD[core])
        elif n == 1 and trail and core in EN_AFTER: put(0, EN_AFTER[core])
        elif n > 1 and lead and core in ('tis', 'twas'): put(0, EN_LEAD[core])
        elif n > 1 and run[1] == 't' and core in EN_NT: out[0] = (EN_NT[core], '', 'elided')
        return out
    if core in EN_WHOLE:
        v = EN_WHOLE[core]
        if "'" in v: out[0] = (v, '', 'whole'); out[1:m] = [('', '', 'whole')] * (m - 1)
        else: put(0, v, 'dialect', m - 1)
        return out
    if core in EN_NAMES or name(core):
        out[0] = (name(core) or core, '', 'name'); out[1:m] = [('', '', 'name')] * (m - 1); return out
    a, b = run[0], run[1]
    if m == 2:
        if a == 'y' and b in EN_YOU: out[0] = ('you', '', 'fused'); return out
        if a == 'd' and b in ('you', 'ya'): out[0] = ('do', '', 'fused'); return out
        if b in ('tcha', 'cha'): out[1] = ('you', '', 'fused'); return out
        if a == 't' and b in ('be', 'see', 'me', 'would'): out[0] = ('to' if b != 'would' else 'it', '', 'fused'); return out
        if b == 'em': put(1, 'them'); return out
        if b == 'er': put(1, 'her'); return out
        if b == 'n': out[1] = ('than', '', 'dialect') if a in ('more', 'better', 'bigger', 'farther', 'trouble', 'less') else ('one', '', 'dialect'); return out
    return out
def resolve(lang, run, lead, trail, lem, known, name):
    return {'fr': _fr, 'de': _de, 'en': _en}[lang](list(run), lead, trail, lem, known, name)
