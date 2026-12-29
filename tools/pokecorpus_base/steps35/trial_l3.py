"""Trial, 12-29: the lockword test over the games (L3) on the main-series games. Not part of the method."""
import os,sys,pickle,gzip,collections,json,csv
import numpy as np
from scipy.stats import beta
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import runs as R
OUT_=set('Sleep Stadium Ranch DreamRadar TCGPocket Box UNITE Colosseum XD BattleRevolution Stadium2 Pokopia LegendsArceus LegendsZA HOME Bank Champions'.split())
B=os.environ['BASE_BUILD']+'/steps35/'
def load(L): return pickle.load(gzip.open(B+f'corpus_{L}.pkl.gz'))
def share(d):
    a=collections.defaultdict(lambda:[0,0])
    for uid,gi,k,u,s,ty,ws,kept in d['recs']:
        if k in R.STORY: a[d['games'][gi]][0]+=len(ws); a[d['games'][gi]][1]+=len(ws)*bool(kept)
    return a
def state(X,n):
    """per word and member: 1 rate inside the band for certain, -1 outside for certain, 0 undecided; and the Log Ratio"""
    X=np.asarray(X,float);n=np.asarray(n,float);N=n.sum();tot=X.sum(1)[:,None];o=(N-n)/n
    with np.errstate(all='ignore'):
        lo=np.where(X>0,beta.ppf(.025,np.maximum(X,1e-9),tot-X+1),0);hi=np.where(X<tot,beta.ppf(.975,X+1,np.maximum(tot-X,1e-9)),1)
        a=np.log2(lo/(1-lo)*o);b=np.log2(hi/(1-hi)*o);p=np.log2(np.maximum(X,.5)/(tot-X)*o)
    return np.where((a>=-.5)&(b<=.5),1,np.where((a>.5)|(b<-.5),-1,0)),p
FAM={'Yellow':'RedBlue','Crystal':'GoldSilver','Emerald':'RubySapphire','Platinum':'DiamondPearl','BrilliantDiamondShiningPearl':'DiamondPearl','UltraSunUltraMoon':'SunMoon'}
if __name__=='__main__':
    ALL={}
    for L in ('ja','en','fr','de'):
        X=R.Lang(L); d=load(L); NEW=collections.defaultdict(collections.Counter); FULL=collections.defaultdict(collections.Counter); seen=collections.defaultdict(set)
        for uid,gi,k,u,s,ty,ws,kept in d['recs']:
            g=d['games'][gi]
            if k not in R.STORY or g in OUT_: continue
            if kept: NEW[g].update(ws)
            m=FAM.get(g,g); t=tuple(ws)
            if t not in seen[m]: seen[m].add(t); FULL[m].update(ws)
        words=sorted(w for w in X.F if X.content(w)); res={}
        k1={r['word']:r for r in csv.DictReader(open(B+f'step3_{L}.tsv',encoding='utf-8'),delimiter='\t')}
        print('=====',L,'members',len(NEW),len(FULL),'sizes',{m:sum(c.values()) for m,c in FULL.items()})
        for nm,M in (('new text, 21 games',NEW),('full text, families',FULL)):
            ns=sorted(M); n=np.array([sum(M[g].values()) for g in ns]); Y=np.array([[M[g].get(w,0) for g in ns] for w in words],float)
            sp=R.lockv(Y,n,False); st,p=state(Y,n); inn=(st==1).sum(1)/len(ns); point=(np.abs(p)<=.5).sum(1)/len(ns); outc=(st==-1).sum(1)
            j=sp=='spread'
            print(nm,'| can be judged and spread',int(j.sum()),'| certain match in all',int((j&(inn==1)).sum()),'| in 90%',int((j&(inn>=.9)).sum()),'| 80%',int((j&(inn>=.8)).sum()),'| 2/3',int((j&(inn>=2/3)).sum()),
                  '|| measured rate in band: all',int((j&(point==1)).sum()),'90%',int((j&(point>=.9)).sum()),'|| no member certainly different',int((j&(outc==0)).sum()),'at most 1',int((j&(outc<=1)).sum()))
            c=st[j]; print('   member-word results: match',f'{(c==1).mean():.0%}','undecided',f'{(c==0).mean():.0%}','different',f'{(c==-1).mean():.0%}')
            for t in ((.9,'90%'),(.8,'80%'),(2/3,'2/3')):
                sel=[i for i in np.where(j&(inn>=t[0]))[0]]; sel.sort(key=lambda i:-Y[i].sum())
                print('  ',t[1],', '.join(words[i]+('*' if 'key' in (k1[words[i]]['K1'],k1[words[i]]['K2']) else '') for i in sel[:45]))
            sel=sorted(np.where(j&(point>=.9))[0],key=lambda i:-Y[i].sum()); print('   measured rate 90%:',', '.join(words[i]+('*' if 'key' in (k1[words[i]]['K1'],k1[words[i]]['K2']) else '') for i in sel[:60]))
            w9=np.where(j&(inn>=.6))[0]; print('   members that differ most often for words matching in 60%+:',collections.Counter(ns[m] for i in w9 for m in range(len(ns)) if st[i,m]!=1).most_common(6))
            for w in dict(ja=['ポケモン','トレーナー','技'],en=['pokémon','trainer','move','battle'],fr=['pokémon','dresseur','capacité'],de=['pokémon','trainer','attacke'])[L]:
                i=words.index(w); print('   ',w,{ns[m]:(round(float(p[i,m]),2),int(st[i,m])) for m in range(len(ns))} if nm.startswith('full') else '')
