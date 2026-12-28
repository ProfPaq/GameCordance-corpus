"""Do both readers file the same game line alike? Lines matched by their words; spellings decided by the neighbour rules counted apart."""
import sys,gzip,glob,collections,re,os
sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness')
import sentence_forms as SF, twoforms as TF
T='/home/claude/pbdata2/build-2026-12-27/tables/'
CODE=re.compile(r'\[[^\]]*\]|\{[^}]*\}|\\[a-z]?')
for l in sys.argv[1:]:
    R=SF.Reader(l); two=TF.FORMS[l]; ok=bad=t2=b2=0; X=collections.Counter(); X2=collections.Counter(); n=0; ex={}
    for g in sorted(os.listdir(T)):
        D={}
        cur=None; W=[]
        p=f'{T}{g}/tokens_{l}.tsv.gz'
        if not os.path.exists(p): continue
        with gzip.open(p,'rt',encoding='utf8') as f:
            next(f)
            for line in f:
                x=line.rstrip('\n').split('\t')
                if x[0]!=cur:
                    if W: D[tuple(a for a,b,c in W)]=W
                    cur,W=x[0],[]
                W.append((x[3],x[5],x[7]))
            if W: D[tuple(a for a,b,c in W)]=W
        for q in glob.glob(f'/home/claude/pc/corpus/{g}/{l}*.txt')+glob.glob(f'/home/claude/pc/corpus/{g}/**/{l}*.txt',recursive=True):
            seen=set()
            for s in open(q,encoding='utf8',errors='replace'):
                s=CODE.sub(' ',s.strip()); s=re.sub(r'\s+',' ',s)
                if s in seen or len(s)<12: continue
                seen.add(s); r=[t for t in R.read(s) if t[3]]; k=tuple(t[3] for t in r)
                if k not in D: continue
                n+=1
                for t,(raw,form,fix) in zip(r,D[k]):
                    if fix.startswith('joined') or '〈' in form or not form or fix in('repeat','printed','stutter','name'): continue
                    if raw in two:
                        t2+=1
                        if t[0]!=form: b2+=1; X2[raw,form,t[0]]+=1; ex.setdefault((raw,form,t[0]),s[:110])
                    elif t[0]==form: ok+=1
                    else: bad+=1; X[raw,form,t[0]]+=1
    print('##',l,'lines',n,'| usual spellings alike %.2f %%'%(100*ok/max(1,ok+bad)),'| rule spellings',t2,'alike %.2f %%'%(100*(1-b2/max(1,t2))))
    print('  usual:',X.most_common(25)); print('  rule:'); 
    for k,c in X2.most_common(25): print('   ',c,k,'|',ex[k])
