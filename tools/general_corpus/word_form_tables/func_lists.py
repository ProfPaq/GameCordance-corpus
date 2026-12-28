import sys; sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness')
import funcwords as FW
s=lambda x:set(x.split())
EN=FW.EN|s("""how why must until something anything everything nothing someone anyone everyone somebody anybody everybody nobody none whichever whenever wherever whomever whoever whereas
due behind per outside inside above below underneath beneath amid amidst among aboard atop unto toward throughout via despite except unless versus plus minus alongside besides beyond beside
ours yours hers theirs thy thou thee ye thine oneself rather yes oh ah hi hey wow yeah hello um uh eh er ha alas gosh bye ay albeit whereby wherein whereupon wherewith whereof thereof therein thereby
herein hereby heretofore hitherto notwithstanding lest till hence thus therefore however nevertheless nonetheless moreover furthermore otherwise else instead whence thence thither hither whither
ought dare s t re d etc versus vs thyself anyways yer yah gainst onboard onto o nay yea hath doth afterward""")
EN-=s('mine dare plus minus')            # mine: mining and mines outnumber the pronoun; plus, minus: read below
EN|=s('plus minus')
FR=FW.FR|s("""celui celui-ci celui-là celle-ci cela ça ceci lequel auquel auxquels auxquelles duquel desquels desquelles quel quelque quelqu'un quelques-uns chacun aucun nul rien plusieurs certain chaque quiconque
puis quand vers car chez pendant dès devant derrière parce parmi quoi durant malgré lorsque puisque hors via outre sauf voire jusque quoique excepté sitôt ès lui-même elle-même eux-mêmes elles-mêmes soi-même moi-même toi-même nous-mêmes vous-même vous-mêmes
voici voilà comment pourquoi combien oui ah oh eh hé hélas ledit dudit audit lui eux me te se le la un du des au aux que ne ce il elle je tu moi toi mon ton son notre votre leur y en on soi nous vous
afin tandis dehors dedans là ici etc aujourd'hui""")
FR-=s("aujourd'hui dehors dedans là ici")
DE=FW.DE|s("""mehr viel was jeder beide wenig etwas einige wo wer nichts solcher pro aufgrund sowie sowohl innerhalb außerhalb oberhalb unterhalb mancher manch jemand niemand derselbe derjenige wobei weder wann außer entweder sobald entgegen
aufs plus minus gen anhand falls sämtlich via solange weshalb weswegen inklusive exklusive soweit wodurch beziehungsweise bzw einschließlich solch fürs allzu ums irgendein irgendwer irgendjemand anstatt zumal angesichts etliche womit zufolge jeglich jeglicher infolge worauf keinerlei hinsichtlich
sofern jenseits diesseits seitens wieviel inmitten soviel zugunsten durchs wider wofür einander binnen anstelle irgendwelcher nebst wonach wovon allerlei übers woran wozu unterm unweit ungeachtet wenngleich mangels vorm sowas vielerlei mitsamt worum worin woraus inwieweit worüber respektive allerhand
obgleich geschweige zwecks irgendetwas irgendwas derlei jedweder zweierlei wohingegen hinterm obschon seinesgleichen wogegen wiewohl anläßlich anlässlich gemäß samt bezüglich dass es sich selbst selber anderer man ander warum wieso woher wohin
dafür davon dazu darauf daran darin darüber darum darunter dahinter davor daneben dagegen danach daraus hierbei hierfür hierzu hiermit hierauf hieran hierin hierüber hiervon hierdurch hierunter woraufhin daraufhin
ja nein doch na naja oh ah ach och hä hallo hey wow äh ähm hm aha paar etc usw insofern sodaß ebender ebendieser desselben unsereiner unseresgleichen jenseits abseits beiderseits samt""")
DE-=s('laut kraft dank paar abseits')
DE|=s('paar')
# read 12-27: words of the shared list that carry a meaning of their own (mine: the noun and the verb outnumber the pronoun; us: now only the
# country; being: only beings; French or: gold in 17 of 30 lines; German einen: to unite)
EN-=s('mine being us are is was were be_ mining'); FR-=s('or'); FR|=s('non quant c d j l m n s t qu jusqu lorsqu puisqu quoiqu quelqu presqu'); DE-=s('einen mir'); DE|=s('s')
EN|=s('ll ve m please therefor')
DE|=s('alle per bitte ausserhalb alledem unters hinters vors versus qua mancherlei einerlei etlich zuviel allzuviel unserm unsres wenns ick ebensoviel sooft beidseits behufs')
FR|=s('mien tien'); EN|=s('mine')        # 12-28: asked for by the chat of the PokéCorpus base
if __name__=='__main__':
    import pickle,collections
    G='/home/claude/gen/'
    if sys.argv[1:]==['write']:
        import ja_marks as J
        T=J.table(); ja={w for w,c in T.items() if J.mark(w,c)}
        with open('/home/claude/gamecordance-corpus/tools/keyness/function_words.tsv','w',encoding='utf8') as f:
            f.write('language\tword\n')
            for l,S in (('ja',ja),('en',EN),('fr',FR),('de',DE)):
                for w in sorted(S): f.write(f'{l}\t{w}\n')
        print({l:len(S) for l,S in (('ja',ja),('en',EN),('fr',FR),('de',DE))}); sys.exit()
    for l,F in (('en',EN),('fr',FR),('de',DE)):
        low=pickle.load(open(f'{G}stats/{l}.pkl','rb'))[0]; M=pickle.load(open(f'{G}base/M_{l}.pkl','rb')); T=collections.defaultdict(list)
        for w,(f,s_) in M.items():
            if f in F: T[f].append((low.get(w,0),w))
        print('==',l,len(F),'| no word form:',' '.join(sorted(x for x in F if x not in T)))
        out=[]
        for f,ws in sorted(T.items(),key=lambda x:-sum(a for a,b in x[1])):
            n=sum(a for a,b in ws); y=[f'{w}{100*c//max(n,1)}' for c,w in sorted(ws,reverse=True) if w!=f and c>=.04*n and c>=100]
            if y: out.append(f+':'+','.join(y))
        print(' '.join(out))
