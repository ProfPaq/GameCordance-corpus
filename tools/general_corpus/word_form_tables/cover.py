import pickle,simplemma,collections
G='/home/claude/gen/'
SKIP=('joined','fix5','remap','repeat','stutter','code','fragment','name','whole','elided','tic','hyphen','syllables','plural','drawn-out','verb+pronoun','noun+ci/là')
def basemap(lang):
    """raw form -> the dictionary form the game text gives it most often (single words; the kinds of correction that hold in any text)"""
    C,_,_=pickle.load(open(f'{G}base/{lang}.pkl','rb')); B={}
    for w,d in C.items():
        if '〈' in w: continue
        # the usual form first; for a spelling the neighbours decide, that is the form it has where they say nothing
        for kinds in (('',),('line',),('misspelling','drawn-out','hyphen','whole')):
            m=collections.Counter()
            for (f,fix),n in d.items():
                if f and '〈' not in f and fix in kinds: m[f]+=n
            if m: B[w]=max(m,key=lambda k:(m[k],k)); break
    return B
if __name__=='__main__':
    for lang in ('en','fr','de'):
        low,cap=pickle.load(open(f'{G}stats/{lang}.pkl','rb')); B=basemap(lang); tot=sum(low.values())
        rest={w:n for w,n in low.items() if w not in B and not ('-' in w and lang!='en')}
        hy={w:n for w,n in low.items() if w not in B and '-' in w}
        print(lang,'forms',len(low),'base',len(B),'| single words outside the base: forms',len(rest),'uses %.2f %%'%(100*sum(rest.values())/tot),'| hyphenated outside the base',len(hy),'%.2f %%'%(100*sum(hy.values())/tot))
        for t in (5000,2000,1000,500,200,100,40,20,10,5): 
            x=[n for n in rest.values() if n>=t]; print('   uses >=',t,'forms',len(x),'%.2f %% of tokens'%(100*sum(x)/tot),end=';')
        print()
        top=sorted(rest.items(),key=lambda x:-x[1])[:160]; print('  ',' '.join(f'{w}({n},{cap.get(w,0)/n:.1f})' for w,n in top))
