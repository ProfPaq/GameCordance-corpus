"""Context counts for French word forms: what stands before them (own-language lines of PokéCorpus)."""
import gzip,pickle,re,sys,collections,os
os.environ['BASE_BUILD']='/home/claude/base/build2'; sys.path.insert(0,'/home/claude/profpaq/gamecordance-corpus/tools/pokecorpus_base'); sys.path.insert(0,'/home/claude/base/variants')
import config as C
DET=set('le la l un une du des de d au aux ce cet cette ces mon ma mes ton ta tes son sa ses notre nos votre vos leur leurs en sans par avec sous sur chaque quelle quel quelles quels aucune aucun toute tout tous toutes les à a_ bonne bon belle beau grande grand petite petit première premier deux trois quatre cinq autre autres nouvelle nouveau même plusieurs certaines pour contre entre vers dans et ou'.split())-{'et','ou','tout'}
PRON=set("je j tu il elle on ils elles qui ne n me m te t se s y lui ça cela nous vous".split())
AUX=set("est a ai as ont sont été était es suis êtes sommes avons avez avait avais étais étaient fut sera seras serai soit sois être avoir ayant étant aura auras aurait bien déjà pas".split())
CT=collections.defaultdict(collections.Counter)
for g in C.ORDER:
    if not os.path.exists(C.p('tok',f'{g}.pkl.gz')): continue
    lang=pickle.load(gzip.open(C.p('lang',f'{g}.pkl.gz')))
    for uid,rec in pickle.load(gzip.open(C.p('tok',f'{g}.pkl.gz'))).items():
        t=rec.get('fr')
        if not t or not C.tr_usable(lang[uid],'fr'): continue
        prev=None
        for s,raw,pos,fl in t:
            c='0' if prev is None else 'D' if prev in DET else 'P' if prev in PRON else 'A' if prev in AUX else 'o'
            CT[raw][c]+=1
            if fl&1: CT[raw]['cap']+=1
            prev=raw if not pos else 'x'
pickle.dump({k:dict(v) for k,v in CT.items()},open('/home/claude/base/variants/fr_ctx.pkl','wb')); print(len(CT))
