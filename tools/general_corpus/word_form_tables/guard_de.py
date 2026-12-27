"""German words no dictionary knows: the lemmatizer cuts -e, -s, -n, -en, -er off names and foreign words (Elvis: elvi). They keep their spelling,
unless the ending is a regular one or the last part of the compound is a known word. -> base/guard_de.pkl: the forms to leave as written"""
import sys,pickle,re,os
sys.path.insert(0,'/home/claude/gen/src')
import dec_de; from dec_de import de2,low,cap
import simplemma,wlex
os.chdir('/home/claude/gen'); R=wlex.load('de'); D=pickle.load(open('base/dec_de.pkl','rb'))
REG=re.compile(r'(?:ung|heit|keit|schaft|ion|tät|ismus|in|isch|lich|ig|ell|iv|al|ar|är|ös|bar|los|sam|haft|end|iert|ant|ent|abel|ibel|artig|förmig|weit|reich|frei|voll|arm|fach|mal|ieren|eln|ern|ing|chen|lein|ling|nis|tum|ist|eur|or|ment|graf|grafie|graphie|logie|thek|ik|ur|anz|enz|ade|age|ette|ine)$')
kn=lambda w: simplemma.is_known(w,'de') or simplemma.is_known(w.capitalize(),'de') or w in R
G=[]
for w,f in D.items():
    if f==w or f in R or kn(w) or kn(f): continue
    if not w.startswith(f[:max(3,len(f)-1)]) : continue
    if REG.search(f) and not (f.endswith(('in','al','ar','ion','ant','ent','or','ist','ur')) and cap[w]>=.9*low[w] and len(w)<9): continue
    ok=False
    for p,s in de2.splits(w):
        if len(s)>=3 and (s in de2.DN or s in de2.LEMN or s in de2.DL or s in de2.LEML) and (de2.known_first(p) or low.get(p,0)>=20): ok=True; break
    if ok: continue
    G.append((low[w],w,f))
G.sort(reverse=True); pickle.dump({w for n,w,f in G},open('base/guard_de.pkl','wb')); print(len(G),sum(g[0] for g in G)); print(' '.join(f'{w}>{f}({n})' for n,w,f in G[:420]))
