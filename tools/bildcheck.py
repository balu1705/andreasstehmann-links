"""Prüft Fotobeispiele, lokale Bildpfade und die Produktkarten-Abdeckung."""
from pathlib import Path
import argparse
import html
import json
import re

CARD = re.compile(r'<article\b[^>]*class="[^"]*product-card[^"]*"[^>]*>.*?</article>', re.I | re.S)

def check(root):
    root = Path(root)
    manifest = json.loads((root / "assets/kaufhilfe/fotobeispiele.json").read_text(encoding="utf-8"))
    errors = []
    for p in manifest:
        if not (root / p["image"]).is_file():
            errors.append("Bilddatei fehlt: " + p["image"])
        for field in ("author", "license", "licenseUrl", "source"):
            if not p.get(field):
                errors.append("Bildnachweis unvollständig: " + p["name"] + " / " + field)
    pages = cards = images = 0
    for path in root.glob("*/index.html"):
        text = path.read_text(encoding="utf-8")
        found = CARD.findall(text)
        if not found:
            continue
        pages += 1
        cards += len(found)
        images += sum(bool(re.search(r'<img\b', card, re.I)) for card in found)
        for src in re.findall(r'<img\b[^>]*\bsrc="(/andreasstehmann-links/[^"]+)"', text, re.I):
            local = html.unescape(src).split("?", 1)[0].removeprefix("/andreasstehmann-links/")
            if not (root / local).is_file():
                errors.append("Bildpfad fehlt: " + str(path.relative_to(root)) + " → " + local)
    return {"Produktseiten": pages, "Produktkarten": cards, "Karten mit Bild": images,
            "Karten ohne Bild": cards-images, "Lizenzierte Fotobeispiele": len(manifest), "Fehler": errors}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    result = check(args.root)
    print("## Bildprüfung")
    for key, value in result.items():
        print(f"- {key}: {value if not isinstance(value, list) else len(value)}")
    for error in result["Fehler"][:50]:
        print("- " + error)
    raise SystemExit(bool(result["Fehler"]))
