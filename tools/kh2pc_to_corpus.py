"""Kingdom Hearts II Final Mix (PC, Steam/Epic HD 1.5+2.5) message files -> corpus.

Usage: OPENKH_MESSAGES=<OpenKh checkout>/OpenKh.Kh2/Messages/Internals \
       python3 kh2pc_to_corpus.py OUT RAW
RAW holds msg/<lang>/<file>.bar as cut, still encrypted, from kh2_first.pkg and
kh2_fifth.pkg (byte ranges from the .hed index; names from KHPCPatchManager's
resources/kh2idx.txt). Decryption and the character tables follow OpenKH
(https://github.com/OpenKH/OpenKh, Apache-2.0).
"""
import os,sys,re
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'kh'))
import egs,kh2msg
OUT,RAW=sys.argv[1],sys.argv[2]
LANGS={'jp':'ja','us':'en','fr':'fr','gr':'de'}
data={}
for src,lang in LANGS.items():
    d=os.path.join(RAW,'msg',src)
    if not os.path.isdir(d): continue
    tables=None
    T=kh2msg.INTL
    if src=='jp':
        T,tables=kh2msg.JP if hasattr(kh2msg,'JP') else (None,None)
        if T is None: print('no Japanese decoder yet; skipping jp'); continue
    for f in sorted(os.listdir(d)):
        if not f.endswith('.bar'): continue
        dec=egs.original(open(os.path.join(d,f),'rb').read())
        for t,n,b in kh2msg.bar(dec):
            m=kh2msg.msg(b)
            if m is None: continue
            fid=f[:-4] if n==f[:-4] else f[:-4]+'_'+n
            for mid,raw in m:
                txt=kh2msg.decode(raw,T,tables)
                if lang!='ja': txt=txt.replace('\u00b4',"'")
                data.setdefault(fid,{}).setdefault(mid,{})[lang]=txt
def blank(s): return not s or not re.sub(r'[\s\u2093]','',s)
os.makedirs(OUT,exist_ok=True)
langs=[l for l in ['ja','en','fr','de'] if any(l in v for f in data.values() for v in f.values())]
total=0
for fid,rows in sorted(data.items()):
    ids=[i for i in sorted(rows) if not all(blank(rows[i].get(l)) for l in langs)]
    if not ids: continue
    with open(os.path.join(OUT,'qid_%s.txt'%fid),'w',encoding='utf-8') as q:
        q.write(''.join('%s.%d\n'%(fid,i) for i in ids))
    for l in langs:
        with open(os.path.join(OUT,'%s_%s.txt'%(l,fid)),'w',encoding='utf-8') as w:
            w.write(''.join(rows[i].get(l,'').replace('\r','').replace('\n','\\n')+'\n' for i in ids))
    total+=len(ids)
print(total,'messages',langs)
