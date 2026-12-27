"""English, French, German general corpus, step 1: the cleaned text of one source, stored once (outside the repository).
python3 clean_efd.py <en|fr|de> <encyclopedia|news|books|web>
Seed 1223. Repeated lines, templated lines and lines in another language are taken out (boiler.py). News: at most 500 documents a site, no site
from another of the languages' countries. Output clean/<lang>_<source>.jsonl.gz, one JSON line per document: r reference, c credit, s sentences;
and <lang>_<source>.stat.pkl, what was taken out. Stops a little after RAW words, so that build_efd.py can take 20 million counted words."""
import gzip, json, random, collections, pickle, sys, re, os
import pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'keyness')]
from boiler import find_repeats, find_runs, strip3
import forms
W = os.environ.get('GC_WORK', '/home/claude/gen/'); R = W + 'raw3/'; OUT = W + 'clean/'; RAW = int(os.environ.get('RAW', 23_000_000))
# documents to look at when the repeated runs of 8 words are counted (1.3 times what the build used)
NDOC = {'en': {'encyclopedia': 48037, 'news': 46144, 'books': 1071, 'web': 725}, 'fr': {'encyclopedia': 95237, 'news': 52010, 'books': 1059, 'web': 833},
        'de': {'encyclopedia': 81393, 'news': 69728, 'books': 1044, 'web': 932}}
SENT = re.compile(r'(?<=[.!?…])\s+|\n+')
OTHER = {'fr': {'de', 'at', 'uk', 'us'}, 'en': {'de', 'at', 'fr'}, 'de': {'fr', 'uk', 'us'}}; CAP = 500


def wiki(lang):
    t = pq.read_table(R + f'wiki_{lang}.parquet', columns=['title', 'text']); ti = t.column('title').to_pylist(); rows = t.column('text').to_pylist()
    idx = list(range(len(rows))); random.shuffle(idx)
    for i in idx: yield (f'wiki_{lang}.parquet row {i}', 'Wikipedia: ' + ti[i], True), rows[i][:5000]


def site(u):
    u = u or ''; return u.split('/')[2] if u.count('/') > 2 else u


def news(lang):
    rows = []
    if lang == 'fr':
        with gzip.open(R + 'news_fr.jsonl.gz', 'rt', encoding='utf8') as g:
            for k, l in enumerate(g):
                r = json.loads(l); t = r.get('maintext') or ''
                if r.get('fasttext_language') == 'fr' and len(t) > 300: rows.append((('news_fr.jsonl.gz line %d' % k, '', False), t, site(r.get('url'))))
    else:
        tb = pq.read_table(R + f'news_{lang}.parquet', columns=['maintext', 'url'])
        rows = [((f'news_{lang}.parquet row {k}', '', False), t, site(u)) for k, (t, u) in enumerate(zip(tb.column('maintext').to_pylist(), tb.column('url').to_pylist())) if t and len(t) > 300]
    rows = [r for r in rows if r[2].rsplit('.', 1)[-1] not in OTHER[lang]]
    idx = list(range(len(rows))); random.shuffle(idx); seen = collections.Counter()
    for i in idx:
        seen[rows[i][2]] += 1
        if seen[rows[i][2]] <= CAP: yield rows[i][0], rows[i][1][:8000]


def books(lang):
    p = pq.ParquetFile(R + f'books_{lang}.parquet'); gs = list(range(p.metadata.num_row_groups)); random.shuffle(gs)
    for g in gs:
        t = p.read_row_group(g, columns=['id', 'text']); ids = t.column('id').to_pylist(); rows = t.column('text').to_pylist()
        idx = list(range(len(rows))); random.shuffle(idx)
        for i in idx:
            x = rows[i]; a = int(len(x) * .05); b = min(a + 120000, int(len(x) * .85))
            if b - a > 5000: yield (f'books_{lang}.parquet row group {g} row {i}', 'Project Gutenberg: %s' % ids[i], True), x[a:b]


def web(lang):
    with gzip.open(R + f'web_{lang}.gz', 'rt', encoding='utf8') as g: lines = g.read().split('\n')
    m = (len(lines) + 999) // 1000; idx = list(range(m)); random.shuffle(idx)
    for i in idx: yield (f'web_{lang}.gz lines {i*1000}-{i*1000+999}', '', False), '\n'.join(lines[i * 1000:i * 1000 + 1000])


GEN = {'encyclopedia': wiki, 'news': news, 'books': books, 'web': web}
if __name__ == '__main__':
    lang, part = sys.argv[1], sys.argv[2]; out = f'{OUT}{lang}_{part}.jsonl.gz'; os.makedirs(OUT, exist_ok=True)
    gen = lambda: GEN[part](lang)
    MINLEN = 25 if part == 'books' else 1
    random.seed(1223)
    rep = find_repeats(gen, MINLEN, per_doc=part != 'web'); stat = [0, 0, 0, 0, 0, 0, 0]
    sh = find_runs(gen, int(1.3 * NDOC[lang][part])); print(lang, part, 'repeated lines', len(rep), 'repeated runs', len(sh), flush=True)
    wre = forms.word_re(lang); n = nd = 0
    random.seed(1223)
    with gzip.open(out + '.tmp', 'wt', encoding='utf8', compresslevel=1) as f:
        for ref, d in gen():
            d = strip3(d, rep, MINLEN, sh, stat, lang); ss = [s for s in SENT.split(d) if s]
            f.write(json.dumps({'r': ref[0], 'c': ref[1] if ref[2] else '', 's': ss}, ensure_ascii=False) + '\n'); nd += 1
            n += sum(1 for s in ss for _ in wre.finditer(s))
            if n >= RAW: break
    os.replace(out + '.tmp', out); pickle.dump(stat, open(f'{OUT}{lang}_{part}.stat.pkl', 'wb'))
    print('DONE', lang, part, 'docs', nd, 'words', n, 'removed', stat, flush=True)
