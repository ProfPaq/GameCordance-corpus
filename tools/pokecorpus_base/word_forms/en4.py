"""English, second layer (12-26): the table of en3.py on top of forms.py, then
 1. -ing forms count under their verb, all of them (forms.py did it for training, opening, meaning, not for fishing, finding, hearing),
    but for the nouns and adjectives of ING_KEEP that are words of their own; irregular past forms likewise (felt, thought, broke);
 2. un- + participle stays an adjective of its own when no such verb exists (unwilling, unexplored);
 3. HAND4: words read by hand."""
import pickle
import en2
from lemminflect import getAllLemmas
ING_KEEP=set('building evening wedding clothing engineering dwelling footing willing bedding housing whiting slaking lightning morning ceiling during wellbeing sibling duckling gosling fledgling darling sterling nothing something anything everything king ring thing string wing spring sling'.split())
HAND4={}
def _w(s):
    for x in s.split():
        a,b=x.split('=') if '=' in x else (x,x); HAND4[a]=b
_w("""felt=feel thought=think thoughts=think broke=break bent=bend drunk=drink rung=ring detailed=detail becalmed=becalm privileged=privilege barbed=barb closer=close closest=close cooler=cool coolest=cool dimmer=dim damper=damp eldest=elder elder elders=elder
 dang starf hasta rei lan og cola bloke trivia gan thyself clad gauges=gauge gauge tori cal ver=version jus=just ta=to na=to sos ds gs cs rs ls bs fs ys trs fes chs pas pts nts ups=up ins=in noes=no abs worse=bad worst=bad handmade matchmade awestruck thunderstruck
 wicked rugged jagged weed weeds=weed dice pent tights riches goods odds stranger strangers=stranger lower lowers=lower lowered=lower lowering=lower maria masse etc oops forme=form formes=form sunglasses veggies=veggie veggie baddies=baddie hades lars andrews stephens janes marcos georges
 congratulations congratulation=congratulations outing outings=outing analyses=analysis belongings upbringing upstanding outcropping sightseeing housecleaning multitasking unwilling unowned overjoyed indebted outdated versed fabled reputed tuckered binoculars winnings droppings furnishings kudos overalls humanities
 surroundings surrounding=surround thurs=thursday tues=tuesday thursdays=thursday tuesdays=tuesday thr handfuls=handful legged blooded=blood hearted=heart bodied=body natured=nature witted=wit crooked stove dove=dove hove=heave rose=rose pokétches=pokétch magnemites=magnemite
 feelings=feel feeling=feel cleaner cleaners=cleaner commoner flatter further means pants guts blues shears physics mechanics biceps gutsy pokémonʼs=pokémon outpouring=outpouring colling=colling holden begone buts=but dus vas dans marcos salles=salle droits=droit
 sims mak=make makin=make zs=zs fthyself=thyself decor=décor yes=yes yess=yes yessir programming=program programmed=program programs=program programmer dissing=dis ltd inc jr tis=it twas=it""")
_w("""tms=tm hms=hm pcs=pc cds=cd dvds=dvd vips=vip npcs=npc tvs=tv mvps=mvp trs=tr dms=dm ids=id tips=tip ivs=iv evs=ev kos=ko ohko ohkos=ohko
 beings=being stocking stockings=stocking leggings legging=leggings tidings helpings=helping toppings=topping topping middling siding bearings icing""")
def fn(w):
    return w in en2.FUNC
known=lambda w: any(w in en2.IX[p] for p in en2.IX)
_LA={}
def lemmas(w):
    if w not in _LA: _LA[w]={k:[x.lower() for x in v] for k,v in getAllLemmas(w).items()}
    return _LA[w]
def make(WF,F):
    def base(w):
        if w in WF: return WF[w][0]
        o=F.lemma(w)
        return WF[o][0] if o in WF else o
    def final(w,_seen=()):
        if w in HAND4: return HAND4[w]
        l=base(w)
        if l is None: return l
        a=lemmas(w)
        if w.endswith('ing') and w not in ING_KEEP and not fn(w):
            v=[x for x in a.get('VERB',[]) if x!=w]
            if v and l not in v:
                x=min(v,key=len) if len(v)>1 else v[0]
                return WF[x][0] if x in WF else HAND4.get(x,x)
        if l!=w and w.startswith('un') and l.startswith('un') and not known(l) and l not in en2.IX['verb']: return w      # unexplored, unforgiving
        if w.endswith('ings') and l==w[:-1] and l not in ING_KEEP and not _seen: return final(l,(w,))
        if l!=w and l in HAND4 and not _seen: return HAND4[l]
        return l
    return final
