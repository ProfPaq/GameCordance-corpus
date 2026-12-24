"""Keyness sections for the 18 type pages, option 3 (12-22). Lists from final_lists6.json.
Per tab: top 20 below 1 in 1,000 (|keywords=), top 20 from 1 in 1,000 to 1 in 100 (|second=), Japanese mimetic words (|mimetic=),
names (|pokemon=, |places=, |other= for moves, abilities and items)."""
import json, re, sys
sys.path.insert(0, '/home/claude/types')
src = open('/home/claude/types/make_pages5.py').read()
exec(src[:src.index('def tabber(entry):')])     # helpers of make_pages3/5: G, PROPER, kroma, TYPES, esc, de_noun, ser, tl, CHANGED, changed_section
from gloss_band5 import FR as GB_FR, DE as GB_DE, JA as GB_JA
from gloss_new6 import NEW as GNEW
for L, d in (('fr', GB_FR), ('de', GB_DE), ('ja', GB_JA)):
    for k, v in d.items(): G[L].setdefault(k, v)
for L, d in GNEW.items():
    for k, v in d.items(): G[L][k] = v
D = json.load(open('/home/claude/types/final_lists6.json'))
EN_KEEP_CASE = True

def gloss(L, e):
    return e.get('gloss') or G[L].get(e['w']) or G[L].get(e['raw'])

def fmt_words(L, lst):
    out = []
    for e in lst:
        w = e['w']; v = f"{e['lrc']:.1f}"
        joined = e['raw'].endswith('〉') or e['raw'] in ('hp', 'pv', 'kp', 'oc', 'ºc')
        if L == 'ja':
            out.append(f"{esc(w)} (''{e['rom']}'', {esc(gloss(L, e))}):{v}")
        elif L == 'en':
            ww = w if joined else (w.capitalize() if (e['cap'] >= 0.9 and w.lower() in EN_PROPER) else w)
            out.append(f"{esc(ww)}:{v}")
        else:
            ww = w
            if L == 'de' and not joined and w not in ('o. ä.',) and de_noun(w, e['cap']): ww = w[:1].upper() + w[1:]
            if L == 'de' and not joined and '-' in ww: ww = '-'.join(p[:1].upper() + p[1:] if de_noun(p, 1.0) else p for p in ww.split('-'))
            gl = gloss(L, e)
            assert gl, (L, w)
            out.append(f"{esc(ww)}:{v}" if gl.lower() == ww.lower() else f"{esc(ww)} ({esc(gl)}):{v}")
    return '; '.join(out)

def fmt_names(L, lst):
    out = []; seen = set()
    for e in lst:
        key = (e.get('en') or e['raw']).lower()
        if key in seen: continue
        seen.add(key)
        w = e['w']; v = f"{e['lrc']:.1f}"; en = e.get('en') or w
        if L == 'ja':
            out.append(f"{w} (''{kroma(w)}'', {en}):{v}")
        else:
            name = w if e.get('kind') in ('move', 'ability', 'item', 'place') or e['raw'].endswith('〉') else (PROPER[L].get(w.lower()) or PROPER[L].get(un(w)) or w.capitalize())
            out.append(f"{name}:{v}" if L == 'en' or name == en else f"{name} ({en}):{v}")
    return '; '.join(out)

def tabber(entry):
    tabs = []
    for L, lab in LANGS:
        x = entry[L]
        ws, sc, ns, mm = x['words'], x['second'], x['names'], x.get('mimetic', [])
        if not (ws or sc or ns or mm): continue
        n = min(20, len(ws)) or 20
        parts = [f"{{{{Keyphrases|n={n}|lang={L}|ref=PokéCorpus"]
        if ws: parts.append(f"|keywords={fmt_words(L, ws)}")
        if sc: parts.append(f"|second={fmt_words(L, sc)}|second_n={min(20, len(sc))}")
        if mm: parts.append(f"|mimetic={fmt_words(L, mm)}|mimetic_n={min(20, len(mm))}")
        for grp, kinds in (('pokemon', ('pokémon',)), ('places', ('place',)), ('other', ('move', 'ability', 'item'))):
            g = [e for e in ns if e.get('kind', 'pokémon') in kinds]
            if g: parts.append(f"|{grp}={fmt_names(L, g)}")
        parts.append('}}')
        tabs.append(f"|-|{lab}=\n" + '\n'.join(parts))
    return '<div style="clear: both;"></div>\n<tabber>\n' + '\n'.join(tabs) + '\n</tabber>\n'

