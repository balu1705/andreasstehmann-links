#!/usr/bin/env python3
"""Ergänzt die Seitensuche und einheitliche Navigation nach dem Website-Build."""
import argparse
import html
import json
import re
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PREFIX = '/andreasstehmann-links/'
ICON = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>'
SEARCH_LINK = '<a class="site-search-link" aria-label="Website durchsuchen" href="'+PREFIX+'suche/">'+ICON+'<span>Suche</span></a>'
CARD = re.compile(r'<article\b[^>]*class="[^"]*product-card[^"]*"[^>]*>.*?</article>', re.S | re.I)

def plain(s):
    s=re.sub(r'<[^>]+>', ' ', s)
    for _ in range(5):
        decoded=html.unescape(s)
        if decoded==s: break
        s=decoded
    return ' '.join(s.split())

def title(card):
    m=re.search(r'<h3\b[^>]*product-card__title[^>]*>(.*?)</h3>',card,re.S)
    return plain(m[1]) if m else ''

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=BASE)
    root=parser.parse_args().root.resolve()
    target=root/'assets/entdecken'; target.mkdir(parents=True,exist_ok=True)
    if root != BASE:
        shutil.copytree(BASE/'assets/entdecken',target,dirs_exist_ok=True)
        shutil.copytree(BASE/'suche',root/'suche',dirs_exist_ok=True)
    records=[]
    for p in sorted(root.glob('*/index.html')):
        s=p.read_text(encoding='utf-8')
        if 'id="product-grid"' not in s: continue
        h=re.search(r'<h1\b[^>]*>(.*?)</h1>',s,re.S)
        if not h: continue
        topic=plain(h[1]); slug=p.parent.name
        if not topic: continue
        records.append(dict(kind='Thema',name=topic,topic=topic,url=PREFIX+slug+'/'))
        def enhance(m):
            card=m[0]; a=re.search(r'data-asin="([A-Z0-9]{10})"',card)
            if not a: return card
            anchor='produkt-'+a[1]
            name=title(card)
            if name:
                records.append(dict(kind='Produkt',name=name,topic=topic,url=PREFIX+slug+'/#'+anchor))
            if ' id="'+anchor+'"' not in card:
                card=card.replace('<article','<article id="'+anchor+'"',1)
            # Mehrfach kodierte Zeichen aus älteren Produktdaten bereinigen.
            def clean_heading(t):
                inner=re.sub(r'(<a\b[^>]*>)([^<]*)(</a>)',lambda a:a[1]+html.escape(plain(a[2]))+a[3],t[2],count=1,flags=re.S)
                return t[1]+inner+t[3]
            return re.sub(r'(<h3\b[^>]*product-card__title[^>]*>)(.*?)(</h3>)',clean_heading,card,count=1,flags=re.S)
        s=CARD.sub(enhance,s)
        p.write_text(s,encoding='utf-8')
    (target/'index.json').write_text(json.dumps(records,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    count=0
    for p in root.rglob('index.html'):
        if '.git' in p.parts or p.parent.name=='suche': continue
        s=p.read_text(encoding='utf-8')
        header=re.search(r'<header\b[^>]*>.*?</header>',s,re.S)
        if not header or 'class="nav-links"' not in header[0]: continue
        s=s.replace('<a class="site-search-link" href=', '<a class="site-search-link" aria-label="Website durchsuchen" href=')
        header=re.search(r'<header\b[^>]*>.*?</header>',s,re.S)
        if 'site-search-link' not in header[0]:
            new=header[0].replace('class="nav-links">','class="nav-links">'+SEARCH_LINK,1)
            s=s[:header.start()]+new+s[header.end():]
        if 'assets/entdecken/design.css' not in s:
            s=s.replace('</head>','<link rel="stylesheet" href="'+PREFIX+'assets/entdecken/design.css?v=1">\n</head>',1)
        # Bilder auf Kategorieübersichten folgen den Themen und ihrer Überschrift.
        photo=re.search(r'<section class="kaufhilfe-guide kaufhilfe-kategorie-fotos">.*?</section>',s,re.S)
        if photo and '</main>' in s and s[photo.end():].lstrip()[:7] != '</main>':
            block=photo[0]
            s=s[:photo.start()].rstrip()+'\n'+s[photo.end():]
            s=s.replace('</main>',block+'\n</main>',1)
        p.write_text(s,encoding='utf-8');count+=1
    print(f'{count} Navigationen, {len(records)} Suchergebnisse')

if __name__=='__main__': main()
