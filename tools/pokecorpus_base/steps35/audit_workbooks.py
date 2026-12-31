"""(new, 12-28) One workbook per tag (type, egg group, gender) with the words and every entry they rest on. Run after entry_tags.py.
Usage: audit_workbooks.py <output folder>; then recalculate the files so that the counted column has values."""
import csv,gzip,pickle,glob,collections,re,sys
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.cell import WriteOnlyCell
import pykakasi
import os
B=os.environ['BASE_BUILD']+'/';OUT=sys.argv[1]+'/';S=B+'steps35/'
R=lambda p:list(csv.DictReader(open(p,encoding='utf-8'),delimiter='\t'))
T={x['message']:x for x in R(S+'pokedex_tags.tsv')}
TX={}
for f in glob.glob(B+'messages/*.pkl.gz'):
    for m in pickle.load(gzip.open(f)):
        if m[0] in T: TX[m[0]]=m[4]
print('entries without text',len(set(T)-set(TX)))
kk=pykakasi.kakasi(); FIX=dict(p.split('=') for p in '燃え盛る=moesakaru 火の粉=hinoko 熱する=nessuru 鬣=tategami 水辺=mizube 優れる=sugureru 草木=kusaki 花弁=hanabira 迸る=hotobashiru 放つ=hanatsu 触る=sawaru 雪山=yukiyama 氷柱=tsurara 極寒=gokkan 熟す=konasu 羽ばたく=habataku 尾羽=oha 花畑=hanabatake 凡そ=oyoso 彼の世=anoyo 暗がり=kuragari 鋼=hagane 止め=todome 守り神=mamorigami 降り注ぐ=furisosogu 塒=negura 組み替える=kumikaeru 引っ掻く=hikkaku 怯む=hirumu 古代=kodai 木の実=kinomi 誘き寄せる=obikiyoseru 弾く=hajiku 浮き袋=ukibukuro'.split())
rom=lambda w:FIX.get(w) or ''.join(x['hepburn'] for x in kk.convert(w))
KC=dict(NO='の ',WO='を ',WA='は ',NI='に ',GA='が ',TTE='って',TA='た',TO='と ',DE='で ',MO='も ',DA='だ',KA='か')
def clean(t):
    t=re.sub(r'\{([^|{}]*)\|[^{}]*\}',r'\1',t)
    t=re.sub(r'<([^<>:]+):[^<>]*>',r'\1',t).replace('<br>',' ')
    t=re.sub(r'<([A-Z]+)>',lambda m:KC.get(m[1],' '),t)
    t=t.replace('#MON','POKéMON').replace('#','POKé')
    t=re.sub(r'\{text_start\}|\\[nrcl]|\[VAR[^\]]*\]|[@\u00ad\x00-\x1f]',' ',t)
    return re.sub(r'\s+',' ',re.sub(r'(?<=[a-zà-ÿ])-\s+(?=[a-zà-ÿ])','-',t)).strip()
F=Font(name='Arial',size=10);H=Font(name='Arial',size=10,bold=True,color='FFFFFF');FI=PatternFill('solid',fgColor='3B4A6B')
def sheet(wb,name,head,rows,wid):
    ws=wb.create_sheet(name); ws.freeze_panes='A2'
    for i,w in enumerate(wid): ws.column_dimensions['ABCDEFGHIJKLMNOP'[i]].width=w
    def c(v,f=F,fill=None):
        x=WriteOnlyCell(ws,value=v); x.font=f
        if fill: x.fill=fill
        return x
    ws.auto_filter.ref=f"A1:{'ABCDEFGHIJKLMNOP'[len(head)-1]}{len(rows)+1}"
    ws.append([c(h,H,FI) for h in head])
    for r in rows: ws.append([c(v) for v in r])
