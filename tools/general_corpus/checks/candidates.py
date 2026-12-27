"""general_corpus/two_form_candidates.tsv: spellings with two dictionary forms that tools/keyness/two_forms.tsv lacks (12-27). Reported, not applied:
each still counts under the form in counts_as. evidence: lines read by Claude, or the word before (French), or the capital (German)."""
import pickle,collections,sys,csv
G='/home/claude/gen/'; OUT=sys.argv[1]
sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness'); import twoforms as TF
M={l:pickle.load(open(f'{G}base/M_{l}.pkl','rb')) for l in('en','fr','de')}; low={l:pickle.load(open(f'{G}stats/{l}.pkl','rb'))[0] for l in M}
game={}
for l in M:
    C,_,_=pickle.load(open(f'{G}base/{l}.pkl','rb')); game[l]={w:sum(d.values()) for w,d in C.items()}
uses=collections.defaultdict(collections.Counter)
for l in M:
    import gzip
    with gzip.open(f'{G}out13/word_forms_{l}.tsv.gz','rt',encoding='utf8') as f:
        next(f)
        for line in f:
            w,n,c=line.rstrip('\n').split('\t'); uses[l][w]=int(n)
EN="""building|build|11 of 24
shot|shoot|14 of 24
bit|bite|2 of 24
thought|thought (the noun; thoughts too)|8 of 20
arms|arms (weapons)|6 of 20
lay|lie|12 of 24
bound|bind|7 of 24
customs|customs (the border)|11 of 20
wound|wind|9 of 24
bore|bear|17 of 24
glasses|glasses (to see with)|17 of 20
bases|basis|1 of 20
lighter|lighter (the thing)|1 of 20
stranger|strange|1 of 20
cooler|cooler (the box)|4 of 20
dove|dive|6 of 20
slew|slay|6 of 20
axes|axis|7 of 20
halves|half|23 of 24
ground|grind|1 of 20
spoke|spoke (of a wheel)|1 of 20"""
rows=[]; mis=tot=0
for x in EN.split('\n'):
    w,o,e=x.split('|'); rows.append(('en',w,uses['en'][w],M['en'][w][0],o,f'read: {e} lines are the other word',game['en'].get(w,0)))
FRR={'compte':'8 of 12','reste':'3 of 12','demande':'6 of 12','passe':'1 of 12','offre':'3 of 12','presse':'12 of 12','annonce':'3 of 12','charge':'12 of 12','joue':'1 of 12','sort':'6 of 10','marche':'6 of 12','risque':'9 of 12','manque':'8 of 12','élève':'2 of 12','porte':'3 of 12'}
for n,w,f,N,V,c,g,b in pickle.load(open(G+'base/two_fr.pkl','rb')):
    if w in TF.FORMS['fr'] or n<500: continue
    t=sum(c); d,p=100*c[0]/max(t,1),100*(c[1]+c[2])/max(t,1)
    fv=f in V; pp=100*c[1]/max(t,1)                       # pronouns only: an adjective stands after être too (il est évident)
    if fv and d>=25: o='/'.join(N)
    elif not fv and pp>=25: o='/'.join(V)
    elif w in FRR: o='/'.join(N if fv else V)
    else: continue
    if o==f: continue
    e=f'after an article, possessive or preposition {d:.0f} %, after a pronoun or auxiliary {p:.0f} %'
    if w in FRR: e=f'read: {FRR[w]} lines are the other word; '+e
    rows.append(('fr',w,uses['fr'][w] or n,f,o,e,b))
