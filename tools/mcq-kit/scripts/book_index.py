"""Index a folder of textbook PDFs without rendering every page.
Usage:
  python book_index.py WORK index BOOKS_DIR        text of every page -> WORK/book_text/<CODE>/p-NNNN.txt, plus toc.txt
  python book_index.py WORK search "term" [CODE]   list book pages containing the term
  python book_index.py WORK render CODE FIRST LAST page images -> WORK/book_pages/<CODE>/p-NNNN.jpg
Page numbers are PDF page numbers (1-based), which usually differ from the printed page numbers.
"""
import sys, os, re, json
import pymupdf
W, cmd = sys.argv[1], sys.argv[2]
IDX = os.path.join(W, 'book_index.json')

def load():
    return json.load(open(IDX, encoding='utf8'))

if cmd == 'index':
    root = sys.argv[3]; books = []; used = set()
    for d, _, files in os.walk(root):
        for f in sorted(files):
            if not f.lower().endswith('.pdf'): continue
            p = os.path.abspath(os.path.join(d, f))
            code = re.sub(r'[^A-Za-z0-9]+', '_', f[:-4]).strip('_').upper()[:40] or 'BOOK'
            while code in used: code += '_X'
            used.add(code)
            try:
                D = pymupdf.open(p)
                out = os.path.join(W, 'book_text', code); os.makedirs(out, exist_ok=True)
                chars = 0
                for i, pg in enumerate(D, 1):
                    t = pg.get_text('text', sort=True); chars += len(t.strip())
                    open(os.path.join(out, 'p-%04d.txt' % i), 'w', encoding='utf8').write(t)
                toc = D.get_toc()
                open(os.path.join(out, 'toc.txt'), 'w', encoding='utf8').write('\n'.join('%s%s  [pdf p.%d]' % ('  ' * (l - 1), t, n) for l, t, n in toc))
                n = len(D)
                rec = {'code': code, 'path': p, 'pages': n, 'scanned': chars / max(n, 1) < 100, 'toc_entries': len(toc)}
            except Exception as e:
                rec = {'code': code, 'path': p, 'error': str(e)}
            books.append(rec); print(rec, flush=True)
    os.makedirs(W, exist_ok=True)
    json.dump(books, open(IDX, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    print(len(books), 'PDFs indexed')
elif cmd == 'search':
    term = sys.argv[3].lower(); only = sys.argv[4] if len(sys.argv) > 4 else None; hits = 0
    for b in load():
        if 'error' in b or (only and b['code'] != only): continue
        for i in range(1, b['pages'] + 1):
            t = open(os.path.join(W, 'book_text', b['code'], 'p-%04d.txt' % i), encoding='utf8').read()
            c = ' '.join(t.split()).lower().count(term)
            if c: print(b['code'], 'pdf p.%d' % i, 'x%d' % c); hits += 1
    print(hits, 'pages')
elif cmd == 'render':
    code, first, last = sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    b = next(x for x in load() if x['code'] == code)
    D = pymupdf.open(b['path']); out = os.path.join(W, 'book_pages', code); os.makedirs(out, exist_ok=True)
    for i in range(first, min(last, len(D)) + 1):
        pg = D[i - 1]; z = min(1.53, 2000 / max(pg.rect.width, pg.rect.height))
        pg.get_pixmap(matrix=pymupdf.Matrix(z, z)).save(os.path.join(out, 'p-%04d.jpg' % i), jpg_quality=80)
    print('rendered to', out)
else:
    sys.exit(__doc__)
