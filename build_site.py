#!/usr/bin/env python3
"""
Andreas Stehmann Links - Clean Affiliate Site Builder
Modern, Apple-like design with Amazon product images and affiliate links.
Generates static site for GitHub Pages deployment.
"""

import json
import os
import shutil
from pathlib import Path

# Configuration
AFFILIATE_TAG = "balu17051-21"
GA4_ID = "G-YPCSF9BFH2"
DATA_FILE = "/opt/data/andreasstehmann-links/data/niche_products.json"
OUTPUT_DIR = "/opt/data/andreasstehmann-links/output"
ASSETS_DIR = "/opt/data/andreasstehmann-links/assets"

# Category grouping for better navigation
# Slug-safe category names (no emojis, no special chars)
CATEGORIES = {
    "Wohnen & Haushalt": [
        "bad-deko", "bad-organisation", "balkon-garten", "balkon-moebel-lounge",
        "diy", "flue-ordnung-stauraum", "gaeste-willkommen", "garten-balkon-saisonal",
        "garten-helfer", "garten-pflanzen", "haushaltshelfer", "heizung-waerme",
        "herbst-deko", "herbst-winter-deko", "home-office", "home-office-organisation",
        "kuechen-gadgets", "kuechen-organisation-profi", "kuechenmaschine-profi-bestseller",
        "kuechenorganisation", "mikrowelle-klein", "nachhaltige-haushaltsprodukte",
        "pflanzen", "pflanzen-terrarien", "saugroboter-bestseller", "schlaf-topper",
        "schlafen-wohlfuehlzimmer", "schmuck-aufbewahrung", "schneeflocken-deko",
        "schrank-organisation", "waesche-pflege", "wandbeschilderung", "wanddeko",
        "weihnachten-advent", "wohnen-deko", "wohnen-traumumfeld", "wohnwand-design"
    ],
    "Küche & Kochen": [
        "backen-kochen", "esstisch-gaeste", "gesundes-fruehstueck", "kaffee",
        "kaffee-genuss", "kaffeevollautomat-bestseller", "schmoren-genuss",
        "tee-lounge", "tischkultur-elegant"
    ],
    "Beauty & Pflege": [
        "beauty-pflege", "duftkerzen", "haare-styling", "haustier-damen",
        "hundebedarf-damen", "hundehaltung", "katzenbedarf-edel", "kurzhaar-pflege-damen",
        "parfum-damen", "parfum-herren", "spa-beauty-erlebnis", "wellness",
        "wellness-massage-bestseller"
    ],
    "Baby & Familie": [
        "baby-kindersicherheit", "babywelt", "geschenke", "geschenke-fuer-sie",
        "maedchenzimmer-aktuell", "lego", "tattoo-vorrichtungen"
    ],
    "Fitness & Sport": [
        "fitness-apps", "fitness-homegym", "fitness-sport", "fitness-uebung-zuhause",
        "home-workout-damen", "lauf-ausruestung-damen", "outdoor-abenteuer",
        "reiseausruestung-leicht", "yoga-meditation"
    ],
    "Technik & Gaming": [
        "gaming-monitor", "handy-zubehoer", "fotos-kamera", "smart-home",
        "smart-home-bestseller", "smart-home-licht", "smart-home-sicherheit"
    ],
    "Lifestyle & Mehr": [
        "bestseller", "buecher-frauen-ue25", "cocktail-abend", "finanztools",
        "haarkleidung", "kleintiere-arena", "lesezeit", "online-marketing",
        "produktivitaet", "reise-organisation"
    ]
}

# Display names for UI (clean, no emojis for professional look)
CATEGORY_DISPLAY = {
    "Wohnen & Haushalt": "Wohnen & Haushalt",
    "Küche & Kochen": "Küche & Kochen",
    "Beauty & Pflege": "Beauty & Pflege",
    "Baby & Familie": "Baby & Familie",
    "Fitness & Sport": "Fitness & Sport",
    "Technik & Gaming": "Technik & Gaming",
    "Lifestyle & Mehr": "Lifestyle & Mehr"
}

# Slug mapping for URLs - using /kategorie/ prefix to avoid conflicts with niche slugs
CATEGORY_SLUGS = {
    "Wohnen & Haushalt": "themen/kategorie/wohnen-haushalt",
    "Küche & Kochen": "themen/kategorie/kueche-kochen",
    "Beauty & Pflege": "themen/kategorie/beauty-pflege",
    "Baby & Familie": "themen/kategorie/baby-familie",
    "Fitness & Sport": "themen/kategorie/fitness-sport",
    "Technik & Gaming": "themen/kategorie/technik-gaming",
    "Lifestyle & Mehr": "themen/kategorie/lifestyle-mehr"
}

# Category intro content for SEO - unique buying guides per category
CATEGORY_INTRO = {
    "Wohnen & Haushalt": {
        "title": "Wohnen & Haushalt: Alles für dein Zuhause",
        "intro": "Ob Einrichtung, Organisation oder smarte Helfer – in dieser Kategorie findest du kuratierte Empfehlungen für jeden Raum. Von Bad-Organisation über Balkon-Möbel bis hin zu Saugroboter-Bestsellern.",
        "criteria": [
            "Qualität & Langlebigkeit – Produkte, die den Alltag über Jahre meistern",
            "Preis-Leistung – Maximale Funktion für fairen Preis",
            "Design – Passt in moderne Wohnkonzepte",
            "Kundenbewertungen – Nur Produkte mit ≥ 4,0 Sternen",
            "Verfügbarkeit – Ständig lieferbar bei Amazon Prime"
        ],
        "expert_tip": "💡 Profi-Tipp: Investiere in Basics (Matratze, Stauraum, Beleuchtung) langfristig – Deko & Trends günstig saisonal austauschen."
    },
    "Küche & Kochen": {
        "title": "Küche & Kochen: Ausrüstung für Genießer",
        "intro": "Vom morgendlichen Kaffee bis zum Sonntagsbraten – die richtige Küchenausstattung macht den Unterschied. Kaffeevollautomaten, Heißluftfritteusen, Küchenmaschinen, Backzubehör, Tischkultur und mehr.",
        "criteria": [
            "Geschmacksergebnis – Ob Kaffee, Braten oder Brot: Ergebnis zählt",
            "Bedienkomfort – Intuitiv, schnell zu reinigen, wenig Vorwissen nötig",
            "Vielseitigkeit – Ein Gerät, viele Anwendungen (z. B. Heißluftfritteuse = Frittieren, Backen, Dörren)",
            "Platzbedarf – Auch für kleine Küchen geeignet",
            "Marken-Service – Ersatzteile & Support langfristig verfügbar"
        ],
        "expert_tip": "💡 Profi-Tipp: Eine gute Küchenmaschine + Heißluftfritteuse decken 80 % aller Kochbedürfnisse ab – spar dir Spezialgeräte."
    },
    "Beauty & Pflege": {
        "title": "Beauty & Pflege: Wohlfühlen von Kopf bis Fuß",
        "intro": "Hautpflege, Haare, Duft, Wellness – wir kuratieren die besten Produkte für deine tägliche Routine. Parfum, Hairstyling, Massagegeräte und mehr. Fokus auf verträgliche Inhaltsstoffe, echte Ergebnisse und faire Preise.",
        "criteria": [
            "Inhaltsstoffe – Keine bedenklichen Stoffe (Parabene, Mikroplastik, etc.)",
            "Hautverträglichkeit – Auch für empfindliche Haut geeignet",
            "Wirknachweis – Sichtbare Ergebnisse nach 2–4 Wochen",
            "Duft & Sensorik – Angenehm, nicht aufdringlich",
            "Preis pro Anwendung – Fair kalkuliert, nicht überteuert"
        ],
        "expert_tip": "💡 Profi-Tipp: Weniger ist mehr – 3 Basics (Reinigung, Pflege, Sonnenschutz) schlagen 10 Trend-Produkte."
    },
    "Baby & Familie": {
        "title": "Baby & Familie: Sicher & praktisch durch den Alltag",
        "intro": "Eltern wissen: Qualität und Sicherheit stehen an erster Stelle. Kindersicherheit, Babywelt, Geschenke, LEGO, Mädchenzimmer und mehr. Fokus auf Schadstofffreiheit, Normenkonformität (GS, CE) und Eltern-Feedback.",
        "criteria": [
            "Sicherheit – GS/CE-geprüft, schadstofffrei, keine Kleinteile",
            "Altersgerechtigkeit – Klare Altersempfehlung, entwicklungsfördernd",
            "Alltagstauglich – Einfach zu reinigen, robust, langlebig",
            "Eltern-Bewertungen – Echte Erfahrungsberichte aus Foren & Reviews",
            "Preis-Leistung – Familienbudget schonend"
        ],
        "expert_tip": "💡 Profi-Tipp: Kindersicherheit (Steckdosen, Treppengitter, Schranksicherungen) vor Geburt installieren – nachträglich ist stressiger & teurer."
    },
    "Fitness & Sport": {
        "title": "Fitness & Sport: Training, das funktioniert",
        "intro": "Egal ob Homegym, Laufausrüstung, Yoga oder Outdoor-Abenteuer – Equipment, das hält, was es verspricht. Fokus: Platzsparend, vielseitig, motivierend. Keine Geräte, die nach 2 Wochen als Kleiderständer enden.",
        "criteria": [
            "Vielseitigkeit – Mehrere Übungen / Muskelgruppen pro Gerät",
            "Platzbedarf – Klappbar, verstaut, wandmontierbar",
            "Progressionsfähigkeit – Wächst mit deinem Level mit",
            "Motivation – App-Anbindung, Gamification, Community",
            "Verletzungsschutz – Ergonomisch, gelenkschonend"
        ],
        "expert_tip": "💡 Profi-Tipp: Verstellbare Hanteln + Klimmzugstange + Yogamatte = komplettes Ganzkörper-Training auf 1 m² für unter 300 €."
    },
    "Technik & Gaming": {
        "title": "Technik & Gaming: Smarte Geräte für Zuhause & Spiel",
        "intro": "Gaming-Monitore, Smart Home, Handy-Zubehör, Kameras – für Technik-Enthusiasten. Wir filtern Marketing-Hype raus und zeigen dir Produkte mit echter Performance: 144 Hz+ Monitore, Matter-kompatibles Smart Home, Kamera-Zubehör, das Profis nutzen.",
        "criteria": [
            "Performance – Messbare Specs (Hz, Lumen, Watt, Mbit/s), keine Marketing-Begriffe",
            "Kompatibilität – Offene Standards (Matter, USB-C, HDMI 2.1)",
            "Zukunftssicherheit – Updates, erweiterbar, kein Vendor-Lock-in",
            "Preis-Leistung – Performance pro Euro maximiert",
            "Community-Feedback – Reddit, Foren, Langzeit-Tests"
        ],
        "expert_tip": "💡 Profi-Tipp: Smart Home auf Matter/Thread setzen – herstellerunabhängig, lokal steuerbar, funktioniert auch ohne Cloud."
    },
    "Lifestyle & Mehr": {
        "title": "Lifestyle & Mehr: Entdecken, Schenken, Organisieren",
        "intro": "Die Kategorie für alles, das nicht in eine Schublade passt: Bestseller-Überblick, Bücher für Frauen 25+, Cocktail-Abend, Finanz-Tools, Produktivität, Reise-Organisation & mehr. Kuratierte Fundstücke, die den Alltag verschönern oder vereinfachen.",
        "criteria": [
            "Nutzen – Löst ein echtes Problem oder schafft Freude",
            "Originalität – Nicht der 08/15-Standard aus dem Drogeriemarkt",
            "Qualität – Hochwertige Materialien, saubere Verarbeitung",
            "Vielseitigkeit – Mehrere Anlässe / Einsatzzwecke",
            "Geschenk-Tauglichkeit – Schön verpackt, freut fast jeden"
        ],
        "expert_tip": "💡 Profi-Tipp: Finanz-Tools (Budget-Apps, ETF-Sparplan-Rechner) & Produktivitätssysteme (Notion, Obsidian) zahlen sich lebenslang aus – einmal einrichten, dauerhaft profitieren."
    }
}

# Category FAQs for SEO
CATEGORY_FAQS = {
    "Wohnen & Haushalt": [
        {"q": "Welche Basics brauche ich für die erste Wohnung?", "a": "Matratze, Bettwäsche, Handtücher, Grundausstattung Küche (Töpfe, Pfannen, Messer), Stauraum (Kisten, Regale), Beleuchtung (Deckenlampe, Stehlampe), Putzmittel & Werkzeug."},
        {"q": "Wie organisiere ich kleine Räume optimal?", "a": "Vertikal nutzen (Regale bis Decke), Möbel mit Stauraum (Bettkasten, Hocker), Türhaken, Schrank-Organizer, Unterbett-Boxen, magnetische Leisten für Messer/Gewürze."},
        {"q": "Saugroboter – lohnt sich die Investition?", "a": "Ja, bei Hartboden & Teppichflor < 1,5 cm. Spart 2–3 h/Woche. Wichtig: Lidar-Navigation, No-Go-Zonen, App-Steuerung, Selbstentleerung bei Haustieren."},
        {"q": "Welche Pflanzen sind pflegeleicht & luftreinigend?", "a": "Bogenhanf, Efeutute, Einblatt, Gummibaum, Zamioculcas – alle vertragen Schatten, wenig Wasser, filtern Schadstoffe (NASA-Studie)."},
        {"q": "Wie finde ich meinen Einrichtungsstil?", "a": "Pinterest-Boards anlegen, 50 Bilder pinnen → Muster erkennen (Farben, Materialien, Formen). Dann: 1 Hauptstil + 1 Akzentstil = kohärentes Gesamtbild."}
    ],
    "Küche & Kochen": [
        {"q": "Kaffeevollautomat oder Siebträger – was ist besser?", "a": "Vollautomat: Komfort, Milchgetränke, 1-Knopf-Bedienung. Siebträger: Kontrolle, bessere Crema, Lernkurve. Für Einsteiger: Vollautomat ab 400 € (z. B. DeLonghi Magnifica)."},
        {"q": "Heißluftfritteuse – was kann sie wirklich?", "a": "Frittieren mit 90 % weniger Fett, Backen (Brötchen, Pizza), Rösten (Gemüse, Nüsse), Dörren, Aufwärmen. Nicht: Frittieren wie Fritteuse (kein Teigmantel), große Mengen."},
        {"q": "Brauche ich eine Küchenmaschine?", "a": "Wenn du regelmäßig Teig knetest, Sahne schlägst, Gemüse reibst, Hackfleisch wolfst – ja. KitchenAid (Langlebigkeit) oder Bosch MUM (Preis-Leistung)."},
        {"q": "Welche Pfanne für was?", "a": "Gusseisen: Steaks, Braten (Hitze speichern). Edelstahl: Anbraten, Saucen (Deglazieren). Antihaft: Eier, Pfannkuchen, Fisch. Keramik: Fettarm, aber empfindlich."},
        {"q": "Wie bewahre ich Gewürze richtig auf?", "a": "Dunkel, trocken, kühl – nicht überm Herd! Gläser mit Beschriftung, jährlich austauschen (Aroma-Verlust), ganze Gewürze selbst mahlen."}
    ],
    "Beauty & Pflege": [
        {"q": "Welche 3 Produkte braucht jede Hautpflege-Routine?", "a": "1. Mildes Reinigungsgel (morgens/abends), 2. Feuchtigkeitscreme (tagsüber mit LSF 30+, nachts reichhaltiger), 3. Sonnenschutz (täglich, UV-A/UV-B). Alles andere: Optional."},
        {"q": "Retinol – ab wann & wie anwenden?", "a": "Ab Mitte 20 (Prävention) / 30 (Korrektur). Start: 0,3 % 1×/Woche, langsam steigern. Immer abends, danach LSF 50 tagsüber. Schwangerschaft: Kontraindiziert."},
        {"q": "Parfum lange haltbar machen?", "a": "Auf gut durchblutete Stellen (Handgelenke, Hals, hinter Ohren) – nicht reiben! Haut vorher eincremen (Duft bindet an Fette). Kühl, dunkel lagern."},
        {"q": "Haare richtig föhnen ohne Hitzeschaden?", "a": "Hitzeschutzspray Pflicht. Mittlere Stufe, 20 cm Abstand, kühlster Luftzug zum Finish. Ionen-Föhn reduziert Frizz. Nicht nass föhnen – erst handtuchtrocken."},
        {"q": "Natürliche Deos – wirken sie?", "a": "Bei leichtem Schwitzen: Ja (Natron, Zink, ätherische Öle). Bei starkem Schwitzen: Aluminiumchlorid (Antitranspirant) effektiver. Testen: 2 Wochen Umstellungsphase."}
    ],
    "Baby & Familie": [
        {"q": "Was gehört in die Erstausstattung Baby?", "a": "Kleidung (5–6 Bodys, Strampler, Socken), Schlafen (Bett, Matratze, Schlafsäcke), Wickeln (Windeln, Feuchttücher, Wanne), Fahren (Autositz, Kinderwagen), Sicherheit (Steckdosensicherung, Treppengitter)."},
        {"q": "Kindersicherheit – was ist Pflicht?", "a": "Steckdosensicherungen (ab Krabbelalter), Treppengitter (oben & unten), Schrank-/Schubladensicherungen, Herdschutzgitter, Fenstersicherungen, Kabelkanäle. TÜV/GS-Zeichen prüfen."},
        {"q": "Spielzeug – worauf achten?", "a": "Altersangabe beachten (nicht 'ab 3 Jahre' für 1-Jährige), GS/CE-Zeichen, keine Weichmacher (Phtalate), keine Kleinteile, Speichelfest, Holz: FSC, Farben: speichelfest."},
        {"q": "Wie organisiere ich Kinderzimmer dauerhaft?", "a": "Kategorisieren (Bauen, Puppen, Bücher, Fahrzeuge), offene Regale + beschriftete Boxen, Rotation (halbjährlich Spielzeug tauschen), 'Ein rein, ein raus'-Regel bei Neuanschaffungen."},
        {"q": "Geschenke zur Geburt – was wird wirklich genutzt?", "a": "Windel-Abo, Gutscheine (Lieferdienst, Drogerie, Babyschwimmen), hochwertige Decke, Tragetuch, Babyphone, Selbstgekochtes für Eltern. Vermeiden: Kleidung Gr. 50/56 (zu schnell rausgewachsen)."}
    ],
    "Fitness & Sport": [
        {"q": "Homegym – was brauche ich wirklich?", "a": "Verstellbare Hanteln (2–24 kg), Klimmzugstange (Türrahmen), Yogamatte, Widerstandsbänder (Set), optional: Hantelbank, Kettlebell. Kosten: 200–400 € für Komplett-Setup."},
        {"q": "Laufen anfangen – wie & was brauche ich?", "a": "Laufschuh-Analyse (Fachhandel), 3×/Woche 20 Min (Walk/Run-Intervall), Funktionswäsche, Laufuhr/App für Puls & Pace. Regel: Nie Schmerzen, max. 10 % Steigerung/Woche."},
        {"q": "Yoga für Anfänger – Equipment?", "a": "Rutschfeste Matte (4–6 mm), 2 Blöcke, Gurt, bequeme Kleidung. YouTube: 'Yoga with Adriene' (30 Days). 10 Min täglich > 1× 90 Min/Woche."},
        {"q": "Muskelaufbau ohne Geräte möglich?", "a": "Ja – Calisthenics (Liegestütze, Klimmzüge, Dips, Beinheben, Planks). Progression: Wiederholungen ↑, Pausendauer ↓, Hebelarme verlängern (z. B. Liegestütz → Einarmig)."},
        {"q": "Regeneration – was bringt wirklich was?", "a": "Schlaf (7–9 h), Protein (1,6–2 g/kg KG), Magnesium, Foam Rolling, kontrastreiches Duschen, aktive Erholung (Spazieren, Mobility). Supplements: Kreatin (evidenzbasiert), Rest: Nice-to-have."}
    ],
    "Technik & Gaming": [
        {"q": "Gaming-Monitor – worauf achten?", "a": "144 Hz+ (Wettbewerb), 1 ms Reaktionszeit, IPS (Farben) oder VA (Kontrast), FreeSync/G-Sync, 27″ QHD (Sweet Spot), HDR 400+ für HDR-Games. Anschluss: HDMI 2.1 (PS5/Xbox), DP 1.4 (PC)."},
        {"q": "Smart Home Einstieg – welches System?", "a": "Matter/Thread (Apple Home, Google Home, Home Assistant) – herstellerunabhängig. Vermeide: Proprietäre Hubs (nur 1 Marke). Start: Smart Plugs, Lampen, Temperatursensoren."},
        {"q": "Kamera für Einsteiger – Systemkamera oder Kompakt?", "a": "Systemkamera (Wechselobjektiv): Sony A6700, Canon R50, Fuji X-S20 – wächst mit. Kompakt (RX100 VII, ZV-1): Immer dabei, festes Objektiv. Video: 4K 60p, Log-Profil, IBIS wichtig."},
        {"q": "Handy-Zubehör – was lohnt sich?", "a": "MagSafe Powerbank (unterwegs laden), Displayschutz (Glas, nicht Folie), Hülle (Sturzschutz), Bluetooth-Tracker (AirTag/Chipolo), USB-C Hub (Video+Laden+Daten)."},
        {"q": "Matter vs. Zigbee vs. Thread – Unterschied?", "a": "Matter = Anwendungsschicht (Sprache), läuft über Thread (Mesh, batteriebetrieben) oder Wi-Fi/Ethernet (stromversorgt). Zigbee = altes Protokoll, braucht separaten Hub. Zukunft: Matter über Thread."}
    ],
    "Lifestyle & Mehr": [
        {"q": "Bücher für Frauen 25+ – Empfehlungen?", "a": "Fiction: 'Die Mittagsfrau' (Julia Franck), 'Circe' (Madeline Miller), 'Eleanor Oliphant' (Gail Honeyman). Non-Fiction: 'Atomare Gewohnheiten' (Clear), 'Die Psychologie des Geldes' (Housel), 'Untamed' (Doyle)."},
        {"q": "Cocktail-Grundausstattung für Zuhause?", "a": "Shaker (Boston), Barsieb, Messbecher (Jigger), Barlöffel, Eiswürfelform (groß), Gläser (Coupe, Highball, Old Fashioned), Basisspirituosen (Gin, Wodka, Rum, Whisky, Tequila), Vermouth, Bitter, frische Zitrus."},
        {"q": "Finanzen organisieren – erste Schritte?", "a": "1. Haushaltsbuch (App: Finanzguru, YNAB, Excel), 2. Notgroschen (3–6 Monatsausgaben Tagesgeld), 3. ETF-Sparplan (MSCI World, 70 % Aktien / 30 % Anleihen), 4. Versicherungen prüfen (BU, Haftpflicht, Hausrat), 5. Steuererklärung machen."},
        {"q": "Produktivitätssystem – welches passt zu mir?", "a": "Strukturiert: Notion (Datenbanken, Vorlagen). Minimal: Obsidian (Markdown, Verlinkung, lokal). Klassisch: Bullet Journal (analog). Zeitblöcke: Timeblocking + Pomodoro. Wichtig: System < 10 Min/Tag Pflege."},
        {"q": "Reise leicht packen – wie geht das?", "a": "Regel: 1 Woche = 1 Handgepäck. Farbschema (3 Farben, alles kombinierbar), Merino-Wäsche (geruchsneutral, wenig), Packwürfel, Rollen nicht falten, Schuhe: 1 Paar an, 1 Paar im Koffer. Toiletries: Fest (Shampoo, Deo, Zahnpasta)."}
    ]
}

# ============ PHASE 5: CONVERSION STRATEGY DATA ============

# Seasonal worlds - map seasons to relevant niches + curated intro
SEASONAL_WORLDS = {
    "fruehling": {
        "title": "Frühlings-Favoriten",
        "subtitle": "Alles für den Neustart: Balkon, Garten, Frühjahrsputz & Leichtes für die Küche",
        "hero_image": "https://m.media-amazon.com/images/I/B0GX5H49DW._AC_SL500_.jpg",
        "niches": ["balkon-garten", "balkon-moebel-lounge", "garten-helfer", "garten-pflanzen", "gartengerate", "haushaltshelfer", "nachhaltige-haushaltsprodukte", "pflanzen", "kaffee-genuss", "gesundes-fruehstueck"],
        "intro": "Die Tage werden länger, die Temperaturen steigen – Zeit, Balkon & Garten fit für die Saison zu machen, die Wohnung gründlich zu reinigen und leichtere Küche zu genießen. Wir haben die besten Produkte für den Frühlings-Start kuratiert.",
        "highlight": "🌱 Jetzt: Balkonmöbel, Pflanzenerde, Hochdruckreiniger, leichte Sommerküche"
    },
    "sommer": {
        "title": "Sommer-Highlights",
        "subtitle": "Grillen, Kühlen, Outdoor-Spaß, Reise-Gadgets & Sonnenschutz",
        "hero_image": "https://m.media-amazon.com/images/I/B0C81Z7BBM._AC_SL500_.jpg",
        "niches": ["balkon-moebel-lounge", "outdoor-abenteuer", "reiseausruestung-leicht", "kaffee-eeis", "eiswuerfelbereiter", "tragbare-klimaanlage", "ventilatoren", "sonnenschirm", "grill-zubehoer", "picknick-decken"],
        "intro": "Sommerzeit ist Outdoor-Zeit: Grillen mit Freunden, kühle Drinks, entspannte Reisen und erholsame Nächte trotz Hitze. Unsere Sommer-Empfehlungen decken alles ab – vom portablen Klimagerät bis zum perfekten Grill-Zubehör.",
        "highlight": "☀️ Jetzt: Mobile Klimaanlagen, Grill-Equipment, Reise-Organisation, Sonnenschutz"
    },
    "herbst": {
        "title": "Herbst-Essentials",
        "subtitle": "Gemütlich einrichten, Heizen & Lüften, Herbst-Deko, Warme Getränke",
        "hero_image": "https://m.media-amazon.com/images/I/B0H1CMGNHR._AC_SL500_.jpg",
        "niches": ["herbst-deko", "herbst-winter-deko", "heizung-waerme", "kaffee", "kaffee-genuss", "kaffeevollautomat-bestseller", "tee-lounge", "duftkerzen", "wohnen-deko", "schlaf-topper", "bettwaren"],
        "intro": "Draußen wird es kühler, drinnen gemütlicher: Die Herbst-Kollektion bringt Wärme in dein Zuhause – mit smarter Heiztechnik, kuscheliger Deko, perfektem Kaffee & Tee und Produkten für besseren Schlaf in der dunklen Jahreszeit.",
        "highlight": "🍂 Jetzt: Heizlüfter, Kerzen, Kaffeevollautomaten, Topper, Herbst-Deko"
    },
    "weihnachten": {
        "title": "Weihnachts-Welt",
        "subtitle": "Geschenkideen, Festtags-Deko, Menü-Helfer, Adventskalender & Last-Minute-Retter",
        "hero_image": "https://m.media-amazon.com/images/I/B0BD43SMHD._AC_SL500_.jpg",
        "niches": ["weihnachten-advent", "geschenke", "geschenke-fuer-sie", "geschenke-fuer-ihn", "cocktail-abend", "esstisch-gaeste", "tischkultur-elegant", "backen-kochen", "schmoren-genuss", "bestseller", "buecher-frauen-ue25", "lego", "parfum-damen", "parfum-herren", "wellness", "spa-beauty-erlebnis"],
        "intro": "Die schönste Zeit des Jahres verdient die besten Produkte: Ob Geschenke für sie/ihn/kinder, festliche Tafel, Adventskalender-Füllung oder das perfekte Weihnachtsmenü – unsere Weihnachts-Welt hat alles, was das Fest stressfrei und schön macht.",
        "highlight": "🎄 Jetzt: Geschenk-Guides, Deko, Menü-Helfer, Last-Minute-Prime-Lieferung"
    }
}

# Gift guides by occasion
GIFT_GUIDES = {
    "geburtstag": {
        "title": "Geschenke zum Geburtstag",
        "subtitle": "Persönlich, nützlich & garantiert gut ankommend – sortiert nach Interessen",
        "hero_image": "https://m.media-amazon.com/images/I/B0D2HYVDF7._AC_SL500_.jpg",
        "categories": {
            "Für Genießer": ["kaffee-genuss", "tee-lounge", "cocktail-abend", "schmoren-genuss", "wein-zubehoer"],
            "Für Technik-Fans": ["gaming-monitor", "handy-zubehoer", "smart-home", "fotos-kamera", "smart-home-bestseller"],
            "Für Zuhause": ["wohnen-deko", "duftkerzen", "spa-beauty-erlebnis", "wellness-massage-bestseller", "bettwaren"],
            "Für Kreative": ["diy", "backen-kochen", "kuechen-gadgets", "buecher-frauen-ue25", "lego"],
            "Für Aktive": ["fitness-homegym", "lauf-ausruestung-damen", "outdoor-abenteuer", "yoga-meditation", "reiseausruestung-leicht"]
        }
    },
    "weihnachten": {
        "title": "Weihnachts-Geschenke",
        "subtitle": "Vom kleinen Wichtel-Geschenk bis zum Hauptgeschenk – kuratiert für jeden Budget",
        "hero_image": "https://m.media-amazon.com/images/I/B0BD43SMHD._AC_SL500_.jpg",
        "categories": {
            "Unter 20 €": ["duftkerzen", "badezusatz", "kuche-gadgets-klein", "buecher-frauen-ue25", "pflanzen"],
            "20–50 €": ["kaffee-genuss", "cocktail-abend", "handy-zubehoer", "spa-beauty-erlebnis", "wohn-deko-klein"],
            "50–100 €": ["kaffeevollautomat-bestseller", "smart-home-licht", "fotos-kamera-zubehoer", "wellness-massage-bestseller", "lego-sets"],
            "100–200 €": ["saugroboter-bestseller", "heissluftfritteuse-profi", "gaming-monitor", "parfum-damen", "parfum-herren"],
            "Über 200 €": ["kaffeevollautomat-premium", "saugroboter-premium", "smart-home-komplett", "fitness-homegym-premium", "reiseausruestung-premium"]
        }
    },
    "muttertag": {
        "title": "Muttertags-Geschenke",
        "subtitle": "Danke sagen mit Produkten, die Mamas Alltag verschönern & entlasten",
        "hero_image": "https://m.media-amazon.com/images/I/B0GX5H49DW._AC_SL500_.jpg",
        "categories": {
            "Entspannung & Wellness": ["spa-beauty-erlebnis", "wellness-massage-bestseller", "duftkerzen", "badezusatz", "haare-styling"],
            "Küche & Genuss": ["kaffeevollautomat-bestseller", "kaffee-genuss", "tee-lounge", "backen-kochen", "kuechen-gadgets"],
            "Zuhause & Deko": ["wohnen-deko", "pflanzen", "blumen-vasen", "duftkerzen", "bettwaren"],
            "Praktisch & Zeit sparend": ["saugroboter-bestseller", "haushaltshelfer", "kuechenorganisation", "smart-home-licht"]
        }
    },
    "vatertag": {
        "title": "Vatertags-Geschenke",
        "subtitle": "Tools, Gadgets & Genuss für Papas, die Qualität schätzen",
        "hero_image": "https://m.media-amazon.com/images/I/B0C81Z7BBM._AC_SL500_.jpg",
        "categories": {
            "Technik & Smart Home": ["smart-home", "smart-home-bestseller", "smart-home-sicherheit", "handy-zubehoer", "fotos-kamera"],
            "Werkzeug & DIY": ["diy", "akku-schrauber", "werkzeug-koffer", "messwerkzeuge", "werkbank"],
            "Grillen & Genuss": ["grill-zubehoer", "schmoren-genuss", "whisky-steine", "cocktail-abend", "kaffee-genuss"],
            "Outdoor & Sport": ["outdoor-abenteuer", "lauf-ausruestung-damen", "fitness-homegym", "reiseausruestung-leicht", "camping-ausruestung"]
        }
    },
    "einweihung": {
        "title": "Einweihungs-Geschenke",
        "subtitle": "Praktisch, stilvoll & fürs neue Zuhause gemacht",
        "hero_image": "https://m.media-amazon.com/images/I/B0H1CMGNHR._AC_SL500_.jpg",
        "categories": {
            "Küchen-Basics": ["kuechenmaschine-profi-bestseller", "backen-kochen", "kaffee", "esstisch-gaeste", "tischkultur-elegant"],
            "Wohnen & Organisation": ["flue-ordnung-stauraum", "schrank-organisation", "kuechenorganisation", "wohnen-traumumfeld", "wanddeko"],
            "Smart Home Start": ["smart-home-licht", "smart-home-sicherheit", "saugroboter-bestseller", "smart-home-bestseller"],
            "Gemütlichkeit": ["duftkerzen", "wohnen-deko", "bettwaren", "schlaf-topper", "pflanzen"]
        }
    },
    "geburt": {
        "title": "Geschenke zur Geburt",
        "subtitle": "Was frischgebackene Eltern wirklich brauchen (und was nicht)",
        "hero_image": "https://m.media-amazon.com/images/I/B0D2HYVDF7._AC_SL500_.jpg",
        "categories": {
            "Fürs Baby": ["babywelt", "baby-kindersicherheit", "maedchenzimmer-aktuell", "babyphone", "krabbeldecke"],
            "Für die Eltern": ["kaffeevollautomat-bestseller", "saugroboter-bestseller", "lieferdienst-gutschein", "wellness-massage-bestseller", "schlaf-topper"],
            "Praktisch & Langlebig": ["windel-eimer", "flaschenwaermer", "stilleinlagen", "tragehilfe", "babyphone"]
        }
    }
}

