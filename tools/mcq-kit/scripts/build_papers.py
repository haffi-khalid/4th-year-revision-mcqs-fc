"""Build past paper pages (one page per paper file, with a part picker when a file holds several papers).
Usage: python build_papers.py REPO SLUG PAPERS_DIR
PAPERS_DIR/<page>.json: {"title": exact file title, "parts": [{"id","t","m","d":[{"id","s","q","o","a","e","k"}]}]}
Writes SLUG/<page>.html. Storage keys are <prefix>_<slug>_<page>_<part id>_v1 and _hist_v1.
Page names, part ids and question order must never change once published.
"""
import sys, os, json, glob, re
REPO, SLUG, DIR = sys.argv[1:4]
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site = json.load(open(os.path.join(REPO, 'site.json'), encoding='utf8'))
tpl = open(os.path.join(KIT, 'templates', 'paper_template.html'), encoding='utf8').read()
for f in sorted(glob.glob(os.path.join(DIR, '*.json'))):
    page = os.path.basename(f)[:-5]; spec = json.load(open(f, encoding='utf8')); ids = set(); pids = set()
    for p in spec['parts']:
        assert re.fullmatch(r'p\d+', p['id']) and p['id'] not in pids and p['d'], p['id']; pids.add(p['id'])
        for x in p['d']:
            assert x['id'] not in ids, x['id']; ids.add(x['id'])
            assert x['q'].strip() and len(x['o']) >= 2 and x['a'] in x['o'], x['id']
            assert list(x['o']) == list('ABCDEFGHIJ'[:len(x['o'])]), x['id']
            assert all(str(v).strip() for v in x['o'].values()) and x['e'].strip(), x['id']
    html = (tpl.replace('__TITLE__', spec['title']).replace('__KEY__', f"{site['prefix']}_{SLUG}_{page}")
            .replace('__INTRO__', spec['intro']).replace('/*PARTS*/[]', json.dumps(spec['parts'], ensure_ascii=False).replace('</', '<\\/')))
    assert '—' not in html and '–' not in html, page + ': no em or en dashes'
    open(os.path.join(REPO, SLUG, page + '.html'), 'w', encoding='utf8').write(html)
    print(f"{SLUG}/{page}.html", repr(spec['title']), len(spec['parts']), 'parts', len(ids), 'questions')
