import os, sys, collections
CORP='/home/claude/pc_clean'
def load(game, langs=('en',)):
    d=collections.OrderedDict()
    gdir=os.path.join(CORP,game)
    for q in sorted(f for f in os.listdir(gdir) if f.startswith('qid_')):
        stem=q[4:]
        files={'qid':q}
        for l in langs:
            p=os.path.join(gdir,f'{l}_{stem}')
            if not os.path.exists(p) and l=='ja': p=os.path.join(gdir,f'ja-Hrkt_{stem}')
            files[l]=p if os.path.exists(p) else None
        hs={k:(open(os.path.join(gdir,v) if k=='qid' else v,encoding='utf-8-sig').read().split('\n') if v else None) for k,v in files.items()}
        Q=hs['qid']
        for i,qid in enumerate(Q):
            if not qid or qid.startswith('~~~') or qid.startswith('Text File'): continue
            d[qid]={l:(hs[l][i] if hs[l] and i<len(hs[l]) else None) for l in langs}
    return d
def unit(qid): return qid.rsplit('.',1)[0]
