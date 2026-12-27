import sys,pickle,collections; sys.argv=['x']; sys.path.insert(0,'/home/claude/base/variants')
import de2,de3
GV=pickle.load(open('/home/claude/base/variants/de_vocab.pkl','rb')); de2.setup(GV); V,CAP=GV[0],GV[1]
R={}; 
for w,c in V.items():
    if '-' in w: continue
    n,why=de3.final(w,CAP[w]>=.5*c)
    if n: R[w]=(n,why)
# closure: a dictionary form that is itself filed elsewhere follows it (dunkelsteines -> dunkelsteine -> dunkelstein), unless
# it is a verb (stählt -> stählen; "Stählen" as a noun is another matter) or a word settled by hand
for w,(n,why) in list(R.items()):
    if w in de3.HAND3 or w in de2.HAND: continue
    seen=[w]
    m=n
    while m in R and R[m][0]!=m and m not in seen and m not in de2.LEMN and m not in de2.LEML and m not in de2.FUNC and not (m.endswith('n') and (de2.an(m)[1]=='VV(INF)' or w.endswith(('t','st','te','ten','test','tet','end','ter','tes','ende','enden','endes','ender','endem')) and not w.endswith(m[:-1]))): seen.append(m); m=R[m][0]
    if m in seen[:-1]: m=n            # a circle
    if m!=n: print('closure',w,n,'->',m); R[w]=(m,why or 'closure')
pickle.dump(R,open('/home/claude/base/variants/de_final.pkl','wb'))
print(len(R))
