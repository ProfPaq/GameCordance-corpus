# Surface statistics for the dictionary forms: for each lower-cased word form of a language, how often it is used
# and how often it is written with a capital, over the four sources (same documents and order as the build, text not filtered).
import sys,collections,pickle,re
lang=sys.argv[1]; src=open('/home/claude/gen/src/build9_efd.py').read()
pre=src[:src.index("gen={'encyclopedia'")]
W=re.compile(r"[^\W\d_]+") if lang=='en' else re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)+|[^\W\d_]+")
low=collections.Counter(); cap=collections.Counter()
for part in ('encyclopedia','news','books','web'):
    sys.argv=['x',lang,part]; g={}; exec(pre,g); gen={'encyclopedia':g['wiki'],'news':g['news'],'books':g['books'],'web':g['web']}[part]
    g['random'].seed(1223); n=0
    for ref,d in gen():
        ws=W.findall(d); n+=len(ws)
        low.update(w.lower() for w in ws); cap.update(w.lower() for w in ws if w[0].isupper())
        if n>=20_000_000: break
    print(lang,part,n,flush=True)
pickle.dump((dict(low),dict(cap)),open(f'/home/claude/gen/stats/{lang}.pkl','wb'))
