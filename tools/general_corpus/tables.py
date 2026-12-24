# Tenth build (dictionary forms from tools/keyness/forms.py): word tables. A joined word found (98 % or more) in one source only is deleted from every table. (rate, everyday level, both flags), neighbour tables and example tables.
import pickle,math,collections,gzip,os,csv
G='/home/claude/gen/'; V=G+'v3/'; OUT=G+'out10/'; NAT=['encyclopedia','news','books','web']
JF={'助詞','助動詞','接続詞','代名詞','連体詞','接頭辞','接尾辞','感動詞'}
fur=pickle.load(open(G+'fur_ja.pkl','rb')); FT,FA,FR=fur[0],fur[1],fur[2]
def passes(w,D,rate,size):
    es=0; ok=True
    for p in NAT:
        d=D[p]
        if size==20: sz=d['s20']; o=sum(1 for x in d['T20'].get(w,()) if x)/20
        else: sz=d['s200']; o=d['P200'].get(w,0)/200
        e=sum(1-math.exp(-rate*s) for s in sz)/len(sz); es+=e
        if o==0 or o<0.8*e: ok=False
    return es/4>=0.5, ok
for lang in ('ja','en','fr','de'):
    D={p:pickle.load(open(f'{G}v10/{lang}_{p}.pkl','rb')) for p in NAT}
    fz=set().union(*[set(D[p]['fused']) for p in NAT]); dele=set()
    for w in fz:
        c=[D[p]['U'].get(w,0) for p in NAT]
        if sum(c)>=20 and max(c)>=0.98*sum(c): dele.add(w)
    for p in NAT:
        d=D[p]; d['n']-=sum(d['U'].get(w,0) for w in dele)
        for w in dele:
            for k in ('U','T20','P200','E'): d[k].pop(w,None)
        d['B']={k:v for k,v in d['B'].items() if k[0] not in dele and k[1] not in dele}
    print(lang,'joined words',len(fz),'deleted as found in one source only',len(dele),'| uses deleted',{p:pickle.load(open(f'{G}v10/{lang}_{p}.pkl','rb'))['n']-D[p]['n'] for p in NAT})
    N={p:D[p]['n'] for p in NAT}; NN=sum(N.values())
    old={}
    for r in csv.DictReader(open(f'{G}out/t/general_corpus_{lang}.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
        old[(r['word'],r['part_of_speech']) if lang=='ja' else r['word']]=r
    if lang=='ja': isf=lambda w:w[1] in JF
    else:
        import sys; sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness'); import funcwords
        # function words: the tagger's list (pos_efd.py), lower-cased, with the type keyness filter's list (funcwords.py)
        func={w.lower() for w in pickle.load(open(f'{G}{lang}_func.pkl','rb'))}|{'en':funcwords.EN,'fr':funcwords.FR,'de':funcwords.DE}[lang]
        isf=lambda w:w in func
    words=[w for w in set().union(*[set(D[p]['T20']) for p in NAT]) if sum(D[p]['U'].get(w,0) for p in NAT)>=40]
    # neighbour flag
    best={}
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
    pickle.dump({((w,o) if side=='before' else (o,w)) for w,(p,o,side,c,u) in best.items() if not isf(w)},open(f'{G}pairs7n_{lang}.pkl','wb'))
    rows=[]; lev=collections.Counter(); moved=collections.Counter(); nf=nfe=nr=nre=0; top=[]
    for w in words:
        cnt={p:D[p]['U'].get(w,0) for p in NAT}; rate=sum(cnt.values())/NN
        j20,ok20=passes(w,D,rate,20); j200,ok200=passes(w,D,rate,200)
        level='core' if (j200 and ok200) else 'common' if (j20 and ok20) else 'cannot tell' if not j20 else 'neither'
        pm=[cnt[p]/N[p]*1e6 for p in NAT]; sp=sorted(pm); f=isf(w)
        r={'word':w[0] if lang=='ja' else w,'part_of_speech':w[1] if lang=='ja' else '','function_word':'yes' if f else 'no','everyday_level':level,'rate_per_million':round((sp[1]+sp[2])/2,2)}
        for p,x in zip(NAT,pm): r[p]=round(x,1)
        r['subtitles']=old.get(w,{}).get('subtitles','') if lang=='ja' else ''
        r['neighbour_flag']=''; r['rate_without_flagged_pair']=''
        if not f:
            lev[level]+=1
            if w in old: moved[(old[w]['everyday_level'],level)]+=1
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
    rows.sort(key=lambda r:-r['rate_per_million'])
    cols=[c for c in rows[0] if lang=='ja' or c not in('part_of_speech','subtitles')]
    with open(f'{OUT}general_corpus_{lang}.tsv','w',encoding='utf8') as f:
        f.write('\t'.join(cols)+'\n')
        for r in rows: f.write('\t'.join(str(r[c]) for c in cols)+'\n')
    known=set(words); tot=collections.Counter()
    for p in NAT: tot.update(D[p]['B'])
    keep=sorted((k for k,c in tot.items() if c>=5),key=lambda k:-tot[k])
    with gzip.open(f'{OUT}neighbours_{lang}.tsv.gz','wt',encoding='utf8') as f:
        f.write(('left\tleft_part_of_speech\tright\tright_part_of_speech' if lang=='ja' else 'left\tright')+'\ttotal\t'+'\t'.join(NAT)+'\n')
        for a,b in keep: f.write(('\t'.join(a+b) if lang=='ja' else a+'\t'+b)+f'\t{tot[(a,b)]}\t'+'\t'.join(str(D[p]['B'].get((a,b),0)) for p in NAT)+'\n')
    with gzip.open(f'{OUT}examples_{lang}.tsv.gz','wt',encoding='utf8') as f:
        f.write(('word\tpart_of_speech' if lang=='ja' else 'word')+'\tsource\tfile_and_position\tsentence_number\tcredit\tsentence\n')
        for w in sorted(known,key=str):
            for p in NAT:
                for pos,sn,credit,s in D[p]['E'].get(w,()): f.write(('\t'.join(w) if lang=='ja' else w)+f'\t{p}\t{pos}\t{sn}\t{credit}\t'+s.replace('\t',' ')+'\n')
    print(f'== {lang}: words',len(rows),'| content words by level',dict(lev),'| neighbour flag',nf,'everyday',nfe,(f'| reading not settled {nr} everyday {nre}' if lang=='ja' else ''),'| pairs',len(keep))
    print('   removed:',{p:(D[p]['stat'][0],round(100*D[p]['stat'][1]/D[p]['stat'][2],2),round(100*sum(D[p]['stat'][4:5])/D[p]['stat'][2],2),round(100*D[p]['stat'][6]/D[p]['stat'][2],2)) for p in NAT},'| words per source',N)
    print('   level changes (old -> new):',{k:v for k,v in moved.items() if k[0]!=k[1]})
    for e in sorted(top,reverse=True)[:10]: print('    flag:',e[1],'|',e[2])
