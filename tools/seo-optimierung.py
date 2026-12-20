#!/usr/bin/env python3
"""Ergänzt bestehende HTML-Seiten nach dem Website-Build. Wiederholbar."""
import argparse
import html
import re
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as ET

BASE = "https://balu1705.github.io/andreasstehmann-links/"
PREFIX = "/andreasstehmann-links/"
# Titel, Beschreibung, H1, Auswahlhilfe, verwandte Seite
PAGES = {
 "heissluftfritteuse": ("Heißluftfritteuse: Zubehör und Auswahlhilfe", "Worauf kommt es bei Heißluftfritteusen und ihrem Zubehör an? Prüfe Garraum, Maße und Reinigung vor deiner Auswahl.", "Heißluftfritteuse und Zubehör", [
 ("Garraum ausmessen", "Prüfe die Innenmaße des Korbs. Eine Backform muss hineinpassen und rundherum Platz für die Luftzirkulation lassen."),
 ("Material prüfen", "Achte bei Formen auf die vom Hersteller angegebene Höchsttemperatur und die Eignung für Lebensmittelkontakt."),
 ("Reinigung planen", "Prüfe in der Anleitung, welche Teile spülmaschinengeeignet sind. Reinige beschichtete Flächen entsprechend den Herstellerhinweisen.")], "kuechenorganisation"),
 "kaffeevollautomat-bestseller": ("Kaffeevollautomat auswählen – Reinigung und Milchsystem", "Eine Kaufhilfe für Kaffeevollautomaten mit Kriterien zu Platzbedarf, Milchsystem, Reinigung und laufendem Aufwand.", "Kaffeevollautomat auswählen", [
 ("Getränke festlegen", "Überlege, ob du vor allem Espresso oder auch Milchgetränke zubereitest. Prüfe, wie das jeweilige Milchsystem gereinigt wird."),
 ("Platz einplanen", "Miss Stellfläche und Höhe aus. Berücksichtige den Platz zum Herausnehmen von Wasserbehälter und Tresterbehälter."),
 ("Folgekosten vergleichen", "Vergleiche Herstellerangaben zu Wasserfiltern, Entkalkung und Reinigungsmitteln für dein Modell.")], "kuechenorganisation"),
 "saugroboter-bestseller": ("Saugroboter auswählen – Bodenarten und Navigation", "Vergleiche Saugroboter nach Bodenart, Navigation, Hindernissen und Wartung. Eine praktische Hilfe für deine Vorauswahl.", "Saugroboter auswählen", [
 ("Boden und Schwellen erfassen", "Notiere Teppiche, Hartböden und Türschwellen. Vergleiche die freigegebene Schwellenhöhe und Teppicheignung der Geräte."),
 ("Hindernisse berücksichtigen", "Kabel und kleine Gegenstände können den Weg behindern. Prüfe die Angaben zur Hinderniserkennung und plane vor dem Einsatz freie Wege."),
 ("Wartung einplanen", "Behälter, Bürsten und Filter brauchen regelmäßige Pflege. Prüfe, wie leicht Ersatzteile erhältlich sind.")], "haushaltshelfer"),
 "home-office-organisation": ("Homeoffice organisieren – Arbeitsplatz und Kabel planen", "Plane deinen Arbeitsplatz zuhause mit einer Checkliste für Stellfläche, Bildschirm, Kabel und griffbereites Zubehör.", "Homeoffice organisieren", [
 ("Arbeitsfläche ausmessen", "Plane Platz für Bildschirm, Tastatur und Maus ein. Miss die Tischfläche vor dem Kauf von Aufsätzen oder Schränken."),
 ("Bildschirm positionieren", "Stelle den Bildschirm so auf, dass du bequem und ohne ständiges Drehen arbeiten kannst. Prüfe die Tragfähigkeit eines Aufsatzes."),
 ("Kabel ordnen", "Lege Kabelwege vorab fest. Lasse ausreichend Spielraum für bewegliche Geräte und halte Steckverbindungen zugänglich.")], "home-office"),
 "gaming-monitor": ("Gaming-Monitor auswählen – Auflösung und Bildrate", "Wähle einen Gaming-Monitor passend zu Grafikkarte, Auflösung, Bildwiederholrate und Anschlüssen. Die wichtigsten Kriterien im Überblick.", "Gaming-Monitor auswählen", [
 ("Auflösung abstimmen", "Prüfe, welche Bildrate dein Rechner in deinen Spielen bei der gewünschten Auflösung erreicht."),
 ("Anschlüsse vergleichen", "Kontrolliere, welche Auflösung und Bildrate über die verfügbaren Anschlüsse unterstützt werden."),
 ("Aufstellung prüfen", "Miss den Schreibtisch und prüfe Höhenverstellung sowie die Kompatibilität mit einem optionalen Monitorarm.")], "home-office-organisation"),
 "smart-home": ("Smart Home Einstieg – Geräte und Kompatibilität", "Plane dein Smart Home mit Blick auf Funkstandards, Steuerung, Datenschutz und mögliche laufende Kosten.", "Smart Home sinnvoll starten", [
 ("Kompatibilität prüfen", "Prüfe für jedes Gerät den unterstützten Funkstandard und ob eine zusätzliche Zentrale erforderlich ist."),
 ("Steuerung wählen", "Kläre, ob die Funktionen lokal, per App oder über einen Cloud-Dienst verfügbar sind."),
 ("Updates und Kosten prüfen", "Lies die Angaben zu Sicherheitsupdates und möglichen Abonnements vor dem Kauf.")], "smart-home-licht"),
 "kuechenorganisation": ("Küche organisieren – Vorräte und Schubladen ordnen", "Praktische Ideen zur Küchenorganisation mit Maßen für Vorratsdosen, Schubladen und häufig genutzte Utensilien.", "Küche organisieren", [
 ("Bestand aufnehmen", "Sortiere Vorräte nach Nutzung und prüfe vorhandene Behälter, bevor du neue kaufst."),
 ("Innenmaße messen", "Miss Schubladen und Schrankfächer innen aus. Berücksichtige Deckel, Griffe und Scharniere."),
 ("Alltag berücksichtigen", "Platziere häufig genutzte Utensilien gut erreichbar und prüfe, ob die Anordnung beim Kochen funktioniert.")], "kuechen-gadgets"),
 "mikrowelle-klein": ("Kleine Mikrowelle auswählen – Maße und Stellplatz", "Prüfe Außenmaße, Belüftung und Innenraum einer kleinen Mikrowelle, bevor du einen passenden Stellplatz auswählst.", "Kleine Mikrowelle auswählen", [
 ("Stellplatz messen", "Plane neben den Außenmaßen auch die vom Hersteller geforderten Lüftungsabstände ein."),
 ("Innenraum prüfen", "Vergleiche die nutzbaren Innenmaße mit deinen Tellern und Gefäßen."),
 ("Bedienung vergleichen", "Achte auf die benötigten Leistungsstufen und darauf, ob Tür und Bedienelemente gut erreichbar sind.")], "kuechenorganisation"),
 "fitness-homegym": ("Homegym einrichten – Platz und Trainingszubehör", "Plane dein Homegym mit ausreichend Platz, geeignetem Boden und Zubehör, das zu deinen Trainingszielen passt.", "Homegym zuhause planen", [
 ("Trainingsfläche messen", "Plane Bewegungsraum und freie Wege zusätzlich zur Stellfläche der Geräte ein."),
 ("Boden berücksichtigen", "Prüfe die Vorgaben des Geräteherstellers zu Untergrund, Belastung und Bodenschutz."),
 ("Zubehör eingrenzen", "Wähle Zubehör passend zu deinen Übungen und beachte Belastungsgrenzen sowie sichere Aufbewahrung.")], "fitness-uebung-zuhause"),
 "handy-zubehoer": ("Handy-Zubehör auswählen – Ladegeräte und Hüllen", "Prüfe Anschlüsse, Ladeleistung und Modellkompatibilität bei Handy-Zubehör wie Ladegeräten, Powerbanks und Hüllen.", "Handy-Zubehör auswählen", [
 ("Modell genau bestimmen", "Prüfe die vollständige Modellbezeichnung vor dem Kauf einer Hülle oder Schutzfolie."),
 ("Laden abstimmen", "Vergleiche die unterstützten Ladeprotokolle und die Leistung von Smartphone, Netzteil und Kabel."),
 ("Anschlüsse prüfen", "Achte bei Adaptern auf die benötigte Daten- und Videoübertragung sowie die unterstützten Anschlüsse.")], "home-office-organisation"),
 "balkon-moebel-lounge": ("Balkonmöbel auswählen – Maße und Witterung", "Finde passende Balkonmöbel mit einer Checkliste zu Stellfläche, Bewegungsraum und wettergerechter Aufbewahrung.", "Balkonmöbel auswählen", [
 ("Nutzfläche ausmessen", "Miss die freie Fläche und lasse Wege zur Balkontür und zum Geländer frei."),
 ("Material prüfen", "Vergleiche Pflegehinweise und die Eignung für den vorgesehenen Außenbereich."),
 ("Aufbewahrung planen", "Prüfe, ob Möbel zusammenklappbar sind und wo Polster bei Regen oder im Winter trocken lagern können.")], "balkon-garten"),
 "baby-kindersicherheit": ("Kindersicherheit zuhause – Babyphone und Auswahlhilfe", "Orientierung zu Babyphones und Kindersicherheit zuhause. Prüfe Reichweite, Stromversorgung und sichere Platzierung nach Anleitung.", "Kindersicherheit zuhause: Babyphone auswählen", [
 ("Funkverbindung prüfen", "Vergleiche die angegebene Reichweite und mögliche Störungen durch Wände. Prüfe, ob eine WLAN-Verbindung nötig ist."),
 ("Sicher platzieren", "Platziere Gerät und Kabel gemäß Herstelleranleitung außerhalb der Reichweite des Kindes."),
 ("Datenschutz beachten", "Prüfe bei vernetzten Geräten Einstellungen, Updates und den Umgang mit Aufnahmen. Ein Babyphone ersetzt keine angemessene Aufsicht.")], "babywelt"),
}