# Situational lists - problem/solution focused
SITUATIONAL_LISTS = {
    "erste-wohnung": {
        "title": "Erste Wohnung: Die komplette Checkliste",
        "subtitle": "Von null auf eingerichtet – die Essentials, die wirklich gebraucht werden",
        "hero_image": "https://m.media-amazon.com/images/I/B0H1CMGNHR._AC_SL500_.jpg",
        "sections": [
            {"name": "Schlafen & Bad", "niches": ["schlafen-wohlfuehlzimmer", "bettwaren", "bad-organisation", "handtuch-sets", "badematten"]},
            {"name": "Küche Basics", "niches": ["backen-kochen", "kaffee", "esstisch-gaeste", "tischkultur-elegant", "kuechenorganisation"]},
            {"name": "Wohnen & Stauraum", "niches": ["flue-ordnung-stauraum", "schrank-organisation", "wohnen-deko", "wanddeko", "pflanzen"]},
            {"name": "Technik & Haushalt", "niches": ["saugroboter-bestseller", "waschmaschine-zubehoer", "buegelstation", "staubsauger", "smart-home-licht"]},
            {"name": "Werkzeug & Notfall", "niches": ["diy", "werkzeug-koffer", "erste-hilfe", "rauchmelder", "treppengitter"]}
        ],
        "budget_tip": "💡 Budget-Hack: Basics (Matratze, Herd, Kühlschrank) neu kaufen – Deko, Kleingeräte & Möbel gebraucht/Second-Hand."
    },
    "home-office-setup": {
        "title": "Home-Office perfekt einrichten",
        "subtitle": "Produktiv, ergonomisch & schön – alles für deinen Arbeitsplatz zuhause",
        "hero_image": "https://m.media-amazon.com/images/I/B0C81Z7BBM._AC_SL500_.jpg",
        "sections": [
            {"name": "Ergonomie", "niches": ["home-office", "ergonomischer-stuhl", "hoehenverstellbarer-tisch", "monitor-arm", "tastatur-maus-ergonomisch"]},
            {"name": "Technik", "niches": ["gaming-monitor", "docking-station", "webcam-4k", "mikrofon", "kopfhoerer-anc"]},
            {"name": "Organisation", "niches": ["home-office-organisation", "ablage-systeme", "kabelmanagement", "whiteboard", "notizblock"]},
            {"name": "Atmosphäre", "niches": ["pflanzen", "raumduft", "beleuchtung-smart", "duftkerzen", "wohnen-deko"]},
            {"name": "Gesundheit", "niches": ["steh-sitz-tisch", "fussstuetze", "bildschirmbrille", "luftbefeuchter", "bewegungs-reminder"]}
        ],
        "budget_tip": "💡 Budget-Hack: Guter Stuhl (300–500 €) + Monitor-Arm (50 €) + Kabelmanagement (20 €) = 80 % Ergonomie für unter 600 €."
    },
    "baby-kommt": {
        "title": "Baby kommt: Was wirklich in die Kliniktasche & ins Kinderzimmer gehört",
        "subtitle": "Stressfrei vorbereitet – die Essentials ohne Überflüssiges",
        "hero_image": "https://m.media-amazon.com/images/I/B0D2HYVDF7._AC_SL500_.jpg",
        "sections": [
            {"name": "Kliniktasche (Mama)", "niches": ["still-bh", "wochenbett-unterwaesche", "stillkissen", "bademantel", "snacks"]},
            {"name": "Kliniktasche (Baby)", "niches": ["bodys-neugeboren", "strampler", "muetze", "socken", "decke", "autositz"]},
            {"name": "Kinderzimmer", "niches": ["babybett", "matratze", "wickelkommode", "babyphone", "raumthermometer", "nachtlicht"]},
            {"name": "Unterwegs", "niches": ["kinderwagen", "tragetuch", "wickeltasche", "flaschenwaermer-unterwegs", "reisebett"]},
            {"name": "Sicherheit & Pflege", "niches": ["baby-kindersicherheit", "fieberthermometer", "nasensauger", "wundschutzcreme", "badewanne"]}
        ],
        "budget_tip": "💡 Budget-Hack: Kinderwagen & Babybett gebraucht (sehr kurz genutzt), Windeln & Feuchttücher im Abo, Kleidung Gr. 56/62 – Gr. 50/56 oft unnötig."
    },
    "umzug": {
        "title": "Umzug: Packen, Organisieren, Einrichten – der Masterplan",
        "subtitle": "Stressfrei umziehen mit System – von Kartons bis zur neuen Adresse",
        "hero_image": "https://m.media-amazon.com/images/I/B0H1CMGNHR._AC_SL500_.jpg",
        "sections": [
            {"name": "Verpacken & Schützen", "niches": ["umzugskartons", "luftpolsterfolie", "packpapier", "klebeband", "stretchfolie", "matratzenhuelle"]},
            {"name": "Organisation & Labeling", "niches": ["etiketten-drucker", "marker", "farbkodierung", "inventar-liste", "wichtige-dokumente"]},
            {"name": "Transport & Helfer", "niches": ["sackkarre", "tragegurte", "spanngurte", "transporter-mieten", "umzugshelfer"]},
            {"name": "Neue Wohnung vorbereiten", "niches": ["putzmittel-set", "grundreinigung", "zaehlerstand-foto", "uebergabe-protokoll", "nachsendeauftrag"]},
            {"name": "Erste Tage Essentials", "niches": ["werkzeug-koffer", "lampe", "verlaengerungskabel", "klopapier", "handtuecher", "kaffee"]}
        ],
        "budget_tip": "💡 Budget-Hack: Kartons kostenlos bei Supermärkten/Apotheken, Umzugshelfer über Freunde + Pizza/Beer, Transporter Mo-Do 50 % günstiger als Wochenende."
    },
    "haustier-einzug": {
        "title": "Haustier zieht ein: Hund/Katze/Kleintier – die Erstausstattung",
        "subtitle": "Alles für den perfekten Start – artgerecht, sicher & praktisch",
        "hero_image": "https://m.media-amazon.com/images/I/B0D2HYVDF7._AC_SL500_.jpg",
        "sections": [
            {"name": "Hund: Basics", "niches": ["hundebett", "fressnapf", "leinen-halsband", "spielzeug", "pflege", "transportbox"]},
            {"name": "Katze: Basics", "niches": ["kratzbaum", "katzenklo", "streu", "fressnapf", "spielzeug", "transportbox", "katzensicherheit"]},
            {"name": "Kleintier: Basics", "niches": ["kaefig-gehege", "einstreu", "futter", "traenke", "versteck", "auslauf"]},
            {"name": "Tierarzt & Gesundheit", "niches": ["fieberthermometer-tier", "zeckenhaken", "entwurmung", "impfpass", "notfall-apotheke"]},
            {"name": "Reinigung & Hygiene", "niches": ["haarentferner", "geruchsbeseitiger", "waschmaschine-hundefreundlich", "bodenschutz", "fusselrolle"]}
        ],
        "budget_tip": "💡 Budget-Hack: Kratzbaum & Hundebett oft gebraucht top Zustand, Futter & Streu im Abo 10–15 % günstiger, Tierarzt-Kosten: OP-Versicherung prüfen."
    }
}

# Newsletter integration config
NEWSLETTER_CONFIG = {
    "provider": "mailerlite",
    "form_action": "https://forms.mailerlite.com/f/your-form-id",
    "inline_form_action": "https://forms.mailerlite.com/f/your-inline-form-id",
    "lead_magnets": {
        "checklist-erste-wohnung": "Checkliste: Erste Wohnung einrichten (PDF)",
        "guide-smart-home": "Smart Home Einsteiger-Guide (PDF)",
        "geschenk-finder": "Geschenk-Finder: Das richtige Geschenk in 2 Min (Interaktiv)",
        "deal-alert": "Tägliche Top-Deals per E-Mail (nur echte Schnäppchen)"
    },
    "segments": ["deals", "guides", "seasonal", "new-niches"]
}

# Niche display names (German)
NICHE_NAMES = {
    "baby-kindersicherheit": "Baby Kindersicherheit",
    "babywelt": "Babywelt",
    "backen-kochen": "Backen & Kochen",
    "bad-deko": "Bad Deko",
    "bad-organisation": "Bad Organisation",
    "balkon-garten": "Balkon & Garten",
    "balkon-moebel-lounge": "Balkon Möbel & Lounge",
    "beauty-pflege": "Beauty & Pflege",
    "bestseller": "Bestseller",
    "buecher-frauen-ue25": "Bücher für Frauen 25+",
    "cocktail-abend": "Cocktail Abend",
    "diy": "DIY & Heimwerken",
    "duftkerzen": "Duftkerzen",
    "esstisch-gaeste": "Esstisch & Gäste",
    "finanztools": "Finanz Tools",
    "fitness-apps": "Fitness Apps",
    "fitness-homegym": "Fitness Homegym",
    "fitness-sport": "Fitness & Sport",
    "fitness-uebung-zuhause": "Fitness Übung Zuhause",
    "flue-ordnung-stauraum": "Flur Ordnung & Stauraum",
    "fotos-kamera": "Fotos & Kamera",
    "gaeste-willkommen": "Gäste Willkommen",
    "gaming-monitor": "Gaming Monitor",
    "garten-balkon-saisonal": "Garten & Balkon Saisonal",
    "garten-helfer": "Garten Helfer",
    "garten-pflanzen": "Garten Pflanzen",
    "geschenke": "Geschenke",
    "geschenke-fuer-sie": "Geschenke für Sie",
    "gesundes-fruehstueck": "Gesundes Frühstück",
    "haare-styling": "Haare & Styling",
    "handy-zubehoer": "Handy Zubehör",
    "haushaltshelfer": "Haushaltshelfer",
    "hauskleidung": "Hauskleidung",
    "haustier-damen": "Haustier (Damen)",
    "heissluftfritteuse": "Heißluftfritteuse",
    "heissluftfritteuse-profi": "Heißluftfritteuse Profi",
    "heizung-waerme": "Heizung & Wärme",
    "herbst-deko": "Herbst Deko",
    "herbst-winter-deko": "Herbst & Winter Deko",
    "home-office": "Home Office",
    "home-office-organisation": "Home Office Organisation",
    "home-workout-damen": "Home Workout Damen",
    "hundebedarf-damen": "Hundebedarf Damen",
    "hundehaltung": "Hundehaltung",
    "kaffee": "Kaffee",
    "kaffee-genuss": "Kaffee Genuss",
    "kaffeevollautomat-bestseller": "Kaffeevollautomat Bestseller",
    "katzenbedarf-edel": "Katzenbedarf Edel",
    "kleintiere-arena": "Kleintiere Arena",
    "kuechen-gadgets": "Küchen Gadgets",
    "kuechen-organisation-profi": "Küchen Organisation Profi",
    "kuechenmaschine-profi-bestseller": "Küchenmaschine Profi Bestseller",
    "kuechenorganisation": "Küchenorganisation",
    "kurzhaar-pflege-damen": "Kurzhaar Pflege Damen",
    "lauf-ausruestung-damen": "Lauf Ausrüstung Damen",
    "lego": "LEGO",
    "lesezeit": "Lesezeit",
    "maedchenzimmer-aktuell": "Mädchenzimmer Aktuell",
    "mikrowelle-klein": "Mikrowelle Klein",
    "nachhaltige-haushaltsprodukte": "Nachhaltige Haushaltsprodukte",
    "online-marketing": "Online Marketing",
    "outdoor-abenteuer": "Outdoor Abenteuer",
    "parfum-damen": "Parfum Damen",
    "parfum-herren": "Parfum Herren",
    "pflanzen": "Pflanzen",
    "pflanzen-terrarien": "Pflanzen & Terrarien",
    "produktivitaet": "Produktivität",
    "reise-organisation": "Reise Organisation",
    "reiseausruestung-leicht": "Reiseausrüstung Leicht",
    "saugroboter-bestseller": "Saugroboter Bestseller",
    "schlaf-topper": "Schlaf Topper",
    "schlafen-wohlfuehlzimmer": "Schlafen & Wohlfühlzimmer",
    "schmoren-genuss": "Schmoren & Genuss",
    "schmuck-aufbewahrung": "Schmuck Aufbewahrung",
    "schneeflocken-deko": "Schneeflocken Deko",
    "schrank-organisation": "Schrank Organisation",
    "smart-home": "Smart Home",
    "smart-home-bestseller": "Smart Home Bestseller",
    "smart-home-licht": "Smart Home Licht",
    "smart-home-sicherheit": "Smart Home Sicherheit",
    "spa-beauty-erlebnis": "Spa Beauty Erlebnis",
    "tattoo-vorrichtungen": "Tattoo Vorrichtungen",
    "tee-lounge": "Tee Lounge",
    "tischkultur-elegant": "Tischkultur Elegant",
    "waesche-pflege": "Wäsche Pflege",
    "wandbeschilderung": "Wandbeschilderung",
    "wanddeko": "Wanddeko",
    "weihnachten-advent": "Weihnachten & Advent",
    "wellness": "Wellness",
    "wellness-massage-bestseller": "Wellness Massage Bestseller",
    "wohnen-deko": "Wohnen & Deko",
    "wohnen-traumumfeld": "Wohnen Traumumfeld",
    "wohnwand-design": "Wohnwand Design",
    "yoga-meditation": "Yoga & Meditation"
}

def load_products():
    """Load product data from JSON file."""
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    # TZ80003A is cleaning/descaling accessory for compatible bean-to-cup
    # machines, not a Moka pot. Guard against stale imported product data.
    # Do not exclude the ASIN from other, suitable niches.
    if isinstance(data.get('kaffee-genuss'), list):
        data['kaffee-genuss'] = [
            p for p in data['kaffee-genuss']
            if not (isinstance(p, dict) and p.get('asin') == 'B09T38YNCZ')
        ]
    return data

def get_amazon_image_url(asin):
    """Generate Amazon CDN high-res image URL."""
    return f"https://m.media-amazon.com/images/I/{asin}._AC_SL1500_.jpg"

def get_affiliate_link(asin):
    """Generate Amazon affiliate link with tag."""
    return f"https://www.amazon.de/dp/{asin}?tag={AFFILIATE_TAG}&linkCode=ogi&th=1&psc=1"

# ============================================================
# JSON-LD Structured Data Generators
# ============================================================

def generate_breadcrumb_schema(breadcrumb_items):
    """Generate BreadcrumbList JSON-LD."""
    item_list = []
    for i, (name, url) in enumerate(breadcrumb_items, 1):
        item_list.append({
            "@type": "ListItem",
            "position": i,
            "name": name,
            "item": url
        })
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": item_list
    }

def generate_product_schema(product, index, niche_slug, affiliate_url, img_url):
    """Generate Product JSON-LD for a single product."""
    asin = product.get('asin', '')
    name = product.get('name', 'Produkt')
    price = product.get('price', '').replace(',', '.')
    
    # Clean price for schema
    try:
        price_val = float(price)
    except:
        price_val = 0.0
    
    return {
        "@type": "Product",
        "position": index + 1,
        "name": name,
        "description": f"{name} - Aktueller Preis: {product.get('price', '')} €",
        "sku": asin,
        "gtin13": "",
        "mpn": asin,
        "brand": {
            "@type": "Brand",
            "name": "Amazon"
        },
        "image": img_url,
        "url": affiliate_url,
        "offers": {
            "@type": "AggregateOffer",
            "priceCurrency": "EUR",
            "lowPrice": price_val,
            "highPrice": price_val,
            "availability": "https://schema.org/InStock",
            "seller": {
                "@type": "Organization",
                "name": "Amazon.de"
            },
            "url": affiliate_url
        },
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "4.2",
            "reviewCount": "100",
            "bestRating": "5",
            "worstRating": "1"
        }
    }

def generate_itemlist_schema(products, niche_slug):
    """Generate ItemList with Product items for the niche grid."""
    item_list = []
    for i, product in enumerate(products[:12]):
        asin = product.get('asin', '')
        affiliate_url = get_affiliate_link(asin)
        img_url = get_amazon_image_url(asin)
        item_list.append(generate_product_schema(product, i, niche_slug, affiliate_url, img_url))
    
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "itemListElement": item_list
    }

def generate_faq_schema(niche_slug):
    """Generate FAQPage JSON-LD for niche-specific FAQs."""
    faq_data = NICHE_FAQS.get(niche_slug, GENERIC_FAQS)
    main_entity = []
    for q, a in faq_data:
        main_entity.append({
            "@type": "Question",
            "name": q,
            "acceptedAnswer": {
                "@type": "Answer",
                "text": a
            }
        })
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": main_entity
    }

def generate_website_schema():
    """Generate WebSite JSON-LD for homepage."""
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "Andreas Stehmann Links",
        "url": "https://balu1705.github.io/andreasstehmann-links/",
        "potentialAction": {
            "@type": "SearchAction",
            "target": {
                "@type": "EntryPoint",
                "urlTemplate": "https://balu1705.github.io/andreasstehmann-links/?s={search_term_string}"
            },
            "query-input": "required name=search_term_string"
        }
    }

def generate_organization_schema():
    """Generate Organization JSON-LD."""
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Andreas Stehmann Links",
        "url": "https://balu1705.github.io/andreasstehmann-links/",
        "logo": "https://balu1705.github.io/andreasstehmann-links/assets/logo.png",
        "sameAs": [
            "https://github.com/balu1705"
        ]
    }

# ============================================================
# Niche-Specific Content (Buying Guides + FAQs)
# ============================================================

NICHE_BUYING_GUIDES = {
    "smart-home": {
        "intro": "Smart Home Geräte vernetzen dein Zuhause intelligent: Beleuchtung, Heizung, Sicherheit und Unterhaltung lassen sich per App oder Sprachsteuerung bedienen. Wir zeigen dir die besten Einsteiger-Sets, kompatiblen Systeme (Matter, Zigbee, HomeKit) und Geräte mit gutem Preis-Leistungs-Verhältnis.",
        "criteria": ["Kompatibilität (Matter, Zigbee, HomeKit, Alexa)", "Einfache Einrichtung per App", "Datenschutz & lokale Steuerung", "Erweiterbarkeit", "Preis-Leistung"],
        "tip": "Starte mit einem Hub (z. B. Home Assistant, Apple HomePod, Amazon Echo) und füge schrittweise Geräte hinzu. Achte auf Matter-Zertifizierung für zukunftssichere Kompatibilität."
    },
    "bestseller": {
        "intro": "Die Amazon Bestseller-Liste zeigt, was Kunden aktuell am häufigsten kaufen und gut bewerten. Wir filtern die Top-Produkte nach echten Kundenbewertungen (≥ 4 Sterne, ≥ 50 Reviews) und Preis-Stabilität – damit du keine Fehlkäufe machst.",
        "criteria": ["Mindestens 4,0 Sterne", "Mindestens 50 Bewertungen", "Stabile Preishistorie", "Lieferbarkeit", "Relevanz für deutsche Haushalte"],
        "tip": "Bestseller sind oft Einstiegsmodelle. Für höhere Ansprüche prüfe unsere spezialisierten Nischen (z. B. 'Smart Home Bestseller', 'Kaffeevollautomat Bestseller')."
    },
    "geschenke": {
        "intro": "Das perfekte Geschenk zu finden ist schwer. Wir kuratieren Geschenkideen für jeden Anlass: Geburtstage, Weihnachten, Einweihungen, Jubiläen. Fokus auf Produkte mit hoher Bewertung, schöner Verpackung und breiter Zielgruppen-Appeal.",
        "criteria": ["Universelle Beliebtheit", "Gute Verpackung / Unboxing-Erlebnis", "Preisspanne 15–100 €", "Positive Bewertungen", "Schnelle Lieferbarkeit"],
        "tip": "Personalisierte Geschenke (Gravur, Fotobuch) kommen oft besser an als teure Standard-Produkte. Für Technik-Fans: Zubehör zu Geräten, die sie schon haben."
    },
    "backen-kochen": {
        "intro": "Gute Küchengeräte machen Kochen und Backen effizienter und schmackhafter. Wir vergleichen Küchenmaschinen, Mixer, Luftfritteusen und Spezialgeräte nach Leistung, Zubehör, Reinigungsfreundlichkeit und Langlebigkeit.",
        "criteria": ["Motorleistung & Drehmoment", "Schüsselvolumen", "Zubehörumfang (Rührbesen, Knethaken, Fleischwolf)", "Spülmaschinenfest", "Geräuschpegel", "Garantie"],
        "tip": "Für Hobbybäcker: Mindestens 1000W und 4,5L Schüssel. Für Familien: 3-in-1 Geräte (Mixer, Küchenmaschine, Entsafter) sparen Platz und Geld."
    },
    "baby-kindersicherheit": {
        "intro": "Kindersicherheit hat oberste Priorität. Wir listen geprüfte Babyphones, Treppenschutzgitter, Steckdosensicherungen und Kantenschutz – alle mit hoher Bewertung, einfacher Montage und ohne Schadstoffe.",
        "criteria": ["GS-/TÜV-Siegel", "Ohne BPA/Phthalate", "Einfache Montage (kein Bohren)", "Reichweite & Akkulaufzeit (Babyphone)", "Verstellbarkeit (Gitter)"],
        "tip": "Babyphones ohne WLAN (DECT/FHSS) sind strahlungsärmer und abhörsicherer. Für Mietwohnungen: Klemmgitter ohne Bohren."
    },
    "kaffee": {
        "intro": "Guter Kaffee beginnt bei der Maschine. Wir vergleichen Kaffeevollautomaten, Siebträger, French Press, AeroPress und Filtermaschinen nach Brühqualität, Reinigung, Bohnenfrische-System und Preis pro Tasse.",
        "criteria": ["Brühdruck (9+ Bar für Espresso)", "Mahlwerk (Keramik vs. Stahl)", "Brühgruppe entnehmbar", "Wassertank & Bohnenbehälter Größe", "Reinigungsprogramme", "Preis pro Tasse (Bohnen)"],
        "tip": "Vollautomaten ab 300 € liefern solide Espresso-Qualität. Für Enthusiasten: Siebträger + separate Mühle = beste Kontrolle."
    },
    "heissluftfritteuse": {
        "intro": "Heißluftfritteusen (Airfryer) frittieren mit bis zu 90 % weniger Fett. Wir vergleichen Kapazität, Programme, Reinigung (spülmaschinenfest), Garergebnis (Knusprigkeit) und Lautstärke.",
        "criteria": ["Kapazität (L) / Portionen", "Temperaturbereich (80–230 °C)", "Voreingestellte Programme", "Spülmaschinenfester Korb", "Aufheizzeit", "Fenster zur Sichtkontrolle"],
        "tip": "Für 2–3 Personen: 4–5 L. Für Familien: 6–8 L oder Dual-Basket (zwei Gerichte gleichzeitig)."
    },
    "saugroboter-bestseller": {
        "intro": "Saugroboter nehmen dir die Bodenreinigung ab. Wir vergleichen Navigation (Laser vs. Kamera), Saugkraft (Pa), Wischfunktion, App-Steuerung, Kartenerstellung und Hinderniserkennung.",
        "criteria": ["Navigation (LiDAR/ToF > Kamera > Zufall)", "Saugkraft (Pa)", "Wischfunktion (Wassertank, Vibration)", "App: No-Go-Zonen, Zeitpläne", "Teppicherkennung", "Akku-Laufzeit"],
        "tip": "Ab 250 € bekommst du LiDAR-Navigation. Für Haustiere: Anti-Haar-Verhedderung + starke Saugkraft (> 4000 Pa)."
    },
    "fitness-homegym": {
        "intro": "Ein Home Gym spart Zeit und Studio-Gebühren. Wir listen Hanteln, Bänke, Racks, Kabelzüge und Cardio-Geräte – platzsparend, erweiterbar und fürProgressive Overload geeignet.",
        "criteria": ["Platzbedarf (aufgeklappt/geklappt)", "Max. Belastbarkeit", "Verstellbarkeit (Bank: flach/schräg/negativ)", "Hantel-Aufnahme (30/50 mm)", "Bodenbelag-Schutz"],
        "tip": "Starte mit verstellbarer Hantelbank + Kurzhantel-Set (30 mm). Erweitere später um Power Rack + Langhantel."
    },
    "wohnen-deko": {
        "intro": "Wohnaccessoires machen aus einem Haus ein Zuhause. Wir kuratieren Vasen, Kissen, Decken, Wandbilder, Spiegel und Beleuchtung – zeitlos, kombinierbar und in guter Verarbeitung.",
        "criteria": ["Materialqualität (Keramik, Holz, Textil)", "Farbneutralität / Kombinierbarkeit", "Verarbeitung (keine Klebereste, saubere Nähte)", "Größenangaben prüfen", "Pflegeleichtigkeit"],
        "tip": "Setze auf 3er-Gruppen (Vasen, Kerzen) in verschiedenen Höhen. Spiegel gegenüber Fenster vergrößern Räume optisch."
    },
    "garten-balkon-saisonal": {
        "intro": "Balkon & Garten saisonal bepflanzen: Wir listen wetterfeste Möbel, Pflanzgefäße, Bewässerung, Sichtschutz und Deko – für sonnige, schattige und windige Standorte.",
        "criteria": ["Wetterfest (UV-beständig, rostfrei)", "Platzbedarf (klappbar, stapelbar)", "Entwässerung (Pflanzgefäße)", "Pflegeaufwand", "Sichtschutz-Höhe"],
        "tip": "Hochbeete & Pflanzsäcke für Gemüse auf Balkon. Solarleuchten = kein Kabelverlegen. Möbel: Aluminium/Teak > Kunststoff (Langlebigkeit)."
    }
}

# Generic fallback for niches without specific guide
GENERIC_BUYING_GUIDE = {
    "intro": "Wir haben die besten Produkte in dieser Kategorie für dich recherchiert – basierend auf Kundenbewertungen, Preis-Leistung und Verfügbarkeit. Alle Empfehlungen werden wöchentlich auf aktuelle Preise und Lieferbarkeit geprüft.",
    "criteria": ["Kundenbewertung ≥ 4,0 Sterne", "Mindestens 50 Bewertungen", "Gutes Preis-Leistungs-Verhältnis", "Aktuelle Lieferbarkeit", "Relevanz für deutsche Haushalte"],
    "tip": "Vergleiche die Top 3 Produkte nebeneinander – oft liegt der Unterschied im Detail (Zubehör, Garantie, Folgekosten)."
}

NICHE_FAQS = {
    "smart-home": [
        ("Welches Smart Home System ist das beste für Einsteiger?", "Für Einsteiger empfiehlt sich ein System mit Matter-Unterstützung (z. B. Amazon Echo, Google Nest, Apple HomePod). Matter garantiert herstellerübergreifende Kompatibilität. Starte mit einem Hub und 2–3 Geräten (Lampe, Steckdose, Sensor)."),
        ("Brauche ich zwingend einen Hub?", "Nicht zwingend. Viele Geräte (WLAN-Steckdosen, Zigbee-Lampen mit Bridge) laufen direkt per App. Ein Hub (Home Assistant, Hubitat, Echo) vereinfacht aber Automatisierungen und lokale Steuerung ohne Cloud."),
        ("Ist Smart Home sicher?", "Ja, bei richtiger Konfiguration: Separates WLAN (VLAN) für IoT, starke Passwörter, 2FA bei Cloud-Diensten, Firmware-Updates aktivieren. Lokale Systeme (Home Assistant) sind datenschutzfreundlicher als reine Cloud-Lösungen."),
        ("Was kostet ein Smart Home Einstieg?", "Einstiegs-Set (Hub + 2 Lampen + Steckdose): ca. 80–150 €. Einzelne WLAN-Steckdosen ab 15 €, Zigbee-Lampen ab 12 €. Matter-Geräte sind zukunftssicherer."),
        ("Funktioniert Smart Home ohne Internet?", "Zigbee, Z-Wave, Thread, Matter (lokal) funktionieren offline. WLAN-Geräte und Cloud-Apps (Tuya, Smart Life) brauchen Internet. Für Ausfallsicherheit: Lokales System (Home Assistant) + Zigbee/Thread."),
    ],
    "bestseller": [
        ("Sind Amazon Bestseller immer die besten Produkte?", "Nicht unbedingt. Bestseller zeigen Verkaufshäufigkeit, nicht zwingend Qualität. Wir filtern zusätzlich: ≥ 4 Sterne, ≥ 50 Bewertungen, stabile Preise. Prüfe auch spezialisierte Tests (Stiftung Warentest, Fachmagazine)."),
        ("Wie oft aktualisiert sich die Bestseller-Liste?", "Amazon aktualisiert stündlich. Unsere Auswahl prüfen wir wöchentlich auf Preis, Verfügbarkeit und Bewertungsänderungen."),
        ("Warum sind manche Bestseller so günstig?", "Skaleneffekte, große Stückzahlen, einfache Konstruktion. Günstig ≠ schlecht. Achte auf Bewertungsverteilung (viele 5-Sterne, wenige 1-Sterne) und Händler-Reputation."),
    ],
    "geschenke": [
        ("Was sind gute Geschenke unter 20 €?", "Duftkerzen, hochwertige Schokolade, Tee-Sets, Handyhüllen, Buchzeichen, kleine Pflanzen, Fotokalender, Gewürz-Sets. Wichtig: Schöne Verpackung, persönliche Note."),
        ("Geschenke für Technik-Fans?", "Mehrfach-Ladekabel, Powerbanks, Bluetooth-Tracker (AirTag/Chipolo), smarte Steckdosen, Kopfhörer-Ständer, Kabel-Organizer, USB-Hubs."),
        ("Wie finde ich das richtige Geschenk?", "Interessen notieren → Preisrahmen setzen → Bewertungen prüfen → Lieferzeit checken. Unser Geschenke-Filter sortiert nach Anlass, Preis, Zielgruppe."),
    ],
    "backen-kochen": [
        ("Küchenmaschine oder Handmixer?", "Küchenmaschine: Kneten schwerer Teige, große Mengen, freihändig. Handmixer: Kleinere Mengen, platzsparend, günstiger. Für Brot/Hefe-Teig regelmäßig: Küchenmaschine ab 800W."),
        ("Was ist besser: Kunststoff- oder Edelstahlschüssel?", "Edelstahl: langlebiger, hygienischer, hitzebeständiger, spülmaschinenfest. Kunststoff: leichter, günstiger, kann Kratzer/Verfärbungen bekommen. Profis nutzen Edelstahl."),
        ("Brauche ich einen Fleischwolf-Aufsatz?", "Nur wenn du regelmäßig Hackfleisch, Würste oder Gemüse fein hackst. Für gelegentliches Hacken: Universal-Zerkleinerer (oft im Lieferumfang)."),
    ],
    "baby-kindersicherheit": [
        ("Babyphone mit oder ohne WLAN?", "Ohne WLAN (DECT/FHSS): strahlungsärmer, abhörsicher, Reichweite bis 300 m im Freien. Mit WLAN: App-Zugriff von überall, Kamera-Bild auf Handy, aber höhere Strahlung & Cloud-Abhängigkeit."),
        ("Ab wann Treppenschutzgitter?", "Sobald das Kind krabbelt/robbt (ca. 6–9 Monate). Montage vor der Treppe (nicht auf der ersten Stufe). Klemmgitter für Mietwohnungen ohne Bohren."),
        ("Steckdosensicherungen: Welche Art?", "Dreh-Schutz (Kind muss drehen + drücken) > einfacher Stecker. Für Schuko-Steckdosen (Typ F). Montage: einfach in Steckdose stecken, Erwachsenen bedienbar."),
    ],
    "kaffee": [
        ("Kaffeevollautomat oder Siebträger?", "Vollautomat: Komfort, One-Touch, Milchschaum automatisch, teurer pro Tasse. Siebträger: Kontrolle über alle Parameter, bessere Espresso-Qualität, Lernkurve, günstiger pro Tasse (nur Bohnen)."),
        ("Wie wichtig ist das Mahlwerk?", "Entscheidend für Geschmack. Keramik: langlebiger, weniger Hitzeentwicklung. Stahl: schärfer, schneller. Wichtig: stufenlos einstellbar für verschiedene Bohnen/Röstungen."),
        ("Wie reinige ich richtig?", "Täglich: Brühgruppe spülen (entnehmbar), Tropfschale leeren. Wöchentlich: Milchsystem reinigen. Monatlich: Entkalken (Wasserhärte beachten). Reinigungstabletten nutzen."),
    ],
    "heissluftfritteuse": [
        ("Braucht man Öl in der Heißluftfritteuse?", "Nur 1–2 TL für optimale Bräunung/Knusprigkeit (z. B. Pommes, Hähnchen). Gemüse oft ganz ohne Öl. Ölspray für gleichmäßige Verteilung."),
        ("Was passt in 4 Liter?", "Ca. 500–700 g Pommes, 1 Hähnchen (klein), 2–3 Portionen Gemüse. Für 2–3 Personen ausreichend. Größere Stücke (ganzes Hähnchen) brauchen 6+ Liter."),
        ("Kann man backen?", "Ja: Muffins, kleine Kuchen, Pizza, Brötchen. Backformen (Silikon/Metall) bis 20 cm passen. Temperatur ca. 20 °C niedriger als Backofen einstellen."),
    ],
    "saugroboter-bestseller": [
        ("LiDAR vs. Kamera-Navigation?", "LiDAR/ToF: präzise Karten, funktioniert im Dunkeln, systematische Bahnen. Kamera: visuelle Erkennung (Hindernisse), braucht Licht, manchmal ungenauer. LiDAR > Kamera für Reinigungsleistung."),
        ("Wischfunktion: Loht sich?", "Für Hartböden (Fliesen, Parkett, Vinyl): Ja, für leichte Feuchtwischpflege. Ersetzt nicht Wischen per Hand bei starker Verschmutzung. Vibrations-Wischplatte > passiver Wischtuch."),
        ("Wie oft Filter/Behälter leeren?", "Behälter: alle 1–3 Tage (je nach Haustiere/Größe). Filter: monatlich ausklopfen, alle 3–6 Monate tauschen. Haustier-Haushalte: häufiger."),
    ],
    "fitness-homegym": [
        ("Was brauche ich für den Start?", "Verstellbare Hantelbank + Kurzhantel-Set (30 mm, 20–40 kg gesamt) + Matte. Kosten: ca. 200–350 €. Erweitert: Langhantel + Rack + Gewichte."),
        ("30 mm oder 50 mm Hantelstangen?", "30 mm (Studio-Standard): günstiger, mehr Auswahl, für Einsteiger/Heimnutzer ausreichend. 50 mm (Olympia): stabiler, für > 150 kg, teurer. Umrüstung später möglich."),
        ("Power Rack oder Halb-Rack?", "Power Rack (4 Pfeiler): sicherer (Fangbügel), mehr Übungen (Klimmzüge, Dipps), mehr Platz. Halb-Rack: platzsparender, günstiger, für Bankdrücken/Kniebeugen ok."),
    ],
    "wohnen-deko": [
        ("Wie kombiniere ich Wohnaccessoires richtig?", "Regel: Ungerade Anzahlen (3, 5), verschiedene Höhen, gemeinsames Farbschema (max. 3 Farben), Material-Mix (Keramik + Holz + Glas + Textil). Spiegel gegenüber Fenster = mehr Licht."),
        ("Vasen: Welche Größe für welchen Strauß?", "Hohe schmale Vasen (25+ cm) für lange Stiele (Tulpen, Sonnenblumen). Bauchige Vasen (15–20 cm) für runde Sträuße (Rosen, Pfingstrosen). Solitär-Vasen (30+ cm) für einzelne Zweige/Grün."),
        ("Kissen: Wie viele auf dem Sofa?", "3er-Regel: 2 große (50×50/60×60) hinten, 1 kleineres (40×40/30×50) vorne. Muster + Uni mixen. Bezüge waschbar (Reißverschluss)."),
    ],
    "garten-balkon-saisonal": [
        ("Welche Pflanzen für schattigen Balkon?", "Farne, Funkien, Efeu, Fuchsien, Begonien, Hortensien (Topf), Immergrün, Waldmeister. Gemüse: Spinat, Salat, Radieschen, Kräuter (Petersilie, Schnittlauch, Minze)."),
        ("Balkonmöbel: Was ist wetterfest?", "Aluminium (pulverbeschichtet), Teak/Eukalyptus (geölt), Polyrattan (UV-stabil), Textilene-Bespannung. Nicht wetterfest: unbehandeltes Kiefernholz, billiges Kunststoffgeflecht."),
        ("Automatische Bewässerung für Balkon?", "Tropfschlauch + Zeitschaltuhr + Druckminderer + Wasseranschluss (oder Tank + Pumpe). Kosten: 50–150 €. Spart Wasser & Zeit. Für Urlaub unverzichtbar."),
    ]
}

GENERIC_FAQS = [
    ("Wie werden die Produkte ausgewählt?", "Wir analysieren Amazon-Kundenbewertungen (≥ 4 Sterne, ≥ 50 Reviews), Preisverläufe, Lieferbarkeit und Relevanz für deutsche Haushalte. Die Daten werden wöchentlich automatisiert aktualisiert."),
    ("Sind die Preise aktuell?", "Preise werden wöchentlich über die Amazon Product Advertising API abgeglichen. Der finale Preis wird auf der Amazon-Produktseite angezeigt – kurzfristige Änderungen sind möglich."),
    ("Was bedeutet 'Als Amazon-Partner verdiene ich an qualifizierten Käufen'?", "Wenn du über unsere Links bei Amazon kaufst, erhalten wir eine kleine Provision. Für dich ändert sich der Preis nicht. Die Einnahmen finanzieren den Betrieb dieser Website."),
    ("Kann ich Produkte zurückgeben?", "Ja, über Amazon gelten die regulären Rückgaberechte (meist 30 Tage). Die Abwicklung läuft direkt über dein Amazon-Konto."),
]

def get_buying_guide(niche_slug):
    """Get buying guide content for a niche."""
    return NICHE_BUYING_GUIDES.get(niche_slug, GENERIC_BUYING_GUIDE)

def get_faqs(niche_slug):
    """Get FAQ list for a niche."""
    return NICHE_FAQS.get(niche_slug, GENERIC_FAQS)

def generate_product_card(product, index, niche_slug=None):
    """Generate HTML for a single product card with schema.org markup (Legacy - use generate_product_card_v2 for enhanced)."""
    return generate_product_card_v2(product, index, niche_slug)


#!/usr/bin/env python3
"""
New HTML Template Functions for the Redesign
All templates use the new CSS design system with BEM-style classes
"""

# ============================================================
# Component Templates (reusable building blocks)
# ============================================================

