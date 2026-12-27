"""Do the two words of a doubtful spelling share their translations in the games? Links of the noun side (after an article; German: capital) and of the other side
(after a pronoun; German: small letter; clear forms of the other word), per language."""
import gzip,collections,pickle,os,csv,re,sys
G='/home/claude/gen/'; T='/home/claude/pbdata/build-2026-12-27/tables/'
src=open('/home/claude/pb/tools/pokecorpus_base/word_forms/fr_ctx.py',encoding='utf8').read(); a=src.index('DET='); b=src.index('CT='); exec(src[a:b])
E_D=set('a an the my your his her its our their this that these those some any no one two another each every of with in for from by'.split()); E_P=set("i you he she it we they to who will would can could must should may might 'll don t not have has had was were be been is are ve am".split())
AL={('en','de'):('en-de',0),('en','fr'):('en-fr',0),('en','ja'):('ja-en',1),('fr','de'):('fr-de',0),('fr','en'):('en-fr',1),('fr','ja'):('ja-fr',1),('de','en'):('en-de',1),('de','fr'):('fr-de',1),('de','ja'):('ja-de',1)}
FW=collections.defaultdict(set)
for r in csv.DictReader(open('/home/claude/gamecordance-corpus/tools/keyness/function_words.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE): FW[r['language']].add(r['word'])
FW['ja']|={'為る','居る','有る','事','成る','物','呉れる'}
LE=pickle.load(open('/home/claude/base/variants/lefff.pkl','rb'))
C=[r for r in csv.DictReader(open(G+'out13/two_form_candidates.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE)]
def toks(g,l,keep=None):
    p=f'{T}{g}/tokens_{l}.tsv.gz'; D=collections.defaultdict(list)
    if os.path.exists(p):
        with gzip.open(p,'rt',encoding='utf8') as f:
            h=next(f).rstrip('\n').split('\t'); k=h.index('pos') if 'pos' in h else h.index('capital'); q=h.index('form')
            for line in f:
                x=line.rstrip('\n').split('\t')
                if keep is None or x[0] in keep: D[x[0]].append((x[3],x[k],x[q]))
    return D
out=[]
for L in ('en','fr','de'):
    M=pickle.load(open(f'{G}base/M_{L}.pkl','rb')); R={r['spelling']:r for r in C if r['language']==L}; clear=collections.defaultdict(list); inv=collections.defaultdict(set)
    for w,(f,s) in M.items():
        if w not in R: inv[f].add(w)
    V={}
    for w,r in R.items():
        o=re.split(r'[,/ ]',r['other_dictionary_form'])[0]; c=r['counts_as']
        if L=='de': vb=lambda x:x.endswith('n') and x!=w or x==w and x==c and c.endswith('n')
        elif L=='fr': vb=lambda x:any(k=='v' for k,l,t in LE.get(x,()) if l==x)
        else: vb=lambda x:x in 'build shoot bite lie bind wind bear dive slay grind halve think speak'.split()
        n,v=(o,c) if vb(c) and not vb(o) else (c,o)
        V[w]=(n,v)
        for f in inv[v]: clear[f].append((w,'v'))
        for f in inv[n]: clear[f].append((w,'n'))
    rel=set(R)|set(clear); N=collections.defaultdict(collections.Counter); U=collections.Counter(); OTH=[x for x in('en','de','fr','ja') if x!=L]
    for g in sorted(os.listdir(T)):
        if not os.path.isdir(T+g): continue
        mine={u:v for u,v in toks(g,L).items() if any(t[0] in rel for t in v)}
        if not mine: continue
        O={x:toks(g,x,mine) for x in OTH}
        for x in OTH:
            n,rev=AL[L,x]; p=f'{T}{g}/align_{n}.tsv.gz'
            if not os.path.exists(p): continue
            with gzip.open(p,'rt',encoding='utf8') as f:
                next(f)
                for line in f:
                    u,l=line.rstrip('\n').split('\t')
                    if u not in mine: continue
                    v=mine[u]; o=O[x].get(u,())
                    for ij in l.split():
                        i,j=map(int,ij.split('-')); i,j=(j,i) if rev else (i,j)
                        if i>=len(v) or j>=len(o) or v[i][0] not in rel: continue
                        t=o[j][2]
                        if not t or t in FW[x]: continue
                        raw,cap,_=v[i]; S=list(clear.get(raw,()))
                        if raw in R:
                            p0=v[i-1][0] if i else ''
                            if L=='de': S.append((raw,'n' if cap=='1' else 'v')) if i else None
                            elif L=='fr': S.append((raw,'n' if p0 in DET else 'v')) if p0 in DET or p0 in PRON else None
                            else: S.append((raw,'n' if p0 in E_D else 'v')) if p0 in E_D or p0 in E_P else None
                        for w,s in S: N[w,s,x][t]+=1
    for w,r in R.items():
        sh=[]; txt=[]
        for x in OTH:
            a,b=N[w,'n',x],N[w,'v',x]; A,B=sum(a.values()),sum(b.values())
            if A>=3 and B>=3:
                st=lambda c,n:(lambda d:d)(collections.Counter()) 
                def ste(c):
                    d=collections.Counter()
                    for k,q in c.items(): d[k[:5] if x!='ja' else k]+=q/sum(c.values())
                    return d
                p,q=ste(a),ste(b); sh.append((x,sum(min(p[k],q[k]) for k in p)))
            if x!='ja' : txt.append(f"{x}: {','.join(k for k,_ in a.most_common(4))} | {','.join(k for k,_ in b.most_common(4))}")
        na=sum(N[w,'n',OTH[0]].values()); nb=sum(N[w,'v',OTH[0]].values())
        out.append((L,w,V[w],r['uses_in_general_corpus'],na,nb,round(max([y for _,y in sh] or [-1]),2),' ; '.join(txt[:2])))
pickle.dump(out,open(G+'mir/mean.pkl','wb'))
for o in out: print(o[0],o[1],'/'.join(o[2]),o[3],f'n{o[4]} v{o[5]}',o[6],o[7],sep='  ')