LN={'ja':'Japanese','en':'English','fr':'French','de':'German'}
def book(kind,out):
    egg=kind=='egg'; gen=kind=='gender'; fn={'egg':'egg_group','type':'type','gender':'gender'}[kind]; col=fn; lab={'egg':'Egg group','type':'Type','gender':'Gender'}[kind]
    also={'egg':[('Also a word of these types','also_key_for_type')],'type':[('Also a word of these egg groups','also_key_for_egg_group')],'gender':[('Also a word of these types','also_key_for_type'),('Also a word of these egg groups','also_key_for_egg_group')]}[kind]
    wb=Workbook(write_only=True)
    seen={}; 
    for x in T.values():
        k=(int(x['national_number']),x['species'],*([x['gender']] if gen else [x[col+'_1'],x[col+'_2']])); seen.setdefault(k,[x,0]); seen[k][1]+=1
    P=[]
    for k,(x,n) in sorted(seen.items()):
        P.append([*k,*( [x['egg_group_from']] if egg else []),n])
    W=[];E=[]
    for L in LN:
        for x in R(S+fn+f'_words_{L}.tsv'):
            g,w=x[col],x['word']; r=len(W)+2
            W.append([LN[L],g,w,rom(w) if L=='ja' else '',int(x['evolution_lines']),f'=COUNTIFS(Evidence!$A:$A,A{r},Evidence!$B:$B,B{r},Evidence!$C:$C,"="&C{r})',(float(x['log2_MH_ratio']) if x['log2_MH_ratio'] not in('inf','') else 'only here'),*[x[c] for _,c in also]])
            assert not re.search(r'[*?~<>]',w),w
            for i in x['entry_ids'].split():
                t=T[i]; E.append([LN[L],g,w,t['species'],int(t['evolution_line'].split('-')[1]),t['game'],i,clean(TX[i].get(L) or (L=='ja' and TX[i].get('ja-Hrkt')) or '')])
    miss=sum(not e[7] for e in E)
    notes=[f'{lab} words in the Pokédex',
     f'Every Pokédex entry carries its {lab.lower()} tag separately from its other tags.'+f' This workbook uses the {lab.lower()} tag only.','',
     'Pokémon: the tag of each Pokémon'+(' and where it comes from (PokeAPI, or for babies their parents).' if egg else '. Legendary and Mythical Pokémon, Ultra Beasts and Paradox Pokémon are named as such and left out of the comparison (user, 28 December 2026).' if gen else ', one row per form with different types (newest types).'),
     f'Words: the key words of each {lab.lower()}. To audit a word, filter Evidence on the same language, group and word.',
     'Evidence: every entry a word rests on. Repeated entries are listed once per evolution line.','',
     'Evolution lines: how many lines of the group use the word. At least three are needed.',
     'Strength: base-2 logarithm of how much more often lines in the group use the word than lines outside it (1 = twice, 2 = four times); "only here" = no line outside the group uses it.',
     'The "Also a word of" columns are for comparison only and play no part in the count.',
     'Romaji: made by program, then read through and corrected by Claude against the spellings in the games.',
     'Counted on 31 December 2026. This file replaces the one of 30 December.']
    if egg: notes[7:7]=['A Pokémon with two egg groups counts in both. Babies have the egg groups of the species they evolve into, and Nidorina and Nidoqueen those of Nidoran♀ (user, 28 December 2026). Ditto has no list: one evolution line is too few.']
    sheet(wb,'Read me',[notes[0]],[[n] for n in notes[1:]],[130])
    sheet(wb,'Pokémon',['No.','Pokémon',*([lab] if gen else [lab+' 1',lab+' 2'])]+(['Source'] if egg else [])+['Pokédex entries'],P,[7,20,15,15]+([24] if egg else [])+[16])
    sheet(wb,'Words',['Language',lab,'Word','Romaji','Evolution lines','Entries','Strength',*[a for a,_ in also]],W,[11,16,20,20,15,9,10,32,32])
    sheet(wb,'Evidence',['Language',lab,'Word','Pokémon','Evolution line','Game','Message ID','Entry text'],E,[11,14,18,18,14,24,44,110])
    wb.save(out); print(out,len(P),len(W),len(E),'no text',miss)
if __name__=='__main__': book('gender',OUT+'Pokedex gender unknown words.xlsx'); book('egg',OUT+'Pokedex egg group words.xlsx'); book('type',OUT+'Pokedex type words.xlsx')
