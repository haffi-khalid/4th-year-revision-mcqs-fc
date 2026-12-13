"""Build a timed practice exam page from past bank items plus new questions.
Usage: python build_mock.py WORK REPO SLUG PAGE KEY SPEC.json
  e.g. python build_mock.py work/ent . ent mock1 mb4y_ent_mock1 work/ent/mock/mock1_spec.json
SPEC: {"title", "minutes", "intro", "past": ["CH-n", ...], "new": "path under WORK", "seed"}
  optional "shuffle_past": true shuffles past options too (skipped when any text names an option letter).
  past ids are bank ids "<chapter>-<n>" from WORK/final; their year labels come from item "years".
  new is a list of {"sec", "stem", "options", "answer", "explanation", "page"}.
Questions are ordered by taxonomy section, with past and new mixed inside each section (fixed seed).
Question ids are "<page>-1", "<page>-2", ... in that order and must never be reordered once published.
KEY must start with the site prefix and must never change (it holds the student's attempts).
"""
import sys, os, json, random, re
W, REPO, SLUG, PAGE, KEY, SPEC = sys.argv[1:7]
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site = json.load(open(os.path.join(REPO, 'site.json'), encoding='utf8'))
if not KEY.startswith(site['prefix'] + '_'): sys.exit(f"storage key must start with '{site['prefix']}_'")
spec = json.load(open(SPEC, encoding='utf8'))
tax = json.load(open(os.path.join(W, 'taxonomy.json'), encoding='utf8'))
secof = {c: s['title'] for s in tax['sections'] for c, _ in s['chapters']}
secs = [s['title'] for s in tax['sections']]
rnd = random.Random(spec.get('seed', 1))
items = []
for pid in spec['past']:
    c, n = pid.rsplit('-', 1)
    it = json.load(open(os.path.join(W, 'final', c + '.json'), encoding='utf8'))[int(n) - 1]
    assert it.get('answer') in (it.get('options') or {}), pid
    yrs = [y for y in it.get('years', []) if y.isdigit()]
    o, a = it['options'], it['answer']
    notes = ' '.join([it.get('explanation', ''), it.get('key_note', '')] + list(o.values()))
    # spec "shuffle_past": spread answer letters, but never where any text refers to an option letter
    if spec.get('shuffle_past') and not re.search(r'\b(option|options|answer|key|keyed|marked|both|and|or)\s+[A-E]\b|\b[A-E]\s*(\)|and|or)\b|\([A-E]\)', notes) \
            and not any(v.lower().startswith(('none', 'all of', 'both')) for v in o.values()):
        keys = list(o); vals = [o[k] for k in keys]; order = vals[:]; rnd.shuffle(order)
        a = keys[order.index(o[a])]; o = dict(zip(keys, order))
    items.append({'s': secof[c], 'src': 'Past paper' + (' ' + ', '.join(yrs) if yrs else ''), 'q': it['stem'], 'o': o,
                  'a': a, 'e': it.get('explanation', ''), 'k': it.get('key_note', ''), 'b': pid})
for it in json.load(open(os.path.join(W, spec['new']), encoding='utf8')):
    assert it['sec'] in secs and it['answer'] in it['options'], it['stem'][:50]
    keys = list(it['options']); vals = [it['options'][k] for k in keys]
    if not any(v.lower().startswith(('none', 'all of')) for v in vals):  # spread answer letters
        order = vals[:]; rnd.shuffle(order); vals = order
    o = dict(zip(keys, vals)); a = keys[vals.index(it['options'][it['answer']])]
    items.append({'s': it['sec'], 'src': 'New question', 'q': it['stem'], 'o': o, 'a': a, 'e': it['explanation'], 'k': '', 'p': it.get('page', '')})
out = []
for s in secs:
    grp = [x for x in items if x['s'] == s]; rnd.shuffle(grp); out += grp
for i, x in enumerate(out): x['id'] = f'{PAGE}-{i + 1}'
tpl = open(os.path.join(KIT, 'templates', 'mock_template.html'), encoding='utf8').read()
html = (tpl.replace('__TITLE__', spec['title']).replace('__KEY__', KEY).replace('__MINUTES__', str(int(spec['minutes'])))
        .replace('__INTRO__', spec['intro']).replace('/*DATA*/[]', json.dumps(out, ensure_ascii=False)))
assert '—' not in html and '–' not in html, 'no em or en dashes'
open(os.path.join(REPO, SLUG, PAGE + '.html'), 'w', encoding='utf8').write(html)
from collections import Counter
print(len(out), 'questions ->', f'{REPO}/{SLUG}/{PAGE}.html', dict(Counter(x['src'] == 'New question' for x in out)), dict(Counter(x['a'] for x in out)))
