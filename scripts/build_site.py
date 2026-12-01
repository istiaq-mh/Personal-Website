#!/usr/bin/env python3
"""Build public static pages from Pages CMS JSON content and approved HTML templates.

Edit content/*.json through Pages CMS; never edit generated site/*.html directly.
Requirements: beautifulsoup4 (pip install -r requirements.txt).
"""
from __future__ import annotations
import argparse
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent

def H(value): return html.escape(str(value if value is not None else ''),quote=True)

def safeurl(value):
    u=str(value or '').strip()
    p=urlsplit(u)
    if p.scheme not in ('http','https') or not p.netloc:
        return '#'
    return H(u)

def imagepath(value):
    path=str(value or '').replace('\\','/').lstrip('/')
    # Uploaded media should be stored locally; never allow external/malicious paths.
    if not path.startswith('assets/') or '..' in path.split('/') or re.search(r'[<>"\']',path):
        return 'assets/favicon.svg'
    return H(path)

def load(name):
    return json.loads((ROOT/'content'/f'{name}.json').read_text(encoding='utf8'))

def replace(node, markup):
    if node is None: raise ValueError('Expected original template element is missing')
    node.clear()
    fragment=BeautifulSoup(markup,'html.parser')
    for c in list(fragment.contents):node.append(c)

def require(s, selector):
    t=s.select_one(selector)
    if t is None:raise ValueError('Missing template selector: '+selector)
    return t

def pub_item(p):
    kind={'journal':'Journal article','chapter':'Book chapter / proceedings','report':'Technical report'}.get(p.get('type'),'Publication')
    link = f'<a href="https://doi.org/{H(p["doi"].strip())}" target="_blank" rel="noopener noreferrer" class="doi-link">DOI ↗</a>' if p.get('doi') else ''
    return (f'<article class="publication-item" data-type="{H(p.get("type","journal"))}" data-year="{H(p.get("year",""))}">'
      f'<div class="pub-meta"><span class="pub-date">{H(p.get("year",""))}</span><span class="pub-kind">{kind}</span></div>'
      f'<div class="pub-main"><h3>{H(p.get("title",""))}</h3><p class="pub-authors">{H(p.get("authors",""))}</p>'
      f'<p class="pub-venue">{H(p.get("venue",""))}</p>{link}</div></article>')

def feature_paper(p):
    link= safeurl('https://doi.org/'+p['doi']) if p.get('doi') else 'publications.html'
    return (f'<article class="featured-paper"><div><span class="paper-year">{H(p.get("year",""))} · PUBLICATION</span>'
            f'<h3>{H(p.get("title",""))}</h3><p>{H(p.get("venue",""))}</p></div>'
            f'<a class="paper-link" aria-label="View publication" href="{link}" target="_blank" rel="noopener noreferrer">↗</a></article>')

def build_publications(s,ps):
    replace(require(s,'.publication-list'),''.join(pub_item(p) for p in ps))
    require(s,'.pub-filter [data-filter="all"] span').string=f'({len(ps)})'
    # This is editorial information, not a hard-coded record count.
    summary=require(s,'.publications-tools .muted')
    summary.string=f'{len(ps)} published and technical works.'

def build_home(s,home,ps):
    ab=require(s,'.home-intro-grid')
    pro=require(ab,'.home-intro-grid .rich-prose') if ab.select_one('.rich-prose') else ab.find_all('div',recursive=False)[1]
    pars=home.get('about_paragraphs',[])
    out=[]
    for p in pars:
        text=H(p).replace('Md Istiaq Hossain','<strong>Md Istiaq Hossain</strong>',1)
        out.append('<p>'+text+'</p>')
    if out:replace(pro,''.join(out))
    selected=[p for p in ps if p.get('featured')]
    selected.sort(key=lambda p:(int(p.get('year',0)),p.get('title','')),reverse=True)
    if not selected: selected=sorted(ps,key=lambda p:int(p.get('year',0)),reverse=True)[:3]
    replace(require(s,'.selected-publications'),''.join(feature_paper(p) for p in selected[:3]))

def build_research(s,rs):
    intro=require(s,'.page-intro-grid')
    intro.find('h2').string=rs.get('intro_heading','')
    replace(require(intro,'.rich-prose'),''.join('<p>'+H(p)+'</p>' for p in rs.get('intro_paragraphs',[])))
    cards=[]
    for t in rs['themes']:
        chips=''.join(f'<span>{H(x)}</span>' for x in t.get('tags',[]))
        cards.append(f'<article class="research-card"><span class="research-tag">{H(t.get("label",""))}</span>'
                     f'<h3>{H(t.get("title",""))}</h3><p>{H(t.get("description",""))}</p>'
                     f'<div class="chip-list">{chips}</div></article>')
    replace(require(s,'.research-cards'),''.join(cards))

