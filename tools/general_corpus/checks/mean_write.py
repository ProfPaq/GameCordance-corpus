"""Claude's reading of mean_sort.py's output, spelling by spelling: same = noun and verb (or adjective and noun) of one meaning; both = one meaning in part, a second one besides; the rest: different."""
import csv,pickle,collections
G='/home/claude/gen/'; s=lambda x:set(x.split())
SAME={'en':s('thought halves'),
'fr':s('reste demande offre annonce risque manque continue avance approche partage risques cesse baisse mérite écoute règne demandes remarque prie frappe contente taxes songe aides reproche fabrique attache tranche casse nage paie entame dépense excuse gêne patrouille torture soutiens colle approches gênes escalade rabat paye sonde disparus chauffe traîne'),
'de':s('dank glauben sitzen bauen betroffenen unterschied erwachsene betroffene maß sitze verstorbenen speichern erwachsenen schrecken verbot verletzte riß heiraten verletzten leuchten mieten beteiligte interessierten küssen unterschieden binden wohn weiden lagern fressen sinnen tönen lasten fesseln irre predigt verbündeten zweifeln segeln verfolgten aufrufen versicherten grüßen double verlorene wetten spiegeln knien verheiratete vertrauten bewaffneten fliesen vollendete sperren ausstieg anrufen maßen begehren verstorbene verborgenen spring urteilen lehnen antritt zusammenhängen irren erkrankten verlassenen beauftragten biss anfange')}
BOTH={'en':s('shot'),'fr':s('charge marche pose touche touches entretiens enveloppe'),'de':s('leiden strich pack')}
E={(o[0],o[1]):o for o in pickle.load(open(G+'mir/mean.pkl','rb'))}
p=G+'out13/two_form_candidates.tsv'; R=list(csv.DictReader(open(p,encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE)); N=collections.Counter(); U=collections.Counter(); thin=collections.Counter()
for l in SAME:
    k={r['spelling'] for r in R if r['language']==l}; print(l,'unknown:',(SAME[l]|BOTH[l])-k,'twice:',SAME[l]&BOTH[l])
for r in R:
    l,w=r['language'],r['spelling']; m='same' if w in SAME[l] else 'both' if w in BOTH[l] else 'different'; o=E[l,w]
    r['meaning']=m; r['meaning_from']='translations in the games' if min(o[4],o[5])>=3 else 'the words alone (too few linked uses of one of them in the games)'
    N[l,m]+=1; U[l,m]+=int(r['uses_in_general_corpus']); thin[m]+=min(o[4],o[5])<3
c=list(R[0])
with open(p,'w',encoding='utf8') as f:
    f.write('\t'.join(c)+'\n')
    for r in R: f.write('\t'.join(r[x] for x in c)+'\n')
print(dict(N)); print(dict(U)); print('thin',dict(thin))
for l in SAME: print(l,'different:',' '.join(r['spelling'] for r in R if r['language']==l and r['meaning']=='different'))
