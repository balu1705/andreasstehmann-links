"""Einheitliche, responsive Navigation für die Themen- und Produktseiten."""
import html
import re
from pathlib import Path

BASE = "/andreasstehmann-links/"
THEMEN = ("wohnen-haushalt", "kueche-kochen", "technik-gaming", "beauty-pflege", "baby-familie", "fitness-sport", "lifestyle-mehr")
ASSETS = BASE + "assets/ux/"

def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def theme(s):
    for t in THEMEN:
        if t in s:
            return t
    for t, words in zip(THEMEN, (
        ("wohn", "haushalt", "möbel", "ordnung", "garten", "lampe", "deko", "kleidung"),
        ("küche", "kochen", "kaffee", "pfanne", "messer", "back"),
        ("technik", "gaming", "wlan", "computer", "monitor", "netzwerk", "smart"),
        ("beauty", "pflege", "kosmetik", "haut", "haar"),
        ("baby", "familie", "kinder", "kindersicherheit", "wickel"),
        ("fitness", "sport", "training", "hantel", "yoga"),
        ("lifestyle", "reise", "outdoor"))):
        if any(w in s.lower() for w in words):
            return t
    return THEMEN[-1]

def decorate(s, t):
    if 'class="ux-site"' not in s and ' ux-site' not in s:
        def body(m):
            tag = m.group()
            if re.search(r'class="[^"]*"', tag):
                tag = re.sub(r'class="([^"]*)"', lambda c: 'class="ux-site ' + c.group(1) + '"', tag, count=1)
            else:
                tag = tag[:-1] + ' class="ux-site">'
            return tag[:-1] + ' data-ux-theme="' + t + '">'
        s = re.sub(r"<body\b[^>]*>", body, s, count=1)
    if ASSETS + "gestaltung.css" not in s:
        s = s.replace("</head>", '<link rel="stylesheet" href="' + ASSETS + 'gestaltung.css">\n<script defer src="' + ASSETS + 'gestaltung.js"></script>\n</head>', 1)
    return s

def category(root, s, t):
    if 'class="ux-topic-picker"' in s:
        return s
    links = []
    for href in re.findall(r'<a class="topic-link-item" href="([^"]+)"', s):
        if not re.fullmatch(re.escape(BASE) + r"[a-z0-9-]+/", href):
            continue
        slug = href[len(BASE):-1]
        p = root / slug / "index.html"
        if not p.is_file() or href in [a[0] for a in links]:
            continue
        if slug in ("themen", "blog", "newsletter", "affiliate-hinweis", "suche"):
            continue
        target = p.read_text(encoding="utf-8")
        if 'id="product-grid"' not in target:
            continue
        h = re.search(r"<h1\b[^>]*>(.*?)</h1>", target, re.S)
        if h:
            title = re.split(r"\s+[–—]\s+|:\s+", plain(h.group(1)))[0]
            if len(title) > 65:
                title = title[:62].rsplit(" ", 1)[0] + " …"
            links.append((href, title))
    pattern = r'<section\b[^>]*class="(?:category-topics|niche-products|topics-overview|topic-section)"[^>]*>.*?</section>'
    matches = list(re.finditer(pattern, s, re.S))
    if not matches or not links:
        return s
    items = "".join('<a class="ux-topic" href="' + html.escape(h, quote=True) + '"><span>' + html.escape(n) + '</span><span aria-hidden="true">→</span></a>' for h,n in links)
    search = '<label class="ux-filter">Themen filtern<input type="search" placeholder="Thema eingeben …" data-ux-filter></label><p class="ux-filter-status" role="status" data-ux-status></p>' if len(links) >= 6 else ""
    section = '<section class="ux-topic-picker"><div class="wrap"><p class="ux-eyebrow">Themenübersicht</p><h2>Was suchst du?</h2><p>Wähle ein Thema und entdecke die passenden Empfehlungen.</p>' + search + '<div class="ux-topic-grid">' + items + '</div></div></section>'
    first = matches[0].start()
    for m in reversed(matches):
        s = s[:m.start()] + (section if m.start() == first else "") + s[m.end():]
    return re.sub(r"(?m)^[ \t]+$", "", s)

