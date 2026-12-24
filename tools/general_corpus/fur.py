# Furigana check: the NDL Lab furigana corpus of Aozora Bunko (readings taken from braille transcriptions) against the tokenizer.
# For every token with a kanji: the reading the corpus gives for it, and the reading the tokenizer chose.
import re,collections,pickle,sys
import pyarrow.ipc as ipc
from fugashi import Tagger
T=Tagger(); R='/home/claude/gen/raw4/'; G='/home/claude/gen/'
RB=re.compile(r'<ruby>(.*?)<rt>(.*?)</rt></ruby>'); KAN=re.compile(r'[\u4e00-\u9fff々]')
H=str.maketrans({chr(c):chr(c-0x60) for c in range(0x30a1,0x30f7)})
tot=collections.Counter(); agree=collections.Counter(); rd=collections.defaultdict(collections.Counter); tokr=collections.defaultdict(collections.Counter)
unal=0; ntok=0; nrow=0; works=set(); SKIP=('補助記号','空白','記号')
for fn in ('data-00000-of-00002.arrow','data-00001-of-00002.arrow'):
    t=ipc.open_stream(R+fn).read_all()
    for out,fp in zip(t.column('output').to_pylist(),t.column('file_path').to_pylist()):
        nrow+=1; works.add(fp)
        plain=[]; spans=[]; p=0; n=0
        for m in RB.finditer(out):
            pre=out[p:m.start()]; plain.append(pre); n+=len(pre)
            spans.append((n,n+len(m.group(1)),m.group(2))); plain.append(m.group(1)); n+=len(m.group(1)); p=m.end()
        plain.append(out[p:]); s=''.join(plain)
        if '<' in s: continue
        pos=0; si=0
        for w in T(s):
            a=s.find(w.surface,pos)
            if a<0: break
            b=a+len(w.surface); pos=b; f=w.feature
            if f.pos1 in SKIP: continue
            ntok+=1
            if not KAN.search(w.surface): continue
            while si<len(spans) and spans[si][1]<=a: si+=1
            j=si; q=a; r=[]; ok=True
            while j<len(spans) and spans[j][0]<b:
                x,y,z=spans[j]
                if x<a or y>b: ok=False; break
                r.append(s[q:x]); r.append(z); q=y; j+=1
            if not ok: unal+=1; continue
            r.append(s[q:b]); ann=''.join(r).translate(H)
            if KAN.search(ann): unal+=1; continue
            k=((f.lemma or w.surface).split('-')[0],f.pos1); tk=(f.kana or '').translate(H)
            tot[k]+=1; rd[k][ann]+=1
            if tk==ann: agree[k]+=1
            else: tokr[k][(tk,ann)]+=1
        if nrow%200000==0: print(nrow,ntok,flush=True)
pickle.dump((dict(tot),dict(agree),dict(rd),dict(tokr),ntok,nrow,len(works),unal),open(G+'fur_ja.pkl','wb'))
print('DONE rows',nrow,'works',len(works),'words',ntok,'kanji tokens read',sum(tot.values()),'agree',sum(agree.values()),'not aligned',unal,flush=True)
