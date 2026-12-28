"""Spellings with one dictionary form that count under another word here than in the corrected game text (branch pokecorpus-base-data-2, 8a0b59c)"""
import pickle,collections,gzip,sys,csv
sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness'); import twoforms as TF, sentence_forms as SF
G='/home/claude/gen/'; OUT=sys.argv[1] if len(sys.argv)>1 else 'out13'
FN=collections.defaultdict(set)
for r in csv.DictReader(open('/home/claude/gamecordance-corpus/tools/keyness/function_words.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE): FN[r['language']].add(r['word'])
rows=[]
for l in('en','fr','de'):
    C,_,_=pickle.load(open(f'{G}base3/{l}.pkl','rb')); B={}
    for w,d in C.items():
        if '〈' in w: continue
        for kinds in (('','elided'),('line',),('misspelling','drawn-out','hyphen','whole')):
            m=collections.Counter()
            for (f,x),n in d.items():
                if f and '〈' not in f and x in kinds: m[f]+=n
            if m: B[w]=max(m,key=lambda k:(m[k],k)); break
    pickle.dump(B,open(f'{G}base3/B_{l}.pkl','wb'))
    M=pickle.load(open(f'{G}base/M_{l}.pkl','rb')); W={}
    with gzip.open(f'{G}{OUT}/word_forms_{l}.tsv.gz','rt') as f:
        next(f)
        for x in f: w,n,c=x.rstrip('\n').split('\t'); W[w]=int(n)
    two=TF.FORMS[l]|SF.Reader(l).special|({'nt'} if 0 else set()); t=s=tc=sc=0; D=[]
    for w,b in B.items():
        n=W.get(w,0); g=sum(v for (f,x),v in C[w].items() if f)
        if w in two: continue
        m=M.get(w,(w,))[0]; t+=n; s+=n*(m==b)
        if b not in FN[l]: tc+=n; sc+=n*(m==b)
        if m!=b: D.append((n,g,w,b,m))
    D.sort(reverse=True); print('##',l,'shared',len(B),'by rule',sum(w in B for w in two),'differ',len(D),'all %.2f content %.2f'%(100*s/t,100*sc/tc)); print(' '.join(f'{w}({g}/{n}):{b}>{m}' for n,g,w,b,m in D[:130]))
    rows+=[(l,w,g,n,b,m) for n,g,w,b,m in D]
if __name__=='__main__':
    with open(f'{G}{OUT}/forms_differing_from_games.tsv','w',encoding='utf8') as f:
        f.write('language\tform\tuses_in_games\tuses_in_general_corpus\tform_in_games\tform_here\n')
        for r in rows: f.write('\t'.join(map(str,r))+'\n')
    print(len(rows),'with general uses',sum(1 for r in rows if r[3]))
