"""What stands before every French word form of the general corpus (the counts fr3.py decides noun or verb by; same classes as fr_ctx.py)."""
import gzip,json,collections,pickle,sys,re
sys.path.insert(0,'/home/claude/gen/src')
import forms_new as FM
src=open('/home/claude/pb/tools/pokecorpus_base/word_forms/fr_ctx.py',encoding='utf8').read()
a=src.index('DET='); b=src.index('CT='); exec(src[a:b])
W=FM.word_re('fr'); CT=collections.defaultdict(lambda:[0,0,0,0,0])          # 0 D P A o
IX={'0':0,'D':1,'P':2,'A':3,'o':4}
for part in ('encyclopedia','news','books','web'):
    n=0
    for line in gzip.open(f'/home/claude/gen/clean/fr_{part}.jsonl.gz','rt',encoding='utf8'):
        for s in json.loads(line)['s']:
            prev=None
            for m in W.finditer(s):
                raw=m.group().lower()
                CT[raw][0 if prev is None else 1 if prev in DET else 2 if prev in PRON else 3 if prev in AUX else 4]+=1; prev=raw; n+=1
        if n>6_000_000: break
    print(part,n,flush=True)
pickle.dump({k:{'0':v[0],'D':v[1],'P':v[2],'A':v[3],'o':v[4]} for k,v in CT.items() if sum(v)>=2},open('/home/claude/base/variants/fr_ctx.pkl','wb')); print(len(CT))