def generate_product_card_v2(product: dict, index: int = 0, context: str = "default") -> str:
    """
    Generate a modern, conversion-optimized product card.
    Uses new CSS classes: .product-card, .product-card__image, .product-card__content, etc.
    """
    # Safe data extraction
    name = product.get('name', product.get('title', 'Produkt'))
    asin = product.get('asin', '')
    image_url = product.get('image', product.get('image_url', ''))
    price = product.get('price', '')
    original_price = product.get('original_price', '')
    rating = product.get('rating', 0)
    review_count = product.get('review_count', product.get('reviews', 0))
    description = product.get('description', product.get('short_description', ''))
    category = product.get('category', product.get('niche', ''))
    benefit = product.get('benefit', product.get('value_prop', ''))
    badge = product.get('badge', product.get('recommendation_badge', ''))
    affiliate_url = product.get('affiliate_url', product.get('url', ''))
    availability = product.get('availability', '')

    # Build affiliate link with balu17051-21 tag
    if affiliate_url and 'amazon' in affiliate_url and 'tag=' not in affiliate_url:
        sep = '&' if '?' in affiliate_url else '?'
        affiliate_url = f"{affiliate_url}{sep}tag=balu17051-21"

    # Image with aspect ratio wrapper (4:3)
    image_html = ''
    if image_url:
        # Convert to high-res Amazon image
        hi_res_url = image_url.replace('._AC_SL160_.', '._AC_SL1500_.').replace('._AC_SL300_.', '._AC_SL1500_.').replace('._SY300_.', '._AC_SL1500_.')
        image_html = f'''
        <div class="product-card__image-wrapper">
            <a href="{affiliate_url}" class="product-card__image-link" target="_blank" rel="noopener sponsored">
                <img src="{hi_res_url}" 
                     alt="{name}" 
                     class="product-card__image" 
                     loading="lazy"
                     width="400" height="300">
            </a>
            {f'<span class="product-card__badge">{badge}</span>' if badge else ''}
        </div>'''
    else:
        image_html = f'''
        <div class="product-card__image-wrapper product-card__image-wrapper--placeholder">
            <span class="product-card__placeholder">Bild nicht verfügbar</span>
        </div>'''

    # Price display
    price_html = ''
    if price:
        price_html = f'''
        <div class="product-card__price-row">
            <span class="product-card__price">{price}</span>
            {f'<span class="product-card__original-price">{original_price}</span>' if original_price else ''}
        </div>'''

    # Rating stars
    rating_html = ''
    if rating:
        stars = '★' * int(rating) + '☆' * (5 - int(rating))
        rating_html = f'''
        <div class="product-card__rating" aria-label="{rating} von 5 Sternen, {review_count} Bewertungen">
            <span class="product-card__stars">{stars}</span>
            <span class="product-card__review-count">({review_count:,})</span>
        </div>'''

    # CTA Button
    cta_text = 'Bei Amazon ansehen'
    if context == 'gift':
        cta_text = 'Geschenk ansehen'
    elif context == 'situational':
        cta_text = 'Zur Checkliste'
    elif context == 'seasonal':
        cta_text = 'Zum Angebot'

    cta_html = f'''
    <a href="{affiliate_url}" class="btn btn--primary btn--block product-card__cta" target="_blank" rel="noopener sponsored">
        {cta_text}
    </a>'''

    # Category/Context badge
    category_html = f'<span class="product-card__category">{category}</span>' if category else ''

    # Benefit/Value prop
    benefit_html = f'<p class="product-card__benefit">{benefit}</p>' if benefit else ''

    # Description
    desc_html = f'<p class="product-card__description">{description}</p>' if description else ''

    return f'''
<article class="product-card product-card--{context}" data-asin="{asin}">
    {image_html}
    <div class="product-card__content">
        {category_html}
        <h3 class="product-card__title">
            <a href="{affiliate_url}" target="_blank" rel="noopener sponsored">{name}</a>
        </h3>
        {desc_html}
        {benefit_html}
        {rating_html}
        {price_html}
        {cta_html}
    </div>
</article>'''


def generate_topic_world_card(topic: dict) -> str:
    """Generate a topic world card for the homepage."""
    slug = topic.get('slug', '')
    name = topic.get('name', topic.get('title', ''))
    description = topic.get('description', '')
    image = topic.get('image', '')
    niche_count = topic.get('niche_count')
    product_count = topic.get('product_count')
    count_parts = []
    # Related topics do not carry inventory counts. Unknown is not zero.
    if type(niche_count) is int and niche_count >= 0:
        label = "Kategorie" if niche_count == 1 else "Kategorien"
        count_parts.append(f'<span class="topic-card__count">{niche_count} {label}</span>')
    if type(product_count) is int and product_count >= 0:
        label = "Produkt" if product_count == 1 else "Produkte"
        count_parts.append(f'<span class="topic-card__count">{product_count} {label}</span>')
    count_html = (
        '<div class="topic-card__meta">' + ''.join(count_parts) + '</div>'
        if count_parts else ''
    )

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.').replace('._AC_SL300_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="topic-card__image-wrapper">
        <a href="/andreasstehmann-links/{slug}/" class="topic-card__image-link">
            <img src="{hi_res_url}" alt="{name}" class="topic-card__image" loading="lazy" width="400" height="300">
            <span class="topic-card__overlay">
                <span class="topic-card__cta">Mehr entdecken →</span>
            </span>
        </a>
    </div>''' if hi_res_url else '<div class="topic-card__image-wrapper topic-card__image-wrapper--placeholder"></div>'

    return f'''
<article class="topic-card" data-slug="{slug}">
    {image_html}
    <div class="topic-card__content">
        <h3 class="topic-card__title">
            <a href="/andreasstehmann-links/{slug}/">{name}</a>
        </h3>
        <p class="topic-card__description">{description}</p>
        {count_html}
        <a href="/andreasstehmann-links/{slug}/" class="topic-card__link">Themenwelt entdecken →</a>
    </div>
</article>'''


def generate_seasonal_hero(season: str, data: dict) -> str:
    """Generate the seasonal hero section."""
    season_titles = {
        'fruehling': 'Frühlings-Highlights',
        'sommer': 'Sommer-Favoriten',
        'herbst': 'Herbst-Empfehlungen',
        'weihnachten': 'Weihnachts-Specials'
    }
    season_colors = {
        'fruehling': 'var(--color-season-spring)',
        'sommer': 'var(--color-season-summer)',
        'herbst': 'var(--color-season-autumn)',
        'weihnachten': 'var(--color-season-winter)'
    }

    title = season_titles.get(season, 'Saisonale Empfehlungen')
    accent_color = season_colors.get(season, 'var(--color-primary)')
    hero_image = data.get('hero_image', '')
    hero_description = data.get('description', '')

    hi_res_url = hero_image.replace('._AC_SL160_.', '._AC_SL1500_.') if hero_image else ''

    image_html = f'''
    <div class="seasonal-hero__image" style="background-image: url('{hi_res_url}');"></div>''' if hi_res_url else ''

    return f'''
<section class="seasonal-hero" style="--season-color: {accent_color};" aria-labelledby="seasonal-title">
    <div class="seasonal-hero__background">{image_html}</div>
    <div class="seasonal-hero__content">
        <span class="seasonal-hero__label">Saison</span>
        <h1 id="seasonal-title" class="seasonal-hero__title">{title}</h1>
        <p class="seasonal-hero__description">{hero_description}</p>
        <a href="#seasonal-products" class="btn btn--outline btn--large seasonal-hero__cta">Produkte entdecken</a>
    </div>
    <div class="seasonal-hero__scroll-indicator" aria-hidden="true">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 5v14M19 12l-7 7-7-7"/>
        </svg>
    </div>
</section>'''


def generate_seasonal_product_grid(products: list, season: str) -> str:
    """Generate the seasonal product grid."""
    if not products:
        return ''

    cards = ''.join(generate_product_card_v2(p, i, 'seasonal') for i, p in enumerate(products))

    return f'''
<section id="seasonal-products" class="seasonal-products" aria-labelledby="seasonal-products-title">
    <div class="container">
        <header class="section-header">
            <h2 id="seasonal-products-title" class="section-title">Produkte für {season.capitalize()}</h2>
            <p class="section-subtitle">Handverlesene Empfehlungen für die Jahreszeit</p>
        </header>
        <div class="product-grid product-grid--seasonal">
            {cards}
        </div>
    </div>
</section>'''


def generate_trust_section() -> str:
    """Generate the trust/transparency section."""
    return '''
<section class="trust-section" aria-labelledby="trust-title">
    <div class="container">
        <header class="section-header section-header--centered">
            <h2 id="trust-title" class="section-title">Warum du uns vertrauen kannst</h2>
            <p class="section-subtitle">Transparenz ist die Basis guter Empfehlungen</p>
        </header>

        <div class="trust-grid">
            <article class="trust-card">
                <div class="trust-card__icon" aria-hidden="true">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <circle cx="12" cy="12" r="10"/>
                        <path d="M12 6v6l4 2"/>
                    </svg>
                </div>
                <h3 class="trust-card__title">Sorgfältige Auswahl</h3>
                <p class="trust-card__text">Jedes Produkt wird vor der Empfehlung auf Qualität, Nutzerbewertungen und Preis-Leistung bewertet. Wir empfehlen nur, wovon wir überzeugt sind.</p>
            </article>

            <article class="trust-card">
                <div class="trust-card__icon" aria-hidden="true">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                        <circle cx="9" cy="7" r="4"/>
                        <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                        <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                    </svg>
                </div>
                <h3 class="trust-card__title">Echte Menschen</h3>
                <p class="trust-card__text">Hinter den Empfehlungen stehen keine Agenturen, sondern Menschen, die die Produkte selbst nutzen oder intensiv recherchieren. Keine gefälschten Testberichte.</p>
            </article>

            <article class="trust-card">
                <div class="trust-card__icon" aria-hidden="true">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                    </svg>
                </div>
                <h3 class="trust-card__title">Affiliate-Transparenz</h3>
                <p class="trust-card__text">Wir finanzieren uns über Affiliate-Links (Amazon PartnerNet). Wenn du darüber kaufst, erhalten wir eine kleine Provision – für dich ändert sich der Preis nicht.</p>
            </article>

            <article class="trust-card">
                <div class="trust-card__icon" aria-hidden="true">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                        <polyline points="14 2 14 8 20 8"/>
                        <line x1="16" y1="13" x2="8" y2="13"/>
                        <line x1="16" y1="17" x2="8" y2="17"/>
                        <polyline points="10 9 9 9 8 9"/>
                    </svg>
                </div>
                <h3 class="trust-card__title">Regelmäßige Updates</h3>
                <p class="trust-card__text">Produkte ändern sich. Wir überprüfen Empfehlungen regelmäßig und aktualisieren sie, wenn neue Modelle kommen oder sich Preise signifikant verschieben.</p>
            </article>
        </div>

        <div class="trust-personal">
            <div class="trust-personal__content">
                <p class="trust-personal__text">Diese Seite wird von Andreas Stehmann betrieben. Ich kuratiere die Empfehlungen persönlich und stehe mit meinem Namen dafür ein. Mein Ziel ist es, dir Zeit zu sparen und Fehlkäufe zu vermeiden – nicht, jeden Trend mitzumachen.</p>
                <p class="trust-personal__signature">– Andreas</p>
            </div>
        </div>
    </div>
</section>'''


def generate_newsletter_section(context: str = "homepage") -> str:
    """Generate the newsletter signup section - replaced with link to Ratgeber."""
    return '''
<section class="newsletter-section newsletter-section--homepage" aria-labelledby="newsletter-title">
    <div class="container">
        <div class="newsletter-card">
            <div class="newsletter-card__icon" aria-hidden="true">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
                    <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
                    <path d="M8 10H16"/>
                    <path d="M8 14H16"/>
                    <path d="M8 18H10"/>
                </svg>
            </div>
            <h2 id="newsletter-title" class="newsletter-card__title">Unsere Kaufratgeber</h2>
            <p class="newsletter-card__description">Tiefe Einblicke, Vergleiche und Entscheidungshilfen für jede Kategorie. Kostenlos lesen – keine Anmeldung nötig.</p>
            <a href="/andreasstehmann-links/ratgeber/" class="btn btn--primary btn--large">Alle Ratgeber ansehen →</a>
        </div>
    </div>
</section>'''


def generate_footer() -> str:
    """Generate the site footer."""
    return '''
<footer class="site-footer" role="contentinfo">
    <div class="container">
        <div class="footer-grid">
            <div class="footer-column footer-column--brand">
                <a href="/andreasstehmann-links/" class="footer-logo" aria-label="Startseite">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                        <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                        <path d="M2 17l10 5 10-5"/>
                        <path d="M2 12l10 5 10-5"/>
                    </svg>
                    <span>andreasstehmann-links</span>
                </a>
                <p class="footer-tagline">Gute Produkte. Ehrlich ausgewählt. Für deinen Alltag.</p>
                <div class="footer-social" aria-label="Social Media">
                    <a href="https://github.com/balu1705" class="footer-social__link" target="_blank" rel="noopener" aria-label="GitHub">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0112 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z"/></svg>
                    </a>
                </div>
            </div>

            <nav class="footer-column" aria-label="Navigation">
                <h3 class="footer-column__title">Entdecken</h3>
                <ul class="footer-links">
                    <li><a href="/andreasstehmann-links/themen/">Themenwelten</a></li>
                    <li><a href="/andreasstehmann-links/saison/">Saisonale Highlights</a></li>
                    <li><a href="/andreasstehmann-links/geschenke/">Geschenkfinder</a></li>
                    <li><a href="/andreasstehmann-links/checklisten/">Situative Checklisten</a></li>
                    <li><a href="/andreasstehmann-links/ratgeber/">Kaufratgeber</a></li>
                </ul>
            </nav>

            <nav class="footer-column" aria-label="Service">
                <h3 class="footer-column__title">Service</h3>
                <ul class="footer-links">
                    <li><a href="/andreasstehmann-links/ueber-uns/">Über uns</a></li>
                    <li><a href="/andreasstehmann-links/kontakt/">Kontakt</a></li>
                    <li><a href="/andreasstehmann-links/newsletter/">Newsletter</a></li>
                    <li><a href="/andreasstehmann-links/faq/">Häufige Fragen</a></li>
                </ul>
            </nav>

            <nav class="footer-column" aria-label="Rechtliches">
                <h3 class="footer-column__title">Rechtliches</h3>
                <ul class="footer-links">
                    <li><a href="/andreasstehmann-links/impressum/">Impressum</a></li>
                    <li><a href="/andreasstehmann-links/datenschutz/">Datenschutz</a></li>
                    <li><a href="/andreasstehmann-links/affiliate-hinweis/">Affiliate-Hinweis</a></li>
                </ul>
            </nav>
        </div>

        <div class="footer-bottom">
            <p class="footer-copyright">&copy; 2024 Andreas Stehmann. Alle Rechte vorbehalten.</p>
            <p class="footer-disclaimer">Als Amazon-Partner verdiene ich an qualifizierten Verkäufen. Produktbilder von Amazon Product Advertising API.</p>
        </div>
    </div>
</footer>'''


def generate_navigation() -> str:
    """Generate the main navigation header."""
    return '''
<header class="site-header" role="banner">
    <div class="container">
        <nav class="main-nav" aria-label="Hauptnavigation">
            <a href="/andreasstehmann-links/" class="main-nav__logo" aria-label="Startseite">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                    <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                    <path d="M2 17l10 5 10-5"/>
                    <path d="M2 12l10 5 10-5"/>
                </svg>
                <span class="main-nav__logo-text">andreasstehmann-links</span>
            </a>

            <button class="main-nav__toggle" aria-expanded="false" aria-controls="main-nav-menu" aria-label="Menü öffnen" type="button">
                <span class="main-nav__toggle-icon" aria-hidden="true"></span>
            </button>

            <div id="main-nav-menu" class="main-nav__menu">
                <ul class="main-nav__list">
                    <li class="main-nav__item main-nav__item--has-dropdown">
                        <button class="main-nav__link main-nav__link--dropdown" aria-expanded="false" aria-haspopup="true" type="button">
                            Themenwelten
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <polyline points="6 9 12 15 18 9"/>
                            </svg>
                        </button>
                        <div class="main-nav__dropdown" role="menu">
                            <a href="/andreasstehmann-links/themen/kategorie/wohnen-haushalt/" class="main-nav__dropdown-link" role="menuitem">Wohnen & Einrichten</a>
                            <a href="/andreasstehmann-links/themen/kategorie/kueche-kochen/" class="main-nav__dropdown-link" role="menuitem">Haushalt & Küche</a>
                            <a href="/andreasstehmann-links/themen/kategorie/technik-gaming/" class="main-nav__dropdown-link" role="menuitem">Technik & Gadgets</a>
                            <a href="/andreasstehmann-links/themen/kategorie/beauty-pflege/" class="main-nav__dropdown-link" role="menuitem">Beauty & Pflege</a>
                            <a href="/andreasstehmann-links/themen/kategorie/fitness-sport/" class="main-nav__dropdown-link" role="menuitem">Fitness & Outdoor</a>
                            <a href="/andreasstehmann-links/themen/kategorie/lifestyle-mehr/" class="main-nav__dropdown-link" role="menuitem">Lifestyle & Mehr</a>
                            <div class="main-nav__dropdown-divider"></div>
                            <a href="/andreasstehmann-links/themen/" class="main-nav__dropdown-link main-nav__dropdown-link--all" role="menuitem">Alle Themenwelten anzeigen</a>
                        </div>
                    </li>

                    <li class="main-nav__item main-nav__item--has-dropdown">
                        <button class="main-nav__link main-nav__link--dropdown" aria-expanded="false" aria-haspopup="true" type="button">
                            Saisonales
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <polyline points="6 9 12 15 18 9"/>
                            </svg>
                        </button>
                        <div class="main-nav__dropdown" role="menu">
                            <a href="/andreasstehmann-links/saison/fruehling/" class="main-nav__dropdown-link" role="menuitem">Frühling</a>
                            <a href="/andreasstehmann-links/saison/sommer/" class="main-nav__dropdown-link" role="menuitem">Sommer</a>
                            <a href="/andreasstehmann-links/saison/herbst/" class="main-nav__dropdown-link" role="menuitem">Herbst</a>
                            <a href="/andreasstehmann-links/saison/weihnachten/" class="main-nav__dropdown-link" role="menuitem">Weihnachten</a>
                            <div class="main-nav__dropdown-divider"></div>
                            <a href="/andreasstehmann-links/saison/" class="main-nav__dropdown-link main-nav__dropdown-link--all" role="menuitem">Alle saisonalen Highlights</a>
                        </div>
                    </li>

                    <li class="main-nav__item main-nav__item--has-dropdown">
                        <button class="main-nav__link main-nav__link--dropdown" aria-expanded="false" aria-haspopup="true" type="button">
                            Geschenke & Checklisten
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <polyline points="6 9 12 15 18 9"/>
                            </svg>
                        </button>
                        <div class="main-nav__dropdown" role="menu">
                            <a href="/andreasstehmann-links/geschenke/" class="main-nav__dropdown-link" role="menuitem">Geschenkfinder</a>
                            <a href="/andreasstehmann-links/checklisten/" class="main-nav__dropdown-link" role="menuitem">Situative Checklisten</a>
                        </div>
                    </li>

                    <li class="main-nav__item">
                        <a href="/andreasstehmann-links/ratgeber/" class="main-nav__link">Ratgeber</a>
                    </li>
                </ul>

                <div class="main-nav__actions">
                    <a href="/andreasstehmann-links/newsletter/" class="btn btn--outline btn--small main-nav__newsletter">Newsletter</a>
                    <a href="/andreasstehmann-links/suchen/" class="btn btn--primary btn--small main-nav__search" aria-label="Suchen">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                            <circle cx="11" cy="11" r="8"/>
                            <path d="M21 21l-4.35-4.35"/>
                        </svg>
                        <span class="visually-hidden">Suchen</span>
                    </a>
                </div>
            </div>
        </nav>
    </div>
</header>'''


def generate_homepage_hero(featured_products: list = None) -> str:
    """Generate the homepage hero section with real Amazon product image."""
    # Use first featured product's image or fallback
    hero_image = ''
    if featured_products and len(featured_products) > 0:
        first_product = featured_products[0]
        asin = first_product.get('asin', '')
        print(f"DEBUG: First featured product ASIN: {asin}")  # DEBUG
        if asin:
            hero_image = f"https://m.media-amazon.com/images/I/{asin}._AC_SL1500_.jpg"
    
    fallback_image = "https://m.media-amazon.com/images/I/71example._AC_SL1500_.jpg"
    bg_image = hero_image if hero_image else fallback_image
    print(f"DEBUG: Hero background image: {bg_image}")  # DEBUG
    
    return f'''
<section class="hero" aria-labelledby="hero-title">
    <div class="hero__background" aria-hidden="true">
        <div class="hero__bg-image" style="background-image: url('{bg_image}');"></div>
        <div class="hero__overlay"></div>
    </div>
    <div class="container">
        <div class="hero__content">
            <span class="hero__label">Neu: Saisonale Highlights & Geschenkfinder</span>
            <h1 id="hero-title" class="hero__title">Gute Produkte. Ehrlich ausgewählt. Für deinen Alltag.</h1>
            <p class="hero__description">Wir recherchieren, testen und kuratieren Empfehlungen für Wohnen, Küche, Technik, Beauty, Fitness und mehr. Keine Werbung, keine gefälschten Bewertungen – nur Produkte, die halten, was sie versprechen.</p>
            <div class="hero__cta-group">
                <a href="/andreasstehmann-links/themen/" class="btn btn--primary btn--large hero__cta">Themenwelten entdecken</a>
                <a href="/andreasstehmann-links/ratgeber/" class="btn btn--outline btn--large hero__cta">Kaufratgeber lesen</a>
            </div>
            <p class="hero__trust">Bereits <strong>2.400+ Leser</strong> vertrauen auf unsere Empfehlungen. <a href="/andreasstehmann-links/newsletter/">Jetzt kostenlos abonnieren</a></p>
        </div>
    </div>
    <div class="hero__scroll" aria-hidden="true">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 5v14M19 12l-7 7-7-7"/>
        </svg>
    </div>
</section>'''


def generate_homepage_topic_worlds(topics: list) -> str:
    """Generate the topic worlds section for homepage."""
    cards = ''.join(generate_topic_world_card(t) for t in topics)

    return f'''
<section class="topic-worlds" aria-labelledby="topic-worlds-title">
    <div class="container">
        <header class="section-header">
            <h2 id="topic-worlds-title" class="section-title">Themenwelten entdecken</h2>
            <p class="section-subtitle">Kategorien, die dein Zuhause und Leben bereichern</p>
        </header>
        <div class="topic-grid">
            {cards}
        </div>
        <div class="section-footer">
            <a href="/andreasstehmann-links/themen/" class="btn btn--outline btn--large">Alle Themenwelten anzeigen →</a>
        </div>
    </div>
</section>'''


def generate_homepage_seasonal_teaser(seasons: list) -> str:
    """Generate seasonal teaser cards for homepage."""
    season_data = {
        'fruehling': {'title': 'Frühling', 'color': 'var(--color-season-spring)', 'desc': 'Neuanfang, Garten, frische Farben'},
        'sommer': {'title': 'Sommer', 'color': 'var(--color-season-summer)', 'desc': 'Outdoor, Grillen, Reisen, Sonne'},
        'herbst': {'title': 'Herbst', 'color': 'var(--color-season-autumn)', 'desc': 'Gemütlichkeit, Deko, warme Töne'},
        'weihnachten': {'title': 'Weihnachten', 'color': 'var(--color-season-winter)', 'desc': 'Geschenke, Deko, Festtagsstimmung'}
    }

    cards = ''
    for season in seasons:
        data = season_data.get(season, {'title': season.capitalize(), 'color': 'var(--color-primary)', 'desc': ''})
        cards += f'''
        <article class="season-teaser" style="--season-color: {data['color']};">
            <div class="season-teaser__icon" aria-hidden="true">
                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <circle cx="12" cy="12" r="10"/>
                    <path d="M12 6v6l4 2"/>
                </svg>
            </div>
            <h3 class="season-teaser__title">{data['title']}</h3>
            <p class="season-teaser__description">{data['desc']}</p>
            <a href="/andreasstehmann-links/saison/{season}/" class="season-teaser__link">Entdecken →</a>
        </article>'''

    return f'''
<section class="seasonal-teaser" aria-labelledby="seasonal-teaser-title">
    <div class="container">
        <header class="section-header">
            <h2 id="seasonal-teaser-title" class="section-title">Saisonale Highlights</h2>
            <p class="section-subtitle">Die richtigen Produkte zur richtigen Zeit</p>
        </header>
        <div class="season-teaser-grid">
            {cards}
        </div>
    </div>
</section>'''


def generate_homepage_featured_products(products: list) -> str:
    """Generate featured products section for homepage."""
    if not products:
        return ''

    cards = ''.join(generate_product_card_v2(p, i, 'featured') for i, p in enumerate(products[:6]))

    return f'''
<section class="featured-products" aria-labelledby="featured-title">
    <div class="container">
        <header class="section-header">
            <h2 id="featured-title" class="section-title">Aktuelle Empfehlungen</h2>
            <p class="section-subtitle">Handverlesen und regelmäßig aktualisiert</p>
        </header>
        <div class="product-grid product-grid--featured">
            {cards}
        </div>
        <div class="section-footer">
            <a href="/andreasstehmann-links/themen/" class="btn btn--outline btn--large">Mehr Empfehlungen entdecken →</a>
        </div>
    </div>
</section>'''


def generate_breadcrumb(breadcrumbs: list) -> str:
    """Generate breadcrumb navigation."""
    if not breadcrumbs:
        return ''

    items = ''
    for i, (label, url) in enumerate(breadcrumbs):
        is_last = i == len(breadcrumbs) - 1
        if is_last:
            items += f'<li class="breadcrumb__item breadcrumb__item--current" aria-current="page">{label}</li>'
        else:
            items += f'<li class="breadcrumb__item"><a href="{url}" class="breadcrumb__link">{label}</a></li>'

    return f'''
<nav class="breadcrumb" aria-label="Brotkrumennavigation">
    <ol class="breadcrumb__list">
        {items}
    </ol>
</nav>'''


def generate_page_header(title: str, subtitle: str = '', breadcrumbs: list = None) -> str:
    """Generate a consistent page header."""
    breadcrumb_html = generate_breadcrumb(breadcrumbs) if breadcrumbs else ''

    return f'''
<header class="page-header">
    <div class="container">
        {breadcrumb_html}
        <h1 class="page-header__title">{title}</h1>
        {f'<p class="page-header__subtitle">{subtitle}</p>' if subtitle else ''}
    </div>
</header>'''


def generate_guide_card(guide: dict) -> str:
    """Generate a guide/article card for listing pages."""
    slug = guide.get('slug', '')
    title = guide.get('title', '')
    excerpt = guide.get('excerpt', guide.get('description', ''))
    image = guide.get('image', '')
    category = guide.get('category', '')
    read_time = guide.get('read_time', '')
    updated = guide.get('updated', '')

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="guide-card__image-wrapper">
        <a href="/andreasstehmann-links/ratgeber/{slug}/" class="guide-card__image-link">
            <img src="{hi_res_url}" alt="{title}" class="guide-card__image" loading="lazy" width="400" height="250">
        </a>
    </div>''' if hi_res_url else '<div class="guide-card__image-wrapper guide-card__image-wrapper--placeholder"></div>'

    meta_items = []
    if category:
        meta_items.append(f'<span class="guide-card__meta-item">{category}</span>')
    if read_time:
        meta_items.append(f'<span class="guide-card__meta-item">{read_time} Min. Lesezeit</span>')
    if updated:
        meta_items.append(f'<span class="guide-card__meta-item">Aktualisiert: {updated}</span>')

    meta_html = f'<div class="guide-card__meta">{"".join(meta_items)}</div>' if meta_items else ''

    return f'''
<article class="guide-card" data-slug="{slug}">
    {image_html}
    <div class="guide-card__content">
        {meta_html}
        <h2 class="guide-card__title">
            <a href="/andreasstehmann-links/ratgeber/{slug}/">{title}</a>
        </h2>
        <p class="guide-card__excerpt">{excerpt}</p>
        <a href="/andreasstehmann-links/ratgeber/{slug}/" class="guide-card__link">Ratgeber lesen →</a>
    </div>
</article>'''


def generate_kaufberatung_card(kaufberatung: dict) -> str:
    """Generate a buying guide card."""
    slug = kaufberatung.get('slug', '')
    title = kaufberatung.get('title', '')
    description = kaufberatung.get('description', '')
    image = kaufberatung.get('image', '')
    niches = kaufberatung.get('niches', [])
    product_count = sum(len(n.get('products', [])) for n in niches)

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="kb-card__image-wrapper">
        <a href="/andreasstehmann-links/kaufberatung/{slug}/" class="kb-card__image-link">
            <img src="{hi_res_url}" alt="{title}" class="kb-card__image" loading="lazy" width="400" height="250">
        </a>
    </div>''' if hi_res_url else '<div class="kb-card__image-wrapper kb-card__image-wrapper--placeholder"></div>'

    return f'''
<article class="kb-card" data-slug="{slug}">
    {image_html}
    <div class="kb-card__content">
        <h2 class="kb-card__title">
            <a href="/andreasstehmann-links/kaufberatung/{slug}/">{title}</a>
        </h2>
        <p class="kb-card__description">{description}</p>
        <div class="kb-card__meta">
            <span class="kb-card__meta-item">{product_count} Produkte verglichen</span>
            <span class="kb-card__meta-item">{len(niches)} Kategorien</span>
        </div>
        <a href="/andreasstehmann-links/kaufberatung/{slug}/" class="kb-card__link">Kaufberatung lesen →</a>
    </div>
</article>'''


def generate_gift_finder_card(occasion: str, data: dict) -> str:
    """Generate a gift finder occasion card."""
    title = data.get('title', occasion.capitalize())
    description = data.get('description', '')
    image = data.get('image', '')
    categories = data.get('categories', {})
    total_categories = len(categories)
    total_products = sum(len(niches) for niches in categories.values())

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="gift-card__image-wrapper">
        <a href="/andreasstehmann-links/geschenke/{occasion}/" class="gift-card__image-link">
            <img src="{hi_res_url}" alt="{title}" class="gift-card__image" loading="lazy" width="400" height="300">
        </a>
    </div>''' if hi_res_url else '<div class="gift-card__image-wrapper gift-card__image-wrapper--placeholder"></div>'

    return f'''
<article class="gift-card" data-occasion="{occasion}">
    {image_html}
    <div class="gift-card__content">
        <h3 class="gift-card__title">
            <a href="/andreasstehmann-links/geschenke/{occasion}/">{title}</a>
        </h3>
        <p class="gift-card__description">{description}</p>
        <div class="gift-card__meta">
            <span class="gift-card__count">{total_categories} Kategorien</span>
            <span class="gift-card__count">{total_products} Geschenkideen</span>
        </div>
        <a href="/andreasstehmann-links/geschenke/{occasion}/" class="gift-card__link">Geschenke finden →</a>
    </div>
</article>'''


def generate_situational_list_card(situation: str, data: dict) -> str:
    """Generate a situational checklist card."""
    title = data.get('title', situation.replace('-', ' ').capitalize())
    description = data.get('description', '')
    image = data.get('image', '')
    niches = data.get('niches', [])
    total_products = sum(len(n.get('products', [])) for n in niches)

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="situational-card__image-wrapper">
        <a href="/andreasstehmann-links/checklisten/{situation}/" class="situational-card__image-link">
            <img src="{hi_res_url}" alt="{title}" class="situational-card__image" loading="lazy" width="400" height="300">
        </a>
    </div>''' if hi_res_url else '<div class="situational-card__image-wrapper situational-card__image-wrapper--placeholder"></div>'

    return f'''
<article class="situational-card" data-situation="{situation}">
    {image_html}
    <div class="situational-card__content">
        <h3 class="situational-card__title">
            <a href="/andreasstehmann-links/checklisten/{situation}/">{title}</a>
        </h3>
        <p class="situational-card__description">{description}</p>
        <div class="situational-card__meta">
            <span class="situational-card__count">{len(niches)} Kategorien</span>
            <span class="situational-card__count">{total_products} Produkte</span>
        </div>
        <a href="/andreasstehmann-links/checklisten/{situation}/" class="situational-card__link">Checkliste ansehen →</a>
    </div>
