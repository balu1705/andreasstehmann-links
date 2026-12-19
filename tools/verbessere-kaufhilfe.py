#!/usr/bin/env python3
"""Ergänzt Kaufhilfen in generierten Nischenseiten. Aufruf: python tools/verbessere-kaufhilfe.py [--root AUSGABE]."""
import argparse
import html
import json
import re
import shutil
import unicodedata
from pathlib import Path
from urllib.parse import quote_plus

BASE = Path(__file__).resolve().parents[1]
# Reihenfolge berücksichtigt spezifische Themen vor allgemeinen Begriffen.
GUIDES = [
    (r'kinder|baby', 'Sicher und altersgerecht auswählen', ['Altersangaben und Warnhinweise prüfen', 'Passende Maße und sichere Befestigung klären', 'Pflegehinweise und Material vergleichen']),
    (r'sicherheit|kamera|alarm|ueberwachung|kindersicherung', 'Konnektivität und Einsatzort prüfen', ['Einsatzort und Befestigung klären', 'Kompatibilität mit vorhandenen Geräten prüfen', 'Datenschutz und lokale Speicherung beachten']),
    (r'licht|beleuchtung|lampe', 'Licht passend zum Raum planen', ['Fassung und Maße abgleichen', 'Helligkeit und Lichtfarbe auswählen', 'Bei smartem Licht die benötigte Bridge prüfen']),
    (r'smart-home|wlan|netzwerk|router', 'Das passende System auswählen', ['WLAN-Abdeckung und Anschlüsse prüfen', 'Kompatibilität mit vorhandener Technik klären', 'Lokale Steuerung und Updates berücksichtigen']),
    (r'kueche|kochen|backen|kaffee|tee|fruehstueck|schmor|mikrowelle', 'Für die Küche auswählen', ['Platz und Maße vorab ausmessen', 'Reinigung und spülmaschinenfeste Teile prüfen', 'Funktionen nach dem tatsächlichen Bedarf auswählen']),
    (r'hund|katzen|haustier', 'Zum Tier und Alltag passend auswählen', ['Größe und Gewicht des Tiers berücksichtigen', 'Material und Reinigung prüfen', 'Zweck und Sicherheit im Alltag abgleichen']),
    (r'garten|balkon|pflanzen|terrarien', 'Für den Standort auswählen', ['Sonnen- und Platzverhältnisse prüfen', 'Wetterfestigkeit und Pflegeaufwand vergleichen', 'Maße und saisonale Nutzung berücksichtigen']),
    (r'beauty|pflege|parfum|spa|wellness|haare|duft', 'Pflegeprodukte bewusst auswählen', ['Anwendungsbereich und Inhaltsstoffe prüfen', 'Duft und persönliche Verträglichkeit beachten', 'Packungsgröße und Anwendung vergleichen']),
    (r'yoga|fitness|massage|sport', 'Für die Anwendung auswählen', ['Platz und Verstellmöglichkeiten prüfen', 'Material und Pflegeaufwand vergleichen', 'Belastungsgrenzen und Sicherheitshinweise beachten']),
    (r'technik|gaming|handy|computer|elektronik|zubehoer', 'Technik passend kombinieren', ['Anschlüsse und Gerätekompatibilität prüfen', 'Lieferumfang und Stromversorgung vergleichen', 'Softwareupdates und Garantiebedingungen beachten']),
    (r'office|arbeit|buero', 'Den Arbeitsplatz sinnvoll ausstatten', ['Maße und Platz am Arbeitsplatz prüfen', 'Ergonomie bei längerer Nutzung berücksichtigen', 'Anschlüsse und Kompatibilität vergleichen']),
    (r'wand|deko|wohnen|wohnwand|tischkultur|schmuck', 'Gestaltung und Maße abstimmen', ['Wandfläche oder Stellfläche ausmessen', 'Farben, Material und Stil vergleichen', 'Befestigung und Pflegehinweise prüfen']),
    (r'schlaf|bett|topper', 'Passform für den Schlafbereich prüfen', ['Matratzen- und Bettmaße abgleichen', 'Material und Pflegehinweise vergleichen', 'Rückgabebedingungen vor dem Kauf lesen']),
    (r'haushalt|ordnung|organisation|waesche|saugroboter|bad|schrank|heizung', 'Für den Haushalt auswählen', ['Maße und Platzbedarf prüfen', 'Reinigung und Wartung berücksichtigen', 'Lieferumfang mit dem eigenen Bedarf abgleichen']),
    (r'geschenk|weihnacht|advent|saison', 'Das Geschenk passend auswählen', ['Interessen und Anlass berücksichtigen', 'Lieferumfang und Versandtermin prüfen', 'Bei Unsicherheit Rückgabebedingungen vergleichen']),
    (r'lego|bastel|diy|hobby', 'Das passende Projekt auswählen', ['Alters- und Sicherheitshinweise beachten', 'Teile und benötigtes Zubehör prüfen', 'Schwierigkeitsgrad und Platzbedarf vergleichen']),
    (r'buch|buecher|lesen', 'Die passende Ausgabe finden', ['Sprache und Ausgabe prüfen', 'Format und Umfang vergleichen', 'Bei Sammelbänden den enthaltenen Titel prüfen']),
]
DEFAULT = ('Die Auswahl eingrenzen', ['Einsatzzweck und persönliche Anforderungen klären', 'Maße und Lieferumfang vergleichen', 'Aktuellen Preis und Bedingungen beim Anbieter prüfen'])
ARTICLE = re.compile(r'<article\b[^>]*class="[^"]*product-card[^"]*"[^>]*>.*?</article>', re.S | re.I)
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.lower().replace('ß','ss')) if not unicodedata.combining(c))
def plain(s):
    return html.unescape(html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
def title_of(card):
    m = re.search(r'<h3\b[^>]*product-card__title[^>]*>(.*?)</h3>', card, re.S)
    return plain(m[1]) if m else ''
def clean_card(card):
    card = re.sub(r'<div\b[^>]*class="[^"]*product-card__image-wrapper[^"]*"[^>]*>.*?</div>', '', card, flags=re.S)
    card = re.sub(r'<div\b[^>]*class="[^"]*product-card__price-row[^"]*"[^>]*>.*?</div>', '', card, flags=re.S)
    card = re.sub(r'<img\b[^>]*>', '', card, flags=re.S)
    def shorten(m):
        label=plain(m[2])
        if len(label)>95:
            label=label[:92].rsplit(' ',1)[0].rstrip(' ,-|')+'…'
        return m[1]+html.escape(label)+m[3]
    card=re.sub(r'(<h3\b[^>]*product-card__title[^>]*>\s*<a\b[^>]*>)(.*?)(</a>)',shorten,card,flags=re.S)
    return card
def featured(entries):
    if not entries: return ''
    esc = lambda s: html.escape(str(s), quote=True)
    parts = ['<div class="kaufhilfe-fotos"><h3>Produktbeispiele mit Bild</h3><p>Modellbeispiele zur Orientierung. Verfügbarkeit und Ausführung bitte bei Amazon prüfen.</p><div class="kaufhilfe-foto-grid">']
    for e in entries:
        search = 'https://www.amazon.de/s?k=' + quote_plus(e['name']) + '&tag=balu17051-21'
        lic = ('<a href="'+esc(e['licenseUrl'])+'">'+esc(e['license'])+'</a>') if e.get('licenseUrl','').startswith('https://') else esc(e['license'])
        parts.append(f'<article class="kaufhilfe-foto"><img src="/andreasstehmann-links/{esc(e["image"])}" alt="{esc(e["name"])}" loading="lazy" width="320" height="240"><div><p class="kaufhilfe-kicker">{esc(e["kind"])}</p><h4>{esc(e["name"])}</h4><a class="kaufhilfe-amazon" href="{esc(search)}" target="_blank" rel="noopener sponsored">Auf Amazon suchen ↗</a><p class="kaufhilfe-credit">Foto: {esc(e["author"])} · {lic} · <a href="{esc(e["source"])}">Bildquelle</a> · verkleinert</p></div></article>')
    return ''.join(parts) + '</div></div>'
def transform(path, root, photos, groups):
    s = path.read_text(encoding='utf-8')
    if 'id="product-grid"' not in s or 'kaufhilfe-guide' in s: return False
    cards = ARTICLE.findall(s)
    if not cards: return False
    slug = path.parent.name
    h1 = re.search(r'<h1\b[^>]*>(.*?)</h1>', s, re.S)
    title = plain(h1[1]) if h1 else slug.replace('-',' ')
    topic = norm(slug + ' ' + title)
    heading, tips = DEFAULT
    for pattern, h, t in GUIDES:
        if re.search(pattern, topic): heading, tips = h, t; break
    esc = lambda s: html.escape(str(s), quote=True)
    guide = '<section class="kaufhilfe-guide" aria-labelledby="kaufhilfe-titel"><div class="container"><p class="kaufhilfe-kicker">Kaufhilfe · '+esc(title)+'</p><h2 id="kaufhilfe-titel">'+esc(heading)+'</h2><ul class="kaufhilfe-tipps">' + ''.join('<li>'+esc(t)+'</li>' for t in tips) + '</ul>'
    guide += featured([e for e in photos if e['category']==slug]) + '</div></section>\n'
    s = s.replace('<main>', '<main>\n'+guide, 1)
    if guide not in s: return False
    seen = set(); unique = []
    for c in cards:
        m = re.search(r'data-asin="([^"]+)"', c)
        key = m[1] if m else title_of(c)
        if key in seen: continue
        seen.add(key); unique.append(clean_card(c))
    words = {w for w in re.findall(r'[a-z0-9]{4,}', topic) if w not in {'bestseller','profi','design','edel','fuer','und'}}
    def relevance(c):
        t = norm(title_of(c))
        score = sum(2 for w in words if w in t)
        if re.search(r'ersatzteil|ersatzmodul|leistungsmodul|reparatur', t): score -= 5
        return score
    unique.sort(key=relevance, reverse=True)
    # Unterschiedliche Produkttypen zuerst zeigen.
    kinds=[r'steckdose|zwischenstecker',r'lautsprecher|speaker|echo',r'kamera|cam',r'lampe|beleuchtung|leuchte|\blicht',r'router|repeater|fritz',r'sensor|thermometer',r'controller|konsole',r'kabel|adapter|ladegeraet']
    first=[]; rest=[]; used_kinds=set()
    for c in unique:
        t=norm(title_of(c))
        kind=next((i for i,pat in enumerate(kinds) if re.search(pat,t)),None)
        if kind is not None and kind not in used_kinds:
            first.append(c); used_kinds.add(kind)
        else: rest.append(c)
    unique=first+rest
    # Ersatz der vorhandenen Karten im einzigen Produktbereich.
    it = iter(unique)
    used = False
    def replace_card(m):
        nonlocal used
        try: return next(it)
        except StopIteration: return ''
    s = ARTICLE.sub(replace_card, s)
    s = re.sub(r'\d+ handverlesene Empfehlungen', str(len(unique))+' Produktideen', s)
    s = s.replace('Empfohlene Produkte', 'Produktideen entdecken')
    s = s.replace('Produktbilder von Amazon Product Advertising API.', 'Bildnachweise stehen bei den jeweiligen Bildern.')
    s = re.sub(r'Entdecke die besten Produkte fuer [^<"]+', 'Orientierung und Produktideen zu '+esc(title)+'.', s)
    s = s.replace('Direkt zu den Produkten</a>', 'Zu den Produktideen</a>')
    s = s.replace('Entdecke die besten Produkte fuer '+slug.replace('-',' ')+'.', 'Orientierung und Produktideen zu '+title+'.')
    # Verwandte Themen aus derselben Kategorie direkt verlinken.
    peers=next((g for g in groups if slug in g),[])
    peers=[v for v in peers if v!=slug and (root/v/'index.html').is_file()]
    peers.sort(key=lambda v: -len(set(slug.split('-')) & set(v.split('-'))))
    related=[]
    for peer in peers[:4]:
        target=(root/peer/'index.html').read_text(encoding='utf-8')
        h=re.search(r'<h1\b[^>]*>(.*?)</h1>',target,re.S)
        name=plain(h[1]) if h else peer.replace('-',' ')
        related.append('<a class="kaufhilfe-verwandt" href="/andreasstehmann-links/'+peer+'/">'+esc(name)+' →</a>')
    if related:
        section='<section class="kaufhilfe-verwandte"><div class="container"><h2>Weitere Themen aus dieser Kategorie</h2><nav aria-label="Weitere Themen">'+''.join(related)+'</nav></div></section>'
        s=re.sub(r'<section\b[^>]*class="[^"]*related-niches[^"]*"[^>]*>.*?</section>',lambda _:section,s,count=1,flags=re.S)
    # Projektpfade für GitHub Pages korrigieren.
    def fix_link(m):
        link = m[1]
        if link.startswith('//') or link.startswith('/andreasstehmann-links/'): return m[0]
        dest = link.split('?',1)[0].split('#',1)[0].lstrip('/')
        if not dest or (root / dest).exists() or (root / dest / 'index.html').exists():
            return 'href="/andreasstehmann-links/'+link.lstrip('/')+'"'
        return m[0]
    s = re.sub(r'href="(/[^"]*)"', fix_link, s)
    def direct(m):
        target = m[1]
        return 'href="/andreasstehmann-links/'+target+'/"' if (root/target/'index.html').is_file() else m[0]
    s = re.sub(r'href="/andreasstehmann-links/themen/([^/"]+)/"', direct, s)
    canon = 'https://balu1705.github.io/andreasstehmann-links/' + path.parent.relative_to(root).as_posix().strip('/') + '/'
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m:m[1]+canon+m[2], s)
    # Die alten strukturierten Daten enthielten ungeprüfte Bildadressen und Preise.
    items = []
    for c in unique:
        name = title_of(c)
        link = re.search(r'<a\b[^>]*href="([^"]+)"', c)
        if name and link:
            items.append({'@type':'ListItem','position':len(items)+1,'name':name,'url':html.unescape(link[1])})
    schema = json.dumps({'@context':'https://schema.org','@type':'ItemList','name':title,'itemListElement':items},ensure_ascii=False).replace('<','\\u003c')
    s = re.sub(r'<script type="application/ld\+json">\s*\{.*?</script>', lambda m:'<script type="application/ld+json">'+schema+'</script>', s, count=1, flags=re.S)
    s = s.replace('</head>', '<link rel="stylesheet" href="/andreasstehmann-links/assets/kaufhilfe/kaufhilfe.css?v=1">\n<script defer src="/andreasstehmann-links/assets/kaufhilfe/kaufhilfe.js?v=1"></script>\n</head>',1)
    path.write_text('\n'.join(line.rstrip() for line in s.split('\n')),encoding='utf-8')
    return True
