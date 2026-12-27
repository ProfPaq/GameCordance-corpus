"""English: the dictionary form of any word form, by the rules and hand lists of the game text (pokecorpus_base/word_forms/en2-en4.py),
run on the general corpus's word counts. final(w); checked against the form the game text really has (cover.basemap)."""
import sys,pickle,os
W='/home/claude/pb/tools/pokecorpus_base/word_forms'
_a=sys.argv; sys.argv=['x']; sys.path.insert(0,W); os.chdir(W)
import en2,en3,en4
sys.argv=_a
sys.path.insert(0,'/home/claude/gen/src')
G='/home/claude/gen/'
import collections; low,cap=(collections.Counter(x) for x in pickle.load(open(G+'stats/en.pkl','rb')))
en2.setup((low,cap)); F=en2.F_
SP=en3.SPELL
class WFd(dict):
    """what en_wf.pkl held: form -> (dictionary form, old, reason) where the lists of en3.py say something"""
    def __contains__(self,w): return self.get(w) is not None
    def __getitem__(self,w): return self.get(w)
    _c={}
    def get(self,w,d=None):
        if w in self._c: return self._c[w]
        r=None
        if w in en3.LIST: r=(en3.LIST[w],None,'by hand')
        elif w in en3.ACCENTS: r=(en3.ACCENTS[w],None,'accents')
        else:
            o=F.lemma(w)
            x=SP.get(o) or (SP.get(w) if o==w else None)
            if x: r=(x if x!=w else w,o,'spelling')
        self._c[w]=r; return r
WF=WFd(); final=en4.make(WF,F)
if __name__=='__main__':
    from cover import basemap
    B=basemap('en'); bad=[]; n=t=0
    for w,b in B.items():
        c=low.get(w,0); t+=c; f=final(w)
        if f!=b: bad.append((c,w,f,b)); n+=c
    bad.sort(reverse=True); print('base words',len(B),'differ',len(bad),'uses %.3f %%'%(100*n/t)); print(' '.join(f'{w}:{f}|{b}({c})' for c,w,f,b in bad[:400]))
