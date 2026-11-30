#!/usr/bin/env python3
"""Simple offline checks for a locally built academic website."""
from pathlib import Path
from urllib.parse import urlsplit
import json,sys
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent.parent
SITE=ROOT/'site'
errors=[]
count=0
for source in SITE.glob('*.html'):
 count+=1
 soup=BeautifulSoup(source.read_text(encoding='utf8'),'html.parser')
 if not soup.title or not soup.select_one('main'): errors.append(f'{source.name}: missing title or main')
 for node in soup.select('[href], [src]'):
  link=node.get('href') or node.get('src','')
  if not link or link.startswith(('#','mailto:','tel:')):continue
  if urlsplit(link).scheme:continue
  dest=SITE/link.split('#')[0].split('?')[0]
  if not dest.exists():errors.append(f'{source.name}: broken local link {link}')
records={
 'publications':('publications.html','.publication-item'),
 'resources':('resources.html','.student-tool'),
 'mentorship':('activities.html','.mentor-project'),
}
for key,(filename,selector) in records.items():
 expected=len(json.loads((ROOT/'content'/f'{key}.json').read_text()))
 actual=len(BeautifulSoup((SITE/filename).read_text(),'html.parser').select(selector))
 if expected!=actual:errors.append(f'{filename}: expected {expected} {key}, got {actual}')
print(f'Checked {count} HTML files and CMS-sourced records')
if errors:
 for msg in errors:print('ERROR:',msg,file=sys.stderr)
 raise SystemExit(1)
print('PASS: All local links, page structure, and CMS record counts')