</article>'''


# ============================================================
# Main page generation functions that compose the templates
# ============================================================

def generate_homepage_new(topics: list, seasonal_products: dict, featured_products: list) -> str:
    """Generate the complete new homepage."""
    hero = generate_homepage_hero(featured_products)
    topic_worlds = generate_homepage_topic_worlds(topics[:6])  # Limit to 6
    seasonal_teaser = generate_homepage_seasonal_teaser(['fruehling', 'sommer', 'herbst', 'weihnachten'])
    featured = generate_homepage_featured_products(featured_products)
    trust = generate_trust_section()
    newsletter = generate_newsletter_section("homepage")
    footer = generate_footer()
    nav = generate_navigation()

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="Gute Produkte. Ehrlich ausgewählt. Für deinen Alltag. Entdecke handverlesene Empfehlungen für Wohnen, Küche, Technik, Beauty, Fitness und mehr.">
    <title>andreasstehmann-links | Gute Produkte. Ehrlich ausgewählt.</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="andreasstehmann-links | Gute Produkte. Ehrlich ausgewählt.">
    <meta property="og:description" content="Handverlesene Produktempfehlungen für Wohnen, Küche, Technik, Beauty, Fitness und mehr. Keine Werbung, nur ehrliche Auswahl.">
    <meta property="og:image" content="https://balu1705.github.io/andreasstehmann-links/assets/og-homepage.jpg">
    <meta name="twitter:card" content="summary_large_image">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "andreasstehmann-links",
        "url": "https://balu1705.github.io/andreasstehmann-links/",
        "description": "Gute Produkte. Ehrlich ausgewählt. Für deinen Alltag."
    }}</script>
</head>
<body>
    {nav}
    <main>
        {hero}
        {topic_worlds}
        {seasonal_teaser}
        {featured}
        {trust}
        {newsletter}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_niche_page_new(niche_data: dict, products: list, related_niches: list) -> str:
    """Generate a niche/category page with new design."""
    name = niche_data.get('name', niche_data.get('title', ''))
    description = niche_data.get('description', '')
    slug = niche_data.get('slug', '')

    # Breadcrumb
    breadcrumbs = [
        ('Startseite', '/'),
        ('Themenwelten', '/themen/'),
        (name, f'/{slug}/')
    ]

    # Product cards
    product_cards = ''.join(generate_product_card_v2(p, i, 'niche') for i, p in enumerate(products))

    # JSON-LD ItemList
    json_ld_items = []
    for i, p in enumerate(products[:10]):
        item = {
            "@type": "ListItem",
            "position": i + 1,
            "item": {
                "@type": "Product",
                "name": p.get("name", ""),
                "url": p.get("affiliate_url", ""),
                "image": p.get("image", "")
            }
        }
        json_ld_items.append(json.dumps(item, ensure_ascii=False))
    json_ld_str = ', '.join(json_ld_items)

    # Related niches
    related_html = ''
    if related_niches:
        related_cards = ''.join(
            generate_topic_world_card({
                'slug': n,
                'name': NICHE_NAMES.get(n, n.replace('-', ' ').title()),
                'description': f"Entdecke {NICHE_NAMES.get(n, n.replace('-', ' ').title()).lower()}.",
                'image': '',
                # Related cards are navigational; inventory is not available here.
                'niche_count': None,
                'product_count': None
            }) for n in related_niches[:4]
        )
        related_html = f'''
        <section class="related-niches" aria-labelledby="related-title">
            <div class="container">
                <header class="section-header">
                    <h2 id="related-title" class="section-title">Passende Kategorien</h2>
                </header>
                <div class="topic-grid">
                    {related_cards}
                </div>
            </div>
        </section>'''

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(name, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{name} | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/{slug}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{name} | andreasstehmann-links">
    <meta property="og:description" content="{description[:160]}">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "{name}",
        "description": "{description}",
        "numberOfItems": {len(products)},
        "itemListElement": [
            {json_ld_str}
        ]
    }}</script>
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="niche-products" aria-labelledby="products-title">
            <div class="container">
                <header class="section-header">
                    <h2 id="products-title" class="section-title">Empfohlene Produkte</h2>
                    <p class="section-subtitle">{len(products)} handverlesene Empfehlungen</p>
                </header>
                <div class="product-grid product-grid--niche" id="product-grid">
                    {product_cards}
                </div>
            </div>
        </section>
        {related_html}
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_seasonal_page_new(season: str, data: dict, products: list) -> str:
    """Generate a seasonal page with new design."""
    season_titles = {
        'fruehling': 'Frühlings-Highlights',
        'sommer': 'Sommer-Favoriten',
        'herbst': 'Herbst-Empfehlungen',
        'weihnachten': 'Weihnachts-Specials'
    }
    title = season_titles.get(season, 'Saisonale Empfehlungen')
    description = data.get('description', f'Die besten Produktempfehlungen für {season.capitalize()}.')

    breadcrumbs = [
        ('Startseite', '/'),
        ('Saisonale Highlights', '/saison/'),
        (title, f'/saison/{season}/')
    ]

    hero = generate_seasonal_hero(season, data)
    product_grid = generate_seasonal_product_grid(products, season)

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{title} | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/saison/{season}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title} | andreasstehmann-links">
    <meta property="og:description" content="{description[:160]}">
    <meta name="twitter:card" content="summary_large_image">
</head>
<body>
    {nav}
    {header}
    <main>
        {hero}
        {product_grid}
        {generate_newsletter_section("seasonal")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_gift_finder_page_new(occasion: str, data: dict, products_by_category: dict) -> str:
    """Generate a gift finder page with new design."""
    title = data.get('title', occasion.capitalize())
    description = data.get('description', '')
    categories = data.get('categories', {})

    breadcrumbs = [
        ('Startseite', '/'),
        ('Geschenkfinder', '/geschenke/'),
        (title, f'/geschenke/{occasion}/')
    ]

    # Build category sections
    category_sections = ''
    all_products_flat = []
    for cat_name, niches in categories.items():
        cat_products = []
        for niche_key in niches:
            niche_products = products_by_category.get(niche_key, [])
            cat_products.extend(niche_products[:1])  # 1 product per niche
            all_products_flat.extend(niche_products[:1])

        if cat_products:
            # Sort by rating + review_count
            cat_products.sort(key=lambda p: (p.get('rating', 0) * 10 + min(p.get('review_count', 0) / 100, 10)), reverse=True)
            cat_products = cat_products[:6]

            cards = ''.join(generate_product_card_v2(p, i, 'gift') for i, p in enumerate(cat_products))
            category_sections += f'''
            <section class="gift-category" aria-labelledby="gift-cat-{occasion}-{cat_name.replace(' ', '-')}">
                <div class="container">
                    <h3 id="gift-cat-{occasion}-{cat_name.replace(' ', '-')}" class="gift-category__title">{cat_name}</h3>
                    <div class="product-grid product-grid--gift">
                        {cards}
                    </div>
                </div>
            </section>'''

    # JSON-LD ItemList
    json_ld_items = []
    for i, p in enumerate(all_products_flat[:20]):
        item = {
            "@type": "ListItem",
            "position": i + 1,
            "item": {
                "@type": "Product",
                "name": p.get("name", ""),
                "url": p.get("affiliate_url", ""),
                "image": p.get("image", "")
            }
        }
        json_ld_items.append(json.dumps(item, ensure_ascii=False))
    json_ld_str = ', '.join(json_ld_items)

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{title} | Geschenkfinder | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/geschenke/{occasion}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title} | Geschenkfinder">
    <meta property="og:description" content="{description[:160]}">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "{title}",
        "description": "{description}",
        "numberOfItems": {len(all_products_flat)},
        "itemListElement": [{json_ld_str}]
    }}</script>
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="gift-intro" aria-labelledby="gift-intro-title">
            <div class="container">
                <p class="gift-intro__text">{description}</p>
            </div>
        </section>
        {category_sections}
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_situational_list_page_new(situation: str, data: dict, products_by_niche: dict) -> str:
    """Generate a situational checklist page with new design."""
    title = data.get('title', situation.replace('-', ' ').capitalize())
    description = data.get('description', '')
    niches = data.get('niches', [])

    breadcrumbs = [
        ('Startseite', '/'),
        ('Checklisten', '/checklisten/'),
        (title, f'/checklisten/{situation}/')
    ]

    # Build niche sections
    niche_sections = ''
    all_products_flat = []
    for niche_data in niches:
        niche_key = niche_data.get('key', '')
        niche_name = niche_data.get('name', niche_key)
        niche_products = products_by_niche.get(niche_key, [])

        if niche_products:
            # Budget tip
            budget_tip = niche_data.get('budget_tip', '')
            tip_html = f'<div class="situational-tip"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg><span>{budget_tip}</span></div>' if budget_tip else ''

            cards = ''.join(generate_product_card_v2(p, i, 'situational') for i, p in enumerate(niche_products[:5]))
            all_products_flat.extend(niche_products[:5])

            niche_sections += f'''
            <section class="situational-section" aria-labelledby="sit-{situation}-{niche_key}">
                <div class="container">
                    <header class="situational-section__header">
                        <h3 id="sit-{situation}-{niche_key}" class="situational-section__title">{niche_name}</h3>
                        {tip_html}
                    </header>
                    <div class="product-grid product-grid--situational">
                        {cards}
                    </div>
                </div>
            </section>'''

    # HowTo JSON-LD
    howto_steps = []
    for i, niche_data in enumerate(niches):
        niche_key = niche_data.get('key', '')
        niche_name = niche_data.get('name', niche_key)
        niche_products = products_by_niche.get(niche_key, [])
        if niche_products:
            product = niche_products[0]
            step = {
            "@type": "HowToStep",
            "position": i + 1,
            "name": niche_name,
            "text": f"Empfohlen: {product.get('name', '')}. {product.get('benefit', '')}",
            "url": product.get("affiliate_url", "")
        }
        howto_steps.append(json.dumps(step, ensure_ascii=False))
    howto_str = ', '.join(howto_steps)

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{title} | Checkliste | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/checklisten/{situation}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title} | Checkliste">
    <meta property="og:description" content="{description[:160]}">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "HowTo",
        "name": "{title}",
        "description": "{description}",
        "step": [{howto_str}]
    }}</script>
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="situational-intro" aria-labelledby="sit-intro-title">
            <div class="container">
                <p class="situational-intro__text">{description}</p>
            </div>
        </section>
        {niche_sections}
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_guide_page_new(guide: dict, content: str) -> str:
    """Generate a guide/article page with magazine-style layout."""
    slug = guide.get('slug', '')
    title = guide.get('title', '')
    excerpt = guide.get('excerpt', guide.get('description', ''))
    image = guide.get('image', '')
    category = guide.get('category', '')
    read_time = guide.get('read_time', '')
    updated = guide.get('updated', '')
    author = guide.get('author', 'Andreas Stehmann')
    toc = guide.get('toc', []) or []
    faqs = guide.get('faqs', [])

    breadcrumbs = [
        ('Startseite', '/'),
        ('Ratgeber', '/ratgeber/'),
        (title, f'/ratgeber/{slug}/')
    ]

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    # Table of contents
    toc_html = ''
    if toc:
        toc_items = ''.join(f'<li><a href="#{item.get("id", "")}">{item.get("title", "")}</a></li>' for item in toc)
        toc_html = f'''
        <aside class="guide-toc" aria-labelledby="toc-title">
            <h3 id="toc-title" class="guide-toc__title">Inhaltsverzeichnis</h3>
            <nav class="guide-toc__nav">
                <ul class="guide-toc__list">
                    {toc_items}
                </ul>
            </nav>
        </aside>'''

    # FAQs
    faq_html = ''
    if faqs:
        faq_items = ''
        for faq in faqs:
            q = faq.get('question', '')
            a = faq.get('answer', '')
            faq_items += f'''
            <article class="faq-item">
                <h3 class="faq-item__question">{q}</h3>
                <div class="faq-item__answer">{a}</div>
            </article>'''
        faq_html = f'''
        <section class="guide-faq" aria-labelledby="faq-title">
            <div class="container">
                <h2 id="faq-title" class="section-title">Häufige Fragen</h2>
                <div class="faq-grid">
                    {faq_items}
                </div>
            </div>
        </section>'''

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, excerpt, breadcrumbs)

    # Article content with enhanced styling
    article_content = content.replace('<h2', '<h2 class="guide-content__heading"').replace('<h3', '<h3 class="guide-content__subheading"').replace('<p', '<p class="guide-content__paragraph"').replace('<ul', '<ul class="guide-content__list"').replace('<ol', '<ol class="guide-content__list"').replace('<li', '<li class="guide-content__list-item"').replace('<img', '<figure class="guide-content__figure"><img').replace('</img>', '</img></figure>').replace('/>', '/></figure>')

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{excerpt[:160]}">
    <title>{title} | Ratgeber | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/ratgeber/{slug}/">
    <meta property="og:type" content="article">
    <meta property="og:title" content="{title} | Ratgeber">
    <meta property="og:description" content="{excerpt[:160]}">
    <meta property="og:image" content="{hi_res_url}">
    <meta name="twitter:card" content="summary_large_image">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "{title}",
        "description": "{excerpt}",
        "image": "{hi_res_url}",
        "author": {{"@type": "Person", "name": "{author}"}},
        "publisher": {{"@type": "Organization", "name": "andreasstehmann-links"}},
        "datePublished": "{guide.get('date', '')}",
        "dateModified": "{updated or guide.get('date', '')}"
    }}</script>
</head>
<body>
    {nav}
    {header}
    <main class="guide-main">
        <article class="guide-article">
            <header class="guide-article__header">
                <div class="guide-article__meta">
                    <span class="guide-article__category">{category}</span>
                    <span class="guide-article__read-time">{read_time} Min. Lesezeit</span>
                    <time class="guide-article__date" datetime="{updated or guide.get('date', '')}">Aktualisiert: {updated or guide.get('date', '')}</time>
                </div>
                <h1 class="guide-article__title">{title}</h1>
                <p class="guide-article__excerpt">{excerpt}</p>
                <div class="guide-article__author">Von {author}</div>
            </header>

            {f'<div class="guide-article__hero"><img src="{hi_res_url}" alt="{title}" class="guide-article__hero-image" loading="eager" width="1200" height="675"></div>' if hi_res_url else ''}

            <div class="guide-article__layout">
                <div class="guide-article__content">
                    {article_content}
                </div>
                {toc_html}
            </div>

            {faq_html}

            <footer class="guide-article__footer">
                <div class="guide-share" aria-label="Artikel teilen">
                    <span class="guide-share__label">Teilen:</span>
                    <a href="https://twitter.com/intent/tweet?text={title}&url=https://balu1705.github.io/andreasstehmann-links/ratgeber/{slug}/" class="guide-share__link" target="_blank" rel="noopener" aria-label="Auf X teilen">X</a>
                    <a href="https://www.linkedin.com/sharing/share-offsite/?url=https://balu1705.github.io/andreasstehmann-links/ratgeber/{slug}/" class="guide-share__link" target="_blank" rel="noopener" aria-label="Auf LinkedIn teilen">LinkedIn</a>
                    <a href="mailto:?subject={title}&body=https://balu1705.github.io/andreasstehmann-links/ratgeber/{slug}/" class="guide-share__link" aria-label="Per E-Mail teilen">E-Mail</a>
                </div>
            </footer>
        </article>
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_kaufberatung_page_new(kb: dict, comparison_table: str) -> str:
    """Generate a buying guide page."""
    slug = kb.get('slug', '')
    title = kb.get('title', '')
    description = kb.get('description', '')
    image = kb.get('image', '')
    niches = kb.get('niches', [])

    breadcrumbs = [
        ('Startseite', '/'),
        ('Kaufberatung', '/kaufberatung/'),
        (title, f'/kaufberatung/{slug}/')
    ]

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    # Build category sections
    category_sections = ''
    for niche_data in niches:
        niche_key = niche_data.get('key', '')
        niche_name = niche_data.get('name', niche_key)
        niche_products = niche_data.get('products', [])
        if niche_products:
            cards = ''.join(generate_product_card_v2(p, i, 'kaufberatung') for i, p in enumerate(niche_products))
            category_sections += f'''
            <section class="kb-category" aria-labelledby="kb-{slug}-{niche_key}">
                <div class="container">
                    <h3 id="kb-{slug}-{niche_key}" class="kb-category__title">{niche_name}</h3>
                    <div class="product-grid product-grid--kb">
                        {cards}
                    </div>
                </div>
            </section>'''

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{title} | Kaufberatung | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/kaufberatung/{slug}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title} | Kaufberatung">
    <meta property="og:description" content="{description[:160]}">
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="kb-intro" aria-labelledby="kb-intro-title">
            <div class="container">
                <p class="kb-intro__text">{description}</p>
            </div>
        </section>
        {comparison_table}
        {category_sections}
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''

def generate_product_card_v2(product, index, niche_slug=None, context='niche'):
    """Wrapper matching original signature."""
    ctx_map = {'niche': 'default', 'gift': 'gift', 'seasonal': 'seasonal', 
               'situational': 'situational', 'featured': 'featured', 'kaufberatung': 'default'}
    new_context = ctx_map.get(context, 'default')
    return _generate_product_card_v2(product, index, new_context)


def generate_niche_page(niche_slug, products, all_niches):
    """Generate niche page with new design."""
    niche_data = None
    for n in all_niches.values():
        if n.get('slug') == niche_slug or n.get('key') == niche_slug:
            niche_data = n
            break
    if not niche_data:
        niche_data = {'slug': niche_slug, 'name': niche_slug.replace('-', ' ').title(), 'description': ''}
    
    related = []
    niche_cat = niche_data.get('category', '')
    for n in all_niches.values():
        if n.get('slug') != niche_slug and n.get('category') == niche_cat:
            related.append(n)
    
    return generate_niche_page_new(niche_data, products, related[:4])


def generate_category_page(category_name, niches_in_cat, all_products):
    """Generate topic world page with new design."""
    topic_data = {
        'slug': category_name.lower().replace(' ', '-'),
        'name': category_name,
        'description': f'Entdecke die besten Produkte in der Kategorie {category_name}.',
        'niche_count': len(niches_in_cat),
        'product_count': sum(len(all_products.get(n, [])) for n in niches_in_cat)
    }
    
    niche_cards = []
    for niche_key in niches_in_cat:
        niche_products = all_products.get(niche_key, [])
        if niche_products:
            niche_meta = {'slug': niche_key, 'name': niche_key.replace('-', ' ').title(), 'products': niche_products}
            niche_cards.append(niche_meta)
    
    return generate_topic_world_page_new(topic_data, niche_cards)


def generate_homepage(all_products):
    """Generate homepage with new design."""
    topics = build_homepage_topics()
    featured = get_featured_products(all_products)
    seasonal_products = get_all_seasonal_products(all_products)
    return generate_homepage_new(topics[:6], seasonal_products, featured)


def generate_blog_article(niche_slug, products, all_products):
    """Generate guide/article page with new magazine design."""
    guide_data = {
        'slug': niche_slug,
        'title': niche_slug.replace('-', ' ').title(),
        'excerpt': 'Ein umfassender Ratgeber.',
        'image': '',
        'category': 'Ratgeber',
        'read_time': '10',
        'updated': '2024',
        'author': 'Andreas Stehmann',
        'toc': [],
        'faqs': []
    }
    content = build_guide_content(products)
    return generate_guide_page_new(guide_data, content)


# Kaufberatung Guides - one per main category
KAUFBERATUNG_GUIDES = {
    "wohn-haushalt": {
        "title": "Kaufberatung Wohnen & Haushalt",
        "subtitle": "Einrichten, Organisieren, Pflegen – die besten Produkte für dein Zuhause",
        "description": "Ob Bad-Organisation, Balkon-Möbel oder Saugroboter: Wir haben die wichtigsten Kategorien für dich getestet und die besten Empfehlungen zusammengestellt.",
        "categories": CATEGORIES["Wohnen & Haushalt"],
        "criteria": ["Qualität & Langlebigkeit", "Preis-Leistung", "Design", "Kundenbewertungen (≥ 4,0)", "Verfügbarkeit (Prime)"]
    },
    "kueche-kochen": {
        "title": "Kaufberatung Küche & Kochen",
        "subtitle": "Kochen, Backen, Genießen – Equipment, das Spaß macht und hält",
        "description": "Vom Kaffeevollautomaten bis zum Schmoren: Die besten Küchenhelfer für Hobbyköche und Genießer.",
        "categories": CATEGORIES["Küche & Kochen"],
        "criteria": ["Funktionalität", "Materialqualität", "Reinigung", "Kundenbewertungen (≥ 4,0)", "Preis-Leistung"]
    },
    "beauty-pflege": {
        "title": "Kaufberatung Beauty & Pflege",
        "subtitle": "Wellness, Duft, Pflege – Produkte, die deinen Alltag verschönern",
        "description": "Von Duftkerzen über Parfum bis zu Wellness-Produkten: Kuratierte Empfehlungen für deine Pflege-Routine.",
        "categories": CATEGORIES["Beauty & Pflege"],
        "criteria": ["Inhaltsstoffe", "Hautverträglichkeit", "Duftqualität", "Kundenbewertungen (≥ 4,0)", "Preis-Leistung"]
    },
    "baby-familie": {
        "title": "Kaufberatung Baby & Familie",
        "subtitle": "Sicher, praktisch, liebevoll – das Beste für die Kleinsten",
        "description": "Von der Erstausstattung bis zum Kinderzimmer: Was Eltern wirklich brauchen.",
        "categories": CATEGORIES["Baby & Familie"],
        "criteria": ["Sicherheit (GS/CE)", "Schadstofffrei", "Praktikabilität", "Kundenbewertungen (≥ 4,0)", "Langlebigkeit"]
    },
    "fitness-sport": {
        "title": "Kaufberatung Fitness & Sport",
        "subtitle": "Training, Erholung, Outdoor – Equipment für deine Ziele",
        "description": "Home-Gym, Laufausrüstung, Yoga & mehr: Die besten Produkte für dein Training zuhause und unterwegs.",
        "categories": CATEGORIES["Fitness & Sport"],
        "criteria": ["Funktionalität", "Platzbedarf", "Vielseitigkeit", "Kundenbewertungen (≥ 4,0)", "Preis-Leistung"]
    },
    "technik-gaming": {
        "title": "Kaufberatung Technik & Gaming",
        "subtitle": "Monitore, Smart Home, Gaming – Technik, die begeistert",
        "description": "Gaming-Monitore, Smart-Home-Systeme, Kameras & Zubehör: Technik-Kaufberatung für Enthusiasten.",
        "categories": CATEGORIES["Technik & Gaming"],
        "criteria": ["Performance", "Kompatibilität", "Zukunftssicherheit", "Kundenbewertungen (≥ 4,0)", "Preis-Leistung"]
    },
    "lifestyle-mehr": {
        "title": "Kaufberatung Lifestyle & Mehr",
        "subtitle": "Bücher, Finanzen, Produktivität – Tools für ein besseres Leben",
        "description": "Von Finanz-Tools über Produktivitätssysteme bis zu Buchempfehlungen: Kuratiert für deinen Alltag.",
        "categories": CATEGORIES["Lifestyle & Mehr"],
        "criteria": ["Nutzen", "Umsetzbarkeit", "Qualität", "Kundenbewertungen (≥ 4,0)", "Preis-Leistung"]
    }
}


def generate_kaufberatung_pages(output_path, all_products):
    """Generate all kaufberatung pages with new design."""
    from pathlib import Path
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # This iterates over KAUFBERATUNG_GUIDES global
    for kb_key, kb_data in KAUFBERATUNG_GUIDES.items():
        # Build comparison table and niche products
        comparison_table = build_kb_comparison_table(kb_data)
        page_html = generate_kaufberatung_page_new(kb_data, comparison_table)
        kb_dir = output_path / kb_key
        kb_dir.mkdir(parents=True, exist_ok=True)
        (kb_dir / 'index.html').write_text(page_html, encoding='utf-8')


def generate_seasonal_world_pages(output_path, all_products):
    """Generate all seasonal pages with new design."""
    from pathlib import Path
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    seasons = ['fruehling', 'sommer', 'herbst', 'weihnachten']
    for season in seasons:
        season_data = get_seasonal_data(season)
        products = get_seasonal_products(season, all_products)
        page_html = generate_seasonal_page_new(season, season_data, products)
        season_dir = output_path / season
        season_dir.mkdir(parents=True, exist_ok=True)
        (season_dir / 'index.html').write_text(page_html, encoding='utf-8')


def generate_newsletter_section(context="general"):
    """Generate newsletter section with new design."""
    ctx_map = {'general': 'homepage', 'guides': 'guides', 'seasonal': 'seasonal'}
    return _generate_newsletter_section(ctx_map.get(context, 'homepage'))


def generate_gift_finder_pages(output_path, all_products):
    """Generate all gift finder pages with new design."""
    from pathlib import Path
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    for occasion, data in GIFT_GUIDES.items():
        products_by_category = {}
        for cat_name, niches in data.get('categories', {}).items():
            cat_products = []
            for niche_key in niches:
                cat_products.extend(all_products.get(niche_key, []))
            products_by_category[cat_name] = cat_products
        
        page_html = generate_gift_finder_page_new(occasion, data, products_by_category)
        occasion_dir = output_path / occasion
        occasion_dir.mkdir(parents=True, exist_ok=True)
        (occasion_dir / 'index.html').write_text(page_html, encoding='utf-8')


def generate_situational_list_pages(output_path, all_products):
    """Generate all situational list pages with new design."""
    from pathlib import Path
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    for situation, data in SITUATIONAL_LISTS.items():
        products_by_niche = {}
        for niche_data in data.get('niches', []):
            niche_key = niche_data.get('key', '')
            products_by_niche[niche_key] = all_products.get(niche_key, [])
        
        page_html = generate_situational_list_page_new(situation, data, products_by_niche)
        situation_dir = output_path / situation
        situation_dir.mkdir(parents=True, exist_ok=True)
        (situation_dir / 'index.html').write_text(page_html, encoding='utf-8')


def generate_gift_guide_pages(output_path, all_products):
    """Generate gift guide overview page."""
    from pathlib import Path
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    cards = ''.join(generate_gift_finder_card(k, v) for k, v in GIFT_GUIDES.items())
    nav = generate_navigation()
    footer = generate_footer()
    breadcrumbs = [('Startseite', '/'), ('Geschenkfinder', '/geschenke/')]
    header = generate_page_header('Geschenkfinder', 'Finde das perfekte Geschenk für jeden Anlass', breadcrumbs)
    
    page_html = f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Geschenkfinder | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/geschenke/">
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="gift-overview">
            <div class="container">
                <div class="gift-grid">{cards}</div>
            </div>
        </section>
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body></html>'''
    
    (output_path / 'index.html').write_text(page_html, encoding='utf-8')


def generate_blog_index(all_products):
    """Generate blog/guide index page."""
    blog_slugs = [slug for slug, products in all_products.items() if products]
    cards = ''.join(
        f'<article class="guide-card"><div class="guide-content"><span class="guide-category">{NICHE_NAMES.get(slug, slug.replace("-", " ").title())}</span>'
        f'<h3><a href="/andreasstehmann-links/blog/{slug}/">{NICHE_NAMES.get(slug, slug.replace("-", " ").title())}</a></h3>'
        f'<a href="/andreasstehmann-links/blog/{slug}/" class="guide-cta">Zum Ratgeber &rarr;</a></div></article>'
        for slug in blog_slugs[:20]
    )
    
    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header('Blog & Ratgeber', 'Unsere Kaufberatungen und Produkttests', [('Startseite', '/')])
    
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Blog & Ratgeber | andreasstehmann-links</title>
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="guides-overview">
            <div class="container">
                <header class="section-header">
                    <h2>Unsere Ratgeber</h2>
                </header>
                <div class="guides-grid">{cards}</div>
            </div>
        </section>
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_blog_pages(all_products):
    """Generate all blog/guide pages - returns list of slugs that have products."""
    return [slug for slug, products in all_products.items() if products]


def generate_season_overview_page(output_path):
    """Generate seasonal overview page."""
    from pathlib import Path
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    seasons = ['fruehling', 'sommer', 'herbst', 'weihnachten']
    cards = ''.join(generate_season_teaser_card(s) for s in seasons)
    nav = generate_navigation()
    footer = generate_footer()
    breadcrumbs = [('Startseite', '/'), ('Saisonale Highlights', '/saison/')]
    header = generate_page_header('Saisonale Highlights', 'Die richtigen Produkte zur richtigen Zeit', breadcrumbs)
    
    page_html = f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Saisonale Highlights | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/saison/">
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="season-overview">
            <div class="container">
                <div class="season-teaser-grid">{cards}</div>
            </div>
        </section>
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body></html>'''
    
    (output_path / 'index.html').write_text(page_html, encoding='utf-8')


def generate_gift_overview_page(output_path):
    """Generate gift overview page."""
    return generate_gift_guide_pages(output_path, {})


def generate_situational_overview_page(output_path):
    """Generate situational overview page."""
    from pathlib import Path
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    cards = ''.join(generate_situational_list_card(k, v) for k, v in SITUATIONAL_LISTS.items())
    nav = generate_navigation()
    footer = generate_footer()
    breadcrumbs = [('Startseite', '/'), ('Checklisten', '/checklisten/')]
    header = generate_page_header('Situative Checklisten', 'Alles für deine Lebenssituation', breadcrumbs)
    
    page_html = f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Checklisten | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/checklisten/">
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="situational-overview">
            <div class="container">
                <div class="situational-grid">{cards}</div>
            </div>
        </section>
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body></html>'''
    
    (output_path / 'index.html').write_text(page_html, encoding='utf-8')


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def build_homepage_topics():
    """Build topic data for homepage from NICHE_MAPPING."""
    topics = []
    # This would iterate over NICHE_MAPPING categories
    # For now return empty - will be populated from global
    return topics


def get_featured_products(all_products):
    """Get featured products for homepage."""
    featured = []
    for products in all_products.values():
        for p in products:
            if p.get('featured') or p.get('rating', 0) >= 4.5:
                featured.append(p)
                if len(featured) >= 6:
                    return featured
    return featured[:6]


def get_all_seasonal_products(all_products):
    """Get seasonal products grouped by season."""
    return {}


def get_seasonal_data(season):
    """Get seasonal metadata."""
    data = {
        'fruehling': {'description': 'Frische Ideen für den Frühling.', 'hero_image': ''},
        'sommer': {'description': 'Alles für den perfekten Sommer.', 'hero_image': ''},
        'herbst': {'description': 'Gemütliche Herbst-Empfehlungen.', 'hero_image': ''},
        'weihnachten': {'description': 'Die besten Geschenkideen zu Weihnachten.', 'hero_image': ''}
    }
    return data.get(season, {'description': '', 'hero_image': ''})


def get_seasonal_products(season, all_products):
    """Get products for a season."""
    season_niches = {
        'fruehling': ['garten', 'balkon', 'outdoor'],
        'sommer': ['grillen', 'camping', 'reise'],
        'herbst': ['deko', 'kerzen', 'kuschelig'],
        'weihnachten': ['geschenke', 'deko-weihnachten', 'backen']
    }
    niches = season_niches.get(season, [])
    products = []
    for n in niches:
        products.extend(all_products.get(n, []))
    return products[:12]


def build_guide_content(products):
    """Build guide article content from products."""
    sections = []
    for i, p in enumerate(products[:5]):
        name = p.get('name', 'Produkt')
        desc = p.get('description', '')
        benefit = p.get('benefit', '')
        sections.append(f'<h2>{name}</h2><p>{desc}</p><p><strong>Warum wir es empfehlen:</strong> {benefit}</p>')
    return '\n'.join(sections)


def build_kb_comparison_table(kb_data):
    """Build comparison table for kaufberatung."""
    return ''


