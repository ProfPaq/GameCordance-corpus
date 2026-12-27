import gzip,json,sys,collections,re,unicodedata
from concurrent.futures import ProcessPoolExecutor
G='/home/claude/gen/'
INV=re.compile('[\u00ad\u200b\u200c\u200d\u2060\ufeff\u200e\u200f\u202a-\u202e\u2066-\u2069]')
IN=re.compile('[^\\W\\d_][\u00ad\u200b\u200c\u200d\u2060\ufeff\u200e\u200f]+[^\\W\\d_]')
COMB=re.compile('[a-zA-Z][\u0300-\u036f]')
def one(a):
    l,p=a; c=collections.Counter(); n=0; docs=0; ex=[]; comb=0; cut=0; tot=0
    for line in gzip.open(f'{G}clean/{l}_{p}.jsonl.gz','rt',encoding='utf8'):
        d=json.loads(line); hit=0
        for s in d['s']:
            tot+=1
            if INV.search(s):
                hit=1
                for ch in INV.findall(s): c[f'U+{ord(ch):04X}']+=1
                k=len(IN.findall(s)); cut+=k
                if k and len(ex)<3: ex.append(s[:110].replace('\u00ad','¬').replace('\u200b','|'))
            if COMB.search(s): comb+=1
        docs+=hit
    return l,p,dict(c),docs,cut,comb,tot,ex
if __name__=='__main__':
    J=[(l,p) for l in ('en','fr','de') for p in ('encyclopedia','news','books','web')]
    with ProcessPoolExecutor(2) as e:
        for r in e.map(one,J): print(r[0],r[1],'chars',r[2],'documents',r[3],'inside words',r[4],'sentences with loose accents',r[5],'of',r[6]); print('   ',r[7][:2])
