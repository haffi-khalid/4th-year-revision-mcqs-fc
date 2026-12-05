"""Create the new site's root files from templates and site.json. Run once, from the new repo root.
Usage: python tools/mcq-kit/scripts/init_site.py .
Refuses to overwrite an existing index.html (so it can never reset a live site).
"""
import sys, os, json, shutil, re
REPO = sys.argv[1]
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site = json.load(open(os.path.join(REPO, 'site.json'), encoding='utf8'))
if not re.fullmatch(r'[a-z0-9]{2,12}', site['prefix']):
    sys.exit('site.json "prefix" must be 2-12 lowercase letters or digits')
if os.path.exists(os.path.join(REPO, 'index.html')):
    sys.exit('index.html already exists: this folder is already a site. Nothing changed.')
for src, dst in (('hub_index.html', 'index.html'), ('manifest.json', 'manifest.json'), ('sw.js', 'sw.js')):
    t = open(os.path.join(KIT, 'templates', src), encoding='utf8').read()
    t = (t.replace('__SITE_NAME__', site['site_name']).replace('__SUBTITLE__', site.get('subtitle', 'Subject by subject.'))
          .replace('__PREFIX__', site['prefix']))
    if src == 'hub_index.html':
        t = t.replace('content="Revision"', 'content="%s"' % site.get('short_name', 'Revision'))
    if src == 'manifest.json':
        t = t.replace('"short_name":"Revision"', '"short_name":"%s"' % site.get('short_name', 'Revision'))
    open(os.path.join(REPO, dst), 'w', encoding='utf8', newline='\n').write(t)
shutil.copy(os.path.join(KIT, 'templates', 'icon.png'), os.path.join(REPO, 'icon.png'))
open(os.path.join(REPO, '.nojekyll'), 'w').close()
print('site files created')