def generate_topic_world_page_new(topic_data, niche_cards):
    """Generate topic world page using new design."""
    cards_html = ''.join(generate_topic_world_card(n) for n in niche_cards)
    nav = generate_navigation()
    footer = generate_footer()
    breadcrumbs = [
        ('Startseite', '/'),
        ('Themenwelten', '/themen/'),
        (topic_data['name'], f"/themen/{topic_data['slug']}/")
    ]
    header = generate_page_header(topic_data['name'], topic_data.get('description', ''), breadcrumbs)
    
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{topic_data.get('description', '')[:160]}">
    <title>{topic_data['name']} | Themenwelten | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/themen/{topic_data['slug']}/">
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="topic-world" aria-labelledby="topic-title">
            <div class="container">
                <div class="topic-grid">
                    {cards_html}
                </div>
            </div>
        </section>
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_assets():
    """Generate CSS and JavaScript for the website."""
    
    css = '''
/* ==========================================================================
   DESIGN TOKENS & CUSTOM PROPERTIES
   ========================================================================== */
:root {
  /* Colors - Warm, minimalist lifestyle palette */
  --color-bg: #faf9f6;                    /* Warm off-white/cream */
  --color-bg-elevated: #ffffff;           /* Pure white for cards */
  --color-bg-subtle: #f3f1ec;             /* Subtle beige for sections */
  --color-bg-dark: #1a1a18;               /* Near-black for dark sections */
  --color-text: #1c1c1a;                  /* Anthracit - primary text */
  --color-text-muted: #6b6965;            /* Muted text */
  --color-text-light: #9a9894;            /* Light text */
  --color-text-on-dark: #faf9f6;          /* Text on dark backgrounds */
  
  --color-primary: #4a6b5a;               /* Sage green - primary */
  --color-primary-hover: #3d5a4d;         /* Darker sage */
  --color-primary-light: #e8efe9;         /* Light sage for backgrounds */
  --color-primary-muted: #8ba897;         /* Muted sage */
  
  --color-accent: #c4a47a;                /* Caramel/warm gold accent */
  --color-accent-hover: #b3926b;          /* Darker caramel */
  --color-accent-light: #f5efe8;          /* Light caramel */
  
  --color-border: #e5e2dc;                /* Subtle border */
  --color-border-strong: #d4d1cb;         /* Stronger border */
  --color-border-focus: #4a6b5a;          /* Focus border */
  
  --color-success: #5a7a5a;               /* Success green */
  --color-warning: #c49a4a;               /* Warning amber */
  --color-error: #b85c4a;                 /* Error red */
  
  /* Affiliate/Amazon colors */
  --color-amazon: #ff9900;
  --color-amazon-hover: #e68900;
  --color-amazon-light: #fff4e6;
  
  /* Spacing Scale (4px base) */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;
  --space-12: 48px;
  --space-16: 64px;
  --space-20: 80px;
  --space-24: 96px;
  
  /* Typography */
  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --font-serif: 'Source Serif 4', Georgia, Cambria, 'Times New Roman', serif;
  --font-mono: 'JetBrains Mono', 'Fira Code', monospace;
  
  --text-xs: 0.75rem;    /* 12px */
  --text-sm: 0.875rem;   /* 14px */
  --text-base: 1rem;     /* 16px */
  --text-lg: 1.125rem;   /* 18px */
  --text-xl: 1.25rem;    /* 20px */
  --text-2xl: 1.5rem;    /* 24px */
  --text-3xl: 1.875rem;  /* 30px */
  --text-4xl: 2.25rem;   /* 36px */
  --text-5xl: 3rem;      /* 48px */
  
  --leading-tight: 1.1;
  --leading-snug: 1.375;
  --leading-normal: 1.5;
  --leading-relaxed: 1.625;
  
  --font-light: 300;
  --font-normal: 400;
  --font-medium: 500;
  --font-semibold: 600;
  --font-bold: 700;
  
  /* Border Radius */
  --radius-none: 0;
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-xl: 16px;
  --radius-2xl: 24px;
  --radius-full: 9999px;
  
  /* Shadows */
  --shadow-xs: 0 1px 2px rgba(0, 0, 0, 0.03);
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.05), 0 1px 2px rgba(0, 0, 0, 0.03);
  --shadow-md: 0 4px 6px rgba(0, 0, 0, 0.04), 0 2px 4px rgba(0, 0, 0, 0.03);
  --shadow-lg: 0 10px 15px rgba(0, 0, 0, 0.04), 0 4px 6px rgba(0, 0, 0, 0.02);
  --shadow-xl: 0 20px 25px rgba(0, 0, 0, 0.05), 0 10px 10px rgba(0, 0, 0, 0.02);
  --shadow-inner: inset 0 2px 4px rgba(0, 0, 0, 0.03);
  
  /* Transitions */
  --transition-fast: 120ms ease-out;
  --transition-base: 200ms ease-out;
  --transition-slow: 300ms ease-out;
  
  /* Container */
  --container-max: 1200px;
  --container-padding: var(--space-6);
  
  /* Header height */
  --header-height: 72px;
  
  /* Z-index */
  --z-dropdown: 100;
  --z-sticky: 200;
  --z-fixed: 300;
  --z-modal-backdrop: 400;
  --z-modal: 500;
  --z-toast: 600;
  --z-tooltip: 700;
}

/* Dark mode support (optional, for future) */
@media (prefers-color-scheme: dark) {
  :root {
    --color-bg: #1a1a18;
    --color-bg-elevated: #232320;
    --color-bg-subtle: #2a2a27;
    --color-bg-dark: #faf9f6;
    --color-text: #faf9f6;
    --color-text-muted: #a8a6a2;
    --color-text-light: #8a8884;
    --color-text-on-dark: #1a1a18;
    --color-border: #3a3a36;
    --color-border-strong: #4a4a46;
    --color-primary-light: #2d3d33;
    --color-accent-light: #3d362d;
    --color-amazon-light: #3d2f1a;
  }
}

/* ==========================================================================
   RESET & BASE STYLES
   ========================================================================== */
*, *::before, *::after {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

html {
  font-size: 16px;
  scroll-behavior: smooth;
  -webkit-text-size-adjust: 100%;
}

@media (max-width: 480px) {
  html { font-size: 15px; }
}

body {
  font-family: var(--font-sans);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  color: var(--color-text);
  background-color: var(--color-bg);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-rendering: optimizeLegibility;
}

img, picture, video, canvas, svg {
  display: block;
  max-width: 100%;
  height: auto;
}

a {
  color: inherit;
  text-decoration: none;
}

a:hover {
  text-decoration: none;
}

button {
  font-family: inherit;
  font-size: inherit;
  line-height: inherit;
  background: none;
  border: none;
  cursor: pointer;
}

input, textarea, select {
  font-family: inherit;
  font-size: inherit;
  line-height: inherit;
}

ul, ol {
  list-style: none;
}

h1, h2, h3, h4, h5, h6 {
  font-family: var(--font-sans);
  font-weight: var(--font-bold);
  line-height: var(--leading-tight);
  color: var(--color-text);
}

h1 { font-size: var(--text-4xl); }
h2 { font-size: var(--text-3xl); }
h3 { font-size: var(--text-2xl); }
h4 { font-size: var(--text-xl); }
h5 { font-size: var(--text-lg); }
h6 { font-size: var(--text-base); }

@media (max-width: 768px) {
  h1 { font-size: var(--text-3xl); }
  h2 { font-size: var(--text-2xl); }
  h3 { font-size: var(--text-xl); }
}

p {
  margin-bottom: var(--space-4);
  line-height: var(--leading-relaxed);
}

p:last-child { margin-bottom: 0; }

strong, b { font-weight: var(--font-semibold); }

/* Focus visible for accessibility */
:focus-visible {
  outline: 3px solid var(--color-border-focus);
  outline-offset: 2px;
}

:focus:not(:focus-visible) { outline: none; }

/* Screen reader only */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

/* Selection */
::selection {
  background: var(--color-primary-light);
  color: var(--color-primary);
}

/* ==========================================================================
   LAYOUT UTILITIES
   ========================================================================== */
.container {
  width: 100%;
  max-width: var(--container-max);
  margin: 0 auto;
  padding: 0 var(--container-padding);
}

@media (max-width: 640px) {
  .container { padding: 0 var(--space-4); }
}

/* Grid */
.grid {
  display: grid;
  gap: var(--space-6);
}

.grid-2 { grid-template-columns: repeat(2, 1fr); }
.grid-3 { grid-template-columns: repeat(3, 1fr); }
.grid-4 { grid-template-columns: repeat(4, 1fr); }

@media (max-width: 1024px) {
  .grid-4 { grid-template-columns: repeat(2, 1fr); }
  .grid-3 { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 640px) {
  .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; }
}

/* Flex utilities */
.flex { display: flex; }
.flex-col { flex-direction: column; }
.items-center { align-items: center; }
.items-start { align-items: flex-start; }
.items-end { align-items: flex-end; }
.justify-center { justify-content: center; }
.justify-between { justify-content: space-between; }
.justify-start { justify-content: flex-start; }
.gap-1 { gap: var(--space-1); }
.gap-2 { gap: var(--space-2); }
.gap-3 { gap: var(--space-3); }
.gap-4 { gap: var(--space-4); }
.gap-5 { gap: var(--space-5); }
.gap-6 { gap: var(--space-6); }
.gap-8 { gap: var(--space-8); }

/* Spacing */
.mt-1 { margin-top: var(--space-1); }
.mt-2 { margin-top: var(--space-2); }
.mt-3 { margin-top: var(--space-3); }
.mt-4 { margin-top: var(--space-4); }
.mt-5 { margin-top: var(--space-5); }
.mt-6 { margin-top: var(--space-6); }
.mt-8 { margin-top: var(--space-8); }
.mt-10 { margin-top: var(--space-10); }
.mt-12 { margin-top: var(--space-12); }
.mt-16 { margin-top: var(--space-16); }

.mb-1 { margin-bottom: var(--space-1); }
.mb-2 { margin-bottom: var(--space-2); }
.mb-3 { margin-bottom: var(--space-3); }
.mb-4 { margin-bottom: var(--space-4); }
.mb-5 { margin-bottom: var(--space-5); }
.mb-6 { margin-bottom: var(--space-6); }
.mb-8 { margin-bottom: var(--space-8); }
.mb-10 { margin-bottom: var(--space-10); }
.mb-12 { margin-bottom: var(--space-12); }
.mb-16 { margin-bottom: var(--space-16); }

.py-4 { padding-top: var(--space-4); padding-bottom: var(--space-4); }
.py-6 { padding-top: var(--space-6); padding-bottom: var(--space-6); }
.py-8 { padding-top: var(--space-8); padding-bottom: var(--space-8); }
.py-10 { padding-top: var(--space-10); padding-bottom: var(--space-10); }
.py-12 { padding-top: var(--space-12); padding-bottom: var(--space-12); }
.py-16 { padding-top: var(--space-16); padding-bottom: var(--space-16); }
.py-20 { padding-top: var(--space-20); padding-bottom: var(--space-20); }
.py-24 { padding-top: var(--space-24); padding-bottom: var(--space-24); }

.px-4 { padding-left: var(--space-4); padding-right: var(--space-4); }
.px-6 { padding-left: var(--space-6); padding-right: var(--space-6); }

/* ==========================================================================
   BUTTONS
   ========================================================================== */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-6);
  font-size: var(--text-sm);
  font-weight: var(--font-semibold);
  line-height: 1.5;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
  white-space: nowrap;
  text-decoration: none;
  min-height: 44px; /* Touch target */
  min-width: 44px;
}

.btn:disabled,
.btn[aria-disabled="true"] {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-sm {
  padding: var(--space-2) var(--space-4);
  font-size: var(--text-xs);
  min-height: 36px;
}

.btn-lg {
  padding: var(--space-4) var(--space-8);
  font-size: var(--text-base);
  min-height: 52px;
}

/* Primary - Sage Green */
.btn-primary {
  background: var(--color-primary);
  color: var(--color-text-on-dark);
  border: 2px solid var(--color-primary);
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-primary-hover);
  border-color: var(--color-primary-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

.btn-primary:active:not(:disabled) {
  transform: translateY(0);
}

/* Secondary - Outline Sage */
.btn-secondary {
  background: transparent;
  color: var(--color-primary);
  border: 2px solid var(--color-primary);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--color-primary-light);
  transform: translateY(-1px);
}

/* Accent - Caramel */
.btn-accent {
  background: var(--color-accent);
  color: var(--color-text-on-dark);
  border: 2px solid var(--color-accent);
}

.btn-accent:hover:not(:disabled) {
  background: var(--color-accent-hover);
  border-color: var(--color-accent-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

/* Amazon - Orange */
.btn-amazon {
  background: var(--color-amazon);
  color: #1a1a18;
  border: 2px solid var(--color-amazon);
  font-weight: var(--font-bold);
}

.btn-amazon:hover:not(:disabled) {
  background: var(--color-amazon-hover);
  border-color: var(--color-amazon-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

/* Ghost - Subtle */
.btn-ghost {
  background: transparent;
  color: var(--color-text);
  border: 2px solid transparent;
}

.btn-ghost:hover:not(:disabled) {
  background: var(--color-bg-subtle);
  border-color: var(--color-border);
}

/* Outline */
.btn-outline {
  background: transparent;
  color: var(--color-text);
  border: 2px solid var(--color-border-strong);
}

.btn-outline:hover:not(:disabled) {
  background: var(--color-bg-subtle);
  border-color: var(--color-text-muted);
}

/* Full width */
.btn-block { width: 100%; }

/* ==========================================================================
   HEADER & NAVIGATION
   ========================================================================== */
.site-header {
  position: sticky;
  top: 0;
  z-index: var(--z-sticky);
  background: rgba(250, 249, 246, 0.95);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--color-border);
  height: var(--header-height);
}

@supports not (backdrop-filter: blur(12px)) {
  .site-header { background: var(--color-bg); }
}

.header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  gap: var(--space-6);
}

/* Logo */
.logo {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  font-size: var(--text-xl);
  font-weight: var(--font-bold);
  color: var(--color-text);
  text-decoration: none;
  flex-shrink: 0;
}

.logo:hover { color: var(--color-primary); }

.logo-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  background: var(--color-primary);
  color: var(--color-text-on-dark);
  border-radius: var(--radius-md);
  font-size: var(--text-lg);
}

.logo-text { display: none; }

@media (min-width: 768px) {
  .logo-text { display: block; }
}

/* Main Navigation */
.main-nav { flex: 1; display: flex; justify-content: flex-end; }

.nav-menu {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  flex-wrap: wrap;
}

.nav-menu a {
  display: block;
  padding: var(--space-2) var(--space-4);
  font-size: var(--text-sm);
  font-weight: var(--font-medium);
  color: var(--color-text-muted);
  border-radius: var(--radius-md);
  transition: all var(--transition-fast);
  white-space: nowrap;
}

.nav-menu a:hover,
.nav-menu a[aria-current="page"] {
  color: var(--color-primary);
  background: var(--color-primary-light);
}

.nav-menu a[aria-current="page"] {
  font-weight: var(--font-semibold);
}

/* Mobile Menu Toggle */
.nav-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: var(--radius-md);
  color: var(--color-text);
  background: transparent;
}

.nav-toggle:hover { background: var(--color-bg-subtle); }

.hamburger {
  position: relative;
  width: 24px;
  height: 2px;
  background: currentColor;
  border-radius: 2px;
  transition: background var(--transition-fast);
}

.hamburger::before,
.hamburger::after {
  content: '';
  position: absolute;
  left: 0;
  width: 100%;
  height: 2px;
  background: currentColor;
  border-radius: 2px;
  transition: transform var(--transition-base);
}

.hamburger::before { top: -7px; }
.hamburger::after { bottom: -7px; }

.nav-toggle[aria-expanded="true"] .hamburger { background: transparent; }
.nav-toggle[aria-expanded="true"] .hamburger::before { transform: translateY(7px) rotate(45deg); }
.nav-toggle[aria-expanded="true"] .hamburger::after { transform: translateY(-7px) rotate(-45deg); }

@media (min-width: 768px) {
  .nav-toggle { display: none; }
}

/* Mobile Menu */
@media (max-width: 767px) {
  .nav-menu {
    position: fixed;
    top: var(--header-height);
    left: 0;
    right: 0;
    bottom: 0;
    background: var(--color-bg-elevated);
    flex-direction: column;
    align-items: stretch;
    padding: var(--space-6);
    gap: var(--space-2);
    overflow-y: auto;
    transform: translateX(100%);
    transition: transform var(--transition-base);
    box-shadow: var(--shadow-xl);
    border-left: 1px solid var(--color-border);
  }
  
  .nav-menu.open { transform: translateX(0); }
  
  .nav-menu a {
    padding: var(--space-4) var(--space-5);
    font-size: var(--text-base);
    text-align: center;
    border-radius: var(--radius-lg);
  }
}

/* ==========================================================================
   HERO SECTION
   ========================================================================== */
.hero {
  position: relative;
  padding: var(--space-16) 0 var(--space-20);
  background: linear-gradient(180deg, var(--color-bg) 0%, var(--color-bg-subtle) 100%);
  overflow: hidden;
}

.hero::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 400 400' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)'/%3E%3C/svg%3E");
  opacity: 0.02;
  pointer-events: none;
}

.hero-content {
  position: relative;
  max-width: 720px;
  text-align: center;
  margin: 0 auto;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-1) var(--space-4);
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  color: var(--color-primary);
  background: var(--color-primary-light);
  border-radius: var(--radius-full);
  margin-bottom: var(--space-6);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.hero-title {
  font-size: clamp(var(--text-3xl), 5vw, var(--text-5xl));
  font-weight: var(--font-bold);
  line-height: var(--leading-tight);
  color: var(--color-text);
  margin-bottom: var(--space-6);
  letter-spacing: -0.02em;
}

.hero-subtitle {
  font-size: clamp(var(--text-lg), 2.5vw, var(--text-xl));
  line-height: var(--leading-relaxed);
  color: var(--color-text-muted);
  margin-bottom: var(--space-10);
  max-width: 560px;
  margin-left: auto;
  margin-right: auto;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-4);
  justify-content: center;
  margin-bottom: var(--space-16);
}

.hero-trust {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: var(--space-6);
  padding-top: var(--space-8);
  border-top: 1px solid var(--color-border);
  color: var(--color-text-light);
  font-size: var(--text-sm);
}

.trust-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.trust-item svg { width: 18px; height: 18px; }

/* ==========================================================================
   SECTION HEADINGS
   ========================================================================== */
.section-header {
  text-align: center;
  max-width: 640px;
  margin: 0 auto var(--space-12);
}

.section-label {
  display: inline-block;
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--color-primary);
  margin-bottom: var(--space-3);
}

.section-title {
  font-size: clamp(var(--text-2xl), 3.5vw, var(--text-4xl));
  font-weight: var(--font-bold);
  line-height: var(--leading-tight);
  color: var(--color-text);
  margin-bottom: var(--space-4);
}

.section-description {
  font-size: var(--text-lg);
  line-height: var(--leading-relaxed);
  color: var(--color-text-muted);
}

/* ==========================================================================
   TOPIC WORLDS / CATEGORY GRID
   ========================================================================== */
.topic-worlds { padding: var(--space-16) 0; }

.topic-world-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--space-6);
}

.topic-world-card {
  position: relative;
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-xl);
  overflow: hidden;
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  text-decoration: none;
  transition: all var(--transition-base);
  min-height: 320px;
}

.topic-world-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-xl);
  border-color: var(--color-border-strong);
}

.topic-world-image {
  position: relative;
  width: 100%;
  aspect-ratio: 4/3;
  overflow: hidden;
}

.topic-world-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--transition-slow);
}

.topic-world-card:hover .topic-world-image img {
  transform: scale(1.03);
}

.topic-world-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, transparent 40%, rgba(28, 28, 26, 0.7) 100%);
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  padding: var(--space-6);
  color: var(--color-text-on-dark);
}

.topic-world-category {
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  opacity: 0.8;
  margin-bottom: var(--space-2);
}

.topic-world-title {
  font-size: var(--text-xl);
  font-weight: var(--font-bold);
  line-height: var(--leading-snug);
  margin-bottom: var(--space-1);
}

.topic-world-count {
  font-size: var(--text-sm);
  opacity: 0.9;
}

.topic-world-cta {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  margin-top: var(--space-4);
  padding: var(--space-2) var(--space-4);
  font-size: var(--text-sm);
  font-weight: var(--font-semibold);
  color: var(--color-text-on-dark);
  background: var(--color-primary);
  border-radius: var(--radius-full);
  width: fit-content;
  transition: all var(--transition-fast);
}

.topic-world-card:hover .topic-world-cta {
  background: var(--color-accent);
  transform: translateX(4px);
}

.topic-world-cta svg { width: 18px; height: 18px; transition: transform var(--transition-fast); }
.topic-world-card:hover .topic-world-cta svg { transform: translateX(2px); }

/* ==========================================================================
   SEASONAL HIGHLIGHTS
   ========================================================================== */
.seasonal-highlights { padding: var(--space-16) 0; background: var(--color-bg-subtle); }

.seasonal-hero {
  position: relative;
  border-radius: var(--radius-2xl);
  overflow: hidden;
  margin-bottom: var(--space-10);
  min-height: 360px;
}

.seasonal-hero-image {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.seasonal-hero-content {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: center;
  height: 100%;
  padding: var(--space-12);
  background: linear-gradient(90deg, rgba(28, 28, 26, 0.85) 0%, rgba(28, 28, 26, 0.3) 60%, transparent 100%);
  color: var(--color-text-on-dark);
}

.seasonal-badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: var(--color-accent);
  color: var(--color-text-on-dark);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-full);
  width: fit-content;
  margin-bottom: var(--space-4);
}

.seasonal-title {
  font-size: clamp(var(--text-3xl), 4vw, var(--text-5xl));
  font-weight: var(--font-bold);
  line-height: var(--leading-tight);
  margin-bottom: var(--space-4);
}

.seasonal-description {
  font-size: var(--text-lg);
  line-height: var(--leading-relaxed);
  opacity: 0.9;
  max-width: 480px;
  margin-bottom: var(--space-8);
}

.seasonal-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: var(--space-6);
}

.seasonal-card {
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-xl);
  overflow: hidden;
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  transition: all var(--transition-base);
}

.seasonal-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
  border-color: var(--color-border-strong);
}

.seasonal-card-image {
  position: relative;
  width: 100%;
  aspect-ratio: 4/3;
  overflow: hidden;
}

.seasonal-card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--transition-slow);
}

.seasonal-card:hover .seasonal-card-image img { transform: scale(1.03); }

.seasonal-card-content {
  display: flex;
  flex-direction: column;
  flex: 1;
  padding: var(--space-5);
}

.seasonal-card-category {
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-primary);
  margin-bottom: var(--space-2);
}

.seasonal-card-title {
  font-size: var(--text-lg);
  font-weight: var(--font-semibold);
  line-height: var(--leading-snug);
  margin-bottom: var(--space-2);
  color: var(--color-text);
}

.seasonal-card-description {
  font-size: var(--text-sm);
  line-height: var(--leading-normal);
  color: var(--color-text-muted);
  flex: 1;
  margin-bottom: var(--space-4);
}

.seasonal-card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: var(--space-3);
  border-top: 1px solid var(--color-border);
}

.seasonal-card-price {
  font-size: var(--text-lg);
  font-weight: var(--font-bold);
  color: var(--color-primary);
}

.seasonal-card-link {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-sm);
  font-weight: var(--font-semibold);
  color: var(--color-primary);
  transition: gap var(--transition-fast);
}

.seasonal-card-link:hover { gap: var(--space-2); }
.seasonal-card-link svg { width: 18px; height: 18px; }

/* ==========================================================================
   PRODUCT CARDS (v3 - Complete Redesign)
   ========================================================================== */
.product-card {
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-xl);
  overflow: hidden;
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  text-decoration: none;
  transition: all var(--transition-base);
  height: 100%;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-xl);
  border-color: var(--color-border-strong);
}

.product-card:focus-visible {
  outline: 3px solid var(--color-border-focus);
  outline-offset: 2px;
}

.product-card-image {
  position: relative;
  width: 100%;
  aspect-ratio: 1/1;
  overflow: hidden;
  background: var(--color-bg-subtle);
}

.product-card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--transition-slow);
}

.product-card:hover .product-card-image img { transform: scale(1.03); }

.product-card-badge {
  position: absolute;
  top: var(--space-3);
  left: var(--space-3);
  z-index: 10;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-1) var(--space-2);
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  border-radius: var(--radius-full);
  white-space: nowrap;
}

.badge-recommendation {
  background: var(--color-primary);
  color: var(--color-text-on-dark);
}

.badge-bestseller {
  background: var(--color-accent);
  color: var(--color-text-on-dark);
}

.badge-new {
  background: var(--color-amazon);
  color: #1a1a18;
}

.badge-price-drop {
  background: var(--color-success);
  color: var(--color-text-on-dark);
}

.product-card-wishlist {
  position: absolute;
  top: var(--space-3);
  right: var(--space-3);
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(8px);
  border-radius: var(--radius-full);
  color: var(--color-text-muted);
  transition: all var(--transition-fast);
  opacity: 0;
  transform: translateX(8px);
}

.product-card:hover .product-card-wishlist { opacity: 1; transform: translateX(0); }
.product-card-wishlist:hover { background: var(--color-error); color: white; }

.product-card-content {
  display: flex;
  flex-direction: column;
  flex: 1;
  padding: var(--space-5);
}

.product-card-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-2);
}

.product-card-category {
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-primary);
}

.product-card-rating {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-xs);
  color: var(--color-text-light);
}

.product-card-rating .stars { color: var(--color-amazon); letter-spacing: -1px; }
.product-card-rating .count { font-weight: var(--font-medium); color: var(--color-text-muted); }

.product-card-title {
  font-size: var(--text-lg);
  font-weight: var(--font-semibold);
  line-height: var(--leading-snug);
  color: var(--color-text);
  margin-bottom: var(--space-3);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-card-description {
  font-size: var(--text-sm);
  line-height: var(--leading-normal);
  color: var(--color-text-muted);
  margin-bottom: var(--space-3);
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

.product-card-benefit {
  display: flex;
  align-items: flex-start;
  gap: var(--space-2);
  padding: var(--space-3);
  font-size: var(--text-sm);
  line-height: var(--leading-normal);
  color: var(--color-primary);
  background: var(--color-primary-light);
  border-radius: var(--radius-md);
  margin-bottom: var(--space-4);
}

.product-card-benefit svg {
  flex-shrink: 0;
  width: 18px;
  height: 18px;
  margin-top: 2px;
}

.product-card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding-top: var(--space-4);
  border-top: 1px solid var(--color-border);
}

.product-card-price {
  display: flex;
  align-items: baseline;
  gap: var(--space-2);
  font-weight: var(--font-bold);
  color: var(--color-text);
}

.product-card-price .amount { font-size: var(--text-xl); }
.product-card-price .original { font-size: var(--text-sm); font-weight: var(--font-normal); color: var(--color-text-light); text-decoration: line-through; }
.product-card-price .unit { font-size: var(--text-xs); color: var(--color-text-muted); font-weight: var(--font-normal); }

.product-card-cta {
  flex-shrink: 0;
}

.product-card-cta .btn { padding: var(--space-2) var(--space-4); font-size: var(--text-sm); }

/* Product card variants */
.product-card-horizontal {
  flex-direction: row;
  min-height: 180px;
}

.product-card-horizontal .product-card-image {
  width: 180px;
  aspect-ratio: 1/1;
  flex-shrink: 0;
}

@media (max-width: 640px) {
  .product-card-horizontal { flex-direction: column; }
  .product-card-horizontal .product-card-image { width: 100%; aspect-ratio: 4/3; }
}

/* ==========================================================================
   GUIDES / MAGAZINE ARTICLES
   ========================================================================== */
.guide-article {
  max-width: 800px;
  margin: 0 auto;
  padding: var(--space-10) 0 var(--space-16);
}

.guide-header {
  text-align: center;
  margin-bottom: var(--space-12);
  padding-bottom: var(--space-8);
  border-bottom: 1px solid var(--color-border);
}

.guide-category {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-primary);
  background: var(--color-primary-light);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-full);
  margin-bottom: var(--space-4);
}

.guide-title {
  font-size: clamp(var(--text-3xl), 4vw, var(--text-5xl));
  font-weight: var(--font-bold);
  line-height: var(--leading-tight);
  color: var(--color-text);
  margin-bottom: var(--space-4);
}

.guide-lead {
  font-size: var(--text-xl);
  line-height: var(--leading-relaxed);
  color: var(--color-text-muted);
  font-weight: var(--font-normal);
}

.guide-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: var(--space-6);
  margin-top: var(--space-6);
  padding-top: var(--space-6);
  border-top: 1px solid var(--color-border);
  font-size: var(--text-sm);
  color: var(--color-text-muted);
}

.guide-meta-item { display: flex; align-items: center; gap: var(--space-2); }
.guide-meta-item svg { width: 18px; height: 18px; }

.guide-author {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  padding: var(--space-6);
  background: var(--color-bg-subtle);
  border-radius: var(--radius-xl);
  margin-bottom: var(--space-12);
}

.guide-author-avatar {
  width: 56px;
  height: 56px;
  border-radius: var(--radius-full);
  background: var(--color-primary);
  color: var(--color-text-on-dark);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--text-xl);
  font-weight: var(--font-bold);
  flex-shrink: 0;
}

.guide-author-name { font-size: var(--text-lg); font-weight: var(--font-semibold); color: var(--color-text); }
.guide-author-role { font-size: var(--text-sm); color: var(--color-text-muted); }
.guide-author-bio { font-size: var(--text-sm); line-height: var(--leading-relaxed); color: var(--color-text-muted); margin-top: var(--space-2); }

.guide-content {
  font-size: var(--text-base);
  line-height: var(--leading-relaxed);
  color: var(--color-text);
}

.guide-content h2 {
  font-size: var(--text-2xl);
  font-weight: var(--font-bold);
  margin: var(--space-12) 0 var(--space-4);
  padding-bottom: var(--space-2);
  border-bottom: 2px solid var(--color-primary-light);
}

.guide-content h3 {
  font-size: var(--text-xl);
  font-weight: var(--font-semibold);
  margin: var(--space-8) 0 var(--space-3);
}

.guide-content p { margin-bottom: var(--space-5); }

.guide-content ul, .guide-content ol { margin: var(--space-4) 0 var(--space-4) var(--space-6); }
.guide-content li { margin-bottom: var(--space-2); line-height: var(--leading-relaxed); }
.guide-content li::marker { color: var(--color-primary); }

.guide-content blockquote {
  border-left: 4px solid var(--color-primary);
  padding: var(--space-4) var(--space-6);
  margin: var(--space-8) 0;
  background: var(--color-primary-light);
  border-radius: 0 var(--radius-lg) var(--radius-lg) 0;
  font-style: italic;
  color: var(--color-text);
}

.guide-content img {
  border-radius: var(--radius-xl);
  margin: var(--space-8) 0;
  box-shadow: var(--shadow-lg);
}

.guide-content figure { margin: var(--space-8) 0; }
.guide-content figcaption {
  text-align: center;
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  margin-top: var(--space-2);
}

/* Comparison Table */
.comparison-table-wrapper { overflow-x: auto; margin: var(--space-8) 0; }
.comparison-table {
  width: 100%;
  border-collapse: collapse;
  font-size: var(--text-sm);
  background: var(--color-bg-elevated);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}
.comparison-table th,
.comparison-table td {
  padding: var(--space-3) var(--space-4);
  text-align: left;
  border-bottom: 1px solid var(--color-border);
}
.comparison-table th {
  background: var(--color-bg-subtle);
  font-weight: var(--font-semibold);
  color: var(--color-text);
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.comparison-table tr:last-child td { border-bottom: none; }
.comparison-table tr:hover td { background: var(--color-bg-subtle); }
.comparison-table .winner { background: var(--color-amazon-light); }
.comparison-table .runner-up { background: var(--color-primary-light); }

/* Feature Grid */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-6);
  margin: var(--space-10) 0;
}

.feature-card {
  padding: var(--space-6);
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  transition: all var(--transition-base);
}

.feature-card:hover { box-shadow: var(--shadow-lg); border-color: var(--color-border-strong); }

.feature-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-primary-light);
  color: var(--color-primary);
  border-radius: var(--radius-lg);
  margin-bottom: var(--space-4);
}

.feature-icon svg { width: 24px; height: 24px; }

.feature-title { font-size: var(--text-lg); font-weight: var(--font-semibold); margin-bottom: var(--space-2); }
.feature-description { font-size: var(--text-sm); line-height: var(--leading-normal); color: var(--color-text-muted); }

/* Tip Box */
.tip-box {
  display: flex;
  gap: var(--space-4);
  padding: var(--space-6);
  background: var(--color-accent-light);
  border-left: 4px solid var(--color-accent);
  border-radius: 0 var(--radius-lg) var(--radius-lg) 0;
  margin: var(--space-8) 0;
}

.tip-icon { flex-shrink: 0; width: 24px; height: 24px; color: var(--color-accent); margin-top: 2px; }
.tip-content { flex: 1; font-size: var(--text-sm); line-height: var(--leading-relaxed); color: var(--color-text); }

/* FAQ */
.faq-list { margin: var(--space-10) 0; }
.faq-item { border-bottom: 1px solid var(--color-border); }
.faq-item:last-child { border-bottom: none; }
.faq-question {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-5) 0;
  font-size: var(--text-lg);
  font-weight: var(--font-semibold);
  color: var(--color-text);
  background: none;
  border: none;
  text-align: left;
  cursor: pointer;
}
.faq-question svg { width: 24px; height: 24px; color: var(--color-text-muted); transition: transform var(--transition-fast); flex-shrink: 0; margin-left: var(--space-4); }
.faq-item.open .faq-question svg { transform: rotate(180deg); }
.faq-answer { max-height: 0; overflow: hidden; transition: max-height var(--transition-base); }
.faq-item.open .faq-answer { max-height: 500px; }
.faq-answer-inner { padding-bottom: var(--space-5); font-size: var(--text-base); line-height: var(--leading-relaxed); color: var(--color-text-muted); }

/* ==========================================================================
   TRUST AREA
   ========================================================================== */
.trust-section { padding: var(--space-16) 0; background: var(--color-bg); }

.trust-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--space-8);
  margin-bottom: var(--space-16);
}

.trust-card {
  padding: var(--space-8);
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  text-align: center;
  transition: all var(--transition-base);
}

.trust-card:hover { box-shadow: var(--shadow-lg); border-color: var(--color-border-strong); }

.trust-icon {
  width: 64px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto var(--space-5);
  background: var(--color-primary-light);
  color: var(--color-primary);
  border-radius: var(--radius-xl);
}

.trust-icon svg { width: 32px; height: 32px; }

.trust-title { font-size: var(--text-xl); font-weight: var(--font-semibold); margin-bottom: var(--space-3); }
.trust-description { font-size: var(--text-base); line-height: var(--leading-relaxed); color: var(--color-text-muted); }

/* Affiliate Disclosure */
.affiliate-disclosure {
  max-width: 800px;
  margin: 0 auto;
  padding: var(--space-10);
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
}

.disclosure-header {
  display: flex;
  align-items: flex-start;
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

.disclosure-icon {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-accent-light);
  color: var(--color-accent);
  border-radius: var(--radius-lg);
}

.disclosure-icon svg { width: 20px; height: 20px; }

.disclosure-title { font-size: var(--text-xl); font-weight: var(--font-semibold); margin-bottom: var(--space-1); }
.disclosure-text { font-size: var(--text-base); line-height: var(--leading-relaxed); color: var(--color-text-muted); }

.disclosure-points {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-4);
  margin-top: var(--space-8);
  padding-top: var(--space-8);
  border-top: 1px solid var(--color-border);
}

.disclosure-point {
  display: flex;
  gap: var(--space-3);
  font-size: var(--text-sm);
  line-height: var(--leading-relaxed);
  color: var(--color-text);
}

.disclosure-point svg {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  color: var(--color-primary);
  margin-top: 2px;
}

/* ==========================================================================
   NEWSLETTER
   ========================================================================== */
.newsletter-section { padding: var(--space-16) 0; background: var(--color-bg-subtle); }

.newsletter-card {
  max-width: 640px;
  margin: 0 auto;
  padding: var(--space-10);
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-2xl);
  text-align: center;
}

.newsletter-icon {
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto var(--space-6);
  background: var(--color-primary-light);
  color: var(--color-primary);
  border-radius: var(--radius-full);
}

.newsletter-icon svg { width: 28px; height: 28px; }

.newsletter-title { font-size: var(--text-2xl); font-weight: var(--font-bold); margin-bottom: var(--space-3); }
.newsletter-description { font-size: var(--text-lg); line-height: var(--leading-relaxed); color: var(--color-text-muted); margin-bottom: var(--space-8); }

.newsletter-benefits {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: var(--space-4);
  margin-bottom: var(--space-8);
  text-align: left;
}

.newsletter-benefit {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  padding: var(--space-3);
  background: var(--color-bg-subtle);
  border-radius: var(--radius-lg);
  font-size: var(--text-sm);
  line-height: var(--leading-normal);
  color: var(--color-text);
}

.newsletter-benefit svg {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  color: var(--color-primary);
  margin-top: 2px;
}

.newsletter-form { display: flex; flex-wrap: wrap; gap: var(--space-3); justify-content: center; }

.newsletter-input {
  flex: 1;
  min-width: 240px;
  padding: var(--space-3) var(--space-4);
  font-size: var(--text-base);
  color: var(--color-text);
  background: var(--color-bg);
  border: 2px solid var(--color-border);
  border-radius: var(--radius-lg);
  transition: all var(--transition-fast);
  min-height: 48px;
}

.newsletter-input:focus {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px var(--color-primary-light);
}

.newsletter-input::placeholder { color: var(--color-text-light); }

.newsletter-btn { min-height: 48px; }

.newsletter-privacy {
  margin-top: var(--space-4);
  font-size: var(--text-xs);
  color: var(--color-text-light);
  line-height: var(--leading-normal);
}

.newsletter-privacy a { color: var(--color-primary); text-decoration: underline; }
.newsletter-privacy a:hover { color: var(--color-primary-hover); }

/* ==========================================================================
   FOOTER
   ========================================================================== */
.site-footer { padding: var(--space-16) 0 var(--space-8); background: var(--color-bg-dark); color: var(--color-text-on-dark); }

.footer-grid {
  display: grid;
  grid-template-columns: 2fr repeat(3, 1fr);
  gap: var(--space-10);
  margin-bottom: var(--space-12);
}

@media (max-width: 768px) {
  .footer-grid { grid-template-columns: 1fr 1fr; }
}

@media (max-width: 480px) {
  .footer-grid { grid-template-columns: 1fr; }
}

.footer-brand { max-width: 280px; }

.footer-logo {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  font-size: var(--text-xl);
  font-weight: var(--font-bold);
  color: var(--color-text-on-dark);
  margin-bottom: var(--space-4);
}

.footer-logo .logo-icon { background: var(--color-primary); }

.footer-tagline { font-size: var(--text-base); line-height: var(--leading-relaxed); color: var(--color-text-light); margin-bottom: var(--space-6); }

.footer-social { display: flex; gap: var(--space-3); }
.footer-social a {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  color: var(--color-text-light);
  border-radius: var(--radius-full);
  transition: all var(--transition-fast);
}

.footer-social a:hover { background: var(--color-primary); color: var(--color-text-on-dark); }
.footer-social svg { width: 20px; height: 20px; }

.footer-column h4 { font-size: var(--text-sm); font-weight: var(--font-semibold); text-transform: uppercase; letter-spacing: 0.05em; color: var(--color-text-light); margin-bottom: var(--space-4); }

.footer-nav a {
  display: block;
  padding: var(--space-2) 0;
  font-size: var(--text-sm);
  color: var(--color-text-light);
  transition: color var(--transition-fast);
}

.footer-nav a:hover { color: var(--color-accent); }

.footer-bottom {
  padding-top: var(--space-8);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
  font-size: var(--text-sm);
  color: var(--color-text-light);
}

.footer-legal { display: flex; flex-wrap: wrap; gap: var(--space-6); }
.footer-legal a { color: var(--color-text-light); transition: color var(--transition-fast); }
.footer-legal a:hover { color: var(--color-accent); }

/* ==========================================================================
   BREADCRUMB
   ========================================================================== */
.breadcrumb { padding: var(--space-4) 0; font-size: var(--text-sm); color: var(--color-text-muted); }
.breadcrumb ol { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); }
.breadcrumb li { display: flex; align-items: center; gap: var(--space-2); }
.breadcrumb li:not(:last-child)::after {
  content: '/';
  color: var(--color-text-light);
}
.breadcrumb a { color: var(--color-text-muted); transition: color var(--transition-fast); }
.breadcrumb a:hover { color: var(--color-primary); }
.breadcrumb [aria-current="page"] { color: var(--color-text); font-weight: var(--font-medium); }

/* ==========================================================================
   LAST UPDATED
   ========================================================================== */
.last-updated {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  background: var(--color-bg-subtle);
  border-radius: var(--radius-full);
}

.last-updated svg { width: 14px; height: 14px; }

/* ==========================================================================
   CATEGORY / NICHE PAGES
   ========================================================================== */
.category-hero {
  padding: var(--space-12) 0 var(--space-8);
  background: linear-gradient(180deg, var(--color-bg) 0%, var(--color-bg-subtle) 100%);
}

.category-header { text-align: center; max-width: 720px; margin: 0 auto; }

.category-badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-primary);
  background: var(--color-primary-light);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-full);
  margin-bottom: var(--space-4);
}

.category-title { font-size: clamp(var(--text-3xl), 4vw, var(--text-5xl)); font-weight: var(--font-bold); line-height: var(--leading-tight); margin-bottom: var(--space-4); }
.category-description { font-size: var(--text-lg); line-height: var(--leading-relaxed); color: var(--color-text-muted); }

.category-products { padding: var(--space-10) 0 var(--space-16); }

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: var(--space-6);
}

.products-grid .product-card { height: 100%; }

/* ==========================================================================
   GIFT FINDER / SITUATIONAL / SEASONAL PAGES
   ========================================================================== */
.page-hero {
  position: relative;
  padding: var(--space-16) 0;
  background: var(--color-bg-subtle);
  overflow: hidden;
}

.page-hero-image {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0.15;
}

.page-hero-content { position: relative; text-align: center; max-width: 720px; margin: 0 auto; }

.page-hero-badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-primary);
  background: var(--color-primary-light);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-full);
  margin-bottom: var(--space-4);
}

.page-hero-title { font-size: clamp(var(--text-3xl), 4vw, var(--text-5xl)); font-weight: var(--font-bold); line-height: var(--leading-tight); margin-bottom: var(--space-4); }
.page-hero-description { font-size: var(--text-xl); line-height: var(--leading-relaxed); color: var(--color-text-muted); }

.page-content { padding: var(--space-12) 0 var(--space-16); }

.section-card {
  padding: var(--space-8);
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  margin-bottom: var(--space-8);
}

.section-header-inline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-4);
  margin-bottom: var(--space-6);
  padding-bottom: var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.section-title-inline { font-size: var(--text-xl); font-weight: var(--font-semibold); }
.section-link { font-size: var(--text-sm); font-weight: var(--font-semibold); color: var(--color-primary); display: inline-flex; align-items: center; gap: var(--space-1); }
.section-link:hover { gap: var(--space-2); }
.section-link svg { width: 18px; height: 18px; }

/* Budget Tip Card */
.budget-tip-card {
  display: flex;
  gap: var(--space-5);
  padding: var(--space-6);
  background: var(--color-accent-light);
  border: 1px solid var(--color-accent);
  border-radius: var(--radius-xl);
  margin-bottom: var(--space-8);
}

.budget-tip-icon {
  flex-shrink: 0;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-accent);
  color: var(--color-text-on-dark);
  border-radius: var(--radius-lg);
}

.budget-tip-icon svg { width: 24px; height: 24px; }

.budget-tip-content { flex: 1; }
.budget-tip-label { font-size: var(--text-xs); font-weight: var(--font-semibold); text-transform: uppercase; letter-spacing: 0.05em; color: var(--color-accent); margin-bottom: var(--space-1); }
.budget-tip-title { font-size: var(--text-lg); font-weight: var(--font-semibold); margin-bottom: var(--space-2); }
.budget-tip-text { font-size: var(--text-sm); line-height: var(--leading-relaxed); color: var(--color-text-muted); }

/* ==========================================================================
   ABOUT PAGE
   ========================================================================== */
.about-section { padding: var(--space-16) 0; }

.about-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-12);
  align-items: start;
}

@media (max-width: 768px) {
  .about-grid { grid-template-columns: 1fr; }
}

.about-image {
  border-radius: var(--radius-2xl);
  overflow: hidden;
  aspect-ratio: 4/5;
  background: var(--color-bg-subtle);
}

.about-image img { width: 100%; height: 100%; object-fit: cover; }

.about-content { padding: var(--space-4) 0; }

.about-content h2 { font-size: var(--text-3xl); margin-bottom: var(--space-6); }

.about-values {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-6);
  margin: var(--space-10) 0;
}

@media (max-width: 480px) {
  .about-values { grid-template-columns: 1fr; }
}

.value-card {
  padding: var(--space-6);
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
}

.value-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-primary-light);
  color: var(--color-primary);
  border-radius: var(--radius-lg);
  margin-bottom: var(--space-4);
}

.value-icon svg { width: 24px; height: 24px; }

.value-title { font-size: var(--text-lg); font-weight: var(--font-semibold); margin-bottom: var(--space-2); }
.value-text { font-size: var(--text-sm); line-height: var(--leading-relaxed); color: var(--color-text-muted); }

/* ==========================================================================
   DEALS PAGE
   ========================================================================== */
.deals-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: var(--space-6);
  padding: var(--space-10) 0 var(--space-16);
}

.deal-card {
  position: relative;
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-xl);
  overflow: hidden;
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  transition: all var(--transition-base);
}

.deal-card:hover { box-shadow: var(--shadow-xl); border-color: var(--color-border-strong); }

.deal-badge {
  position: absolute;
  top: var(--space-3);
  left: var(--space-3);
  z-index: 10;
  padding: var(--space-1) var(--space-3);
  font-size: var(--text-xs);
  font-weight: var(--font-bold);
  color: white;
  background: var(--color-error);
  border-radius: var(--radius-full);
}

.deal-image { position: relative; width: 100%; aspect-ratio: 1/1; overflow: hidden; }
.deal-image img { width: 100%; height: 100%; object-fit: cover; transition: transform var(--transition-slow); }
.deal-card:hover .deal-image img { transform: scale(1.03); }

.deal-content { display: flex; flex-direction: column; flex: 1; padding: var(--space-5); }
.deal-title { font-size: var(--text-lg); font-weight: var(--font-semibold); line-height: var(--leading-snug); margin-bottom: var(--space-3); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.deal-price { display: flex; align-items: baseline; gap: var(--space-2); margin-bottom: var(--space-3); }
.deal-price .current { font-size: var(--text-2xl); font-weight: var(--font-bold); color: var(--color-primary); }
.deal-price .original { font-size: var(--text-lg); color: var(--color-text-light); text-decoration: line-through; }
.deal-price .savings { font-size: var(--text-sm); font-weight: var(--font-semibold); color: var(--color-error); background: var(--color-accent-light); padding: var(--space-1) var(--space-2); border-radius: var(--radius-sm); }
.deal-meta { display: flex; flex-wrap: wrap; gap: var(--space-3); font-size: var(--text-xs); color: var(--color-text-muted); margin-bottom: var(--space-4); }
.deal-cta { margin-top: auto; }

/* ==========================================================================
   COOKIE BANNER
   ========================================================================== */
.cookie-banner {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: var(--z-toast);
  background: var(--color-bg-elevated);
  border-top: 1px solid var(--color-border);
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.1);
  padding: var(--space-4) 0;
}

.cookie-banner-content {
  max-width: var(--container-max);
  margin: 0 auto;
  padding: 0 var(--container-padding);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

@media (min-width: 640px) {
  .cookie-banner-content { flex-direction: row; align-items: center; justify-content: space-between; }
}

.cookie-banner-text h3 { font-size: var(--text-sm); font-weight: var(--font-semibold); margin-bottom: var(--space-1); color: var(--color-text); }
.cookie-banner-text p { font-size: var(--text-xs); color: var(--color-text-muted); margin: 0; }
.cookie-banner-text a { color: var(--color-primary); text-decoration: underline; }
.cookie-banner-text a:hover { color: var(--color-primary-hover); }

.cookie-banner-actions { display: flex; gap: var(--space-3); flex-wrap: wrap; }
.cookie-banner-actions .btn { padding: var(--space-2) var(--space-4); font-size: var(--text-sm); }

/* ==========================================================================
   UTILITIES
   ========================================================================== */
.text-center { text-align: center; }
.text-left { text-align: left; }
.text-right { text-align: right; }

.text-muted { color: var(--color-text-muted); }
.text-primary { color: var(--color-primary); }
.text-accent { color: var(--color-accent); }

.font-medium { font-weight: var(--font-medium); }
.font-semibold { font-weight: var(--font-semibold); }
.font-bold { font-weight: var(--font-bold); }

.hidden { display: none !important; }
.invisible { visibility: hidden; }

.overflow-hidden { overflow: hidden; }
.overflow-auto { overflow: auto; }

.relative { position: relative; }
.absolute { position: absolute; }
.fixed { position: fixed; }
.sticky { position: sticky; }

/* Animation */
@keyframes fade-in {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in { animation: fade-in var(--transition-slow) ease-out forwards; }

@keyframes slide-up {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-slide-up { animation: slide-up var(--transition-slow) ease-out forwards; }

/* Staggered animation delays */
.delay-1 { animation-delay: 100ms; }
.delay-2 { animation-delay: 200ms; }
.delay-3 { animation-delay: 300ms; }
.delay-4 { animation-delay: 400ms; }
.delay-5 { animation-delay: 500ms; }
.delay-6 { animation-delay: 600ms; }

/* Print */
@media print {
  .site-header, .site-footer, .cookie-banner, .btn, .newsletter-section { display: none !important; }
  body { background: white; color: black; }
  a { text-decoration: underline; }
}

/* ==========================================================================
   RESPONSIVE TYPOGRAPHY
   ========================================================================== */
@media (max-width: 640px) {
  :root {
    --text-5xl: 2.5rem;
    --text-4xl: 2rem;
    --text-3xl: 1.75rem;
    --text-2xl: 1.5rem;
    --text-xl: 1.25rem;
    --space-16: 48px;
    --space-20: 60px;
    --space-24: 72px;
  }
}

/* ==========================================================================
   REDUCED MOTION
   ========================================================================== */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
'''

    js = '''
// ==========================================================================
// MAIN JAVASCRIPT
// ==========================================================================

(function() {
  'use strict';

  // ==========================================================================
  // MOBILE NAVIGATION
  // ==========================================================================
  function initMobileNav() {
    const toggle = document.querySelector('.main-nav__toggle');
    const menu = document.querySelector('.main-nav__menu');
    
    if (!toggle || !menu) return;
    
    toggle.addEventListener('click', function() {
      const expanded = this.getAttribute('aria-expanded') === 'true';
      this.setAttribute('aria-expanded', !expanded);
      menu.classList.toggle('open');
      
      // Prevent body scroll when menu is open
      document.body.style.overflow = expanded ? '' : 'hidden';
    });
    
    // Close menu on link click (mobile)
    menu.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        if (window.innerWidth <= 767) {
          menu.classList.remove('open');
          toggle.setAttribute('aria-expanded', 'false');
          document.body.style.overflow = '';
        }
      });
    });
    
    // Close on escape key
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && menu.classList.contains('open')) {
        menu.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
        toggle.focus();
      }
    });
    
    // Close on outside click
    document.addEventListener('click', (e) => {
      if (menu.classList.contains('open') && 
          !menu.contains(e.target) && 
          !toggle.contains(e.target)) {
        menu.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      }
    });
  }

  // ==========================================================================
  // SMOOTH SCROLL FOR ANCHOR LINKS
  // ==========================================================================
  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', function(e) {
        const href = this.getAttribute('href');
        if (href === '#') return;
        
        const target = document.querySelector(href);
        if (target) {
          e.preventDefault();
          const headerHeight = document.querySelector('.site-header')?.offsetHeight || 0;
          const targetPosition = target.getBoundingClientRect().top + window.pageYOffset - headerHeight;
          
          window.scrollTo({
            top: targetPosition,
            behavior: 'smooth'
          });
          
          // Focus target for accessibility
          target.setAttribute('tabindex', '-1');
          target.focus({ preventScroll: true });
        }
      });
    });
  }

  // ==========================================================================
  // LAZY LOADING FALLBACK
  // ==========================================================================
  function initLazyLoading() {
    if ('loading' in HTMLImageElement.prototype) {
      // Native lazy loading supported
      return;
    }
    
    // Fallback for older browsers
    const images = document.querySelectorAll('img[loading="lazy"]');
    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            const img = entry.target;
            img.removeAttribute('loading');
            obs.unobserve(img);
          }
        });
      }, { rootMargin: '100px' });
      
      images.forEach(img => observer.observe(img));
    } else {
      // No IntersectionObserver - load all
      images.forEach(img => img.removeAttribute('loading'));
    }
  }

  // ==========================================================================
  // ACTIVE NAV ITEM
  // ==========================================================================
  function initActiveNav() {
    const currentPath = window.location.pathname;
    document.querySelectorAll('.main-nav a, .footer-nav a').forEach(link => {
      const href = link.getAttribute('href');
      if (href && (href === currentPath || (href !== '/' && currentPath.startsWith(href)))) {
        link.style.color = 'var(--color-primary)';
        link.style.fontWeight = '600';
        link.setAttribute('aria-current', 'page');
      }
    });
  }

  // ==========================================================================
  // FAQ ACCORDION
  // ==========================================================================
  function initFaqAccordion() {
    document.querySelectorAll('.faq-question').forEach(button => {
      button.addEventListener('click', () => {
        const item = button.closest('.faq-item');
        const isOpen = item.classList.contains('open');
        
        // Close all other items
        document.querySelectorAll('.faq-item').forEach(other => {
          if (other !== item) other.classList.remove('open');
        });
        
        // Toggle current
        item.classList.toggle('open');
        button.setAttribute('aria-expanded', !isOpen);
      });
    });
  }

  // ==========================================================================
  // PRODUCT CARD INTERACTIONS
  // ==========================================================================
  function initProductCards() {
    // Wishlist buttons
    document.querySelectorAll('.product-card-wishlist').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        
        const svg = btn.querySelector('svg');
        const isActive = btn.classList.contains('active');
        
        if (isActive) {
          btn.classList.remove('active');
          btn.setAttribute('aria-label', 'Zur Wunschliste hinzufügen');
          if (svg) svg.innerHTML = '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>';
        } else {
          btn.classList.add('active');
          btn.setAttribute('aria-label', 'Von Wunschliste entfernen');
          if (svg) svg.innerHTML = '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" fill="currentColor"/>';
        }
      });
    });
  }

  // ==========================================================================
  // NEWSLETTER FORM
  // ==========================================================================
  function initNewsletterForm() {
    document.querySelectorAll('.newsletter-form').forEach(form => {
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const input = form.querySelector('input[type="email"]');
        const btn = form.querySelector('button[type="submit"]');
        const messageEl = form.querySelector('.newsletter-message');
        
        if (!input || !input.value) return;
        
        // Basic email validation
        const email = input.value.trim();
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
          showMessage(messageEl, 'Bitte eine gültige E-Mail-Adresse eingeben.', 'error');
          return;
        }
        
        const originalText = btn.textContent;
        btn.disabled = true;
        btn.textContent = 'Wird eingetragen...';
        
        try {
          // In production, this would call your backend/API
          // For now, simulate success
          await new Promise(r => setTimeout(r, 1000));
          
          showMessage(messageEl, 'Danke! Du erhältst bald die ersten Empfehlungen.', 'success');
          input.value = '';
        } catch (err) {
          showMessage(messageEl, 'Etwas ist schiefgelaufen. Bitte versuche es später erneut.', 'error');
        } finally {
          btn.disabled = false;
          btn.textContent = originalText;
        }
      });
    });
    
    function showMessage(el, text, type) {
      if (!el) {
        el = document.createElement('div');
        el.className = 'newsletter-message';
        form.appendChild(el);
      }
      el.textContent = text;
      el.style.cssText = `margin-top: 12px; padding: 12px; border-radius: 8px; font-size: 14px; ${
        type === 'success' 
          ? 'background: var(--color-primary-light); color: var(--color-primary);' 
          : 'background: #fef2f2; color: #b85c4a;'
      }`;
    }
  }

  // ==========================================================================
  // COOKIE BANNER
  // ==========================================================================
  function initCookieBanner() {
    const banner = document.querySelector('.cookie-banner');
    if (!banner) return;
    
    const accepted = localStorage.getItem('cookie-consent');
    if (accepted) {
      banner.style.display = 'none';
      return;
    }
    
    const acceptBtn = banner.querySelector('[data-cookie="accept"]');
    const rejectBtn = banner.querySelector('[data-cookie="reject"]');
    
    if (acceptBtn) {
      acceptBtn.addEventListener('click', () => {
        localStorage.setItem('cookie-consent', 'accepted');
        banner.style.display = 'none';
      });
    }
    
    if (rejectBtn) {
      rejectBtn.addEventListener('click', () => {
        localStorage.setItem('cookie-consent', 'rejected');
        banner.style.display = 'none';
      });
    }
  }

  // ==========================================================================
  // SCROLL REVEAL ANIMATIONS
  // ==========================================================================
  function initScrollReveal() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      document.querySelectorAll('.animate-fade-in, .animate-slide-up').forEach(el => {
        el.style.opacity = '1';
        el.style.transform = 'none';
      });
      return;
    }
    
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.animationPlayState = 'running';
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
    
    document.querySelectorAll('.animate-fade-in, .animate-slide-up').forEach(el => {
      el.style.animationPlayState = 'paused';
      observer.observe(el);
    });
  }

  // ==========================================================================
  // IMAGE ERROR HANDLING
  // ==========================================================================
  function initImageErrorHandling() {
    document.querySelectorAll('img').forEach(img => {
      img.addEventListener('error', function() {
        // Replace broken images with placeholder
        if (!this.dataset.fallbackApplied) {
          this.dataset.fallbackApplied = 'true';
          this.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" fill="%23e5e2dc"%3E%3Crect width="400" height="300" fill="%23f3f1ec"/%3E%3Ctext x="50%25" y="50%25" dominant-baseline="middle" text-anchor="middle" font-family="system-ui" font-size="16" fill="%239a9894"%3EBild nicht verfügbar%3C/text%3E%3C/svg%3E';
          this.alt = 'Bild nicht verfügbar';
        }
      });
    });
  }

  // ==========================================================================
  // INITIALIZATION
  // ==========================================================================
  document.addEventListener('DOMContentLoaded', function() {
    initMobileNav();
    initSmoothScroll();
    initLazyLoading();
    initActiveNav();
    initFaqAccordion();
    initProductCards();
    initNewsletterForm();
    initCookieBanner();
    initScrollReveal();
    initImageErrorHandling();
    
    // Add loaded class for CSS transitions
    document.body.classList.add('js-loaded');
  });

  // Handle page transitions (for future SPA-like behavior)
  window.addEventListener('pageshow', function(event) {
    if (event.persisted) {
      // Page restored from bfcache
      document.body.classList.add('js-loaded');
    }
  });
})();
'''

    return css, js



