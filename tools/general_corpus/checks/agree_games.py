"""Where the final forms and the games' own forms differ: shares, and the list for the other side (game uses, general uses)"""
import sys,pickle,collections,gzip,csv
sys.path.insert(0,'/home/claude/gen/src')
from cover import basemap
G='/home/claude/gen/'
rows=[]
for l in ('en','fr','de'):
    M=pickle.load(open(f'{G}base/M_{l}.pkl','rb')); B=basemap(l); C,_,_=pickle.load(open(f'{G}base/{l}.pkl','rb')); W=collections.Counter()
    with gzip.open(f'{G}out13/word_forms_{l}.tsv.gz','rt',encoding='utf8') as f:
        next(f)
        for line in f: w,n,c=line.rstrip('\n').split('\t'); W[w]=int(n)
    gu={w:sum(n for (f,x),n in d.items() if f) for w,d in C.items()}; t=tg=s=sg=k=0; D=[]
    for w,b in B.items():
        if w not in M: continue
        t+=W[w]; tg+=gu[w]
        if M[w][0]==b: s+=W[w]; sg+=gu[w]
        else: k+=1; D.append((gu[w],W[w],w,b,M[w][0]))
    D.sort(reverse=True); print(l,'forms shared',len(B),'differ',k,'| same form for %.2f %% of the general uses, %.2f %% of the game uses'%(100*s/t,100*sg/tg)); print('  ',' '.join(f'{w}({g}/{n}):{b}>{m}' for g,n,w,b,m in D[:130]))
    rows+=[(l,w,g,n,b,m) for g,n,w,b,m in D]
with open(G+'out13/forms_differing_from_games.tsv','w',encoding='utf8') as f:
    f.write('language\tform\tuses_in_games\tuses_in_general_corpus\tform_in_games\tform_here\n')
    for r in rows: f.write('\t'.join(map(str,r))+'\n')
print(len(rows))