def refine_choices(root):
    # Offensichtlich themenfremde Altdaten aus besonders betroffenen Listen entfernen.
    rules={
      'pflanzen': (r'pflanzkasten|blumenkasten|blumentopf|pflanzgefäß|pflanzgefaess|hochbeet|pflanzenerde', 8),
      'wellness': (r'massage|wellness|sauna|badezusatz|aroma|entspann', 10),
      'wellness-massage-bestseller': (r'massage|shiatsu', 8),
      'saugroboter-bestseller': (r'saugroboter|roomba|deebot', 6),
      'lego': (r'^lego\b', 8),
    }
    pool=[]
    for p in root.glob('*/index.html'):
        text=p.read_text(encoding='utf-8')
        if 'kaufhilfe-guide' in text: pool.extend(ARTICLE.findall(text))
    for slug,(pattern,limit) in rules.items():
        path=root/slug/'index.html'
        if not path.is_file(): continue
        s=path.read_text(encoding='utf-8')
        if 'data-auswahl-geprueft="1"' in s or 'id="product-grid"' not in s: continue
        own=ARTICLE.findall(s)
        if not own: continue
        selected=[]; seen=set()
        for c in own+pool:
            name=title_of(c); asin=re.search(r'data-asin="([^"]+)"',c)
            if not asin or asin[1] in seen or not re.search(pattern,name,re.I): continue
            if re.search(r'kompatibel mit lego',name,re.I) and slug=='lego': continue
            seen.add(asin[1]);selected.append(c)
            if len(selected)>=limit: break
        if not selected: continue
        done=False
        def sub(m):
            nonlocal done
            if done:return ''
            done=True;return '\n'.join(selected)
        s=ARTICLE.sub(sub,s)
        s=s.replace('id="product-grid"','id="product-grid" data-auswahl-geprueft="1"',1)
        s=re.sub(r'(<p class="section-subtitle">)\d+ Produktideen',lambda m:m[1]+str(len(selected))+' Produktideen',s,count=1)
        items=[]
        for c in selected:
            a=re.search(r'<a\b[^>]*href="([^"]+)"',c)
            if a: items.append({'@type':'ListItem','position':len(items)+1,'name':title_of(c),'url':html.unescape(a[1])})
        def schema(m):
            data=json.loads(m[1]);data['itemListElement']=items
            data.pop('numberOfItems',None)
            return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+'</script>'
        s=re.sub(r'<script type="application/ld\+json">(.*?)</script>',schema,s,count=1,flags=re.S)
        if slug=='pflanzen':
            s=s.replace('Orientierung und Produktideen zu Pflanzen.','Pflanzgefäße und Hochbeete für die Begrünung entdecken.')
        path.write_text(s,encoding='utf-8')

