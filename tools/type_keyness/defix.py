"""German lemma corrections for type keyness (12-19)."""
import lemmatize_freq as LM
SURF={'dunkeln':'dunkel','rinde':'rinde','beutel':'beutel','laut':'laut','ausstoßen':'ausstoßen','lösch':'löschen','stählen':'stählen','stähle':'stählen','spannen':'spannen','spinne':'spinne','biß':'biss','fluß':'fluss'}
POST={'putz':'putzen','millionen':'million','lichen':'licht','polle':'pollen','trope':'tropen','fossilie':'fossil','außenden':'aussenden','funk':'funke',
 'sing':'singen','gleit':'gleiten','schwarzer':'schwarz','hochgiftige':'hochgiftig','psychokinetische':'psychokinetisch',
 'vulkanischen':'vulkanisch','elektromagnetischen':'elektromagnetisch','schneereichen':'schneereich','winde':'wind',
 'löffeln':'löffel','giftsporen':'giftspore','psykräfte':'psykraft','wassersalven':'wassersalve','wassergeschosse':'wassergeschoss','arme':'arm'}
def de_lem(w, gcap):
    gc=gcap.get(w,0)
    if w in SURF: return SURF[w]
    if w=='klauen' and gc>=0.5: return 'klaue'
    L=LM.lem(w,'de',gc>=0.5)
    # a mostly capitalised noun must not be turned into a verb by the -t/-l -> -en rule
    # a mostly capitalised noun must not be turned into a verb (Ast -> asen, Haut -> hauen, Futter -> futtern)
    if gc>=0.8 and L!=w and L in gcap and gcap[L]<0.5: L=w
    # a lemma never seen as a word of its own is a lemmatizer artefact (Art -> aren)
    if gc>=0.5 and L!=w and L not in gcap and L.endswith('en') and not w.endswith('n'): L=w
    return POST.get(L,L)