def build_teaching(s,ts):
    intro=require(s,'.page-intro-grid')
    intro.find('h2').string=ts.get('intro_heading','')
    replace(require(intro,'.rich-prose'),''.join('<p>'+H(x)+'</p>' for x in ts.get('intro_paragraphs',[])))
    markup=''.join(f'<div class="timeline-entry"><span class="timeline-years">{H(a.get("period",""))}</span>'
                   f'<div><h3>{H(a.get("position",""))}</h3><p><strong>{H(a.get("institution",""))}</strong>'
                   f'{" · "+H(a["location"]) if a.get("location") else ""}</p></div></div>'
                   for a in ts.get('appointments',[]))
    replace(require(s,'.timeline'),markup)

def presentation(t):
    status=t.get('status','presented')
    cls='presentation-upcoming' if status=='upcoming' else 'presentation-recent'
    flag='UPCOMING' if status=='upcoming' else 'PRESENTED'
    date_iso=t.get('date_iso','')
    date_html=f'<time datetime="{H(date_iso)}">{H(t.get("date_label",""))}</time>' if date_iso else f'<span>{H(t.get("date_label",""))}</span>'
    details=''.join('<span>'+H(x)+'</span>' for x in t.get('details',[]))
    extra=f'<div class="presentation-facts">{details}</div>' if details else ''
    collaborator=f'<p class="presentation-collaborator">{H(t["collaborator"])}</p>' if t.get('collaborator') else ''
    return (f'<article class="presentation-card {cls}"><div class="presentation-card-header"><span class="presentation-status">{flag}</span>{date_html}</div>'
            f'<h3>{H(t.get("title",""))}</h3><p class="presentation-session">{H(t.get("venue",""))}</p>'
            f'{extra}<p>{H(t.get("description",""))}</p>{collaborator}</article>')

def talk_item(t):
    return f'<article class="talk-item"><span class="talk-date">{H(t.get("date_label",""))}</span><div><h3>{H(t.get("title",""))}</h3><p>{H(t.get("venue",""))}</p></div></article>'

def mentor_card(t):
    tags=''.join(f'<span>{H(x)}</span>' for x in t.get('tags',[]))
    pres=t.get('presentations') or []
    extras=''
    if pres:
        lis=[]
        for x in pres:
            match=re.match(r'^([^:]{2,32}):\s*(.*)$',x)
            lis.append('<li>'+((f'<strong>{H(match.group(1))}:</strong> {H(match.group(2))}') if match else H(x))+'</li>')
        extras='<ul class="mentor-presentations">'+''.join(lis)+'</ul>'
    return (f'<article class="mentor-project"><div class="mentor-meta"><span>{H(t.get("badge",""))}</span><span>{H(t.get("meta",""))}</span></div>'
            f'<h3>{H(t.get("name",""))}</h3><p class="mentor-paper-title">{H(t.get("project_title",""))}</p>'
            f'<p>{H(t.get("description",""))}</p>{extras}<div class="mentor-tags">{tags}</div></article>')

def build_activities(s,talks,service,mentors):
    featured=[t for t in talks if t.get('featured')]
    others=[t for t in talks if not t.get('featured')]
    replace(require(s,'.presentation-feature-grid'),''.join(presentation(t) for t in featured))
    replace(require(s,'.talk-list'),''.join(talk_item(t) for t in others))
    sections=s.select('main section .two-column-list .detail-group ul.detailed-list')
    if len(sections)<2:raise ValueError('Professional service list changed in template')
    replace(sections[0],''.join('<li>'+H(v)+'</li>' for v in service.get('professional',[])))
    replace(sections[1],''.join('<li>'+H(v)+'</li>' for v in service.get('outreach',[])))
    replace(require(s,'.mentor-projects'),''.join(mentor_card(m) for m in mentors))

def build_cv(s,talks):
    h=next((x for x in s.find_all('h2') if 'Recent and upcoming presentations' in x.get_text()),None)
    if h:
        ul=h.find_next_sibling('ul')
        # A compact selected talks list; first upcoming, then latest featured.
        featured=[x for x in talks if x.get('featured')]
        selected=featured[:5]
        replace(ul,''.join(f'<li><span>{H(t.get("date_label",""))}</span><div><strong>{H(t.get("title",""))}</strong><p>{H(t.get("venue",""))}</p></div></li>' for t in selected))