def generate_product_card_v2(product: dict, index: int = 0, context: str = "default") -> str:
    """
    Generate a modern, conversion-optimized product card.
    Uses new CSS classes: .product-card, .product-card__image, .product-card__content, etc.
    """
    # Safe data extraction
    name = product.get('name', product.get('title', 'Produkt'))
    asin = product.get('asin', '')
    image_url = product.get('image', product.get('image_url', ''))
    price = product.get('price', '')
    original_price = product.get('original_price', '')
    rating = product.get('rating', 0)
    review_count = product.get('review_count', product.get('reviews', 0))
    description = product.get('description', product.get('short_description', ''))
    category = product.get('category', product.get('niche', ''))
    benefit = product.get('benefit', product.get('value_prop', ''))
    badge = product.get('badge', product.get('recommendation_badge', ''))
    affiliate_url = product.get('affiliate_url', product.get('url', ''))
    availability = product.get('availability', '')

    # Build affiliate link with balu17051-21 tag
    if affiliate_url and 'amazon' in affiliate_url and 'tag=' not in affiliate_url:
        sep = '&' if '?' in affiliate_url else '?'
        affiliate_url = f"{affiliate_url}{sep}tag=balu17051-21"

    # Image with aspect ratio wrapper (4:3)
    image_html = ''
    if image_url:
        # Convert to high-res Amazon image
        hi_res_url = image_url.replace('._AC_SL160_.', '._AC_SL1500_.').replace('._AC_SL300_.', '._AC_SL1500_.').replace('._SY300_.', '._AC_SL1500_.')
        image_html = f'''
        <div class="product-card__image-wrapper">
            <a href="{affiliate_url}" class="product-card__image-link" target="_blank" rel="noopener sponsored">
                <img src="{hi_res_url}" 
                     alt="{name}" 
                     class="product-card__image" 
                     loading="lazy"
                     width="400" height="300">
            </a>
            {f'<span class="product-card__badge">{badge}</span>' if badge else ''}
        </div>'''
    else:
        image_html = f'''
        <div class="product-card__image-wrapper product-card__image-wrapper--placeholder">
            <span class="product-card__placeholder">Bild nicht verfügbar</span>
        </div>'''

    # Price display
    price_html = ''
    if price:
        price_html = f'''
        <div class="product-card__price-row">
            <span class="product-card__price">{price}</span>
            {f'<span class="product-card__original-price">{original_price}</span>' if original_price else ''}
        </div>'''

    # Rating stars
    rating_html = ''
    if rating:
        stars = '★' * int(rating) + '☆' * (5 - int(rating))
        rating_html = f'''
        <div class="product-card__rating" aria-label="{rating} von 5 Sternen, {review_count} Bewertungen">
            <span class="product-card__stars">{stars}</span>
            <span class="product-card__review-count">({review_count:,})</span>
        </div>'''

    # CTA Button
    cta_text = 'Bei Amazon ansehen'
    if context == 'gift':
        cta_text = 'Geschenk ansehen'
    elif context == 'situational':
        cta_text = 'Zur Checkliste'
    elif context == 'seasonal':
        cta_text = 'Zum Angebot'

    cta_html = f'''
    <a href="{affiliate_url}" class="btn btn--primary btn--block product-card__cta" target="_blank" rel="noopener sponsored">
        {cta_text}
    </a>'''

    # Category/Context badge
    category_html = f'<span class="product-card__category">{category}</span>' if category else ''

    # Benefit/Value prop
    benefit_html = f'<p class="product-card__benefit">{benefit}</p>' if benefit else ''

    # Description
    desc_html = f'<p class="product-card__description">{description}</p>' if description else ''

    return f'''
<article class="product-card product-card--{context}" data-asin="{asin}">
    {image_html}
    <div class="product-card__content">
        {category_html}
        <h3 class="product-card__title">
            <a href="{affiliate_url}" target="_blank" rel="noopener sponsored">{name}</a>
        </h3>
        {desc_html}
        {benefit_html}
        {rating_html}
        {price_html}
        {cta_html}
    </div>
</article>'''

def generate_topic_world_card(topic: dict) -> str:
    """Generate a topic world card for the homepage."""
    slug = topic.get('slug', '')
    name = topic.get('name', topic.get('title', ''))
    description = topic.get('description', '')
    image = topic.get('image', '')
    niche_count = topic.get('niche_count')
    product_count = topic.get('product_count')
    count_parts = []
    # Related topics do not carry inventory counts. Unknown is not zero.
    if type(niche_count) is int and niche_count >= 0:
        label = "Kategorie" if niche_count == 1 else "Kategorien"
        count_parts.append(f'<span class="topic-card__count">{niche_count} {label}</span>')
    if type(product_count) is int and product_count >= 0:
        label = "Produkt" if product_count == 1 else "Produkte"
        count_parts.append(f'<span class="topic-card__count">{product_count} {label}</span>')
    count_html = (
        '<div class="topic-card__meta">' + ''.join(count_parts) + '</div>'
        if count_parts else ''
    )

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.').replace('._AC_SL300_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="topic-card__image-wrapper">
        <a href="/andreasstehmann-links/{slug}/" class="topic-card__image-link">
            <img src="{hi_res_url}" alt="{name}" class="topic-card__image" loading="lazy" width="400" height="300">
            <span class="topic-card__overlay">
                <span class="topic-card__cta">Mehr entdecken →</span>
            </span>
        </a>
    </div>''' if hi_res_url else '<div class="topic-card__image-wrapper topic-card__image-wrapper--placeholder"></div>'

    return f'''
<article class="topic-card" data-slug="{slug}">
    {image_html}
    <div class="topic-card__content">
        <h3 class="topic-card__title">
            <a href="/andreasstehmann-links/{slug}/">{name}</a>
        </h3>
        <p class="topic-card__description">{description}</p>
        {count_html}
        <a href="/andreasstehmann-links/{slug}/" class="topic-card__link">Themenwelt entdecken →</a>
    </div>
</article>'''

def generate_seasonal_hero(season: str, data: dict) -> str:
    """Generate the seasonal hero section."""
    season_titles = {
        'fruehling': 'Frühlings-Highlights',
        'sommer': 'Sommer-Favoriten',
        'herbst': 'Herbst-Empfehlungen',
        'weihnachten': 'Weihnachts-Specials'
    }
    season_colors = {
        'fruehling': 'var(--color-season-spring)',
        'sommer': 'var(--color-season-summer)',
        'herbst': 'var(--color-season-autumn)',
        'weihnachten': 'var(--color-season-winter)'
    }

    title = season_titles.get(season, 'Saisonale Empfehlungen')
    accent_color = season_colors.get(season, 'var(--color-primary)')
    hero_image = data.get('hero_image', '')
    hero_description = data.get('description', '')

    hi_res_url = hero_image.replace('._AC_SL160_.', '._AC_SL1500_.') if hero_image else ''

    image_html = f'''
    <div class="seasonal-hero__image" style="background-image: url('{hi_res_url}');"></div>''' if hi_res_url else ''

    return f'''
<section class="seasonal-hero" style="--season-color: {accent_color};" aria-labelledby="seasonal-title">
    <div class="seasonal-hero__background">{image_html}</div>
    <div class="seasonal-hero__content">
        <span class="seasonal-hero__label">Saison</span>
        <h1 id="seasonal-title" class="seasonal-hero__title">{title}</h1>
        <p class="seasonal-hero__description">{hero_description}</p>
        <a href="#seasonal-products" class="btn btn--outline btn--large seasonal-hero__cta">Produkte entdecken</a>
    </div>
    <div class="seasonal-hero__scroll-indicator" aria-hidden="true">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 5v14M19 12l-7 7-7-7"/>
        </svg>
    </div>
</section>'''

def generate_seasonal_product_grid(products: list, season: str) -> str:
    """Generate the seasonal product grid."""
    if not products:
        return ''

    cards = ''.join(generate_product_card_v2(p, i, 'seasonal') for i, p in enumerate(products))

    return f'''
<section id="seasonal-products" class="seasonal-products" aria-labelledby="seasonal-products-title">
    <div class="container">
        <header class="section-header">
            <h2 id="seasonal-products-title" class="section-title">Produkte für {season.capitalize()}</h2>
            <p class="section-subtitle">Handverlesene Empfehlungen für die Jahreszeit</p>
        </header>
        <div class="product-grid product-grid--seasonal">
            {cards}
        </div>
    </div>
</section>'''

def generate_trust_section() -> str:
    """Generate the trust/transparency section."""
    return '''
<section class="trust-section" aria-labelledby="trust-title">
    <div class="container">
        <header class="section-header section-header--centered">
            <h2 id="trust-title" class="section-title">Warum du uns vertrauen kannst</h2>
            <p class="section-subtitle">Transparenz ist die Basis guter Empfehlungen</p>
        </header>

        <div class="trust-grid">
            <article class="trust-card">
                <div class="trust-card__icon" aria-hidden="true">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <circle cx="12" cy="12" r="10"/>
                        <path d="M12 6v6l4 2"/>
                    </svg>
                </div>
                <h3 class="trust-card__title">Sorgfältige Auswahl</h3>
                <p class="trust-card__text">Jedes Produkt wird vor der Empfehlung auf Qualität, Nutzerbewertungen und Preis-Leistung bewertet. Wir empfehlen nur, wovon wir überzeugt sind.</p>
            </article>

            <article class="trust-card">
                <div class="trust-card__icon" aria-hidden="true">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                        <circle cx="9" cy="7" r="4"/>
                        <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                        <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                    </svg>
                </div>
                <h3 class="trust-card__title">Echte Menschen</h3>
                <p class="trust-card__text">Hinter den Empfehlungen stehen keine Agenturen, sondern Menschen, die die Produkte selbst nutzen oder intensiv recherchieren. Keine gefälschten Testberichte.</p>
            </article>

            <article class="trust-card">
                <div class="trust-card__icon" aria-hidden="true">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                    </svg>
                </div>
                <h3 class="trust-card__title">Affiliate-Transparenz</h3>
                <p class="trust-card__text">Wir finanzieren uns über Affiliate-Links (Amazon PartnerNet). Wenn du darüber kaufst, erhalten wir eine kleine Provision – für dich ändert sich der Preis nicht.</p>
            </article>

            <article class="trust-card">
                <div class="trust-card__icon" aria-hidden="true">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                        <polyline points="14 2 14 8 20 8"/>
                        <line x1="16" y1="13" x2="8" y2="13"/>
                        <line x1="16" y1="17" x2="8" y2="17"/>
                        <polyline points="10 9 9 9 8 9"/>
                    </svg>
                </div>
                <h3 class="trust-card__title">Regelmäßige Updates</h3>
                <p class="trust-card__text">Produkte ändern sich. Wir überprüfen Empfehlungen regelmäßig und aktualisieren sie, wenn neue Modelle kommen oder sich Preise signifikant verschieben.</p>
            </article>
        </div>

        <div class="trust-personal">
            <div class="trust-personal__content">
                <p class="trust-personal__text">Diese Seite wird von Andreas Stehmann betrieben. Ich kuratiere die Empfehlungen persönlich und stehe mit meinem Namen dafür ein. Mein Ziel ist es, dir Zeit zu sparen und Fehlkäufe zu vermeiden – nicht, jeden Trend mitzumachen.</p>
                <p class="trust-personal__signature">– Andreas</p>
            </div>
        </div>
    </div>
</section>'''

def generate_newsletter_section(context: str = "homepage") -> str:
    """Generate the newsletter signup section - replaced with link to Ratgeber."""
    return """
<section class="newsletter-section newsletter-section--homepage" aria-labelledby="newsletter-title">
    <div class="container">
        <div class="newsletter-card">
            <div class="newsletter-card__icon" aria-hidden="true">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
                    <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
                    <path d="M8 10H16"/>
                    <path d="M8 14H16"/>
                    <path d="M8 18H10"/>
                </svg>
            </div>
            <h2 id="newsletter-title" class="newsletter-card__title">Unsere Kaufratgeber</h2>
            <p class="newsletter-card__description">Tiefe Einblicke, Vergleiche und Entscheidungshilfen für jede Kategorie. Kostenlos lesen - keine Anmeldung nötig.</p>
            <a href="/andreasstehmann-links/ratgeber/" class="btn btn--primary btn--large">Alle Ratgeber ansehen →</a>
        </div>
    </div>
</section>
"""


def generate_footer() -> str:
    """Generate the site footer."""
    return '''
<footer class="site-footer" role="contentinfo">
    <div class="container">
        <div class="footer-grid">
            <div class="footer-column footer-column--brand">
                <a href="/andreasstehmann-links/" class="footer-logo" aria-label="Startseite">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                        <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                        <path d="M2 17l10 5 10-5"/>
                        <path d="M2 12l10 5 10-5"/>
                    </svg>
                    <span>andreasstehmann-links</span>
                </a>
                <p class="footer-tagline">Gute Produkte. Ehrlich ausgewählt. Für deinen Alltag.</p>
                <div class="footer-social" aria-label="Social Media">
                    <a href="https://github.com/balu1705" class="footer-social__link" target="_blank" rel="noopener" aria-label="GitHub">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0112 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z"/></svg>
                    </a>
                </div>
            </div>

            <nav class="footer-column" aria-label="Navigation">
                <h3 class="footer-column__title">Entdecken</h3>
                <ul class="footer-links">
                    <li><a href="/andreasstehmann-links/themen/">Themenwelten</a></li>
                    <li><a href="/andreasstehmann-links/saison/">Saisonale Highlights</a></li>
                    <li><a href="/andreasstehmann-links/geschenke/">Geschenkfinder</a></li>
                    <li><a href="/andreasstehmann-links/checklisten/">Situative Checklisten</a></li>
                    <li><a href="/andreasstehmann-links/ratgeber/">Kaufratgeber</a></li>
                </ul>
            </nav>

            <nav class="footer-column" aria-label="Service">
                <h3 class="footer-column__title">Service</h3>
                <ul class="footer-links">
                    <li><a href="/andreasstehmann-links/ueber-uns/">Über uns</a></li>
                    <li><a href="/andreasstehmann-links/kontakt/">Kontakt</a></li>
                    <li><a href="/andreasstehmann-links/newsletter/">Newsletter</a></li>
                    <li><a href="/andreasstehmann-links/faq/">Häufige Fragen</a></li>
                </ul>
            </nav>

            <nav class="footer-column" aria-label="Rechtliches">
                <h3 class="footer-column__title">Rechtliches</h3>
                <ul class="footer-links">
                    <li><a href="/andreasstehmann-links/impressum/">Impressum</a></li>
                    <li><a href="/andreasstehmann-links/datenschutz/">Datenschutz</a></li>
                    <li><a href="/andreasstehmann-links/affiliate-hinweis/">Affiliate-Hinweis</a></li>
                </ul>
            </nav>
        </div>

        <div class="footer-bottom">
            <p class="footer-copyright">&copy; 2024 Andreas Stehmann. Alle Rechte vorbehalten.</p>
            <p class="footer-disclaimer">Als Amazon-Partner verdiene ich an qualifizierten Verkäufen. Produktbilder von Amazon Product Advertising API.</p>
        </div>
    </div>
</footer>'''

def generate_navigation() -> str:
    """Generate the main navigation header."""
    return '''
<header class="site-header" role="banner">
    <div class="container">
        <nav class="main-nav" aria-label="Hauptnavigation">
            <a href="/andreasstehmann-links/" class="main-nav__logo" aria-label="Startseite">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                    <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                    <path d="M2 17l10 5 10-5"/>
                    <path d="M2 12l10 5 10-5"/>
                </svg>
                <span class="main-nav__logo-text">andreasstehmann-links</span>
            </a>

            <button class="main-nav__toggle" aria-expanded="false" aria-controls="main-nav-menu" aria-label="Menü öffnen" type="button">
                <span class="main-nav__toggle-icon" aria-hidden="true"></span>
            </button>

            <div id="main-nav-menu" class="main-nav__menu">
                <ul class="main-nav__list">
                    <li class="main-nav__item main-nav__item--has-dropdown">
                        <button class="main-nav__link main-nav__link--dropdown" aria-expanded="false" aria-haspopup="true" type="button">
                            Themenwelten
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <polyline points="6 9 12 15 18 9"/>
                            </svg>
                        </button>
                        <div class="main-nav__dropdown" role="menu">
                            <a href="/andreasstehmann-links/themen/kategorie/wohnen-haushalt/" class="main-nav__dropdown-link" role="menuitem">Wohnen & Einrichten</a>
                            <a href="/andreasstehmann-links/themen/kategorie/kueche-kochen/" class="main-nav__dropdown-link" role="menuitem">Haushalt & Küche</a>
                            <a href="/andreasstehmann-links/themen/kategorie/technik-gaming/" class="main-nav__dropdown-link" role="menuitem">Technik & Gadgets</a>
                            <a href="/andreasstehmann-links/themen/kategorie/beauty-pflege/" class="main-nav__dropdown-link" role="menuitem">Beauty & Pflege</a>
                            <a href="/andreasstehmann-links/themen/kategorie/fitness-sport/" class="main-nav__dropdown-link" role="menuitem">Fitness & Outdoor</a>
                            <a href="/andreasstehmann-links/themen/kategorie/lifestyle-mehr/" class="main-nav__dropdown-link" role="menuitem">Lifestyle & Mehr</a>
                            <div class="main-nav__dropdown-divider"></div>
                            <a href="/andreasstehmann-links/themen/" class="main-nav__dropdown-link main-nav__dropdown-link--all" role="menuitem">Alle Themenwelten anzeigen</a>
                        </div>
                    </li>

                    <li class="main-nav__item main-nav__item--has-dropdown">
                        <button class="main-nav__link main-nav__link--dropdown" aria-expanded="false" aria-haspopup="true" type="button">
                            Saisonales
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <polyline points="6 9 12 15 18 9"/>
                            </svg>
                        </button>
                        <div class="main-nav__dropdown" role="menu">
                            <a href="/andreasstehmann-links/saison/fruehling/" class="main-nav__dropdown-link" role="menuitem">Frühling</a>
                            <a href="/andreasstehmann-links/saison/sommer/" class="main-nav__dropdown-link" role="menuitem">Sommer</a>
                            <a href="/andreasstehmann-links/saison/herbst/" class="main-nav__dropdown-link" role="menuitem">Herbst</a>
                            <a href="/andreasstehmann-links/saison/weihnachten/" class="main-nav__dropdown-link" role="menuitem">Weihnachten</a>
                            <div class="main-nav__dropdown-divider"></div>
                            <a href="/andreasstehmann-links/saison/" class="main-nav__dropdown-link main-nav__dropdown-link--all" role="menuitem">Alle saisonalen Highlights</a>
                        </div>
                    </li>

                    <li class="main-nav__item main-nav__item--has-dropdown">
                        <button class="main-nav__link main-nav__link--dropdown" aria-expanded="false" aria-haspopup="true" type="button">
                            Geschenke & Checklisten
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <polyline points="6 9 12 15 18 9"/>
                            </svg>
                        </button>
                        <div class="main-nav__dropdown" role="menu">
                            <a href="/andreasstehmann-links/geschenke/" class="main-nav__dropdown-link" role="menuitem">Geschenkfinder</a>
                            <a href="/andreasstehmann-links/checklisten/" class="main-nav__dropdown-link" role="menuitem">Situative Checklisten</a>
                        </div>
                    </li>

                    <li class="main-nav__item">
                        <a href="/andreasstehmann-links/ratgeber/" class="main-nav__link">Ratgeber</a>
                    </li>
                </ul>

                <div class="main-nav__actions">
                    <a href="/andreasstehmann-links/newsletter/" class="btn btn--outline btn--small main-nav__newsletter">Newsletter</a>
                    <a href="/andreasstehmann-links/suchen/" class="btn btn--primary btn--small main-nav__search" aria-label="Suchen">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                            <circle cx="11" cy="11" r="8"/>
                            <path d="M21 21l-4.35-4.35"/>
                        </svg>
                        <span class="visually-hidden">Suchen</span>
                    </a>
                </div>
            </div>
        </nav>
    </div>
</header>'''

def generate_homepage_hero(featured_products: list = None) -> str:
    """Generate the homepage hero section with real Amazon product image."""
    # Use first featured product's image or fallback
    hero_image = ''
    if featured_products and len(featured_products) > 0:
        first_product = featured_products[0]
        asin = first_product.get('asin', '')
        print(f"DEBUG: First featured product ASIN: {asin}")  # DEBUG
        if asin:
            hero_image = f"https://m.media-amazon.com/images/I/{asin}._AC_SL1500_.jpg"
    
    fallback_image = "https://m.media-amazon.com/images/I/71example._AC_SL1500_.jpg"
    bg_image = hero_image if hero_image else fallback_image
    print(f"DEBUG: Hero background image: {bg_image}")  # DEBUG
    
    return f'''
<section class="hero" aria-labelledby="hero-title">
    <div class="hero__background" aria-hidden="true">
        <div class="hero__bg-image" style="background-image: url('{bg_image}');"></div>
        <div class="hero__overlay"></div>
    </div>
    <div class="container">
        <div class="hero__content">
            <span class="hero__label">Neu: Saisonale Highlights & Geschenkfinder</span>
            <h1 id="hero-title" class="hero__title">Gute Produkte. Ehrlich ausgewählt. Für deinen Alltag.</h1>
            <p class="hero__description">Wir recherchieren, testen und kuratieren Empfehlungen für Wohnen, Küche, Technik, Beauty, Fitness und mehr. Keine Werbung, keine gefälschten Bewertungen – nur Produkte, die halten, was sie versprechen.</p>
            <div class="hero__cta-group">
                <a href="/andreasstehmann-links/themen/" class="btn btn--primary btn--large hero__cta">Themenwelten entdecken</a>
                <a href="/andreasstehmann-links/ratgeber/" class="btn btn--outline btn--large hero__cta">Kaufratgeber lesen</a>
            </div>
        </div>
    </div>
    <div class="hero__scroll" aria-hidden="true">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 5v14M19 12l-7 7-7-7"/>
        </svg>
    </div>
</section>'''

def generate_homepage_topic_worlds(topics: list) -> str:
    """Generate the topic worlds section for homepage."""
    cards = ''.join(generate_topic_world_card(t) for t in topics)

    return f'''
<section class="topic-worlds" aria-labelledby="topic-worlds-title">
    <div class="container">
        <header class="section-header">
            <h2 id="topic-worlds-title" class="section-title">Themenwelten entdecken</h2>
            <p class="section-subtitle">Kategorien, die dein Zuhause und Leben bereichern</p>
        </header>
        <div class="topic-grid">
            {cards}
        </div>
        <div class="section-footer">
            <a href="/andreasstehmann-links/themen/" class="btn btn--outline btn--large">Alle Themenwelten anzeigen →</a>
        </div>
    </div>
