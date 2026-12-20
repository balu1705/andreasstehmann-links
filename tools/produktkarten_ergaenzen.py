"""Ergänzt geprüfte Modellangaben und gekennzeichnete Amazon-Suchlinks."""
from pathlib import Path
from urllib.parse import quote_plus
import html
import json
import re

MODELS = {
    "gaming-monitor": [
        ("AOC 24G4X", "23,8 Zoll · Full HD · 180 Hz · Fast IPS",
         "Kompaktes Format für schnelle Spiele in Full HD. Höhenverstellung und Pivot sind vorhanden.",
         "https://www.aoc.com/pl/products/652/leaflet?language=en"),
        ("LG UltraGear 27GS75Q-B", "27 Zoll · QHD · 180 Hz · IPS",
         "QHD bietet mehr Bildpunkte für Details. LG nennt bis zu 200 Hz im Overclocking-Modus.",
         "https://www.lg.com/fr/moniteurs/gaming/lg-27gs75q-b-moniteur-ultragear/"),
        ("Dell G2724D", "27 Zoll · QHD · Fast IPS",
         "Dell nennt 165 Hz über DisplayPort und 144 Hz über HDMI. Anschlüsse vor der Auswahl abgleichen.",
         "https://www.dell.com/de-de/shop/dell-27-gamingmonitor-g2724d/apd/210-bhtk/monitore-und-monitorzubehr"),
    ],
    "mikrowelle-klein": [
        ("MEDION LIFE MD 11475", "20 Liter · 700 Watt · 5 Leistungsstufen",
         "Mit zwei Drehreglern, Auftaufunktion und Timer. Die Maße laut MEDION betragen etwa 43 × 24 × 33 cm (B × H × T).",
         "https://www.medion.com/de/shop/p/kochen--zubereiten-medion-life-mikrowelle-md-11475-schwarz-700-w-leistung-20-l-kompakt-5-mikrowellenstufen-auftaufunktion-timerfunktion-50076264A1"),
        ("SEVERIN MW 7790", "20 Liter · 700 Watt · 5 Leistungsstufen",
         "Solo-Mikrowelle mit Timer und Drehteller. Prüfe den Stellplatz inklusive der vorgeschriebenen Lüftungsabstände.",
         "https://severin.com/de-de/ernaehrung-und-zubereitung/mikrowellen-oefen/mikrowellen-solo/mw-7790-mikrowelle-solo/"),
        ("CASO M20 electronic", "20 Liter · 800 Watt · 8 Kochprogramme",
         "Mit Digitalanzeige, Timer und Edelstahl-Innenraum. Die Maße laut CASO betragen 45,5 × 25,5 × 40 cm (B × H × T).",
         "https://caso-design.de/de/p/caso-m20-electronic/"),
    ],
}

def ergänzen(root):
    root = Path(root)
    esc = lambda s: html.escape(s, quote=True)
    for slug, models in MODELS.items():
        path = root / slug / "index.html"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        cards, items = [], []
        for i, (name, facts, description, source) in enumerate(models, 1):
            url = "https://www.amazon.de/s?k=" + quote_plus(name) + "&tag=balu17051-21"
            cards.append(
                '<article class="product-card product-card--niche" data-search="'+esc(name.lower())+'">'
                '<div class="product-card__content"><p class="affiliate-disclaimer">Modell '+str(i).zfill(2)+'</p>'
                '<h3 class="product-card__title">'+esc(name)+'</h3>'
                '<p><strong>'+esc(facts)+'</strong></p><p>'+esc(description)+'</p>'
                '<p><a href="'+esc(source)+'" target="_blank" rel="noopener noreferrer">Herstellerangaben</a></p>'
                '<a class="btn btn--outline btn--block product-card__cta" href="'+esc(url)+'" target="_blank" rel="noopener sponsored">'
                'Modell auf Amazon suchen</a><p class="affiliate-disclaimer">Affiliate-Link</p></div></article>'
            )
            items.append({"@type": "ListItem", "position": i, "name": name, "url": url})
        section = (
            '<section class="niche-products" aria-labelledby="products-title"><div class="container">'
            '<header class="section-header"><h2 id="products-title" class="section-title">Konkrete Modelle im Überblick</h2>'
            '<p class="section-subtitle">Drei Modellbeispiele. Angaben nach Hersteller, Verfügbarkeit auf Amazon prüfen.</p></header>'
            '<div class="product-grid product-grid--niche" id="product-grid">'
            + "\n".join(cards) + '</div></div></section>'
        )
        text, count = re.subn(r'<section class="niche-products".*?</section>', lambda m: section, text, count=1, flags=re.S)
        if count != 1:
            raise ValueError("Produktbereich fehlt: " + slug)
        schema = json.dumps({"@context":"https://schema.org","@type":"ItemList","name":slug,"itemListElement":items}, ensure_ascii=False)
        text, count = re.subn(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1]+schema+m[2], text, count=1, flags=re.S)
        if count != 1:
            raise ValueError("Produktdaten fehlen: " + slug)
        text = text.replace("mit 10 konkreten Produktempfehlungen", "mit zwei vorgestellten Modellen")
        path.write_text(text, encoding="utf-8")