# Seitenspezifische Suchbegriffe und Suchergebnis-Texte.
KEYWORD_METADATA = {'heissluftfritteuse': ('Heißluftfritteuse Zubehör – Silikonformen & Größe', 'Welches Airfryer-Zubehör passt? Vergleiche Silikonformen, Einsätze und Zubehörsets nach Korbgröße, Material und Reinigung.'), 'kaffeevollautomat-bestseller': ('Kaffeevollautomat kaufen – mit Milchsystem oder ohne?', 'Kaffeevollautomaten nach Getränken, Milchsystem, Platzbedarf und Reinigung auswählen. Die wichtigsten Kriterien für deine Kaufentscheidung.'), 'saugroboter-bestseller': ('Saugroboter auswählen – mit Wischfunktion und Navigation', 'Welche Saugroboter-Funktionen passen zu deinem Zuhause? Achte auf Bodenarten, Navigation, Wischfunktion und Wartung.'), 'home-office-organisation': ('Homeoffice einrichten – Schreibtisch & Stauraum planen', 'Arbeitsplatz zuhause einrichten mit passendem Stauraum, Schreibtischaufsatz und sinnvoller Kabelorganisation. Praktische Auswahlhilfe.'), 'gaming-monitor': ('Gaming-Monitor – Auflösung, Hz und Anschlüsse', 'Gaming-Monitor auswählen mit Blick auf Auflösung, Bildwiederholrate in Hz und Anschlüsse. Prüfe, was zu deinem PC oder deiner Konsole passt.'), 'smart-home': ('Smart Home einrichten – WLAN-Steckdosen & Geräte', 'Smart Home starten mit WLAN-Steckdosen, Lautsprechern und Kameras. Prüfe Kompatibilität, Steuerung und mögliche laufende Kosten.'), 'kuechenorganisation': ('Küchenorganisation – Vorratsdosen & Schubladen ordnen', 'Vorratsdosen und Küchenutensilien sinnvoll organisieren. Plane Schrank- und Schubladenmaße, bevor du neue Behälter auswählst.'), 'mikrowelle-klein': ('Kleine Mikrowelle – Maße, Innenraum & Stellplatz', 'Eine kleine Mikrowelle für wenig Platz auswählen. Vergleiche Außenmaße, Innenraum, Leistung und nötige Lüftungsabstände.'), 'fitness-homegym': ('Homegym-Zubehör – Fitnessbänder & Kettlebells', 'Zubehör fürs Homegym auswählen mit Widerstandsbändern und Kettlebells. Berücksichtige Trainingsziel, Platz und sicheren Untergrund.'), 'handy-zubehoer': ('Handy-Zubehör – USB-C-Ladegeräte, Powerbanks & Hüllen', 'Handy-Zubehör passend zum Smartphone auswählen. Prüfe Ladeleistung, USB-C-Anschlüsse und die Modellkompatibilität von Hüllen.'), 'balkon-moebel-lounge': ('Balkonmöbel – Lounge-Sets für kleine Balkone auswählen', 'Balkonmöbel nach Stellfläche, Material und Witterung auswählen. Achte bei Lounge-Sets auf Maße und Platz zum Bewegen.'), 'baby-kindersicherheit': ('Babyphone mit Kamera – mit oder ohne WLAN?', 'Babyphones mit Kamera vergleichen und WLAN-Optionen, Reichweite, Stromversorgung und Datenschutz bei der Auswahl berücksichtigen.')}

