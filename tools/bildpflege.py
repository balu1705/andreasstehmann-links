"""Ergänzt freigegebene Fotobeispiele mit Quellen- und Lizenzangaben."""
import argparse
import html
import json
import re
from pathlib import Path
from urllib.parse import quote_plus

PREFIX = "/andreasstehmann-links/"

def ergaenzen(root):
    root = Path(root)
    manifest = root / "assets/kaufhilfe/fotobeispiele.json"
    if not manifest.is_file():
        return 0
    photos = json.loads(manifest.read_text(encoding="utf-8"))
    count = 0
    esc = lambda s: html.escape(str(s), quote=True)
    for slug in sorted({s for p in photos for s in p["pages"]}):
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            raise ValueError("Ungültiger Seitenpfad")
        path = root / slug / "index.html"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        text = re.sub(r'<section class="foto-beispiele".*?</section>\s*', '', text, flags=re.S)
        figures = []
        for p in photos:
            if slug not in p["pages"]:
                continue
            image = p["image"]
            if not (root / image).is_file() or not p.get("author") or not p.get("licenseUrl"):
                continue
            if image in text:
                continue
            figures.append(
                '<figure class="foto-beispiele__karte"><img loading="lazy" decoding="async" src="'
                + PREFIX + esc(image) + '" alt="' + esc(p["name"]) + '">'
                + '<figcaption><strong>' + esc(p["name"]) + '</strong>'
                + '<small>Foto: ' + esc(p["author"]) + ' · <a href="' + esc(p["licenseUrl"])
                + '">' + esc(p["license"]) + '</a> · <a href="' + esc(p["source"])
                + '">Quelle</a> · verkleinert</small>'
                + '<a class="foto-beispiele__amazon" href="https://www.amazon.de/s?k='
                + esc(quote_plus(p["name"])) + '&amp;tag=balu17051-21" target="_blank" rel="noopener sponsored">'
                + 'Auf Amazon suchen</a><small>Affiliate-Link</small></figcaption></figure>'
            )
        if not figures or "</main>" not in text:
            continue
        section = (
            '<section class="foto-beispiele" aria-label="Fotobeispiele"><div class="container">'
            '<h2>Geräte als Fotobeispiele</h2><p>Die Fotos zeigen die genannten Geräte zur Orientierung. '
            'Die Modelle in der Produktliste können abweichen.</p><div class="foto-beispiele__raster">'
            + "".join(figures) + '</div></div></section>\n'
        )
        product_section = re.search(r'<section class="niche-products"[^>]*>.*?</section>', text, re.S)
        if product_section:
            text = text[:product_section.end()] + "\n" + section + text[product_section.end():]
        else:
            text = text.replace("</main>", section + "</main>", 1)
        if "assets/kaufhilfe/fotobeispiele.css" not in text:
            text = text.replace("</head>", '<link rel="stylesheet" href="' + PREFIX
                                + 'assets/kaufhilfe/fotobeispiele.css">\n</head>', 1)
        path.write_text(text, encoding="utf-8")
        count += 1
    return count

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    print("Fotobeispiele ergänzt:", ergaenzen(parser.parse_args().root))