def product(s):
    guide = re.search(r'<section class="kaufhilfe-guide" aria-labelledby="kaufhilfe-titel">.*?</section>', s, re.S)
    products = re.search(r'<section class="niche-products"[^>]*>.*?</section>', s, re.S)
    if guide and products and guide.start() < products.start():
        g = guide.group()
        s = s[:guide.start()] + s[guide.end():]
        p = re.search(r'<section class="niche-products"[^>]*>.*?</section>', s, re.S)
        if p:
            s = s[:p.end()] + "\n" + g + s[p.end():]
    s = re.sub(r'<section class="newsletter-section[^"]*"[^>]*>.*?</section>', "", s, flags=re.S)
    s = re.sub(r'<section\b[^>]*id="seo-share-section"[^>]*>.*?</section>', "", s, flags=re.S)
    if 'class="ux-jumps"' not in s and 'id="products-title"' in s:
        links = '<a href="#products-title">Empfehlungen ansehen ↓</a>'
        if 'id="kaufhilfe-titel"' in s:
            links += '<a href="#kaufhilfe-titel">Zur Kaufhilfe ↓</a>'
        s = re.sub(r'(<p class="page-header__subtitle">.*?</p>)', lambda m: m.group() + '<nav class="ux-jumps" aria-label="Auf dieser Seite">' + links + '</nav>', s, count=1, flags=re.S)
    return s

def produktbilder(root, s):
    def card(m):
        block = m.group()
        if 'class="ux-product-image"' in block:
            return block
        asin = re.search(r'data-asin="([A-Z0-9]{10})"', block)
        if not asin:
            asin = re.search(r'amazon\.de/(?:dp|gp/product)/([A-Z0-9]{10})', block)
        if not asin or not (root / "assets" / (asin.group(1) + ".jpg")).is_file():
            return block
        title = re.search(r'<h3\b[^>]*>(.*?)</h3>', block, re.S)
        name = plain(title.group(1)) if title else "Produkt"
        image = '<div class="ux-product-image"><img loading="lazy" decoding="async" src="' + ASSETS.replace("ux/", "") + asin.group(1) + '.jpg" alt="' + html.escape(name, quote=True) + '"></div>'
        return re.sub(r'(<article\b[^>]*>)', lambda x: x.group(1) + image, block, count=1)
    return re.sub(r'<article\b[^>]*class="[^"]*product-card[^"]*"[^>]*>.*?</article>', card, s, flags=re.S)


def anwenden(root):
    root = Path(root)
    pages = [root / "index.html", root / "kategorie/index.html"]
    pages += list(root.glob("kategorie/*/index.html"))
    pages += [p for p in root.glob("*/index.html") if 'id="product-grid"' in p.read_text(encoding="utf-8") and p.parent.name != "kategorie"]
    for p in pages:
        if not p.is_file():
            continue
        s = p.read_text(encoding="utf-8")
        t = theme(p.parent.name if p.parent != root else "")
        if p.parent == root:
            def homecard(m):
                return m.group(1) + '<span class="ux-topic-art" aria-hidden="true"><img src="' + ASSETS + theme(m.group(2)) + '.svg" alt="" loading="lazy"></span>'
            if 'class="ux-topic-art"' not in s:
                s = re.sub(r'(<a class="topic-card" href="' + re.escape(BASE) + r'kategorie/([a-z0-9-]+)/">)', homecard, s)
        elif p.parent.parent == root / "kategorie":
            s = category(root, s, t)
        elif p.parent != root / "kategorie":
            s = produktbilder(root, product(s))
        s = decorate(s, t)
        p.write_text(s, encoding="utf-8")
