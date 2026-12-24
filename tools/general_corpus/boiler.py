# Repeated text: a line (digits levelled, case and spacing ignored) that is found in THR or more documents of a source
# (for web text: THR or more times) is taken out before counting. Lines shorter than MINLEN are kept, except in the encyclopedia.
import re,random,collections
DIG=re.compile(r'\d'); WS=re.compile(r'\s+'); THR=5
def norm(l): return DIG.sub('0',WS.sub(' ',l.strip()).lower())
def find_repeats(genf,minlen,per_doc=True):
    random.seed(1223); c=collections.Counter()
    for ref,d in genf():
        ls=[hash(n) for n in map(norm,d.split('\n')) if len(n)>=minlen]
        c.update(set(ls) if per_doc else ls)
    return {h for h,v in c.items() if v>=THR}
def strip(d,rep,minlen,stat):
    out=[]
    for l in d.split('\n'):
        n=norm(l)
        if len(n)>=minlen and hash(n) in rep: stat[0]+=1; stat[1]+=len(l)
        else: out.append(l)
    stat[2]+=len(d)
    return '\n'.join(out)

# Templated text: repeated text with a changing part. A run of 8 words (digits levelled) is 'frequent' when it is found in
# SDOC or more documents of the source. A line is taken out when half or more of its runs are frequent.
# Every second run is looked at (chosen by its own content); the runs are counted over the first `maxdocs` documents in build order.
WORD=re.compile(r'\w+'); SN=8; SDOC=20
def runs(n):
    t=WORD.findall(n)
    return [h for h in (hash(' '.join(t[i:i+SN])) for i in range(len(t)-SN+1)) if h&1==0]
def find_runs(genf,maxdocs):
    random.seed(1223); c=collections.Counter(); k=0
    for ref,d in genf():
        s=set()
        for l in d.split('\n'): s.update(runs(norm(l)))
        c.update(s); k+=1
        if k>=maxdocs: break
    return {h for h,v in c.items() if v>=SDOC}
def strip2(d,rep,minlen,sh,stat):
    out=[]
    for l in d.split('\n'):
        n=norm(l)
        if len(n)>=minlen and hash(n) in rep: stat[0]+=1; stat[1]+=len(l)
        else:
            r=runs(n)
            if r and 2*sum(h in sh for h in r)>=len(r): stat[3]+=1; stat[4]+=len(l)
            else: out.append(l)
    stat[2]+=len(d)
    return '\n'.join(out)

# Text in another language. A line of 8 or more words is taken out when another language's function words outnumber
# the source language's by 3 or more and are at least twice as many. Japanese: a line of 40 or more characters of which
# under a tenth are kana or kanji.
STOP={'en':'the and of to is was that with for this are were which from have has been their they would there his her not but by at an it on as',
 'fr':'le la les des du et est une un dans pour que qui sur pas avec par au aux ce cette sont été plus elle il nous vous leur ses',
 'de':'der die das und ist den dem ein eine nicht mit von zu auf für sich auch im wird wurde als nach bei aus oder sind einer zum zur des',
 'es':'el los las del y es una por con para que se su como más fue al lo pero este',
 'it':'il lo gli della del di e è che per con non una sono nel alla dei più come anche',
 'nl':'het een van en is dat op te zijn voor met niet aan er maar ook bij naar uit werd',
 'pt':'o os as do da dos das e é que para com não uma por mais foi ao como seu'}
STOP={k:set(v.split()) for k,v in STOP.items()}
JP=re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')
def foreign(l,lang):
    if lang=='ja':
        s=l.strip(); return len(s)>=40 and len(JP.findall(s))<0.1*len(s)
    t=WORD.findall(l.lower())
    if len(t)<8: return False
    own=sum(w in STOP[lang] for w in t); oth=max(sum(w in s for w in t) for k,s in STOP.items() if k!=lang)
    return oth-own>=3 and oth>=2*own
def strip3(d,rep,minlen,sh,stat,lang):
    out=[]
    for l in d.split('\n'):
        if foreign(l,lang): stat[5]+=1; stat[6]+=len(l); continue
        n=norm(l)
        if len(n)>=minlen and hash(n) in rep: stat[0]+=1; stat[1]+=len(l)
        else:
            r=runs(n) if sh is not None else None
            if r and 2*sum(h in sh for h in r)>=len(r): stat[3]+=1; stat[4]+=len(l)
            else: out.append(l)
    stat[2]+=len(d)
    return '\n'.join(out)