D_=lambda w: (lambda c: f"after an article, possessive or preposition {100*c['D']/max(sum(c.values()),1):.0f} %")(CT[w])
CT=pickle.load(open('/home/claude/base/variants/fr_ctx.pkl','rb')); have={r[1] for r in rows if r[0]=='fr'}
for w,o,e in (('fonds','fonds (money)','read: 15 of 16'),('communiqué','communiqué (press release)','read: 15 of 16'),('rentrée','rentrée (return to school or work)','read: 15 of 16'),('aides','aide','read: 16 of 16'),
              ('précise','préciser','read: 10 of 16'),('marine','marine (navy)','read: 14 of 24'),('permis','permis (licence)','read: 4 of 16'),('seconde','seconde (of time)','read: 2 of 16'),('été','été (summer)','read: 0 of 16'),
              ('est','est (east)','read: 0 of 24')):
    rows=[r for r in rows if not (r[0]=='fr' and r[1]==w)]
    rows.append(('fr',w,uses['fr'][w],M['fr'][w][0],o,f'{e} lines are the other word; {D_(w)}',game['fr'].get(w,0)))
rows.append(('fr','cannes',uses['fr']['cannes'],M['fr']['cannes'][0],'cannes (the city)','written with a capital 84 %',game['fr'].get('cannes',0)))
MAN={'dichter':('dichter (poet)','read: 11 of 12'),'heißen':('heißen (to be called)','read: 4 of 12'),'reiche':('reich','read: 9 of 12'),'weine':('wein','read: 9 of 12'),'vertrieb':('vertrieb (sales)','read: 9 of 12'),'austritt':('austritt (exit)',''),
     'taube':('taube (dove)',''),'anfange':('anfang',''),'sitze':('sitz',''),'pack':('pack (pack)',''),'biss':('biss (bite)',''),'wohn':('wohn- (first part of a compound)',''),'gene':('gen (gene)',''),'spring':('spring (English)',''),'lauten':('laut',''),'thaler':('','')}
capn={}
with gzip.open(f'{G}out13/word_forms_de.tsv.gz','rt',encoding='utf8') as f:
    next(f)
    for line in f:
        w,n,c=line.rstrip('\n').split('\t'); capn[w]=(int(n),int(c))
for n,w,f,noun,verb,lo,up,g in pickle.load(open(G+'base/two_de_v.pkl','rb')):
    if w in TF.FORMS['de']: continue
    k=lo if f==noun else up; o=verb if f==noun else noun
    if f not in(noun,verb): k=min(lo,up); o=f'{noun}, {verb}'
    mis+=k; tot+=n
    if n<200 or k<.1*n or w in ('vereinigten','vereinigte','vereinten','vereinte'): continue
    nn=noun.split(',')[0].strip()
    if f==verb and nn!=w and capn.get(nn,(0,0))[1]<.3*capn.get(w,(0,1))[1]: continue      # das Lesen is the verb; die Lese is rare
    rows.append(('de',w,uses['de'][w] or n,f,o,f'written with a capital {100*up/n:.0f} %'+(' (the noun)' if f==verb else '; small letters are the verb'),g))
for w,(o,e) in MAN.items():
    if not o or w not in capn or M['de'].get(w,('',))[0]==o.split(' ')[0] and '(' not in o: continue
    rows=[r for r in rows if not (r[0]=='de' and r[1]==w)]; n,c=capn[w]
    rows.append(('de',w,n,M['de'][w][0],o,(f'{e} lines are the other word; ' if e else '')+f'written with a capital {100*c/n:.0f} %',game['de'].get(w,0)))
rows.sort(key=lambda r:({'en':0,'fr':1,'de':2}[r[0]],-r[2]))
with open(OUT,'w',encoding='utf8') as f:
    f.write('language\tspelling\tuses_in_general_corpus\tcounts_as\tother_dictionary_form\tevidence\tuses_in_games\n')
    for r in rows: f.write('\t'.join(map(str,r))+'\n')
print(collections.Counter(r[0] for r in rows),'| German: uses',tot,'at most misfiled',mis)
for l in('en','fr','de'): print(l,' '.join(f'{r[1]}({r[2]}):{r[3]}|{r[4]}' for r in rows if r[0]==l)[:2600])
