"""Korean lemma sequences for the lines that have a Korean version (12-21): Kiwi tokenizer, content words only
(nouns, verb and adjective stems + 다, roots, adverbs). Output: align/ko.pkl = {line id: [lemma, ...]}."""
import pickle, re
from kiwipiepy import Kiwi
A = '/home/claude/types/align/'
ja = pickle.load(open(A + 'ja.pkl', 'rb')); EX = pickle.load(open(A + 'line_extra.pkl', 'rb'))
kw = Kiwi()
KEEP = {'NNG': 0, 'NNP': 0, 'XR': 0, 'MAG': 0, 'SL': 0, 'VV': 1, 'VA': 1, 'VV-R': 1, 'VA-R': 1, 'VV-I': 1, 'VA-I': 1}
def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'<NEXT>|\\[nrc]|[\n\r@]|\[[^\]]*\]', ' ', t)).strip()
out = {}
for q in ja:
    t = clean((EX.get(q) or {}).get('ko') or '')
    if not t: continue
    seq = []
    for tok in kw.tokenize(t):
        if tok.tag in KEEP: seq.append(tok.form + ('다' if KEEP[tok.tag] else ''))
    out[q] = seq
pickle.dump(out, open(A + 'ko.pkl', 'wb'))
print('ko', len(out), 'lines')
