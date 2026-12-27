"""Names and nouns filed under another word, seen by their capitals. English, French: forms written with a capital in 80 % or more of their uses that
count under another word and make up 30 % or more of it. German: capital forms (80 %) under a word whose other uses are in small letters, and small forms under a noun."""
import gzip,csv,collections,sys
OUT='/home/claude/gen/out13/'
for l in sys.argv[1:]:
    T=collections.defaultdict(list); N=collections.Counter(); K=collections.Counter()
    with gzip.open(f'{OUT}form_counts_{l}.tsv.gz','rt',encoding='utf8') as f:
        for r in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE):
            n,c=int(r['uses']),int(r['uses_with_capital']); T[r['counts_as']].append((n,c,r['form'])); N[r['counts_as']]+=n; K[r['counts_as']]+=c
    if l!='de':
        R=sorted(((n,w,x) for x,v in T.items() for n,c,w in v if w!=x and n>=60 and c>=.8*n and n>=.3*N[x]),reverse=True)
        print('==',l,len(R)); print(' '.join(f'{w}({n}):{x}' for n,w,x in R[:420]))
    else:
        A=[];B=[]
        for x,v in T.items():
            for n,c,w in v:
                if w==x or n<60: continue
                on,oc=N[x]-n,K[x]-c
                if c>=.8*n and on>=20 and oc<.4*on: A.append((n,w,x,round(oc/on,1)))
                if c<=.2*n and on>=20 and oc>.8*on: B.append((n,w,x,round(oc/on,1)))
        A.sort(reverse=True); B.sort(reverse=True)
        print('== capital forms under a small-letter word',len(A)); print(' '.join(f'{w}({n}):{x}' for n,w,x,s in A[:420]))
        print('== small forms under a noun',len(B)); print(' '.join(f'{w}({n}):{x}' for n,w,x,s in B[:300]))
