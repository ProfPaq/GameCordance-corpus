"""The most frequent dictionary forms of the finished table with the spellings counted under each (3 % or more of its uses); ! = the dictionary form itself is hardly written"""
import csv,gzip,sys,collections
OUT='/home/claude/gen/out14/'; l,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
T=collections.defaultdict(list); N=collections.Counter()
with gzip.open(f'{OUT}form_counts_{l}.tsv.gz','rt',encoding='utf8') as f:
    for r in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE): T[r['counts_as']].append((int(r['uses']),r['form'])); N[r['counts_as']]+=int(r['uses'])
out=[]
for i,(f,n) in enumerate(N.most_common(b)):
    if i<a: continue
    s=[(c,w) for c,w in sorted(T[f],reverse=True) if w!=f and c>=max(.03*n,30)]; own=next((c for c,w in T[f] if w==f),0)
    out.append(f+('' if own>=.03*n else '!')+('('+' '.join(w for c,w in s)+')' if s else ''))
print(' '.join(out))