def optimize_page(path, slug, data):
    text = path.read_text(encoding="utf-8")
    title, desc, heading, tips, related = data
    title, desc = KEYWORD_METADATA.get(slug, (title, desc))
    esc = lambda s: html.escape(s, quote=True)
    full_title = esc(title + " | Andreas Stehmann")
    desc = esc(desc)
    text = re.sub(r"<title>.*?</title>", lambda m: "<title>"+full_title+"</title>", text, count=1, flags=re.I|re.S)
    text = re.sub(r'<meta\s+name="description"[^>]*>', lambda m: '<meta name="description" content="'+desc+'">', text, count=1, flags=re.I)
    for prop, val in [("og:title", full_title), ("og:description", desc)]:
        text = re.sub(r'(<meta\s+property="'+prop+r'"\s+content=")[^"]*(")', lambda m: m[1]+val+m[2], text, count=1, flags=re.I)
    text = re.sub(r'(<h1\b[^>]*>).*?(</h1>)', lambda m:m[1]+esc(heading)+m[2], text, count=1, flags=re.I|re.S)
    text = re.sub(r'(<p class="page-header__subtitle">).*?(</p>)', lambda m:m[1]+desc+m[2], text, count=1, flags=re.S)
    guide = '<section class="kaufhilfe-guide" aria-labelledby="kaufhilfe-titel"><div class="container"><p class="kaufhilfe-kicker">Kaufhilfe</p><h2 id="kaufhilfe-titel">Worauf du achten solltest</h2><ul class="kaufhilfe-tipps">'
    guide += "".join("<li><strong>"+esc(t)+"</strong><br>"+esc(b)+"</li>" for t,b in tips)
    guide += '</ul><p><a href="'+PREFIX+related+'/">Verwandte Empfehlungen ansehen</a></p></div></section>'
    text, n = re.subn(r'<section class="kaufhilfe-guide".*?</section>', lambda m:guide, text, count=1, flags=re.S)
    if n != 1:
        if "<main>" not in text:
            raise ValueError(f"Hauptinhalt fehlt: {slug}")
        text = text.replace("<main>", "<main>\n" + guide, 1)
    path.write_text(text, encoding="utf-8")

