"""The dictionary form of every word form of the general corpus and of the game text:
hand/<lang>.txt (read by hand) > the game text's form > the rules (dec_<lang>.py), old and drawn-out spellings under today's.
mk(lang) -> {form: (dictionary form, where it comes from: hand, game, rule, old, drawn)}"""
import pickle,collections,sys,re,itertools,functools
sys.path.insert(0,'/home/claude/gen/src'); G='/home/claude/gen/'
from cover import basemap
import oldde,wlex
def hand(lang):
    H={}
    for line in open(f'{G}hand/{lang}.txt',encoding='utf8'):
        if line.startswith('#'): continue
        for x in line.split():
            if x=='KEEP': continue
            a,b=x.split('=',1) if '=' in x else (x,x); H[a]=b
    return H
RUN=re.compile(r'([^\W\d_])\1\1+')
def cuts(w):
    """a drawn-out word with every run of three or more letters cut to one or two"""
    ps=[]; pos=0
    for m in RUN.finditer(w): ps.append((w[pos:m.start()],)); ps.append((m.group(1),m.group(1)*2)); pos=m.end()
    ps.append((w[pos:],)); return [''.join(x) for x in itertools.product(*ps)] if len(ps)<9 else []
def old_fr(w,used):
    """spelling before 1835 (avoit, étoient, enfans, momens) -> today's"""
    c=[]
    if re.search(r'oi(?:s|t|ent)$',w): c.append(re.sub(r'oi(s|t|ent)$',r'ai\1',w))
    if re.search(r'[ae]ns$',w) and len(w)>5: c.append(w[:-1]+'ts')
    if w.startswith('es') and len(w)>4: c+=['é'+x[2:] for x in [w]+c]
    c=[x for x in c if used(x)>=max(20,3*used(w))]
    return max(c,key=used) if c else None
@functools.lru_cache(None)
def known(lang):
    R=wlex.load(lang); return R
def hyphreps(lang):
    """letters -> the hyphenated spelling the game text counts under (Linktausch: link-tausch)"""
    if lang=='en': return {}
    C,_,_=pickle.load(open(f'{G}base/{lang}.pkl','rb')); n=collections.Counter()
    for w,d in C.items():
        for (f,x),c in d.items():
            if '-' in f and '〈' not in f and x in('','hyphen'): n[f]+=c
    H={}
    for f,c in n.items():
        k=f.replace('-','')
        if len(k)>5 and (k not in H or n[H[k]]<c): H[k]=f
    for k in list(H):                                   # unless the game text also keeps the unbroken spelling
        if any(x==''for (f,x) in C.get(k,{}) if f==k): del H[k]
    return H
def mk(lang,log=None):
    low=pickle.load(open(f'{G}stats/{lang}.pkl','rb'))[0]; B=basemap(lang); D=pickle.load(open(f'{G}base/dec_{lang}.pkl','rb')); H=hand(lang); M={}
    used=lambda x: low.get(x,0); R=known(lang)
    for w,n in low.items():
        if w in H: M[w]=(H[w],'hand')
        elif w in B: M[w]=(B[w],'game')
        elif w in D: M[w]=(D[w],'rule')
    for w in B:
        if w not in M: M[w]=(H.get(w,B[w]),'hand' if w in H else 'game')
    for w in H: M.setdefault(w,(H[w],'hand'))
    HY=hyphreps(lang)
    import os
    GU=pickle.load(open(f'{G}base/guard_{lang}.pkl','rb')) if os.path.exists(f'{G}base/guard_{lang}.pkl') else set()
    for w,(f,s) in list(M.items()):
        if s!='rule': continue
        if RUN.search(w):
            c=[x for x in cuts(w) if x in M and len(x)>=2 and used(x)>=20*used(w)]
            if c: M[w]=(M[max(c,key=used)][0],'drawn'); continue
        if w not in R or f==w or f not in R:
            x=oldde.new(w,used,lambda x: x in R) if lang=='de' else old_fr(w,used) if lang=='fr' else None
            if x and x in M and x not in NAMES_OLD and w not in NAMES_OLD:
                M[w]=(M[x][0],'old')
                if log is not None: log.append((used(w),w,x,M[x][0]))
                continue
        if f!=w and lang=='de' and f not in R:
            x=oldde.new(f,used,lambda x: x in R)
            if x and x in M: M[w]=(M[x][0],'old'); log is not None and log.append((used(w),w,x,M[x][0])); continue
        if w in GU and used(f)<.5*used(w): f=w; M[w]=(w,s)                      # a name or foreign word whose ending the lemmatizer cut off
        if f in HY: M[w]=(HY[f],s)
    # a dictionary form that is itself filed elsewhere follows it, once
    for w,(f,s) in list(M.items()):
        if f!=w and f in M and M[f][0]!=f and s in('rule','old') and M[f][1]!='game': M[w]=(M[f][0],s)
        elif lang=='fr' and f!=w and f in M and M[f][0]!=f and s in('rule','old') and fem(f,M[f][0]): M[w]=(M[f][0],s)
    return M
NAMES_OLD=set('walther walter bertha berta martha marta günther lothar roth thal rath mathias matthias katharina catherine edith judith ruth elisabeth thomas anthony timothy dorothy kenneth keith smith thompson thomson theo theodor theresa therese thea dorothea agatha goethe luther meyer mayer reynolds harvey disney sydney turkey money monkey key they grey hey stanley ashley wesley riley bailey audrey jeffrey geoffrey whitney courtney godfrey humphrey percy françois benoît dubois artois blois valois gaulois villageois bourgeois sournois hormis français jean jehan evans owens hans lens sens'.split())
def fem(f,g):
    """g is the masculine of the feminine f (navale: naval, chienne: chien, offensive: offensif)"""
    return f.endswith('e') and not f.endswith('ante') and (g==f[:-1] or f.endswith(('elle','enne','onne','ette')) and g==f[:-2] or f.endswith('ive') and g==f[:-2]+'f' or f.endswith('euse') and g in (f[:-2]+'r',f[:-2]+'x') or f.endswith('ère') and g==f[:-3]+'er')
def top(lang,k0,k1,M=None,extra=lambda w:None):
    low=pickle.load(open(f'{G}stats/{lang}.pkl','rb'))[0]; M=M or mk(lang); T=collections.defaultdict(list); N=collections.Counter()
    for w,n in low.items():
        f=extra(w) or (M[w][0] if w in M else w); N[f]+=n; T[f].append((n,w))
    out=[]
    for i,(f,n) in enumerate(N.most_common(k1)):
        if i<k0: continue
        fs=sorted(T[f],reverse=True); s=[(c,w) for c,w in fs if w!=f and c>=max(.03*n,30)]
        own=next((c for c,w in fs if w==f),0)
        out.append(f+('' if own>=.03*n else '!')+(('('+' '.join(w for c,w in s)+')') if s else ''))
    return out
if __name__=='__main__':
    lang=sys.argv[1]
    if len(sys.argv)>3: print(' '.join(top(lang,int(sys.argv[2]),int(sys.argv[3]))))
    else:
        log=[]; M=mk(lang,log); log.sort(reverse=True); print(lang,len(M),collections.Counter(s for f,s in M.values())); print('old',len(log),sum(x[0] for x in log)); print(' '.join(f'{w}>{x}>{f}({n})' if f!=x else f'{w}>{x}({n})' for n,w,x,f in log[:int(sys.argv[2]) if len(sys.argv)>2 else 260]))