def tool_card(r,i):
    url=safeurl(r.get('url',''))
    title=H(r.get('title',''))
    return (f'<article class="student-tool" data-resource-category="{H(r.get("category",""))}">'
            f'<a class="student-tool-thumbnail" href="{url}" target="_blank" rel="noopener noreferrer" aria-label="Open {title} website in a new tab">'
            f'<img src="{imagepath(r.get("thumbnail",""))}" alt="{title} illustrated thumbnail" width="600" height="340" loading="lazy"></a>'
            f'<div class="student-tool-top"><span class="student-tool-icon" aria-hidden="true">{H(r.get("icon",""))}</span>'
            f'<span class="student-tool-index">{i:02d} / RESOURCE</span></div>'
            f'<h3><a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a></h3>'
            f'<p>{H(r.get("description",""))}</p><div class="student-tool-bottom"><span class="student-tool-fit">{H(r.get("suitable_for",""))}</span>'
            f'<a class="student-tool-open" href="{url}" target="_blank" rel="noopener noreferrer">Visit site <span aria-hidden="true">↗</span></a></div></article>')

def build_resources(s,rs):
    replace(require(s,'.student-resource-grid'),''.join(tool_card(r,i) for i,r in enumerate(rs,1)))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default='site')
    args=parser.parse_args()
    output=(ROOT/args.output).resolve()
    if output==ROOT or output==ROOT/'templates': raise ValueError('Unsafe output path')
    if output.exists():shutil.rmtree(output)
    output.mkdir(parents=True)
    shutil.copytree(ROOT/'assets',output/'assets')
    # Keep Google Search Console HTML verification tokens in the published root.
    # GitHub Pages deploys output/ rather than the repository root.
    for verification in ROOT.glob('google*.html'):
        if verification.is_file():
            shutil.copy2(verification, output / verification.name)
    (output/'.nojekyll').write_text('')
    data={n:load(n) for n in ['publications','presentations','research','teaching','service','mentorship','resources','homepage']}
    count=0
    for source in sorted((ROOT/'templates').glob('*.html')):
        soup=BeautifulSoup(source.read_text(encoding='utf8'),'html.parser')
        if source.name=='publications.html':build_publications(soup,data['publications'])
        if source.name=='index.html':build_home(soup,data['homepage'],data['publications'])
        if source.name=='research.html':build_research(soup,data['research'])
        if source.name=='teaching.html':build_teaching(soup,data['teaching'])
        if source.name=='activities.html':build_activities(soup,data['presentations'],data['service'],data['mentorship'])
        if source.name=='cv.html':build_cv(soup,data['presentations'])
        if source.name=='resources.html':build_resources(soup,data['resources'])
        # A single public, approximate unique-visitor count shared by all pages.
        # CounterAPI.com is a third-party service; no database or login required.
        footer = soup.select_one('.footer-bottom')
        if footer is not None and soup.body is not None:
            counter = soup.new_tag('span', attrs={
                'class': 'site-visitor-counter',
                'aria-label': 'Approximate website visitor count',
            })
            label = soup.new_tag('span', attrs={'class': 'site-visitor-label'})
            label.string = 'Visitors'
            counter_value = soup.new_tag('span', attrs={
                'class': 'counterapi site-visitor-number',
                'ns': 'istiaq-mh.github.io',
                'key': 'Personal-Website',
                'action': 'visit',
                'unique': 'true',
                'noCss': 'true',
                'noIcon': 'true',
                'noLink': 'true',
                'noAnim': 'true',
            })
            counter_value.string = '—'
            counter.append(label)
            counter.append(counter_value)
            footer.append(counter)
            # Defer loading so the external service cannot block page rendering.
            script = soup.new_tag('script', src='https://counterapi.com/c.js', defer='')
            soup.body.append(script)
        # Declare the canonical address so search engines use the published
        # GitHub Pages URL rather than an internal repository path.
        base_url = 'https://istiaq-mh.github.io/Personal-Website/'
        canonical = base_url if source.name == 'index.html' else base_url + source.name
        if soup.head is not None:
            tag = soup.new_tag('link', rel='canonical', href=canonical)
            soup.head.append(tag)
        (output/source.name).write_text(str(soup)+'\n',encoding='utf8')
        count+=1
    # Generate a sitemap of the actual public HTML pages after each CMS build.
    # Skip verification and asset files; lastmod is omitted rather than guessed.
    from xml.sax.saxutils import escape as xml_escape
    sitemap_urls = [
        base_url if p.name == 'index.html' else base_url + p.name
        for p in sorted(output.glob('*.html'))
        if not p.name.startswith('google')
    ]
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + ''.join('  <url><loc>'+xml_escape(u)+'</loc></url>\n' for u in sitemap_urls)
               + '</urlset>\n')
    (output/'sitemap.xml').write_text(sitemap, encoding='utf8')
    print(f'Built {count} pages and sitemap with {len(sitemap_urls)} URLs in {output}')
    return 0
if __name__=='__main__':raise SystemExit(main())