TERMS = 'Mega Evolution, Z-Power, critical hit, status condition, Special Attack, Special Defense, stat change, Ultra Beast, Ultra Wormhole, Gigantamax, Tera Type'

def intro(t):
    return (
        f"The Pokédex list compares the Pokédex entries of {t}-type Pokémon with the Pokédex entries of Pokémon that are not {t}-type, "
        f"and the move list compares the descriptions of {t}-type moves with the descriptions of moves of other types, "
        "in the games in PokéCorpus apart from Pokémon Bank and Pokémon Home."
        '<ref name="pokecorpus33bd36f">[https://github.com/abcboy101/poke-corpus PokéCorpus] (abcboy101), GitHub repository, commit 33bd36f, 10 December 2026.</ref> '
        "Every Pokémon and move counts under its current type in every game, and a Pokémon with two types counts for both. "
        "Each evolution line counts once in the Pokédex list and each move once in the move list: a word counts for an evolution line or a move when any of its texts uses the word. "
        f"A word is listed when at least three {t}-type evolution lines or moves use the word, when the {t}-type evolution lines or moves use the word "
        "at least twice as often as evolution lines or moves of other types with a similar amount of text, "
        f"and when the chance that luck alone gives the word so many {t}-type evolution lines or moves is below 1 in 1,000."
        "<ref>The evolution lines or moves of each comparison are sorted into ten bands of equal size by how many different words they use. "
        "The chance is computed exactly for the type labels shuffled at random within each band (one hypergeometric distribution per band, combined over the bands), "
        "and the rate ratio behind “twice as often” is the Mantel–Haenszel rate ratio over the same bands.</ref> "
        "Words that meet the first two conditions with a chance between 1 in 1,000 and 1 in 100 are listed apart. "
        f"The figure beside each word is how many times as often the {t}-type evolution lines or moves use the word, taken at the low end of what the counts allow "
        "and written as a power of two (1.0 = twice as often, 2.0 = four times as often)."
        "<ref>The figure is the base-2 logarithm of the Mantel–Haenszel rate ratio at the lowest common odds ratio under which the type's evolution lines or moves "
        "reach so many users of the word in at least 1 of 20 tries (an exact one-sided bound from Fisher's noncentral hypergeometric distribution in each band).</ref> "
        "Each list shows the 20 words with the highest figures, and every word tied at the cut-off. "
        "Names of Pokémon, moves, abilities, items and regions are listed apart, and Japanese mimetic words have a list of their own; "
        "Japanese, French and German entries are glossed. "
        f"Names, type phrases (such as Fire-type move) and the game terms {TERMS} count as one word in every language, and their own words do not count on their own."
        "<ref>In the Japanese text, kana that the tokenizer reads as the wrong word are counted under the word the kana spells. "
        "Where a later game reprints the Pokédex entry or move description of a game written in kana only, the reprint's kanji text is counted. "
        "Elsewhere the English, French, German and Korean words aligned with the kana, the Korean and Chinese text of the same line "
        "and the Japanese words around it decide, for example ぜんしん (''zenshin'') as 全身 (whole body), not 前進 (advance), "
        "and あいて (''aite'') as 相手 (opponent), not 空く (become empty) and て. "
        "English, French and German words are counted under their root, and a French or German word with a hyphen counts as one word.</ref>\n")

if __name__ == '__main__':
    sections = {}
    for t in TYPES:
        title = f'{t}-type (term)'
        s = '== Keyness ==\n' + intro(t)
        s += '\n=== Pokédex entries ===\n' + tabber(D[t]['dex'])
        s += '\n=== Move descriptions ===\n' + tabber(D[t]['move'])
        s += changed_section(t)
        sections[title] = s + '\n'
    json.dump(sections, open('/home/claude/types/keyness_sections8.json', 'w'), ensure_ascii=False)
    print({k: len(v) for k, v in sections.items()})