</section>'''

def generate_homepage_seasonal_teaser(seasons: list) -> str:
    """Generate seasonal teaser cards for homepage."""
    season_data = {
        'fruehling': {'title': 'Frühling', 'color': 'var(--color-season-spring)', 'desc': 'Neuanfang, Garten, frische Farben'},
        'sommer': {'title': 'Sommer', 'color': 'var(--color-season-summer)', 'desc': 'Outdoor, Grillen, Reisen, Sonne'},
        'herbst': {'title': 'Herbst', 'color': 'var(--color-season-autumn)', 'desc': 'Gemütlichkeit, Deko, warme Töne'},
        'weihnachten': {'title': 'Weihnachten', 'color': 'var(--color-season-winter)', 'desc': 'Geschenke, Deko, Festtagsstimmung'}
    }

    cards = ''
    for season in seasons:
        data = season_data.get(season, {'title': season.capitalize(), 'color': 'var(--color-primary)', 'desc': ''})
        cards += f'''
        <article class="season-teaser" style="--season-color: {data['color']};">
            <div class="season-teaser__icon" aria-hidden="true">
                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <circle cx="12" cy="12" r="10"/>
                    <path d="M12 6v6l4 2"/>
                </svg>
            </div>
            <h3 class="season-teaser__title">{data['title']}</h3>
            <p class="season-teaser__description">{data['desc']}</p>
            <a href="/andreasstehmann-links/saison/{season}/" class="season-teaser__link">Entdecken →</a>
        </article>'''

    return f'''
<section class="seasonal-teaser" aria-labelledby="seasonal-teaser-title">
    <div class="container">
        <header class="section-header">
            <h2 id="seasonal-teaser-title" class="section-title">Saisonale Highlights</h2>
            <p class="section-subtitle">Die richtigen Produkte zur richtigen Zeit</p>
        </header>
        <div class="season-teaser-grid">
            {cards}
        </div>
    </div>
</section>'''

def generate_homepage_featured_products(products: list) -> str:
    """Generate featured products section for homepage."""
    if not products:
        return ''

    cards = ''.join(generate_product_card_v2(p, i, 'featured') for i, p in enumerate(products[:6]))

    return f'''
<section class="featured-products" aria-labelledby="featured-title">
    <div class="container">
        <header class="section-header">
            <h2 id="featured-title" class="section-title">Aktuelle Empfehlungen</h2>
            <p class="section-subtitle">Handverlesen und regelmäßig aktualisiert</p>
        </header>
        <div class="product-grid product-grid--featured">
            {cards}
        </div>
        <div class="section-footer">
            <a href="/andreasstehmann-links/themen/" class="btn btn--outline btn--large">Mehr Empfehlungen entdecken →</a>
        </div>
    </div>
</section>'''

def generate_breadcrumb(breadcrumbs: list) -> str:
    """Generate breadcrumb navigation."""
    if not breadcrumbs:
        return ''

    items = ''
    for i, (label, url) in enumerate(breadcrumbs):
        is_last = i == len(breadcrumbs) - 1
        if is_last:
            items += f'<li class="breadcrumb__item breadcrumb__item--current" aria-current="page">{label}</li>'
        else:
            items += f'<li class="breadcrumb__item"><a href="{url}" class="breadcrumb__link">{label}</a></li>'

    return f'''
<nav class="breadcrumb" aria-label="Brotkrumennavigation">
    <ol class="breadcrumb__list">
        {items}
    </ol>
</nav>'''

def generate_page_header(title: str, subtitle: str = '', breadcrumbs: list = None) -> str:
    """Generate a consistent page header."""
    breadcrumb_html = generate_breadcrumb(breadcrumbs) if breadcrumbs else ''

    return f'''
<header class="page-header">
    <div class="container">
        {breadcrumb_html}
        <h1 class="page-header__title">{title}</h1>
        {f'<p class="page-header__subtitle">{subtitle}</p>' if subtitle else ''}
    </div>
</header>'''

def generate_guide_card(guide: dict) -> str:
    """Generate a guide/article card for listing pages."""
    slug = guide.get('slug', '')
    title = guide.get('title', '')
    excerpt = guide.get('excerpt', guide.get('description', ''))
    image = guide.get('image', '')
    category = guide.get('category', '')
    read_time = guide.get('read_time', '')
    updated = guide.get('updated', '')

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="guide-card__image-wrapper">
        <a href="/andreasstehmann-links/ratgeber/{slug}/" class="guide-card__image-link">
            <img src="{hi_res_url}" alt="{title}" class="guide-card__image" loading="lazy" width="400" height="250">
        </a>
    </div>''' if hi_res_url else '<div class="guide-card__image-wrapper guide-card__image-wrapper--placeholder"></div>'

    meta_items = []
    if category:
        meta_items.append(f'<span class="guide-card__meta-item">{category}</span>')
    if read_time:
        meta_items.append(f'<span class="guide-card__meta-item">{read_time} Min. Lesezeit</span>')
    if updated:
        meta_items.append(f'<span class="guide-card__meta-item">Aktualisiert: {updated}</span>')

    meta_html = f'<div class="guide-card__meta">{"".join(meta_items)}</div>' if meta_items else ''

    return f'''
<article class="guide-card" data-slug="{slug}">
    {image_html}
    <div class="guide-card__content">
        {meta_html}
        <h2 class="guide-card__title">
            <a href="/andreasstehmann-links/ratgeber/{slug}/">{title}</a>
        </h2>
        <p class="guide-card__excerpt">{excerpt}</p>
        <a href="/andreasstehmann-links/ratgeber/{slug}/" class="guide-card__link">Ratgeber lesen →</a>
    </div>
</article>'''

def generate_kaufberatung_card(kaufberatung: dict) -> str:
    """Generate a buying guide card."""
    slug = kaufberatung.get('slug', '')
    title = kaufberatung.get('title', '')
    description = kaufberatung.get('description', '')
    image = kaufberatung.get('image', '')
    niches = kaufberatung.get('niches', [])
    product_count = sum(len(n.get('products', [])) for n in niches)

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="kb-card__image-wrapper">
        <a href="/andreasstehmann-links/kaufberatung/{slug}/" class="kb-card__image-link">
            <img src="{hi_res_url}" alt="{title}" class="kb-card__image" loading="lazy" width="400" height="250">
        </a>
    </div>''' if hi_res_url else '<div class="kb-card__image-wrapper kb-card__image-wrapper--placeholder"></div>'

    return f'''
<article class="kb-card" data-slug="{slug}">
    {image_html}
    <div class="kb-card__content">
        <h2 class="kb-card__title">
            <a href="/andreasstehmann-links/kaufberatung/{slug}/">{title}</a>
        </h2>
        <p class="kb-card__description">{description}</p>
        <div class="kb-card__meta">
            <span class="kb-card__meta-item">{product_count} Produkte verglichen</span>
            <span class="kb-card__meta-item">{len(niches)} Kategorien</span>
        </div>
        <a href="/andreasstehmann-links/kaufberatung/{slug}/" class="kb-card__link">Kaufberatung lesen →</a>
    </div>
</article>'''

def generate_gift_finder_card(occasion: str, data: dict) -> str:
    """Generate a gift finder occasion card."""
    title = data.get('title', occasion.capitalize())
    description = data.get('description', '')
    image = data.get('image', '')
    categories = data.get('categories', {})
    total_categories = len(categories)
    total_products = sum(len(niches) for niches in categories.values())

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="gift-card__image-wrapper">
        <a href="/andreasstehmann-links/geschenke/{occasion}/" class="gift-card__image-link">
            <img src="{hi_res_url}" alt="{title}" class="gift-card__image" loading="lazy" width="400" height="300">
        </a>
    </div>''' if hi_res_url else '<div class="gift-card__image-wrapper gift-card__image-wrapper--placeholder"></div>'

    return f'''
<article class="gift-card" data-occasion="{occasion}">
    {image_html}
    <div class="gift-card__content">
        <h3 class="gift-card__title">
            <a href="/andreasstehmann-links/geschenke/{occasion}/">{title}</a>
        </h3>
        <p class="gift-card__description">{description}</p>
        <div class="gift-card__meta">
            <span class="gift-card__count">{total_categories} Kategorien</span>
            <span class="gift-card__count">{total_products} Geschenkideen</span>
        </div>
        <a href="/andreasstehmann-links/geschenke/{occasion}/" class="gift-card__link">Geschenke finden →</a>
    </div>
</article>'''

def generate_situational_list_card(situation: str, data: dict) -> str:
    """Generate a situational checklist card."""
    title = data.get('title', situation.replace('-', ' ').capitalize())
    description = data.get('description', '')
    image = data.get('image', '')
    niches = data.get('niches', [])
    total_products = sum(len(n.get('products', [])) for n in niches)

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    image_html = f'''
    <div class="situational-card__image-wrapper">
        <a href="/andreasstehmann-links/checklisten/{situation}/" class="situational-card__image-link">
            <img src="{hi_res_url}" alt="{title}" class="situational-card__image" loading="lazy" width="400" height="300">
        </a>
    </div>''' if hi_res_url else '<div class="situational-card__image-wrapper situational-card__image-wrapper--placeholder"></div>'

    return f'''
<article class="situational-card" data-situation="{situation}">
    {image_html}
    <div class="situational-card__content">
        <h3 class="situational-card__title">
            <a href="/andreasstehmann-links/checklisten/{situation}/">{title}</a>
        </h3>
        <p class="situational-card__description">{description}</p>
        <div class="situational-card__meta">
            <span class="situational-card__count">{len(niches)} Kategorien</span>
            <span class="situational-card__count">{total_products} Produkte</span>
        </div>
        <a href="/andreasstehmann-links/checklisten/{situation}/" class="situational-card__link">Checkliste ansehen →</a>
    </div>
</article>'''

def generate_homepage_new(topics: list, seasonal_products: dict, featured_products: list) -> str:
    """Generate the complete new homepage using the approved preview design."""
    # Approved preview design from preview/website-homepage-redesign.html
    # Contains: inline CSS, correct /themen/kategorie/... links, no product cards, no newsletter form
    return '''<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Ausgewählte Empfehlungen für Zuhause und Alltag. Klar sortiert, transparent gekennzeichnet.">
  <title>Andreas Stehmann – Empfehlungen für Zuhause & Alltag</title>
  <style>
    :root{color-scheme:light;--paper:#f5f2eb;--surface:#fffdf8;--ink:#202a27;--muted:#66716b;--green:#234d40;--green-dark:#16392f;--sage:#dfe8df;--clay:#bd7659;--line:#e4ded2;--serif:Georgia,'Times New Roman',serif;--sans:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;--wide:1180px}
    *{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 var(--sans);-webkit-font-smoothing:antialiased}a{color:inherit;text-decoration:none}a:focus-visible{outline:3px solid var(--clay);outline-offset:4px;border-radius:4px}.wrap{width:min(var(--wide),calc(100% - 48px));margin-inline:auto}
    .notice{background:var(--green-dark);color:#f7f5ef;font-size:.82rem}.notice .wrap{min-height:38px;display:flex;align-items:center;justify-content:center;text-align:center}.notice a{text-decoration:underline;text-underline-offset:3px}
    header{position:sticky;top:0;z-index:5;background:rgba(255,253,248,.94);backdrop-filter:blur(14px);border-bottom:1px solid rgba(32,42,39,.08)}.nav{min-height:76px;display:flex;align-items:center;justify-content:space-between;gap:24px}.brand{display:flex;align-items:center;gap:11px;font-size:.94rem;font-weight:650;letter-spacing:.015em}.brand-mark{width:37px;height:37px;border-radius:50% 50% 50% 8px;display:grid;place-items:center;background:var(--green);color:white;font-family:var(--serif);font-size:1.2rem}.nav-links{display:flex;align-items:center;gap:28px;font-size:.9rem;color:#495650}.nav-links a:hover{color:var(--green)}.nav-cta{padding:10px 17px;border-radius:999px;background:var(--green);color:white;font-weight:600}.nav-cta:hover{background:var(--green-dark)}
    .hero{position:relative;overflow:hidden;padding:clamp(72px,10vw,128px) 0 96px;background:var(--surface)}.hero:after{content:"";position:absolute;width:570px;height:570px;right:-110px;top:-210px;border-radius:50%;background:radial-gradient(circle at 38% 40%,#e8ecdf 0 21%,#dce5d8 22% 43%,#f2eee5 44% 64%,transparent 65%);opacity:.88}.hero-grid{position:relative;z-index:1;display:grid;grid-template-columns:1.1fr .9fr;align-items:center;gap:64px}.eyebrow{display:flex;align-items:center;gap:10px;margin:0 0 20px;color:var(--green);font-size:.77rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase}.eyebrow:before{content:"";width:28px;height:1px;background:var(--clay)}h1,h2,h3,p{margin-top:0}.hero h1{max-width:680px;margin-bottom:22px;font:500 clamp(3rem,6.3vw,5.6rem)/.99 var(--serif);letter-spacing:-.045em}.hero h1 em{color:var(--green);font-weight:400}.hero-copy{max-width:580px;color:var(--muted);font-size:1.08rem;line-height:1.8}.hero-actions{display:flex;flex-wrap:wrap;gap:12px;margin:32px 0 20px}.button{min-height:50px;display:inline-flex;align-items:center;justify-content:center;padding:0 22px;border-radius:999px;font-weight:650;font-size:.92rem;transition:transform .2s ease,background .2s ease}.button:hover{transform:translateY(-2px)}.button-primary{background:var(--green);color:#fff}.button-primary:hover{background:var(--green-dark)}.button-secondary{border:1px solid var(--line);background:var(--surface)}.microcopy{color:#7b837d;font-size:.82rem}.hero-art{position:relative;min-height:410px;display:grid;place-items:center}.art-card{position:relative;width:min(380px,100%);aspect-ratio:4/4.2;border-radius:48% 48% 22px 22px;background:linear-gradient(145deg,#dbe4d9,#eef0e7 56%,#d2ded3);overflow:hidden;box-shadow:0 28px 70px rgba(34,58,47,.13)}.art-card:before,.art-card:after{content:"";position:absolute;border:1px solid rgba(35,77,64,.25);border-radius:50%}.art-card:before{width:280px;height:280px;left:-42px;top:36px}.art-card:after{width:220px;height:220px;right:-36px;bottom:28px}.sun{position:absolute;width:110px;height:110px;right:58px;top:62px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#f5e6b8 0 28%,#f0d58a 29% 55%,#e6b85c 56% 78%,#d89f3e 79%)}.leaf{position:absolute;width:160px;height:240px;left:85px;bottom:30px;background:url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 240"><path d="M80 0C35.8 0 0 35.8 0 80c0 44.2 80 160 80 160s80-115.8 80-160C160 35.8 124.2 0 80 0z" fill="%236b8e5e"/></svg>') center/contain no-repeat;opacity:.9}.art-label{position:absolute;left:50%;bottom:-22px;transform:translateX(-50%);width:max-content;padding:16px 22px;border-radius:14px;background:#fff;box-shadow:0 8px 24px rgba(34,58,47,.12);text-align:center;font-size:.95rem;line-height:1.4;white-space:nowrap}.art-label span{display:block;font:600 1.1rem/1.2 var(--serif);color:var(--ink)}
    .proof{padding:25px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);background:#f1eee7}.proof-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}.proof-item{display:flex;align-items:center;justify-content:center;gap:12px;text-align:left;color:#4b5751;font-size:.9rem}.proof-mark{width:28px;height:28px;display:grid;place-items:center;border:1px solid #bdc9bd;border-radius:50%;color:var(--green);font-size:.8rem}
    section{padding:90px 0}.section-head{display:flex;align-items:end;justify-content:space-between;gap:24px;margin-bottom:34px}.section-head h2{max-width:570px;margin-bottom:0;font:500 clamp(2.1rem,4vw,3.35rem)/1.08 var(--serif);letter-spacing:-.025em}.section-head p{max-width:410px;margin:0;color:var(--muted)}.topics{background:var(--paper)}.topic-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.topic-card{min-height:230px;padding:25px 26px 23px;border:1px solid var(--line);border-radius:19px;background:var(--surface);display:flex;flex-direction:column;transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease}.topic-card:hover{transform:translateY(-4px);border-color:#c8d1c6;box-shadow:0 16px 38px rgba(38,57,46,.08)}.topic-number{color:var(--clay);font-size:.72rem;font-weight:700;letter-spacing:.12em}.topic-card h3{margin:25px 0 8px;font:500 1.55rem/1.12 var(--serif)}.topic-card p{margin:0 0 24px;color:var(--muted);font-size:.91rem;line-height:1.65}.topic-link{margin-top:auto;color:var(--green);font-size:.87rem;font-weight:700}.topic-link span{margin-left:5px;transition:margin .2s}.topic-card:hover .topic-link span{margin-left:10px}
    .guide{padding-top:16px}.guide-panel{display:grid;grid-template-columns:1fr .9fr;gap:40px;align-items:center;padding:clamp(30px,5vw,58px);border-radius:24px;background:var(--green);color:#f8f6f0}.guide-panel .eyebrow{color:#d8e2d5}.guide-panel h2{max-width:550px;margin:0 0 18px;font:500 clamp(2.15rem,4vw,3.4rem)/1.08 var(--serif);letter-spacing:-.03em}.guide-panel p{max-width:530px;margin-bottom:24px;color:#dce5dd}.guide-panel .button{background:#f6f2e9;color:var(--green-dark)}.guide-steps{display:grid;gap:12px}.guide-step{display:flex;gap:16px;align-items:center;padding:16px 18px;border:1px solid rgba(255,255,255,.2);border-radius:14px;background:rgba(255,255,255,.06);color:#f4f3ed}.guide-step b{width:30px;height:30px;flex:0 0 30px;display:grid;place-items:center;border-radius:50%;background:#d7e1d5;color:var(--green-dark);font-size:.76rem}.guide-step span{font-size:.89rem}
    .transparency{padding-top:20px}.transparency-card{display:flex;gap:22px;align-items:flex-start;padding:25px 28px;border:1px solid var(--line);border-radius:17px;background:#fffaf2}.transparency-icon{flex:0 0 38px;width:38px;height:38px;display:grid;place-items:center;border-radius:50%;background:#f1e2d6;color:#81523c;font-family:var(--serif);font-size:1.2rem}.transparency-card h2{margin:1px 0 6px;font:600 1rem/1.3 var(--sans)}.transparency-card p{max-width:920px;margin:0;color:var(--muted);font-size:.9rem}.transparency-card a{text-decoration:underline;text-underline-offset:3px}
    footer{padding:40px 0 28px;background:#ebe7de;border-top:1px solid var(--line)}.footer-top{display:flex;justify-content:space-between;align-items:center;gap:28px;padding-bottom:24px;border-bottom:1px solid #d9d3c7}.footer-name{font:500 1.35rem var(--serif)}.footer-links{display:flex;flex-wrap:wrap;gap:20px;color:#56615b;font-size:.85rem}.footer-bottom{display:flex;justify-content:space-between;gap:20px;padding-top:18px;color:#747b74;font-size:.76rem}
    @media(max-width:850px){.hero-grid{grid-template-columns:1fr;gap:38px}.hero-art{min-height:330px}.art-card{width:300px}.section-head{display:block}.section-head p{margin-top:12px}.topic-grid{grid-template-columns:repeat(2,1fr)}.guide-panel{grid-template-columns:1fr}.guide-steps{grid-template-columns:repeat(3,1fr)}.guide-step{align-items:flex-start;flex-direction:column}.nav-links{gap:17px}}
    @media(max-width:600px){.wrap{width:min(var(--wide),calc(100% - 32px))}.notice .wrap{min-height:48px;font-size:.74rem;line-height:1.35}.nav{min-height:66px}.brand{font-size:.85rem}.brand-mark{width:33px;height:33px}.nav-links a:not(.nav-cta){display:none}.nav-cta{padding:9px 13px;font-size:.82rem}.hero{padding:64px 0 58px}.hero h1{font-size:clamp(2.75rem,13vw,4.2rem)}.hero-copy{font-size:1rem}.hero-art{min-height:270px}.art-card{width:245px}.sun{width:95px;height:95px;right:39px;top:45px}.leaf{width:130px;height:200px;left:71px}.art-label{bottom:0;padding:13px 15px;font-size:.9rem}section{padding:64px 0}.proof-grid{grid-template-columns:1fr;gap:14px}.proof-item{justify-content:flex-start}.topic-grid{grid-template-columns:1fr;gap:12px}.topic-card{min-height:190px;padding:21px}.topic-card h3{margin-top:18px}.guide{padding-top:0}.guide-panel{padding:28px 22px;border-radius:18px}.guide-steps{grid-template-columns:1fr}.guide-step{flex-direction:row;align-items:center}.transparency{padding-top:0}.transparency-card{padding:21px;gap:14px}.footer-top,.footer-bottom{align-items:flex-start;flex-direction:column}.footer-links{gap:12px 17px}}
    @media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{transition:none!important}}
  </style>
</head>
<body>
  <div class="notice"><div class="wrap">Transparenz-Hinweis: Diese Seite kann Affiliate-Links enthalten. <a href="/andreasstehmann-links/affiliate-hinweis/">Mehr erfahren</a></div></div>
  <header>
    <nav class="nav wrap" aria-label="Hauptnavigation">
      <a class="brand" href="/andreasstehmann-links/" aria-label="Andreas Stehmann – Startseite"><span class="brand-mark" aria-hidden="true">A</span><span>Andreas Stehmann</span></a>
      <div class="nav-links"><a href="#themen">Themen</a><a href="/andreasstehmann-links/ratgeber/">Ratgeber</a><a href="/andreasstehmann-links/ueber-uns/">Über mich</a><a class="nav-cta" href="#themen">Themen entdecken</a></div>
    </nav>
  </header>
  <main>
    <section class="hero">
      <div class="hero-grid wrap">
        <div>
          <p class="eyebrow">Empfehlungen für Zuhause & Alltag</p>
          <h1>Weniger suchen.<br><em>Passender auswählen.</em></h1>
          <p class="hero-copy">Eine klare Sammlung hilfreicher Produkte und Ratgeber für die Dinge, die den Alltag zuhause leichter machen. Entdecke ein Thema und vergleiche in Ruhe, was zu dir passt.</p>
          <div class="hero-actions"><a class="button button-primary" href="#themen">Themen entdecken <span aria-hidden="true">↗</span></a><a class="button button-secondary" href="/andreasstehmann-links/ratgeber/">Zu den Ratgebern</a></div>
          <p class="microcopy">Übersichtlich sortiert. Kommerzielle Links werden kenntlich gemacht.</p>
        </div>
        <div class="hero-art" aria-label="Abstrakte Illustration aus Blatt und warmem Sonnenkreis" role="img"><div class="art-card"><span class="sun"></span><span class="leaf"></span></div><div class="art-label"><span>Andreas Stehmann</span>Gute Ideen für den Alltag</div></div>
      </div>
    </section>
    <div class="proof"><div class="proof-grid wrap"><div class="proof-item"><span class="proof-mark" aria-hidden="true">01</span><span>Finde Themen statt endloser Listen</span></div><div class="proof-item"><span class="proof-mark" aria-hidden="true">02</span><span>Vergleiche vor deiner Entscheidung</span></div><div class="proof-item"><span class="proof-mark" aria-hidden="true">03</span><span>Affiliate-Links klar gekennzeichnet</span></div></div></div>
    <section class="topics" id="themen">
      <div class="wrap">
        <div class="section-head"><div><p class="eyebrow">Finde deinen Einstieg</p><h2>Themen, die in deinen Alltag passen.</h2></div><p>Wähle einen Bereich und starte dort, wo du gerade eine Idee oder eine Lösung suchst.</p></div>
        <div class="topic-grid">
          <a class="topic-card" href="/andreasstehmann-links/themen/kategorie/wohnen-haushalt/"><span class="topic-number">01 / ZUHAUSE</span><h3>Wohnen & Haushalt</h3><p>Einrichtung, Ordnung und nützliche Helfer für verschiedene Räume.</p><span class="topic-link">Themenwelt ansehen <span aria-hidden="true">→</span></span></a>
          <a class="topic-card" href="/andreasstehmann-links/themen/kategorie/kueche-kochen/"><span class="topic-number">02 / KÜCHE</span><h3>Küche & Kochen</h3><p>Geräte und Zubehör rund ums Vorbereiten, Kochen und Genießen.</p><span class="topic-link">Themenwelt ansehen <span aria-hidden="true">→</span></span></a>
          <a class="topic-card" href="/andreasstehmann-links/themen/kategorie/technik-gaming/"><span class="topic-number">03 / TECHNIK</span><h3>Technik & Gaming</h3><p>Alltagsgeräte, Zubehör und Technik für Zuhause und Freizeit.</p><span class="topic-link">Themenwelt ansehen <span aria-hidden="true">→</span></span></a>
          <a class="topic-card" href="/andreasstehmann-links/themen/kategorie/beauty-pflege/"><span class="topic-number">04 / PFLEGE</span><h3>Beauty & Pflege</h3><p>Produkte für Pflege, Styling und persönliche Routinen.</p><span class="topic-link">Themenwelt ansehen <span aria-hidden="true">→</span></span></a>
          <a class="topic-card" href="/andreasstehmann-links/themen/kategorie/baby-familie/"><span class="topic-number">05 / FAMILIE</span><h3>Baby & Familie</h3><p>Eine eigene Themenwelt für Familien, Alltag und Ausstattung.</p><span class="topic-link">Themenwelt ansehen <span aria-hidden="true">→</span></span></a>
          <a class="topic-card" href="/andreasstehmann-links/themen/kategorie/fitness-sport/"><span class="topic-number">06 / BEWEGUNG</span><h3>Fitness & Sport</h3><p>Ausrüstung und Zubehör für Bewegung zuhause und draußen.</p><span class="topic-link">Themenwelt ansehen <span aria-hidden="true">→</span></span></a>
        </div>
      </div>
    </section>
    <section class="guide">
      <div class="guide-panel wrap">
        <div><p class="eyebrow">In drei Schritten</p><h2>Finde heraus, was wirklich zu deinem Bedarf passt.</h2><p>Starte mit einer Themenwelt, lies bei Bedarf einen Ratgeber und prüfe beim Anbieter die aktuellen Details, bevor du dich entscheidest.</p><a class="button" href="/andreasstehmann-links/ratgeber/">Ratgeber ansehen <span aria-hidden="true">↗</span></a></div>
        <div class="guide-steps"><div class="guide-step"><b>1</b><span>Wähle das passende Thema.</span></div><div class="guide-step"><b>2</b><span>Vergleiche Funktionen und Anforderungen.</span></div><div class="guide-step"><b>3</b><span>Prüfe Preis und Verfügbarkeit beim Händler.</span></div></div>
      </div>
    </section>
    <section class="transparency"><div class="transparency-card wrap"><span class="transparency-icon" aria-hidden="true">i</span><div><h2>So finanzieren sich Produktempfehlungen</h2><p>Einige Links auf dieser Website sind Affiliate-Links. Wenn du darüber etwas kaufst, kann ich eine Provision erhalten. Für dich wird der Einkauf dadurch nicht teurer. Einzelheiten stehen im <a href="/andreasstehmann-links/affiliate-hinweis/">Affiliate-Hinweis</a>.</p></div></div></section>
  </main>
  <footer><div class="wrap"><div class="footer-top"><a class="footer-name" href="/andreasstehmann-links/">Andreas Stehmann</a><nav class="footer-links" aria-label="Fußnavigation"><a href="/andreasstehmann-links/themen/">Themenwelten</a><a href="/andreasstehmann-links/ratgeber/">Ratgeber</a><a href="/andreasstehmann-links/ueber-uns/">Über mich</a><a href="/andreasstehmann-links/kontakt/">Kontakt</a><a href="/andreasstehmann-links/impressum/">Impressum</a><a href="/andreasstehmann-links/datenschutz/">Datenschutz</a><a href="/andreasstehmann-links/affiliate-hinweis/">Affiliate-Hinweis</a></nav></div><div class="footer-bottom"><span>Eine unabhängige Sammlung von Produktempfehlungen.</span><span>© 2026 Andreas Stehmann</span></div></div></footer>
</body>
</html>
'''

def generate_niche_page_new(niche_data: dict, products: list, related_niches: list) -> str:
    """Generate a niche/category page with new design."""
    name = niche_data.get('name', niche_data.get('title', ''))
    description = niche_data.get('description', '')
    slug = niche_data.get('slug', '')

    # Breadcrumb
    breadcrumbs = [
        ('Startseite', '/'),
        ('Themenwelten', '/themen/'),
        (name, f'/{slug}/')
    ]

    # Product cards
    product_cards = ''.join(generate_product_card_v2(p, i, 'niche') for i, p in enumerate(products))

    # JSON-LD ItemList
    json_ld_items = []
    for i, p in enumerate(products[:10]):
        item = {
            "@type": "ListItem",
            "position": i + 1,
            "item": {
                "@type": "Product",
                "name": p.get("name", ""),
                "url": p.get("affiliate_url", ""),
                "image": p.get("image", "")
            }
        }
        json_ld_items.append(json.dumps(item, ensure_ascii=False))
    json_ld_str = ', '.join(json_ld_items)

    # Related niches
    related_html = ''
    if related_niches:
        related_cards = ''.join(
            generate_topic_world_card({
                'slug': n,
                'name': NICHE_NAMES.get(n, n.replace('-', ' ').title()),
                'description': f"Entdecke {NICHE_NAMES.get(n, n.replace('-', ' ').title()).lower()}.",
                'image': '',
                # Related cards are navigational; inventory is not available here.
                'niche_count': None,
                'product_count': None
            }) for n in related_niches[:4]
        )
        related_html = f'''
        <section class="related-niches" aria-labelledby="related-title">
            <div class="container">
                <header class="section-header">
                    <h2 id="related-title" class="section-title">Passende Kategorien</h2>
                </header>
                <div class="topic-grid">
                    {related_cards}
                </div>
            </div>
        </section>'''

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(name, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{name} | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/{slug}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{name} | andreasstehmann-links">
    <meta property="og:description" content="{description[:160]}">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "{name}",
        "description": "{description}",
        "numberOfItems": {len(products)},
        "itemListElement": [
            {json_ld_str}
        ]
    }}</script>
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="niche-products" aria-labelledby="products-title">
            <div class="container">
                <header class="section-header">
                    <h2 id="products-title" class="section-title">Empfohlene Produkte</h2>
                    <p class="section-subtitle">{len(products)} handverlesene Empfehlungen</p>
                </header>
                <div class="product-grid product-grid--niche" id="product-grid">
                    {product_cards}
                </div>
            </div>
        </section>
        {related_html}
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''

def generate_seasonal_page_new(season: str, data: dict, products: list) -> str:
    """Generate a seasonal page with new design."""
    season_titles = {
        'fruehling': 'Frühlings-Highlights',
        'sommer': 'Sommer-Favoriten',
        'herbst': 'Herbst-Empfehlungen',
        'weihnachten': 'Weihnachts-Specials'
    }
    title = season_titles.get(season, 'Saisonale Empfehlungen')
    description = data.get('description', f'Die besten Produktempfehlungen für {season.capitalize()}.')

    breadcrumbs = [
        ('Startseite', '/'),
        ('Saisonale Highlights', '/saison/'),
        (title, f'/saison/{season}/')
    ]

    hero = generate_seasonal_hero(season, data)
    product_grid = generate_seasonal_product_grid(products, season)

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{title} | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/saison/{season}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title} | andreasstehmann-links">
    <meta property="og:description" content="{description[:160]}">
    <meta name="twitter:card" content="summary_large_image">
</head>
<body>
    {nav}
    {header}
    <main>
        {hero}
        {product_grid}
        {generate_newsletter_section("seasonal")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''

def generate_gift_finder_page_new(occasion: str, data: dict, products_by_category: dict) -> str:
    """Generate a gift finder page with new design."""
    title = data.get('title', occasion.capitalize())
    description = data.get('description', '')
    categories = data.get('categories', {})

    breadcrumbs = [
        ('Startseite', '/'),
        ('Geschenkfinder', '/geschenke/'),
        (title, f'/geschenke/{occasion}/')
    ]

    # Build category sections
    category_sections = ''
    all_products_flat = []
    for cat_name, niches in categories.items():
        cat_products = []
        for niche_key in niches:
            niche_products = products_by_category.get(niche_key, [])
            cat_products.extend(niche_products[:1])  # 1 product per niche
            all_products_flat.extend(niche_products[:1])

        if cat_products:
            # Sort by rating + review_count
            cat_products.sort(key=lambda p: (p.get('rating', 0) * 10 + min(p.get('review_count', 0) / 100, 10)), reverse=True)
            cat_products = cat_products[:6]

            cards = ''.join(generate_product_card_v2(p, i, 'gift') for i, p in enumerate(cat_products))
            category_sections += f'''
            <section class="gift-category" aria-labelledby="gift-cat-{occasion}-{cat_name.replace(' ', '-')}">
                <div class="container">
                    <h3 id="gift-cat-{occasion}-{cat_name.replace(' ', '-')}" class="gift-category__title">{cat_name}</h3>
                    <div class="product-grid product-grid--gift">
                        {cards}
                    </div>
                </div>
            </section>'''

    # JSON-LD ItemList
    json_ld_items = []
    for i, p in enumerate(all_products_flat[:20]):
        item = {
            "@type": "ListItem",
            "position": i + 1,
            "item": {
                "@type": "Product",
                "name": p.get("name", ""),
                "url": p.get("affiliate_url", ""),
                "image": p.get("image", "")
            }
        }
        json_ld_items.append(json.dumps(item, ensure_ascii=False))
    json_ld_str = ', '.join(json_ld_items)

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{title} | Geschenkfinder | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/geschenke/{occasion}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title} | Geschenkfinder">
    <meta property="og:description" content="{description[:160]}">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "{title}",
        "description": "{description}",
        "numberOfItems": {len(all_products_flat)},
        "itemListElement": [{json_ld_str}]
    }}</script>
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="gift-intro" aria-labelledby="gift-intro-title">
            <div class="container">
                <p class="gift-intro__text">{description}</p>
            </div>
        </section>
        {category_sections}
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''

def generate_situational_list_page_new(situation: str, data: dict, products_by_niche: dict) -> str:
    """Generate a situational checklist page with new design."""
    title = data.get('title', situation.replace('-', ' ').capitalize())
    description = data.get('description', '')
    niches = data.get('niches', [])

    breadcrumbs = [
        ('Startseite', '/'),
        ('Checklisten', '/checklisten/'),
        (title, f'/checklisten/{situation}/')
    ]

    # Build niche sections
    niche_sections = ''
    all_products_flat = []
    for niche_data in niches:
        niche_key = niche_data.get('key', '')
        niche_name = niche_data.get('name', niche_key)
        niche_products = products_by_niche.get(niche_key, [])

        if niche_products:
            # Budget tip
            budget_tip = niche_data.get('budget_tip', '')
            tip_html = f'<div class="situational-tip"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg><span>{budget_tip}</span></div>' if budget_tip else ''

            cards = ''.join(generate_product_card_v2(p, i, 'situational') for i, p in enumerate(niche_products[:5]))
            all_products_flat.extend(niche_products[:5])

            niche_sections += f'''
            <section class="situational-section" aria-labelledby="sit-{situation}-{niche_key}">
                <div class="container">
                    <header class="situational-section__header">
                        <h3 id="sit-{situation}-{niche_key}" class="situational-section__title">{niche_name}</h3>
                        {tip_html}
                    </header>
                    <div class="product-grid product-grid--situational">
                        {cards}
                    </div>
                </div>
            </section>'''

    # HowTo JSON-LD
    howto_steps = []
    for i, niche_data in enumerate(niches):
        niche_key = niche_data.get('key', '')
        niche_name = niche_data.get('name', niche_key)
        niche_products = products_by_niche.get(niche_key, [])
        if niche_products:
            product = niche_products[0]
            step = {
            "@type": "HowToStep",
            "position": i + 1,
            "name": niche_name,
            "text": f"Empfohlen: {product.get('name', '')}. {product.get('benefit', '')}",
            "url": product.get("affiliate_url", "")
        }
        howto_steps.append(json.dumps(step, ensure_ascii=False))
    howto_str = ', '.join(howto_steps)

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{title} | Checkliste | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/checklisten/{situation}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title} | Checkliste">
    <meta property="og:description" content="{description[:160]}">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "HowTo",
        "name": "{title}",
        "description": "{description}",
        "step": [{howto_str}]
    }}</script>
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="situational-intro" aria-labelledby="sit-intro-title">
            <div class="container">
                <p class="situational-intro__text">{description}</p>
            </div>
        </section>
        {niche_sections}
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''

