"""Check flashcard files and build <slug>/flashcards.html.
Usage: python build_flashcards.py WORK REPO SLUG "Title" KEY
Reads WORK/taxonomy.json, WORK/final/<CH>.json (the finished MCQ bank) and WORK/cards/<CH>.json:
  [{"id":"3-f1","f":"front question","a":"answer","w":"why","h":"memory hook","x":"trap","c":"book vs exam key",
    "r":"book, chapter, page","covers":["3-1","3-4"]}]
Fails if any MCQ is not covered by a card, an id repeats, f/a/w is empty, or an em/en dash appears.
Card ids and KEY are permanent: progress is stored against them.
"""
import sys, os, json
W, REPO, SLUG, TITLE, KEY = sys.argv[1:6]
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def J(p): return json.load(open(p, encoding='utf8'))
site = J(os.path.join(REPO, 'site.json'))
if not KEY.startswith(site['prefix'] + '_'): sys.exit(f"storage key must start with '{site['prefix']}_' (see site.json)")
tax = J(os.path.join(W, 'taxonomy.json'))
data, problems, ids, need, got = [], [], set(), set(), set()
for sec in tax['sections']:
    for c, name in sec['chapters']:
        fp = os.path.join(W, 'final', c + '.json')
        if os.path.exists(fp):
            need |= {it.get('qid') or f'{c}-{i+1}' for i, it in enumerate(J(fp))}
        cp = os.path.join(W, 'cards', c + '.json')
        if not os.path.exists(cp): continue
        for k in J(cp):
            if not all(k.get(x) for x in ('id', 'f', 'a', 'w')): problems.append(f'{c}: card missing id/f/a/w: {k.get("id")}')
            if k.get('id') in ids: problems.append(f'duplicate card id {k.get("id")}')
            ids.add(k.get('id'))
            s = json.dumps(k, ensure_ascii=False)
            if '—' in s or '–' in s: problems.append(f'em/en dash in card {k.get("id")}')
            got |= set(k.get('covers') or [])
            data.append({'s': sec['title'], 't': (f'{c}. ' if c[0].isdigit() else '') + name, 'id': k.get('id'),
                         **{x: k.get(x, '') for x in ('f', 'a', 'w', 'h', 'x', 'c', 'r')}})
if need - got: problems.append(f'{len(need - got)} MCQs not covered by any card, e.g. {sorted(need - got)[:15]}')
if got - need: problems.append(f'cards cover unknown MCQ ids: {sorted(got - need)[:15]}')
if not data: problems.append('no cards found')
if problems: print('\n'.join(problems[:40])); sys.exit(1)
html = open(os.path.join(KIT, 'templates', 'flashcards_template.html'), encoding='utf8').read()
payload = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
html = html.replace('__TITLE__', TITLE).replace('__KEY__', KEY).replace('/*DATA*/[]', payload)
os.makedirs(os.path.join(REPO, SLUG), exist_ok=True)
open(os.path.join(REPO, SLUG, 'flashcards.html'), 'w', encoding='utf8').write(html)
print('ALL CHECKS PASSED')
print(f'{len(data)} cards -> {REPO}/{SLUG}/flashcards.html')
print('Add to that subject in index.html:', json.dumps({'href': f'{SLUG}/flashcards.html', 'title': 'Flashcards', 'desc': f'{len(data):,} tap-to-flip cards'}))
