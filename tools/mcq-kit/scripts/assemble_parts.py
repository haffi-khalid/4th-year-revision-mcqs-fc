"""Step 7b. Join the review agents' part files into one file per chapter, ready for finalize.py.
Usage: python assemble_parts.py WORK
Reads WORK/final_parts/<NAME>.json and <NAME>.dropped.json (NAME = chapter code or chapter code + one letter a-h).
Writes WORK/final/<CH>.json and <CH>.dropped.json.
A cluster id that legitimately appears in more than one item (a reviewer split one cluster into two questions) is renamed
"C00123#S2" on its later occurrences, which finalize.py accepts.
"""
import sys, os, json, collections
W = sys.argv[1]
tax = json.load(open(W + '/taxonomy.json'))
codes = [c[0] for s in tax['sections'] for c in s['chapters']]
os.makedirs(W + '/final', exist_ok=True)
parts = sorted(f[:-5] for f in os.listdir(W + '/final_parts') if f.endswith('.json') and not f.endswith('.dropped.json'))
bych = collections.defaultdict(list); drops = collections.defaultdict(list)
for p in parts:
    ch = p if p in codes else p[:-1]
    assert ch in codes, f'unknown chapter for part {p}'
    bych[ch] += json.load(open(f'{W}/final_parts/{p}.json', encoding='utf8'))
    dp = f'{W}/final_parts/{p}.dropped.json'
    if os.path.exists(dp): drops[ch] += json.load(open(dp, encoding='utf8'))
seen = collections.Counter()
for ch in sorted(bych):
    for it in bych[ch]:
        new = []
        for c in it.get('cids', []):
            seen[c] += 1
            new.append(c if seen[c] == 1 else f'{c}#S{seen[c]}')
        it['cids'] = new
print('split cids:', [c for c, v in seen.items() if v > 1])
for ch in bych:
    json.dump(bych[ch], open(f'{W}/final/{ch}.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    json.dump(drops[ch], open(f'{W}/final/{ch}.dropped.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('chapters:', sorted(bych))