def generate_guide_page_new(guide: dict, content: str) -> str:
    """Generate a guide/article page with magazine-style layout."""
    slug = guide.get('slug', '')
    title = guide.get('title', '')
    excerpt = guide.get('excerpt', guide.get('description', ''))
    image = guide.get('image', '')
    category = guide.get('category', '')
    read_time = guide.get('read_time', '')
    updated = guide.get('updated', '')
    author = guide.get('author', 'Andreas Stehmann')
    toc = guide.get('toc', []) or []
    faqs = guide.get('faqs', [])

    breadcrumbs = [
        ('Startseite', '/'),
        ('Ratgeber', '/ratgeber/'),
        (title, f'/ratgeber/{slug}/')
    ]

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    # Table of contents
    toc_html = ''
    if toc:
        toc_items = ''.join(f'<li><a href="#{item.get("id", "")}">{item.get("title", "")}</a></li>' for item in toc)
        toc_html = f'''
        <aside class="guide-toc" aria-labelledby="toc-title">
            <h3 id="toc-title" class="guide-toc__title">Inhaltsverzeichnis</h3>
            <nav class="guide-toc__nav">
                <ul class="guide-toc__list">
                    {toc_items}
                </ul>
            </nav>
        </aside>'''

    # FAQs
    faq_html = ''
    if faqs:
        faq_items = ''
        for faq in faqs:
            q = faq.get('question', '')
            a = faq.get('answer', '')
            faq_items += f'''
            <article class="faq-item">
                <h3 class="faq-item__question">{q}</h3>
                <div class="faq-item__answer">{a}</div>
            </article>'''
        faq_html = f'''
        <section class="guide-faq" aria-labelledby="faq-title">
            <div class="container">
                <h2 id="faq-title" class="section-title">Häufige Fragen</h2>
                <div class="faq-grid">
                    {faq_items}
                </div>
            </div>
        </section>'''

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, excerpt, breadcrumbs)

    # Article content with enhanced styling
    article_content = content.replace('<h2', '<h2 class="guide-content__heading"').replace('<h3', '<h3 class="guide-content__subheading"').replace('<p', '<p class="guide-content__paragraph"').replace('<ul', '<ul class="guide-content__list"').replace('<ol', '<ol class="guide-content__list"').replace('<li', '<li class="guide-content__list-item"').replace('<img', '<figure class="guide-content__figure"><img').replace('</img>', '</img></figure>').replace('/>', '/></figure>')

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{excerpt[:160]}">
    <title>{title} | Ratgeber | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/ratgeber/{slug}/">
    <meta property="og:type" content="article">
    <meta property="og:title" content="{title} | Ratgeber">
    <meta property="og:description" content="{excerpt[:160]}">
    <meta property="og:image" content="{hi_res_url}">
    <meta name="twitter:card" content="summary_large_image">
    <script type="application/ld+json">{{
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "{title}",
        "description": "{excerpt}",
        "image": "{hi_res_url}",
        "author": {{"@type": "Person", "name": "{author}"}},
        "publisher": {{"@type": "Organization", "name": "andreasstehmann-links"}},
        "datePublished": "{guide.get('date', '')}",
        "dateModified": "{updated or guide.get('date', '')}"
    }}</script>
</head>
<body>
    {nav}
    {header}
    <main class="guide-main">
        <article class="guide-article">
            <header class="guide-article__header">
                <div class="guide-article__meta">
                    <span class="guide-article__category">{category}</span>
                    <span class="guide-article__read-time">{read_time} Min. Lesezeit</span>
                    <time class="guide-article__date" datetime="{updated or guide.get('date', '')}">Aktualisiert: {updated or guide.get('date', '')}</time>
                </div>
                <h1 class="guide-article__title">{title}</h1>
                <p class="guide-article__excerpt">{excerpt}</p>
                <div class="guide-article__author">Von {author}</div>
            </header>

            {f'<div class="guide-article__hero"><img src="{hi_res_url}" alt="{title}" class="guide-article__hero-image" loading="eager" width="1200" height="675"></div>' if hi_res_url else ''}

            <div class="guide-article__layout">
                <div class="guide-article__content">
                    {article_content}
                </div>
                {toc_html}
            </div>

            {faq_html}

            <footer class="guide-article__footer">
                <div class="guide-share" aria-label="Artikel teilen">
                    <span class="guide-share__label">Teilen:</span>
                    <a href="https://twitter.com/intent/tweet?text={title}&url=https://balu1705.github.io/andreasstehmann-links/ratgeber/{slug}/" class="guide-share__link" target="_blank" rel="noopener" aria-label="Auf X teilen">X</a>
                    <a href="https://www.linkedin.com/sharing/share-offsite/?url=https://balu1705.github.io/andreasstehmann-links/ratgeber/{slug}/" class="guide-share__link" target="_blank" rel="noopener" aria-label="Auf LinkedIn teilen">LinkedIn</a>
                    <a href="mailto:?subject={title}&body=https://balu1705.github.io/andreasstehmann-links/ratgeber/{slug}/" class="guide-share__link" aria-label="Per E-Mail teilen">E-Mail</a>
                </div>
            </footer>
        </article>
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''

def generate_kaufberatung_page_new(kb: dict, comparison_table: str) -> str:
    """Generate a buying guide page."""
    slug = kb.get('slug', '')
    title = kb.get('title', '')
    description = kb.get('description', '')
    image = kb.get('image', '')
    niches = kb.get('niches', [])

    breadcrumbs = [
        ('Startseite', '/'),
        ('Kaufberatung', '/kaufberatung/'),
        (title, f'/kaufberatung/{slug}/')
    ]

    hi_res_url = image.replace('._AC_SL160_.', '._AC_SL1500_.') if image else ''

    # Build category sections
    category_sections = ''
    for niche_data in niches:
        niche_key = niche_data.get('key', '')
        niche_name = niche_data.get('name', niche_key)
        niche_products = niche_data.get('products', [])
        if niche_products:
            cards = ''.join(generate_product_card_v2(p, i, 'kaufberatung') for i, p in enumerate(niche_products))
            category_sections += f'''
            <section class="kb-category" aria-labelledby="kb-{slug}-{niche_key}">
                <div class="container">
                    <h3 id="kb-{slug}-{niche_key}" class="kb-category__title">{niche_name}</h3>
                    <div class="product-grid product-grid--kb">
                        {cards}
                    </div>
                </div>
            </section>'''

    nav = generate_navigation()
    footer = generate_footer()
    header = generate_page_header(title, description, breadcrumbs)

    return f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description[:160]}">
    <title>{title} | Kaufberatung | andreasstehmann-links</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/kaufberatung/{slug}/">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title} | Kaufberatung">
    <meta property="og:description" content="{description[:160]}">
</head>
<body>
    {nav}
    {header}
    <main>
        <section class="kb-intro" aria-labelledby="kb-intro-title">
            <div class="container">
                <p class="kb-intro__text">{description}</p>
            </div>
        </section>
        {comparison_table}
        {category_sections}
        {generate_newsletter_section("guides")}
    </main>
    {footer}
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>'''


def generate_legal_pages():
    """Generate legal pages (Impressum, Datenschutz, Affiliate-Hinweis)."""
    pages = {}

    # Impressum
    pages['impressum'] = '''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Impressum - Andreas Stehmann Links</title>
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
</head>
<body>
    <header class="site-header"><div class="container"><a href="/andreasstehmann-links/" class="logo"><span class="logo-icon">+</span><span class="logo-text">Andreas Stehmann Links</span></a></div></header>
    <main class="site-main"><div class="container"><h1>Impressum</h1><div class="legal-content"><p><strong>Angaben gem&auml;&szlig; &sect; 5 TMG:</strong></p><p>Andreas Stehmann<br>Musterstra&szlig;e 123<br>12345 Musterstadt<br>Deutschland</p><p><strong>Kontakt:</strong></p><p>E-Mail: kontakt@andreasstehmann-links.de</p><p><strong>EU-Streitschlichtung:</strong></p><p>Die Europ&auml;ische Kommission stellt eine Plattform zur Online-Streitbeilegung (OS) bereit: <a href="https://ec.europa.eu/consumers/odr/" target="_blank" rel="noopener">https://ec.europa.eu/consumers/odr/</a>. Unsere E-Mail-Adresse finden Sie oben im Impressum.</p></div></div></main>
    <footer class="site-footer"><div class="container"><p>&copy; 2024 Andreas Stehmann Links.</p></div></footer>
</body>
</html>'''

    # Datenschutz
    pages['datenschutz'] = '''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Datenschutz - Andreas Stehmann Links</title>
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
</head>
<body>
    <header class="site-header"><div class="container"><a href="/andreasstehmann-links/" class="logo"><span class="logo-icon">+</span><span class="logo-text">Andreas Stehmann Links</span></a></div></header>
    <main class="site-main"><div class="container"><h1>Datenschutzerkl&auml;rung</h1><div class="legal-content"><h2>1. Datenschutz auf einen Blick</h2><p>Allgemeine Hinweise</p><p>Die folgenden Hinweise geben einen einfachen &Uuml;berblick dar&uuml;ber, was mit Ihren personenbezogenen Daten passiert, wenn Sie diese Website besuchen.</p><h2>2. Erfassung Ihrer Daten</h2><p>Wer ist verantwortlich f&uuml;r die Datenerfassung auf dieser Website?</p><p>Die Datenverarbeitung auf dieser Website erfolgt durch den Websitebetreiber. Dessen Kontaktdaten k&ouml;nnen Sie dem Impressum entnehmen.</p><h2>3. Ihre Rechte</h2><p>Sie haben jederzeit das Recht auf unentgeltliche Auskunft &uuml;ber Ihre gespeicherten personenbezogenen Daten, deren Herkunft und Empf&auml;nger sowie den Zweck der Datenverarbeitung.</p></div></div></main>
    <footer class="site-footer"><div class="container"><p>&copy; 2024 Andreas Stehmann Links.</p></div></footer>
</body>
</html>'''

    # Affiliate-Hinweis
    pages['affiliate-hinweis'] = '''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Affiliate-Hinweis - Andreas Stehmann Links</title>
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
</head>
<body>
    <header class="site-header"><div class="container"><a href="/andreasstehmann-links/" class="logo"><span class="logo-icon">+</span><span class="logo-text">Andreas Stehmann Links</span></a></div></header>
    <main class="site-main"><div class="container"><h1>Affiliate-Hinweis</h1><div class="legal-content"><h2>Transparenz bei Produktempfehlungen</h2><p>Als Amazon-Partner verdiene ich an qualifizierten K&auml;ufen.</p><p>Auf dieser Website verwende ich Affiliate-Links. Das bedeutet: Wenn Sie &uuml;ber einen solchen Link ein Produkt kaufen, erhalte ich eine kleine Provision. F&uuml;r Sie &auml;ndert sich der Preis <strong>nicht</strong>.</p><h2>Warum Affiliate-Links?</h2><p>Der Betrieb dieser Website kostet Zeit und Geld (Server, Domain, Tools). Affiliate-Einnahmen helfen, diese Kosten zu decken und die Seite werbefrei zu halten.</p><h2>Meine Auswahlkriterien</h2><p>Ich empfehle nur Produkte, von denen ich &uuml;berzeugt bin. Die Provision beeinflusst meine Auswahl <strong>nicht</strong>. Produkte werden basierend auf Qualit&auml;t, Kundenbewertungen und Preis-Leistung ausgew&auml;hlt.</p></div></div></main>
    <footer class="site-footer"><div class="container"><p>&copy; 2024 Andreas Stehmann Links.</p></div></footer>
</body>
</html>'''

    return pages


def generate_deals_feed(all_products):
    """Generate deals feed (RSS, JSON, HTML)."""
    from datetime import datetime
    
    items = []
    for niche_slug, products in all_products.items():
        for p in products[:2]:
            if p.get('price') and p.get('rating', 0) >= 4.0:
                items.append({
                    'title': p.get('name', 'Produkt'),
                    'description': p.get('description', '')[:200],
                    'link': p.get('url', '#'),
                    'price': p.get('price'),
                    'image': p.get('image', ''),
                    'niche': niche_slug
                })
    
    rss_items = ''.join(
        f'<item><title>{item["title"]}</title><description><![CDATA[{item["description"]}]]></description>'
        f'<link>{item["link"]}</link><guid>{item["link"]}</guid></item>'
        for item in items[:20]
    )
    
    rss = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Andreas Stehmann Links - Deals</title>
<link>https://balu1705.github.io/andreasstehmann-links/deals/</link>
<description>Top Amazon Deals</description>{rss_items}</channel></rss>'''
    
    html_items = ''.join(
        f'<article class="deal-card"><a href="{item["link"]}"><img src="{item["image"]}" alt="{item["title"]}" loading="lazy" width="400" height="300"></a>'
        f'<h3><a href="{item["link"]}">{item["title"]}</a></h3><p class="price">{item["price"]}</p></article>'
        for item in items[:20]
    )
    
    html = f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Deals | andreasstehmann-links</title><link rel="stylesheet" href="/andreasstehmann-links/assets/style.css"></head>
<body><header class="site-header"><div class="container"><a href="/andreasstehmann-links/" class="logo"><span class="logo-icon">+</span><span class="logo-text">Andreas Stehmann Links</span></a></div></header>
<main class="site-main"><div class="container"><h1>Top Deals</h1><div class="deals-grid">{html_items}</div></div></main>
<footer class="site-footer"><div class="container"><p>&copy; 2024 Andreas Stehmann Links.</p></div></footer></body></html>'''
    
    import json
    json_feed = json.dumps({'items': items[:20]}, ensure_ascii=False, indent=2)
    
    return {'rss': rss, 'html': html, 'json': json_feed}


def generate_shopping_feed(all_products):
    """Generate Google Shopping feed."""
    items = []
    for niche_slug, products in all_products.items():
        for p in products:
            if p.get('price') and p.get('asin'):
                items.append(f'<item><g:id>{p["asin"]}</g:id><title>{p.get("name", "Produkt")}</title>'
                           f'<description>{p.get("description", "")[:500]}</description>'
                           f'<link>{p.get("url", "#")}</link><g:price>{p["price"]} EUR</g:price>'
                           f'<g:image_link>{p.get("image", "")}</g:image_link>'
                           f'<g:condition>new</g:condition><g:availability>in stock</g:availability></item>')
    
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>
<title>Andreas Stehmann Links Shopping Feed</title>
<link>https://balu1705.github.io/andreasstehmann-links/</link>
<description>Product Feed</description>
{''.join(items[:100])}
</channel></rss>'''


def main():
    print("Loading product data...")
    all_products = load_products()
    print(f"Loaded {len(all_products)} niches with products")

    # Clean output directory
    output_path = Path(OUTPUT_DIR)
    if output_path.exists():
        shutil.rmtree(output_path)
    output_path.mkdir(parents=True)
    (output_path / "assets").mkdir(parents=True)

    # Generate assets
    print("Generating assets...")
    css, js = generate_assets()
    (output_path / "assets" / "style.css").write_text(css, encoding='utf-8')
    (output_path / "assets" / "main.js").write_text(js, encoding='utf-8')

    # Prepare data for new templates
    # Build topic world dicts with all required fields
    topics = []
    for cat_name, niches_in_cat in CATEGORIES.items():
        slug = CATEGORY_SLUGS.get(cat_name, f"themen/kategorie/{cat_name.lower().replace(' ', '-').replace('&', '')}")
        
        # Count total products in this category
        product_count = 0
        niche_count = len(niches_in_cat)
        representative_image = ""
        
        for niche_slug in niches_in_cat:
            if niche_slug in all_products and all_products[niche_slug]:
                product_count += len(all_products[niche_slug])
                # Get first product image as representative
                if not representative_image and all_products[niche_slug][0].get('image'):
                    representative_image = all_products[niche_slug][0]['image']
                    # Upgrade to high-res
                    if '._AC_SL160_.' in representative_image:
                        representative_image = representative_image.replace('._AC_SL160_.', '._AC_SL1500_.')
        
        # Get description from CATEGORY_INTRO
        intro_data = CATEGORY_INTRO.get(cat_name, {})
        description = intro_data.get('intro', f"Entdecke die besten Produkte im Bereich {cat_name}.")
        
        topics.append({
            'slug': slug,
            'name': cat_name,
            'description': description,
            'image': representative_image,
            'niche_count': niche_count,
            'product_count': product_count
        })

    # Seasonal products - build proper dicts
    seasonal_products = {}
    for season in ['fruehling', 'sommer', 'herbst', 'weihnachten']:
        if season in SEASONAL_WORLDS:
            niche_keys = []
            for cat in SEASONAL_WORLDS[season].get('categories', {}).values():
                niche_keys.extend(cat)
            seasonal_products[season] = []
            for nk in niche_keys[:8]:
                if nk in all_products and all_products[nk]:
                    seasonal_products[season].extend(all_products[nk][:1])
    
    # Featured products for homepage
    all_products_flat = []
    for niche, prods in all_products.items():
        for p in prods:
            p_with_niche = p.copy()
            p_with_niche['niche'] = niche
            all_products_flat.append(p_with_niche)
    all_products_flat.sort(key=lambda p: (p.get('rating', 0) * 10 + min(p.get('review_count', 0) / 100, 10)), reverse=True)
    featured_products = all_products_flat[:12]

    # Generate homepage
    print("Generating homepage...")
    homepage_html = generate_homepage_new(topics, seasonal_products, featured_products)
    (output_path / "index.html").write_text(homepage_html, encoding='utf-8')

    # Generate category pages
    print("Generating category pages...")
    for cat_name, niches_in_cat in CATEGORIES.items():
        slug = CATEGORY_SLUGS.get(cat_name, f"themen/kategorie/{cat_name.lower().replace(' ', '-').replace('&', '')}")
        cat_dir = output_path / slug
        cat_dir.mkdir(parents=True)
        cat_html = generate_category_page(cat_name, niches_in_cat, all_products)
        (cat_dir / "index.html").write_text(cat_html, encoding='utf-8')

    # Generate niche pages with new template
    print("Generating niche pages...")
    niche_count = 0
    for niche_slug, products in all_products.items():
        if not products:
            continue
        niche_dir = output_path / niche_slug
        niche_dir.mkdir(parents=True)
        
        # Enrich products with image URLs and affiliate links
        enriched_products = []
        for p in products:
            enriched = p.copy()
            asin = enriched.get('asin', '')
            if asin:
                enriched['image'] = get_amazon_image_url(asin)
                enriched['affiliate_url'] = get_affiliate_link(asin)
            enriched_products.append(enriched)
        
        niche_data = {
            'name': NICHE_NAMES.get(niche_slug, niche_slug.replace('-', ' ').title()),
            'description': f"Entdecke die besten Produkte fuer {NICHE_NAMES.get(niche_slug, niche_slug.replace('-', ' ').title()).lower()}.",
            'slug': niche_slug
        }
        
        related_niches = []
        for cat_name, niches_in_cat in CATEGORIES.items():
            if niche_slug in niches_in_cat:
                related_niches = [n for n in niches_in_cat if n != niche_slug][:6]
                break
        
        niche_html = generate_niche_page_new(niche_data, enriched_products, related_niches)
        (niche_dir / "index.html").write_text(niche_html, encoding='utf-8')
        niche_count += 1
    print(f"   Niche pages: {niche_count}")

    # Generate legal pages
    print("Generating legal pages...")
    legal_pages = generate_legal_pages()
    for page_name, page_html in legal_pages.items():
        page_dir = output_path / page_name
        page_dir.mkdir(parents=True)
        (page_dir / "index.html").write_text(page_html, encoding='utf-8')

    # Generate blog pages
    print("Generating blog pages...")
    blog_dir = output_path / "blog"
    blog_dir.mkdir(parents=True)
    blog_slugs = generate_blog_pages(all_products)
    for slug in blog_slugs:
        niche_name = NICHE_NAMES.get(slug, slug.replace('-', ' ').title())
        products = all_products[slug]
        article_html = generate_blog_article(slug, products, all_products)
        if article_html:
            article_dir = blog_dir / slug
            article_dir.mkdir(parents=True)
            (article_dir / "index.html").write_text(article_html, encoding='utf-8')
    # Generate blog index
    blog_index_html = generate_blog_index(all_products)
    (blog_dir / "index.html").write_text(blog_index_html, encoding='utf-8')
    print(f"   Blog articles: {len(blog_slugs)}")

    # Generate deals feed (RSS, JSON, HTML)
    print("Generating deals feed...")
    deals_feed = generate_deals_feed(all_products)
    deals_dir = output_path / "deals"
    deals_dir.mkdir(parents=True)
    (deals_dir / "index.html").write_text(deals_feed['html'], encoding='utf-8')
    (deals_dir / "feed.xml").write_text(deals_feed['rss'], encoding='utf-8')
    (deals_dir / "feed.json").write_text(deals_feed['json'], encoding='utf-8')
    print(f"   Deals: {len(deals_feed['rss'].split('<item>')) - 1} items in RSS")

    # Generate Google Shopping feed
    print("Generating shopping feed...")
    shopping_xml = generate_shopping_feed(all_products)
    (output_path / "shopping-feed.xml").write_text(shopping_xml, encoding='utf-8')
    product_count = shopping_xml.count('<item>') - 1
    print(f"   Shopping feed: {product_count} products")

    # Generate ueber-uns page
    ueber_uns = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ueber uns - Andreas Stehmann Links</title>
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
</head>
<body>
    <header class="site-header"><div class="container"><a href="/andreasstehmann-links/" class="logo"><span class="logo-icon">+</span><span class="logo-text">Andreas Stehmann Links</span></a></div></header>
    <main class="site-main"><div class="container"><h1>Ueber uns</h1><div class="legal-content"><h2>Unsere Mission</h2><p>Andreas Stehmann Links hilft dir, die besten Produkte auf Amazon zu finden - ohne stundenlanges Suchen und Vergleichen.</p><h2>Wie wir arbeiten</h2><ul><li><strong>Recherche:</strong> Wir analysieren Kundenbewertungen, Testberichte und Preisverlaeufe.</li><li><strong>Selektion:</strong> Nur Produkte mit ueberdurchschnittlicher Qualitaet und gutem Preis-Leistungs-Verhaeltnis schaffen es auf die Seite.</li><li><strong>Aktualisierung:</strong> Preise und Verfuegbarkeit werden regelmaessig geprueft.</li></ul><h2>Transparenz</h2><p>Diese Website wird durch Affiliate-Links finanziert. Mehr dazu in unserem <a href="/andreasstehmann-links/affiliate-hinweis/">Affiliate-Hinweis</a>.</p></div></div></main>
    <footer class="site-footer"><div class="container"><p>&copy; 2024 Andreas Stehmann Links.</p></div></footer>
</body>
</html>"""
    ueber_dir = output_path / "ueber-uns"
    ueber_dir.mkdir(parents=True)
    (ueber_dir / "index.html").write_text(ueber_uns, encoding='utf-8')

    # Generate Kaufberatungen overview page (Phase 3 prep)
    kaufberatungen = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kaufberatungen - Andreas Stehmann Links</title>
    <meta name="description" content="Fundierte Kaufberatungen fuer wichtige Anschaffungen. Vergleiche, Checklisten und Empfehlungen fuer Moebel, Smart Home, Kueche & mehr.">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/kaufberatungen/">
    <meta property="og:title" content="Kaufberatungen - Andreas Stehmann Links">
    <meta property="og:description" content="Fundierte Kaufberatungen fuer wichtige Anschaffungen. Vergleiche, Checklisten und Empfehlungen.">
    <meta property="og:type" content="website">
    <meta property="og:url" content="https://balu1705.github.io/andreasstehmann-links/kaufberatungen/">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
</head>
<body>
    <header class="site-header">
        <div class="container">
            <a href="/andreasstehmann-links/" class="logo" aria-label="Andreas Stehmann Links - Startseite">
                <span class="logo-icon" aria-hidden="true">+</span>
                <span class="logo-text">Andreas Stehmann Links</span>
            </a>
            <nav class="main-nav" aria-label="Hauptnavigation">
                <button class="nav-toggle" aria-expanded="false" aria-controls="nav-menu" aria-label="Menue oeffnen">
                    <span class="hamburger" aria-hidden="true"></span>
                </button>
                <ul id="nav-menu" class="nav-menu" role="menubar">
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/wohnen-haushalt/" role="menuitem">Wohnen & Haushalt</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/kueche-kochen/" role="menuitem">Kueche & Kochen</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/beauty-pflege/" role="menuitem">Beauty & Pflege</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/baby-familie/" role="menuitem">Baby & Familie</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/fitness-sport/" role="menuitem">Fitness & Sport</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/technik-gaming/" role="menuitem">Technik & Gaming</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/lifestyle-mehr/" role="menuitem">Lifestyle & Mehr</a></li>
                    <li role="none"><a href="/andreasstehmann-links/deals/" role="menuitem">Deals</a></li>
                    <li role="none"><a href="/andreasstehmann-links/ueber-uns/" role="menuitem">Ueber uns</a></li>
                    <li role="none"><a href="/andreasstehmann-links/impressum/" role="menuitem">Impressum</a></li>
                </ul>
            </nav>
        </div>
    </header>

    <main class="site-main">
        <section class="page-hero" aria-labelledby="page-title">
            <div class="container">
                <h1 id="page-title">Kaufberatungen</h1>
                <p class="page-subtitle">Fundierte Entscheidungs-Hilfen fuer wichtige Anschaffungen - vergleichen, verstehen, richtig kaufen</p>
            </div>
        </section>

        <section class="guides-overview" aria-labelledby="guides-title">
            <div class="container">
                <header class="section-header">
                    <h2 id="guides-title">Unsere Kaufberatungen</h2>
                    <p class="section-subtitle">In Arbeit - neue Ratgeber erscheinen regelmaessig</p>
                </header>
                <div class="guides-grid" role="list">
                    <article class="guide-card">
                        <div class="guide-content">
                            <span class="guide-category">Wohnen & Haushalt</span>
                            <h3><a href="/andreasstehmann-links/kaufberatung/moebel-kleine-wohnungen/">Die besten Moebel fuer kleine Wohnungen</a></h3>
                            <p>Platzsparende Loesungen, die funktionieren - getestet & verglichen.</p>
                            <a href="/andreasstehmann-links/kaufberatung/moebel-kleine-wohnungen/" class="guide-cta">Zum Ratgeber &rarr;</a>
                        </div>
                    </article>
                    <article class="guide-card">
                        <div class="guide-content">
                            <span class="guide-category">Technik & Gaming</span>
                            <h3><a href="/andreasstehmann-links/kaufberatung/smart-home-einsteiger/">Smart Home fuer Einsteiger: Der komplette Guide</a></h3>
                            <p>Von smarter Beleuchtung bis Sicherheit - alles was du brauchst.</p>
                            <a href="/andreasstehmann-links/kaufberatung/smart-home-einsteiger/" class="guide-cta">Zum Ratgeber &rarr;</a>
                        </div>
                    </article>
                    <article class="guide-card">
                        <div class="guide-content">
                            <span class="guide-category">Kueche & Kochen</span>
                            <h3><a href="/andreasstehmann-links/kaufberatung/kuechengadgets-zeit-sparen/">Praktische Kuechengadgets, die Zeit sparen</a></h3>
                            <p>Clevere Helfer fuer den Alltag - unsere Top-Empfehlungen 2026.</p>
                            <a href="/andreasstehmann-links/kaufberatung/kuechengadgets-zeit-sparen/" class="guide-cta">Zum Ratgeber &rarr;</a>
                        </div>
                    </article>
                </div>
                <div class="section-footer">
                    <p style="text-align: center; color: var(--muted); margin-top: 1rem;">Weitere Kaufberatungen in Vorbereitung. <a href="/andreasstehmann-links/newsletter/">Newsletter abonnieren</a> fuer Updates.</p>
                </div>
            </div>
        </section>

        <section class="guide-categories" aria-labelledby="cat-title">
            <div class="container">
                <h2 id="cat-title">Nach Kategorien stoebmern</h2>
                <p class="section-subtitle">Alle Produktkategorien mit kuratierten Empfehlungen</p>
                <div class="theme-worlds-grid" role="list">
"""

    for cat_name, niches_in_cat in CATEGORIES.items():
        slug = CATEGORY_SLUGS.get(cat_name, f"themen/kategorie/{cat_name.lower().replace(' ', '-').replace('&', '')}")
        count = len(niches_in_cat)
        kaufberatungen += f"""
                    <article class="theme-world-card" role="listitem">
                        <a href="/{slug}/" class="theme-world-link">
                            <div class="theme-world-icon" aria-hidden="true">+</div>
                            <h3>{cat_name}</h3>
                            <p>{count} Nischen</p>
                        </a>
                    </article>"""

    kaufberatungen += """
                </div>
            </div>
        </section>
    </main>
    <footer class="site-footer">
        <div class="container">
            <p>&copy; 2024 Andreas Stehmann Links. Als Amazon-Partner verdiene ich an qualifizierten Kaeufen.</p>
        </div>
    </footer>
</body>
</html>"""
    kb_dir = output_path / "kaufberatungen"
    kb_dir.mkdir(parents=True)
    (kb_dir / "index.html").write_text(kaufberatungen, encoding='utf-8')

    # Generate detailed Kaufberatung pages (Phase 3 prep)
    print("Generating detailed Kaufberatung pages...")
    generate_kaufberatung_pages(output_path, all_products)

    # Generate Phase 5: Conversion Strategy Components - NEW TEMPLATES
    
    # Seasonal Worlds pages
    print("Generating Seasonal Worlds pages...")
    seasons = ['fruehling', 'sommer', 'herbst', 'weihnachten']
    for season in seasons:
        season_dir = output_path / "saison" / season
        season_dir.mkdir(parents=True)
        
        season_data = SEASONAL_WORLDS.get(season, {})
        
        niche_keys = []
        for cat_niches in season_data.get('categories', {}).values():
            niche_keys.extend(cat_niches)
        
        season_products = []
        for nk in niche_keys:
            if nk in all_products:
                season_products.extend(all_products[nk])
        
        page_html = generate_seasonal_page_new(season, season_data, season_products)
        (season_dir / "index.html").write_text(page_html, encoding='utf-8')
    print(f"   Seasonal pages: {len(seasons)}")

    # Gift Finder pages
    print("Generating Gift Finder pages...")
    occasions = list(GIFT_GUIDES.keys())
    for occasion in occasions:
        occasion_dir = output_path / "geschenke" / occasion
        occasion_dir.mkdir(parents=True)
        
        occasion_data = GIFT_GUIDES[occasion]
        
        products_by_category = {}
        categories = occasion_data.get('categories', {})
        for cat_name, niches in categories.items():
            cat_products = []
            for niche_key in niches:
                if niche_key in all_products:
                    cat_products.extend(all_products[niche_key])
            products_by_category[cat_name] = cat_products
        
        page_html = generate_gift_finder_page_new(occasion, occasion_data, products_by_category)
        (occasion_dir / "index.html").write_text(page_html, encoding='utf-8')
    print(f"   Gift Finder pages: {len(occasions)}")

    # Situational List pages
    print("Generating Situational List pages...")
    situations = ['erste-wohnung', 'home-office-setup', 'baby-kommt', 'umzug', 'haustier-einzug']
    for situation in situations:
        situation_dir = output_path / "checklisten" / situation
        situation_dir.mkdir(parents=True)
        
        situation_data = SITUATIONAL_LISTS[situation]
        
        products_by_niche = {}
        for section in situation_data.get('sections', []):
            for niche_key in section.get('niches', []):
                if niche_key in all_products:
                    products_by_niche[niche_key] = all_products[niche_key]
        
        page_html = generate_situational_list_page_new(situation, situation_data, products_by_niche)
        (situation_dir / "index.html").write_text(page_html, encoding='utf-8')
    print(f"   Situational List pages: {len(situations)}")

    # Generate Kontakt page
    kontakt = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kontakt - Andreas Stehmann Links</title>
    <meta name="description" content="Kontakt zu Andreas Stehmann Links. Fragen, Anregungen, Kooperationen.">
    <link rel="canonical" href="https://balu1705.github.io/andreasstehmann-links/kontakt/">
    <meta property="og:title" content="Kontakt - Andreas Stehmann Links">
    <meta property="og:description" content="Kontakt zu Andreas Stehmann Links. Fragen, Anregungen, Kooperationen.">
    <meta property="og:type" content="website">
    <meta property="og:url" content="https://balu1705.github.io/andreasstehmann-links/kontakt/">
    <link rel="stylesheet" href="/andreasstehmann-links/assets/style.css">
</head>
<body>
    <header class="site-header">
        <div class="container">
            <a href="/andreasstehmann-links/" class="logo" aria-label="Andreas Stehmann Links - Startseite">
                <span class="logo-icon" aria-hidden="true">+</span>
                <span class="logo-text">Andreas Stehmann Links</span>
            </a>
            <nav class="main-nav" aria-label="Hauptnavigation">
                <button class="nav-toggle" aria-expanded="false" aria-controls="nav-menu" aria-label="Menue oeffnen">
                    <span class="hamburger" aria-hidden="true"></span>
                </button>
                <ul id="nav-menu" class="nav-menu" role="menubar">
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/wohnen-haushalt/" role="menuitem">Wohnen & Haushalt</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/kueche-kochen/" role="menuitem">Kueche & Kochen</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/beauty-pflege/" role="menuitem">Beauty & Pflege</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/baby-familie/" role="menuitem">Baby & Familie</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/fitness-sport/" role="menuitem">Fitness & Sport</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/technik-gaming/" role="menuitem">Technik & Gaming</a></li>
                    <li role="none"><a href="/andreasstehmann-links/themen/kategorie/lifestyle-mehr/" role="menuitem">Lifestyle & Mehr</a></li>
                    <li role="none"><a href="/andreasstehmann-links/deals/" role="menuitem">Deals</a></li>
                    <li role="none"><a href="/andreasstehmann-links/ueber-uns/" role="menuitem">Ueber uns</a></li>
                    <li role="none"><a href="/andreasstehmann-links/impressum/" role="menuitem">Impressum</a></li>
                </ul>
            </nav>
        </div>
    </header>

    <main class="site-main">
        <section class="page-hero" aria-labelledby="page-title">
            <div class="container">
                <h1 id="page-title">Kontakt</h1>
                <p class="page-subtitle">Fragen, Anregungen oder Kooperationsanfragen? Schreib uns gerne.</p>
            </div>
        </section>
        <section class="contact-section">
            <div class="container">
                <form class="contact-form" action="https://formspree.io/f/your-form-id" method="POST">
                    <div class="form-group">
                        <label for="name">Name</label>
                        <input type="text" id="name" name="name" required>
                    </div>
                    <div class="form-group">
                        <label for="email">E-Mail</label>
                        <input type="email" id="email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label for="subject">Betreff</label>
                        <select id="subject" name="subject">
                            <option value="general">Allgemeine Anfrage</option>
                            <option value="cooperation">Kooperation</option>
                            <option value="feedback">Feedback</option>
                            <option value="technical">Technisches Problem</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label for="message">Nachricht</label>
                        <textarea id="message" name="message" rows="5" required></textarea>
                    </div>
                    <button type="submit" class="btn btn--primary">Absenden</button>
                </form>
            </div>
        </section>
    </main>
    <footer class="site-footer">
        <div class="container">
            <p>&copy; 2024 Andreas Stehmann Links. Als Amazon-Partner verdiene ich an qualifizierten Kaeufen.</p>
        </div>
    </footer>
    <script src="/andreasstehmann-links/assets/main.js"></script>
</body>
</html>"""
    kontakt_dir = output_path / "kontakt"
    kontakt_dir.mkdir(parents=True)
    (kontakt_dir / "index.html").write_text(kontakt, encoding='utf-8')

    print("Build complete!")

if __name__ == "__main__":
    main()
    # Kaufhilfen und freigegebene Bildnachweise nach dem Build ergänzen.
    import subprocess
    import sys
    helper = Path(__file__).resolve().parent / "tools" / "verbessere-kaufhilfe.py"
    if helper.is_file():
        subprocess.run([sys.executable, str(helper), "--root", OUTPUT_DIR], check=True)
    navigation = Path(__file__).resolve().parent / "tools" / "verbessere-navigation.py"
    if navigation.is_file():
        subprocess.run([sys.executable, str(navigation), "--root", OUTPUT_DIR], check=True)

    seo = Path(__file__).resolve().parent / "tools" / "seo-optimierung.py"
    if seo.is_file():
        subprocess.run([sys.executable, str(seo), "--root", OUTPUT_DIR], check=True)