def add_sharing(path, slug):
    text = path.read_text(encoding="utf-8")
    if "seo-share-section" in text or "</main>" not in text:
        return
    url = BASE + quote(slug, safe="/")
    share = (
        '<section class="kaufhilfe-guide" id="seo-share-section" aria-label="Seite teilen">'
        '<div class="container"><h2>Diese Seite teilen</h2>'
        '<p><a target="_blank" rel="noopener noreferrer" href="https://www.facebook.com/sharer/sharer.php?u='
        + quote(url, safe="") + '">Auf Facebook teilen</a> · '
        '<button type="button" class="seo-copy-link" data-url="' + html.escape(url, quote=True) +
        '">Link für Instagram kopieren</button></p><p class="seo-share-status" role="status"></p></div>'
        '</section><script>document.querySelectorAll(".seo-copy-link").forEach(function(b){'
        'b.addEventListener("click",async function(){var s=document.querySelector(".seo-share-status");'
        'try{await navigator.clipboard.writeText(b.dataset.url);s.textContent="Link kopiert.";}'
        'catch(e){window.prompt("Link zum Kopieren:",b.dataset.url);}});});</script>'
    )
    path.write_text(text.replace("</main>", share + "\n</main>", 1), encoding="utf-8")

def run(root):
    for slug, data in PAGES.items():
        path = root / slug / "index.html"
        if path.is_file():
            optimize_page(path, slug, data)
            add_sharing(path, slug+"/")
    # Ratgeber liegen unter /blog/, die alten /ratgeber/<slug>/-Ziele fehlen.
    listed = set()
    sitemap = root / "sitemap.xml"
    if sitemap.is_file():
        listed = {unquote((n.text or "")[len(BASE):]) for n in ET.parse(sitemap).findall(".//{*}loc") if (n.text or "").startswith(BASE)}
    for path in (root / "blog").glob("*/index.html"):
        slug = path.parent.name
        if "blog/"+slug+"/" not in listed:
            continue
        text = path.read_text(encoding="utf-8")
        text = text.replace(BASE+"ratgeber/"+slug+"/", BASE+"blog/"+slug+"/")
        text = text.replace('href="/ratgeber/"', 'href="'+PREFIX+'blog/"')
        text = text.replace('href="/"', 'href="'+PREFIX+'"')
        path.write_text(text, encoding="utf-8")
    for slug in ("beauty-pflege", "fitness-sport"):
        path = root / slug / "index.html"
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            text = text.replace(BASE+"kaufberatung//", BASE+slug+"/")
            path.write_text(text, encoding="utf-8")
    home = root / "index.html"
    if home.is_file():
        text = home.read_text(encoding="utf-8")
        if (root/"blog"/"index.html").is_file():
            text = text.replace('href="'+PREFIX+'ratgeber/"', 'href="'+PREFIX+'blog/"')
        text = re.sub(r"<title>.*?</title>", "<title>Produktempfehlungen für Zuhause &amp; Alltag | Andreas Stehmann</title>", text, count=1, flags=re.I|re.S)
        text = re.sub(r'<meta\s+name="description"[^>]*>', '<meta name="description" content="Entdecke Kaufhilfen und Produktideen für Küche, Haushalt, Technik und mehr. Vergleiche wichtige Kriterien und finde passende Themen für deinen Alltag.">', text, count=1, flags=re.I)
        if not re.search(r'<link[^>]*rel="canonical"', text, re.I):
            text = text.replace("</head>", '<link rel="canonical" href="'+BASE+'">\n</head>', 1)
        home.write_text(text, encoding="utf-8")
        add_sharing(home, "")
    sitemap = root / "sitemap.xml"
    if sitemap.is_file():
        tree = ET.parse(sitemap)
        urls = []
        for loc in tree.findall(".//{*}loc"):
            url = loc.text or ""
            if not url.startswith(BASE):
                continue
            slug = unquote(url[len(BASE):])
            if slug == "":
                urls.append("")
            elif slug.endswith("/") and (root/slug/"index.html").is_file():
                urls.append(slug)
        for slug in ("wohnen-haushalt","kueche-kochen","technik-gaming","beauty-pflege","baby-familie","fitness-sport","lifestyle-mehr"):
            if (root/"kategorie"/slug/"index.html").is_file():
                urls.append("kategorie/"+slug+"/")
        for slug in ("blog/", "themen/"):
            if (root/slug/"index.html").is_file():
                urls.append(slug)
        lines = ['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        for slug in dict.fromkeys(urls):
            lines.append("  <url><loc>"+html.escape(BASE+quote(slug, safe="/"))+"</loc></url>")
        lines.append("</urlset>")
        sitemap.write_text("\n".join(lines)+"\n", encoding="utf-8")
    from produktkarten_ergaenzen import ergänzen
    ergänzen(root)
    from bildpflege import ergaenzen
    ergaenzen(root)
    from gestaltung import anwenden
    anwenden(root)
    print("SEO-Kaufhilfen und Sitemap aktualisiert.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    run(parser.parse_args().root)
