"""Word forms of the counted kinds only (dex, item, description, dialogue, move), own-language lines, reprints counted once per exact text."""
import gzip,pickle,os,sys,collections
sys.argv=['x']; import config_path, config as C
K=pickle.load(gzip.open(C.p('kinds','kinds.pkl.gz'))); CK={'dex','item','description','dialogue','move'}
S={l:collections.Counter() for l in('en','fr','de')}; CP={l:collections.Counter() for l in S}; EX={l:{} for l in S}
for g in C.ORDER:
    if not os.path.exists(C.p('tok',f'{g}.pkl.gz')): continue
    lang=pickle.load(gzip.open(C.p('lang',f'{g}.pkl.gz'))); mid={m[0]:m[1] for m in pickle.load(gzip.open(C.p('messages',f'{g}.pkl.gz')))}
    for uid,rec in pickle.load(gzip.open(C.p('tok',f'{g}.pkl.gz'))).items():
        if K.get(uid) not in CK: continue
        for l in S:
            t=rec.get(l)
            if not t or not C.tr_usable(lang.get(uid),l): continue
            for i,x in enumerate(t):
                if x[2]: continue
                S[l][x[1]]+=1; CP[l][x[1]]+=x[3]&1
                if x[1] not in EX[l]: EX[l][x[1]]=(mid[uid],' '.join(y[0] for y in t[max(0,i-4):i+5]))
pickle.dump((S,CP,EX),open('/home/claude/base/variants/story_vocab.pkl','wb'))
print({l:(len(S[l]),sum(S[l].values())) for l in S})
