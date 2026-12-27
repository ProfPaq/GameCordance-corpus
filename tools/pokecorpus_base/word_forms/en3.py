"""English corrections, read by hand from the proposals of en2.py (12-26)."""
from breame.data.spelling_constants import BRITISH_ENGLISH_SPELLINGS as _B
LIST={'won':'win','thanks':'thank','gone':'go','bigger':'big','skies':'sky','enveloped':'envelop','enveloping':'envelop','untold':'untold','shook':'shake','buying':'buy','hotter':'hot','deposited':'deposit','bare':'bare',
 'endangered':'endanger','crosses':'cross','frolicking':'frolic','greed':'greed','masses':'mass','panicking':'panic','panicked':'panic','fixing':'fix','fixes':'fix','fixed':'fix','scraping':'scrape','awoken':'awake','loaves':'loaf',
 'wan':'wan','reed':'reed','rumbling':'rumble','dumbfounded':'dumbfound','brewing':'brew','baking':'bake','pompons':'pompon','pricing':'price','conned':'con','conning':'con','cons':'con','piling':'pile','addicted':'addict',
 'determining':'determine','smoothed':'smooth','dispelled':'dispel','longed':'long','bargaining':'bargain','bidden':'bid','bidding':'bid','envied':'envy','forging':'forge','kiwis':'kiwi','manufacturing':'manufacture','slang':'slang',
 'teething':'teethe','aggressives':'aggressive','billing':'bill','budging':'budge','maladies':'malady','preferred':'prefer','preferring':'prefer','morals':'moral','pied':'pied','span':'span','belonging':'belong','sales':'sale','poles':'pole',
 'feathered':'feather','eraser':'eraser','propeller':'propeller','pixie':'pixie','fitfully':'fitfully','disdainfully':'disdainfully','negatively':'negatively','soundlessly':'soundlessly','excitedly':'excitedly','analytical':'analytical',
 'seventh':'seventh','hippo':'hippo','sepia':'sepia','carat':'carat','unauthorized':'unauthorized','bestest':'best','baddest':'bad','losted':'lose','geting':'get','rescueing':'rescue','expeled':'expel','octolocked':'octolock',
 'dynamaxed':'dynamax','dynamaxing':'dynamax','terastallizing':'terastallize','terastallizes':'terastallize','wishlisted':'wishlist','trailblazing':'trailblaze','collabed':'collab','collabing':'collab','unpaired':'unpair','unpairing':'unpair','multistriking':'multistrike'}
PLURALS="""pokéblocks apricorns matchups poffins vips cooldowns malasadas paks xtransceivers ufos kahunas defs electirizers magmarizers sprayducks bbqs gracideas pokéfans atks canatics
craftworks miis slowpoketails draconids mysticas scalchops direshrooms powerguards forepaws dinos slipups speedsters tinymushrooms pokénavs piis loadouts holovators ragecandybars swordcaps syrpents pokémaniacs energypowders
silverpowders twistedspoons mechadolls guideways drupelets brightpowders mchns biometrics litleonids galarians fiddlesticks bugworts rounders deets famers evolvers meds schoolkids shurikens seafloors gizmos randos playmats
lampions gawkers itemfinders firebreathers balmmushrooms hoopsters tunnelers funfests fashionistas chuckers mountaintops quarrelers wingbeats friendos goosebumps faqs canaris locs firepits corkboards tinkagears mossflowers
bffs pkrs pokéballs pokéwalkers apriblenders pokégears photogs meatheads lorekeepers tassets sollerets channelers kantonians pokéathlons callouts meisters cooktops patissiers collabs clubbers shapeshifters archrivals
superfans workarounds wyrms wastepapers waterweeds nighters updos scratchers galettes tumblestones casteliacones everstones confitures eviolites lucarionites absolites garchompites pokéathletes vivichokes veevees
thunderstones deepseascales nevermeltices pokétches barktongues squirtbottles bandmates alikes sandpiles cliffsides somewheres streetscapes abomasites aerodactylites aggronites alakazites ampharosites banettites
blastoisinites blazikenites gardevoirites gengarites gyaradosites heracronites houndoominites kangaskhanites latiasites latiosites manectites mawilites medichamites pinsirites scizorites tyranitarites venusaurites""".split()
for _w in PLURALS: LIST[_w]=_w[:-1]
LIST.update({'pokédexes':'pokédex','dexes':'dex','seshes':'sesh','rachises':'rachis','oopsies':'oopsie','fuzzies':'fuzzy','munchies':'munchies'})
ACCENTS={'pokemon':'pokémon','pokedex':'pokédex','poketch':'pokétch','pokepark':'poképark','pokegear':'pokégear','pokeathlon':'pokéathlon','pokecenter':'pokécenter','pokeball':'pokéball','cafe':'café','naïve':'naive','decor':'décor',
 'voila':'voilà','crêpe':'crepe','doppelgänger':'doppelganger','cliche':'cliché','façade':'facade','puree':'purée','protege':'protégé','protegé':'protégé','fiance':'fiancé','soiree':'soirée','patisserie':'pâtisserie','patissier':'pâtissier',
 'pâtissiers':'pâtissier','saute':'sauté','crouton':'crouton','croûton':'crouton','seïryu':'seiryu','gâteau':'gateau','château':'chateau'}
# British -> American spelling (the games' own), for every word of breame's list but these
NOT=set("""level age ageing disc gauge analysis bus hypothesis cancellation counsel fillet councillor aesthetic aesthetics aesthetically archaeology archaeologist archaeological archaeologically woolly glamour tyre practise tonne sheikh
prologue epilogue monologue dialogue draught louvre worshipper dramatis aeroplane accoutrement exorcise gaol travelogue omelette whisky cheque kerb storey maths licence licensed license leveler buss programme mum mummy arse
ax axe plough gipsy draughtsman esthetic""".split())
SPELL={b:a for b,a in _B.items() if b not in NOT and a not in ('gage','buss','esthetic','esthetics')}
SPELL.update({'programme':'program','programmes':'program','plough':'plow','ploughed':'plow','gipsy':'gypsy','practise':'practice','practised':'practice','practising':'practice','dialog':'dialogue','esthetic':'aesthetic','esthetics':'aesthetics','archeology':'archaeology',
 'archeologist':'archaeologist','archeological':'archaeological','omelet':'omelette','moustache':'mustache','aeon':'eon','unauthorize':'unauthorized','unauthorise':'unauthorized','licence':'license','prolog':'prologue','monolog':'monologue','epilog':'epilogue','glamor':'glamour',
 'signall':'signal','labell':'label','modell':'model','cancell':'cancel','travell':'travel','dispell':'dispel','preferr':'prefer','panick':'panic','frolick':'frolic','conn':'con','fixe':'fix','longe':'long','envie':'envy','masse':'mass','loave':'loaf','crosse':'cross','smoothe':'smooth','deposite':'deposit','determin':'determine','budg':'budge','maladie':'malady'})
