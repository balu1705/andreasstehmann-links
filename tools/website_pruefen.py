"""Prüft Sitemap und interne Links ohne externe Netzwerkaufrufe."""
import argparse
import html
import re
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://balu1705.github.io/andreasstehmann-links/"
PREFIX = "/andreasstehmann-links/"

def related_zero_targets(text):
    """Report related-topic product-count zeroes, not category-level totals."""
    targets = set()
    for section in re.findall(r'<section\b[^>]*class="[^"]*\brelated-niches\b[^"]*"[^>]*>.*?</section>', text, re.I | re.S):
        for card in re.findall(r'<article\b[^>]*class="[^"]*\btopic-card\b[^"]*"[^>]*>.*?</article>', section, re.I | re.S):
            if not re.search(r'<span\b[^>]*class="[^"]*\btopic-card__count\b[^"]*"[^>]*>\s*0\s+Produkte\s*</span>', card, re.I):
                continue
            link = re.search(r'\bhref="(' + re.escape(PREFIX) + r'[^"]+)"', card, re.I)
            if link:
                dest = urllib.parse.unquote(urllib.parse.urlsplit(html.unescape(link[1])).path[len(PREFIX):])
                if dest and not dest.startswith('/') and '..' not in Path(dest).parts:
                    targets.add(dest.rstrip('/'))
    return targets

def has_direct_product_card(text):
    """Only direct product links inside niche product cards, never searches."""
    cards = re.findall(r'<article\b[^>]*class="[^"]*\bproduct-card--niche\b[^"]*"[^>]*>.*?</article>', text, re.I | re.S)
    return any(re.search(r'\bhref="https?://(?:www\.)?amazon\.de/(?:dp|gp/product)/[A-Z0-9]{10}(?=[/?#"]|&)', card, re.I) for card in cards)

def check(root):
    root = Path(root)
    errors, warnings = set(), set()
    sitemap = ET.parse(root / "sitemap.xml")
    urls = [n.text or "" for n in sitemap.findall(".//{*}loc")]
    seen = set()
    product_targets = {}
    for url in urls:
        if not url.startswith(BASE):
            errors.add("Fremde Sitemap-URL: " + url)
            continue
        if url in seen:
            errors.add("Doppelte Sitemap-URL: " + url)
        seen.add(url)
        slug = urllib.parse.unquote(url[len(BASE):])
        if ".." in Path(slug).parts:
            errors.add("Ungültiger Pfad: " + slug)
            continue
        path = root / slug / "index.html"
        if not path.is_file():
            errors.add("Sitemap-Ziel fehlt: " + slug)
            continue
        text = path.read_text(encoding="utf-8")
        # Warn during the transition; static HTML cleanup is a separate review.
        for dest in related_zero_targets(text):
            if dest not in product_targets:
                target = root / dest / "index.html"
                product_targets[dest] = target.is_file() and has_direct_product_card(target.read_text(encoding="utf-8"))
            if product_targets[dest]:
                warnings.add("Falscher Produktzähler in verwandtem Thema: " + dest + " (von " + (slug or "/") + ")")
        if not re.search(r'<title>[^<]+</title>', text, re.I):
            warnings.add("Titel fehlt: " + slug)
        for href in re.findall(r'\bhref="([^"]+)"', text, re.I):
            href = html.unescape(href)
            if href.startswith(PREFIX):
                dest = urllib.parse.unquote(urllib.parse.urlsplit(href).path[len(PREFIX):])
                if ".." in Path(dest).parts:
                    errors.add("Ungültiges Linkziel: " + dest)
                elif not (root / dest).is_file() and not (root / dest / "index.html").is_file():
                    errors.add("Interner Link fehlt: " + dest + " (von " + (slug or "/") + ")")
    return len(urls), sorted(errors), sorted(warnings)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    pages, errors, warnings = check(args.root)
    print("## Website-Prüfung")
    print(f"- Sitemap-Einträge: {pages}")
    print(f"- Fehler: {len(errors)}")
    print(f"- Hinweise: {len(warnings)}")
    for item in (errors + warnings)[:50]:
        print("- " + item)
    raise SystemExit(bool(errors))
