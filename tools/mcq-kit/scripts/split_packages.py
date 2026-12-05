"""Step 6b. Split the per-chapter packages into agent-sized parts (about 100-115 clusters each).
Usage: python split_packages.py WORK [max_clusters=115]
Reads WORK/pkg/<CH>.json (from build_packages.py). Writes WORK/pkg2/<NAME>.json where NAME is the chapter code, or the
chapter code plus a letter (M1a, M1b, ...) when the chapter is big. Each file keeps "chapter" (the real code) and "part".
Review agents read pkg2 and write WORK/final_parts/<NAME>.json (+ .dropped.json). Use assemble_parts.py afterwards.
"""
import sys, os, json, math
W = sys.argv[1]; MAXC = int(sys.argv[2]) if len(sys.argv) > 2 else 115
os.makedirs(W + '/pkg2', exist_ok=True); os.makedirs(W + '/final_parts', exist_ok=True)
names = []
for f in sorted(os.listdir(W + '/pkg')):
    if not f.endswith('.json'): continue
    ch = f[:-5]
    p = json.load(open(f'{W}/pkg/{f}', encoding='utf8'))
    cl = p['clusters']
    if not cl: continue
    k = max(1, math.ceil(len(cl) / MAXC)); sz = math.ceil(len(cl) / k)
    for i in range(k):
        name = ch if k == 1 else ch + 'abcdefgh'[i]
        sub = cl[i * sz:(i + 1) * sz]
        json.dump({'chapter': ch, 'part': name, 'clusters': sub, 'possible_duplicate_pairs': p['possible_duplicate_pairs'], 'existing': p.get('existing', [])},
                  open(f'{W}/pkg2/{name}.json', 'w', encoding='utf8'), ensure_ascii=False)
        names.append((name, len(sub)))
print(len(names), 'packages:', names)