def sync_photos(root, photos):
    for slug in {p['category'] for p in photos}:
        path = root / slug / 'index.html'
        if not path.is_file(): continue
        s = path.read_text(encoding='utf-8')
        guide = re.search(r'<section class="kaufhilfe-guide".*?</section>', s, re.S)
        if not guide or 'class="kaufhilfe-fotos"' in guide[0]: continue
        block = guide[0].replace('</div></section>', featured([p for p in photos if p['category']==slug])+'</div></section>', 1)
        path.write_text(s[:guide.start()]+block+s[guide.end():], encoding='utf-8')

def improve_categories(root, photos):
    # Die Kategorien verlinken auf die tatsächlichen Produktnamen ihrer Unterseiten.
    for path in (root/'kategorie').glob('*/index.html'):
        s=path.read_text(encoding='utf-8')

        def section(m):
            block=m[0]
            link=re.search(r'class="[^"]*topic-link[^"]*"[^>]*|href="(/andreasstehmann-links/[^"]+)"[^>]*class="[^"]*topic-link',block)
            if not link: return block
            url=re.search(r'href="(/andreasstehmann-links/([^"/]+)/)"[^>]*class="[^"]*topic-link',block)
            if not url: return block
            dest=root/url[2]/'index.html'
            if not dest.is_file(): return block
            source=dest.read_text(encoding='utf-8')
            cards=ARTICLE.findall(source)
            entries=[]
            for card in cards:
                title=title_of(card)
                href=re.search(r'<a\b[^>]*href="([^"]+)"',card)
                if title and href and re.search(r'amazon\.de/(?:dp|gp/product)/[A-Z0-9]{10}',href[1]) and title not in [v[0] for v in entries]:
                    entries.append((title,html.unescape(href[1])))
                if len(entries)==3: break
            if not entries:
                return re.sub(r'<div class="kaufhilfe-kategorie product-grid--niche">.*</div>(?=</section>)','',block,count=1,flags=re.S)
            e=lambda v:html.escape(v,quote=True)
            cards_html=''.join('<article class="product-card--niche"><div class="product-card__content"><h3 class="product-card__title"><a href="'+e(u)+'" target="_blank" rel="noopener sponsored nofollow">'+e(t)+'</a></h3><a class="product-card__cta" href="'+e(u)+'" target="_blank" rel="noopener sponsored nofollow">Bei Amazon ansehen</a></div></article>' for t,u in entries)
            grid='<div class="kaufhilfe-kategorie product-grid--niche">'+cards_html+'</div>'
            return re.sub(r'<div class="(?:product-grid|kaufhilfe-kategorie product-grid--niche)">.*</section>',lambda _:grid+'</section>',block,count=1,flags=re.S)
        s=re.sub(r'<section\b[^>]*class="[^"]*topic-section[^"]*"[^>]*>.*?</section>',section,s,flags=re.S)
        if 'assets/kaufhilfe/kaufhilfe.css' not in s:
            s=s.replace('</head>','<link rel="stylesheet" href="/andreasstehmann-links/assets/kaufhilfe/kaufhilfe.css?v=1">\n</head>',1)
        entries=[p for p in photos if p['category']==path.parent.name]
        if entries and 'kaufhilfe-kategorie-fotos' not in s:
            section='<section class="kaufhilfe-guide kaufhilfe-kategorie-fotos"><div class="container">'+featured(entries)+'</div></section>'
            s=s.replace('<main class="site-main">','<main class="site-main">'+section,1)
        path.write_text('\n'.join(line.rstrip() for line in s.split('\n')),encoding='utf-8')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=BASE)
    args=parser.parse_args(); root=args.root.resolve()
    source=BASE/'assets/kaufhilfe'; dest=root/'assets/kaufhilfe'
    if source.resolve()!=dest.resolve(): shutil.copytree(source,dest,dirs_exist_ok=True)
    photos=json.loads((source/'bildnachweise.json').read_text(encoding='utf-8'))
    groups=[]
    for cat in (root/'kategorie').glob('*/index.html'):
        content=cat.read_text(encoding='utf-8')
        slugs=re.findall(r'href="/andreasstehmann-links/([^"/]+)/"[^>]*class="[^"]*topic-link',content)
        if slugs: groups.append(list(dict.fromkeys(slugs)))
    count=0
    for p in root.rglob('index.html'):
        if '.git' not in p.parts and transform(p,root,photos,groups): count+=1
    refine_choices(root)
    sync_photos(root,photos)
    improve_categories(root,photos)
    print(f'{count} Kaufhilfeseiten aktualisiert')
if __name__=='__main__': main()
