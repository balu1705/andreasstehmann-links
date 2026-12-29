"""Prüft Sitemap und interne Links ohne externe Netzwerkaufrufe."""
import argparse
import html
import re
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://balu1705.github.io/andreasstehmann-links/"
PREFIX = "/andreasstehmann-links/"

# Check only generated related-topic cards, not genuine empty categories.
RELATED_BLOCK = re.compile(r'<section\b(?=[^>]*\bclass="[^"]*\brelated-niches\b)[^>]*>.*?</section>', re.I | re.S)
RELATED_CARD = re.compile(r'<article\b(?=[^>]*\bclass="[^"]*\btopic-card\b)[^>]*>.*?</article>', re.I | re.S)
ZERO_PRODUCTS = re.compile(r'<span\b[^>]*\bclass="[^"]*\btopic-card__count\b[^"]*"[^>]*>\s*0\s+Produkte?\s*</span>', re.I)
ASIN_CARD = re.compile(r'<article\b[^>]*\bdata-asin="([A-Z0-9]{10})"[^>]*>.*?</article>', re.I | re.S)

def has_direct_product_card(text):
    for card in ASIN_CARD.finditer(text):
        asin = card.group(1).upper()
        for href in re.findall(r'\bhref="([^"]+)"', card.group(0), re.I):
            url = urllib.parse.urlsplit(html.unescape(href))
            if url.scheme == "https" and url.netloc in ("amazon.de", "www.amazon.de"):
                if re.match(r"/(?:dp|gp/product)/" + re.escape(asin) + r"(?:/|$)", url.path, re.I):
                    return True
    return False

def false_zero_related_targets(root, text):
    targets = set()
    for block in RELATED_BLOCK.finditer(text):
        for card in RELATED_CARD.finditer(block.group(0)):
            if not ZERO_PRODUCTS.search(card.group(0)):
                continue
            for href in re.findall(r'\bhref="([^"]+)"', card.group(0), re.I):
                href = html.unescape(href)
                if href.startswith(BASE):
                    href = PREFIX + href[len(BASE):]
                if not href.startswith(PREFIX):
                    continue
                dest = urllib.parse.unquote(urllib.parse.urlsplit(href).path[len(PREFIX):])
                if not dest or ".." in Path(dest).parts:
                    continue
                target = root / dest
                if not target.is_file():
                    target = target / "index.html"
                if target.is_file() and has_direct_product_card(target.read_text(encoding="utf-8")):
                    targets.add(dest.rstrip("/") + "/")
    return targets

def check(root):
    root = Path(root)
    errors, warnings = set(), set()
    sitemap = ET.parse(root / "sitemap.xml")
    urls = [n.text or "" for n in sitemap.findall(".//{*}loc")]
    seen = set()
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
        if not re.search(r'<title>[^<]+</title>', text, re.I):
            warnings.add("Titel fehlt: " + slug)
        for dest in false_zero_related_targets(root, text):
            warnings.add("Irreführender Produktzähler 0: " + dest + " (von " + (slug or "/") + ")")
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
