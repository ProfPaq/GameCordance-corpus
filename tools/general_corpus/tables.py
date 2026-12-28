"""Tables of the general corpus (thirteenth build): python3 tables.py [ja en fr de]
Per word: function word or not (tools/keyness/function_words.tsv, one mark per spelling), everyday level, general rate (highest and lowest source
dropped, the other two averaged), rate per source, neighbour flag. A joined word with 98 % or more of its uses in one source is deleted from every
table. English, French, German also: the uses of every word form, and of every word form under every dictionary form.
Counts: build_efd.py (English, French, German), build_ja.py (Japanese: unchanged since the tenth build, but for the marks)."""
import pickle,math,collections,gzip,os,csv,sys
G=os.environ.get('GC_WORK','/home/claude/gen/'); OUT=os.environ.get('GC_OUT',G+'out15/'); NAT=['encyclopedia','news','books','web']
BUILD={'ja':'v10','en':'v15','fr':'v15','de':'v15'}; KEY='/home/claude/gamecordance-corpus/tools/keyness/'
os.makedirs(OUT,exist_ok=True)
FUNC=collections.defaultdict(set)
for r in csv.DictReader(open(KEY+'function_words.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE): FUNC[r['language']].add(r['word'])
def passes(w,D,rate,size):
    es=0; ok=True
    for p in NAT:
        d=D[p]
        if size==20: sz=d['s20']; o=sum(1 for x in d['T20'].get(w,()) if x)/20
        else: sz=d['s200']; o=d['P200'].get(w,0)/200
        e=sum(1-math.exp(-rate*s) for s in sz)/len(sz); es+=e
        if o==0 or o<0.8*e: ok=False
    return es/4>=0.5, ok
for lang in sys.argv[1:] or ('ja','en','fr','de'):
    D={p:pickle.load(open(f'{G}{BUILD[lang]}/{lang}_{p}.pkl','rb')) for p in NAT}; N0={p:D[p]['n'] for p in NAT}
    fz=set().union(*[set(D[p]['fused']) for p in NAT]); dele=set()
    for w in fz:
        c=[D[p]['U'].get(w,0) for p in NAT]
        if sum(c)>=20 and max(c)>=0.98*sum(c): dele.add(w)
    for p in NAT:
        d=D[p]; d['n']-=sum(d['U'].get(w,0) for w in dele)
        for w in dele:
            for k in ('U','T20','P200','E'): d[k].pop(w,None)
        d['B']={k:v for k,v in d['B'].items() if k[0] not in dele and k[1] not in dele}
    N={p:D[p]['n'] for p in NAT}; NN=sum(N.values())
    print(lang,'joined words',len(fz),'deleted as found in one source only',len(dele),'| uses deleted',{p:N0[p]-N[p] for p in NAT})
    old={}
    for r in csv.DictReader(open(f'{G}out14/general_corpus_{lang}.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE): old[(r['word'],r['part_of_speech']) if lang=='ja' else r['word']]=r
    F=FUNC[lang]; isf=(lambda w:w[0] in F) if lang=='ja' else (lambda w:w in F)
    words=[w for w in set().union(*[set(D[p]['T20']) for p in NAT]) if sum(D[p]['U'].get(w,0) for p in NAT)>=40]
    spell=collections.Counter()
    if lang!='ja':
        sp=collections.defaultdict(collections.Counter)
        for p in NAT:
            for u,x in D[p]['spell'].items(): sp[u][x]+=D[p]['U'].get(u,0)
        spell={u:c.most_common(1)[0][0] for u,c in sp.items()}
    best={}                                                                     # neighbour flag
    for p in NAT:
        U,B=D[p]['U'],D[p]['B']
        for (a,b),c in B.items():
            if c<20 or isf(a) or isf(b): continue
            for w,o,side in ((a,b,'before'),(b,a,'after')):
                u=U.get(w,0)
                if c<0.5*u: continue
                oc=sum(D[q]['B'].get((a,b),0) for q in NAT if q!=p); ou=sum(D[q]['U'].get(w,0) for q in NAT if q!=p)
                if ou and oc>=0.1*ou: continue
                if w not in best or c>best[w][3]: best[w]=(p,o,side,c,u)
    if lang=='ja': fur=pickle.load(open(G+'fur_ja.pkl','rb')); FT,FA,FR=fur[0],fur[1],fur[2]
    rows=[]; lev=collections.Counter(); moved=collections.Counter(); nf=nfe=nr=nre=0; top=[]
    for w in words:
        cnt={p:D[p]['U'].get(w,0) for p in NAT}; rate=sum(cnt.values())/NN
        j20,ok20=passes(w,D,rate,20); j200,ok200=passes(w,D,rate,200)
        level='core' if (j200 and ok200) else 'common' if (j20 and ok20) else 'cannot tell' if not j20 else 'neither'
        pm=[cnt[p]/N[p]*1e6 for p in NAT]; sr=sorted(pm); f=isf(w)
        r={'word':w[0] if lang=='ja' else w}
        if lang=='ja': r['part_of_speech']=w[1]
        else: r['written_as']=spell.get(w,'') if ' ' in w else ''
        r.update({'function_word':'yes' if f else 'no','everyday_level':level,'rate_per_million':round((sr[1]+sr[2])/2,2)})
        for p,x in zip(NAT,pm): r[p]=round(x,1)
        if lang=='ja': r['subtitles']=old.get(w,{}).get('subtitles','')
        r['neighbour_flag']=''; r['rate_without_flagged_pair']=''
        if not f:
            lev[level]+=1
            if w in old: moved[old[w]['everyday_level'],level]+=1
            if w in best:
                p,o,side,c,u=best[w]; r['neighbour_flag']=f'{p}: {c} of {u} uses stand {side} {o[0] if lang=="ja" else o}'
                s2=sorted((cnt[q]-(c if q==p else 0))/N[q]*1e6 for q in NAT); r['rate_without_flagged_pair']=round((s2[1]+s2[2])/2,2)
                nf+=1; nfe+=level in('core','common'); top.append((u,r['word'],r['neighbour_flag']))
        if lang=='ja':
            t=FT.get(w,0); r['reading_flag']=''; r['uses_in_furigana_corpus']=t or ''; r['tokenizer_reading_agrees']=''; r['readings_in_furigana_corpus']=''
            if t>=10:
                ag=FA.get(w,0)/t; r['tokenizer_reading_agrees']=f'{ag:.2f}'
                if ag<=0.8:
                    r['reading_flag']='reading not settled'; nr+=1; nre+=(not f and level in('core','common'))
                    if w[1] in('名詞','代名詞','副詞','接尾辞','接頭辞'): r['readings_in_furigana_corpus']=', '.join(f'{k} {v}' for k,v in FR[w].most_common(5))
            elif not f and any('\u4e00'<=ch<='\u9fff' for ch in w[0]): r['reading_flag']='not checked'
        rows.append(r)
    rows.sort(key=lambda r:(-r['rate_per_million'],r['word']))
    cols=list(rows[0])
    with open(f'{OUT}general_corpus_{lang}.tsv','w',encoding='utf8') as f:
        f.write('\t'.join(cols)+'\n')
        for r in rows: f.write('\t'.join(str(r[c]) for c in cols)+'\n')
    known=set(words); tot=collections.Counter()
    for p in NAT: tot.update(D[p]['B'])
    keep=sorted((k for k,c in tot.items() if c>=5),key=lambda k:(-tot[k],k))
    with gzip.open(f'{OUT}neighbours_{lang}.tsv.gz','wt',encoding='utf8') as f:
        f.write(('left\tleft_part_of_speech\tright\tright_part_of_speech' if lang=='ja' else 'left\tright')+'\ttotal\t'+'\t'.join(NAT)+'\n')
        for a,b in keep: f.write(('\t'.join(a+b) if lang=='ja' else a+'\t'+b)+f'\t{tot[(a,b)]}\t'+'\t'.join(str(D[p]['B'].get((a,b),0)) for p in NAT)+'\n')
    with gzip.open(f'{OUT}examples_{lang}.tsv.gz','wt',encoding='utf8') as f:
        f.write(('word\tpart_of_speech' if lang=='ja' else 'word')+'\tsource\tfile_and_position\tsentence_number\tcredit\tsentence\n')
        for w in sorted(known,key=str):
            for p in NAT:
                for pos,sn,credit,s in D[p]['E'].get(w,()): f.write(('\t'.join(w) if lang=='ja' else w)+f'\t{p}\t{pos}\t{sn}\t{credit}\t'+s.replace('\t',' ')+'\n')
    if lang!='ja':                                                              # word forms: uses, capitals, and which dictionary form they count under
        W=collections.Counter(); C=collections.Counter(); P=collections.defaultdict(lambda:[0,0,0,0]); K=collections.Counter()
        for i,p in enumerate(NAT):
            for (raw,f,up),n in D[p]['RW'].items():
                W[raw]+=n; P[raw,f][i]+=n
                if up: C[raw]+=n; K[raw,f]+=n
        with gzip.open(f'{OUT}word_forms_{lang}.tsv.gz','wt',encoding='utf8') as f:
            f.write('form\tuses\tuses_with_capital\n'); m=0
            for w,n in sorted(W.items(),key=lambda x:(-x[1],x[0])):
                if n>=5: f.write(f'{w}\t{n}\t{C[w]}\n'); m+=1
        with gzip.open(f'{OUT}form_counts_{lang}.tsv.gz','wt',encoding='utf8') as f:
            f.write('form\tcounts_as\tuses\tuses_with_capital\t'+'\t'.join(NAT)+'\n')
            for (w,x),v in sorted(P.items(),key=lambda y:(-W[y[0][0]],y[0][0],-sum(y[1]),y[0][1])):
                if W[w]>=5: f.write(f'{w}\t{x}\t{sum(v)}\t{K[w,x]}\t'+'\t'.join(map(str,v))+'\n')
        print('   word forms',len(W),'with 5 uses or more',m,'| how the sentence decided a form:',dict(sum((collections.Counter(D[p]['HOW']) for p in NAT),collections.Counter())))
    print(f'== {lang}: words',len(rows),'function words',sum(r['function_word']=='yes' for r in rows),'| content words by level',{k:lev[k] for k in('core','common','neither','cannot tell')},'| neighbour flag',nf,'everyday',nfe,(f'| reading not settled {nr} everyday {nre}' if lang=='ja' else ''),'| pairs',len(keep),'| words per source',N)
    print('   level changes (tenth build -> this one):',{f'{a} -> {b}':n for (a,b),n in moved.most_common() if a!=b})
    for e in sorted(top,reverse=True)[:8]: print('    flag:',e[1],'|',e[2])
