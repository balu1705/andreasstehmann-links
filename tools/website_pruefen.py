"""Prüft Sitemap und interne Links ohne externe Netzwerkaufrufe."""
import argparse
import html
import re
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://balu1705.github.io/andreasstehmann-links/"
PREFIX = "/andreasstehmann-links/"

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
        for href in re.findall(r'\bhref="([^"]+)"', text, re.I):
            href = html.unescape(href)
            if href.startswith(PREFIX):
                dest = urllib.parse.unquote(urllib.parse.urlsplit(href).path[len(PREFIX):])
                if ".." in Path(dest).parts:
                    errors.add("Ungültiges Linkziel: " + dest)
                elif not (root / dest).is_file() and not (root / dest / "index.html").is_file():
                    errors.add("Interner Link fehlt: " + dest + " (von " + (slug or "/") + ")")
    # Blogartikel außerhalb der Sitemap bleiben über interne Links erreichbar.
    for path in sorted((root / "blog").glob("*/index.html")):
        text = path.read_text(encoding="utf-8")
        if re.search(r"""href\s*=\s*["']href=["']""", text, re.I):
            errors.add("Fehlerhaftes href-Attribut: " + path.relative_to(root).as_posix())
    for name in ("kontakt", "newsletter"):
        path = root / name / "index.html"
        if path.is_file() and re.search(r"your-(?:inline-)?form-id", path.read_text(encoding="utf-8")):
            errors.add("Formular-Platzhalter veröffentlicht: " + name)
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
