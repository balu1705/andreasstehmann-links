"""Ergänzt Produktkarten aus Creators API ausschließlich in einem temporären Build."""
import argparse
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TOKEN_ENDPOINTS = {
    "3.1": "https://api.amazon.com/auth/o2/token",
    "3.2": "https://api.amazon.co.uk/auth/o2/token",
    "3.3": "https://api.amazon.co.jp/auth/o2/token",
}
CARD = re.compile(r'<article\b[^>]*class="[^"]*product-card[^"]*"[^>]*>.*?</article>', re.I | re.S)
ASIN = re.compile(r'amazon\.de/(?:dp|gp/product)/([A-Z0-9]{10})(?:[/?#"]|$)', re.I)

def request_json(url, payload, headers=None):
    data = json.dumps(payload).encode()
    for attempt in range(5):
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=45) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise RuntimeError(f"Amazon HTTP {error.code}") from None
            time.sleep(min(30, 2 ** (attempt + 1)))
        except urllib.error.URLError:
            if attempt == 4:
                raise RuntimeError("Amazon-Verbindung fehlgeschlagen") from None
            time.sleep(min(30, 2 ** (attempt + 1)))

def image_url(item):
    primary = (item.get("images") or {}).get("primary") or {}
    for size in ("large", "medium", "small"):
        url = (primary.get(size) or {}).get("url", "")
        p = urllib.parse.urlsplit(url)
        if p.scheme == "https" and p.hostname and (
            p.hostname.endswith(".media-amazon.com") or p.hostname.endswith(".ssl-images-amazon.com")
        ):
            return url
    return ""

def card_asin(card):
    match = ASIN.search(html.unescape(card))
    return match[1].upper() if match else None

def run(root):
    root = Path(root)
    client = os.environ.get("AMAZON_CREATORS_CLIENT_ID", "")
    secret = os.environ.get("AMAZON_CREATORS_CLIENT_SECRET", "")
    version = os.environ.get("AMAZON_CREATORS_VERSION", "3.2")
    if not client or not secret or version not in TOKEN_ENDPOINTS:
        raise RuntimeError("Creators-API-Zugang oder Version fehlt")
    pages, asins = {}, set()
    for path in root.glob("*/index.html"):
        text = path.read_text(encoding="utf-8")
        ids = {card_asin(c) for c in CARD.findall(text)} - {None}
        if ids:
            pages[path] = text
            asins.update(ids)
    if not asins:
        raise RuntimeError("Keine verlinkten ASINs gefunden")
    token = request_json(TOKEN_ENDPOINTS[version], {
        "grant_type": "client_credentials", "client_id": client, "client_secret": secret,
        "scope": "creatorsapi::default",
    }).get("access_token")
    if not token:
        raise RuntimeError("Amazon lieferte kein Zugriffstoken")
    images = {}
    ids = sorted(asins)
    for i in range(0, len(ids), 10):
        if i:
            time.sleep(1.3)
        data = request_json("https://creatorsapi.amazon/catalog/v1/getItems", {
            "itemIds": ids[i:i+10], "itemIdType": "ASIN", "marketplace": "www.amazon.de",
            "partnerTag": "balu17051-21", "resources": ["images.primary.large"],
        }, {"Authorization": "Bearer " + token, "x-marketplace": "www.amazon.de"})
        result = data.get("itemResults") or data.get("itemsResult") or {}
        for item in result.get("items", []):
            asin = (item.get("asin") or "").upper()
            url = image_url(item)
            if asin in asins and url:
                images[asin] = url
    if not images:
        raise RuntimeError("Keine nutzbaren Produktbilder erhalten")
    count = 0
    for path, text in pages.items():
        def add(match):
            nonlocal count
            card = match[0]
            asin = card_asin(card)
            if not asin or asin not in images or re.search(r'<img\b', card, re.I):
                return card
            link = re.search(r'<a\b[^>]*href="([^"]+)"', card, re.I)
            if not link:
                return card
            href = html.unescape(link[1])
            parsed = urllib.parse.urlsplit(href)
            if parsed.hostname not in ("www.amazon.de", "amazon.de") or urllib.parse.parse_qs(parsed.query).get("tag") != ["balu17051-21"]:
                return card
            figure = ('<a class="amazon-produktbild" href="' + html.escape(href, quote=True)
                      + '" target="_blank" rel="noopener sponsored"><img loading="lazy" decoding="async" '
                      + 'alt="Produktbild auf Amazon" src="' + html.escape(images[asin], quote=True) + '"></a>')
            count += 1
            return re.sub(r'(<article\b[^>]*>)', lambda m: m[1]+figure, card, count=1, flags=re.I)
        updated = CARD.sub(add, text)
        if updated != text:
            css = '<style>.amazon-produktbild{display:block;background:white}.amazon-produktbild img{width:100%;height:180px;object-fit:contain;display:block}</style>'
            updated = updated.replace("</head>", css + "</head>", 1)
            path.write_text(updated, encoding="utf-8")
    print(f"Produktkarten mit API-Bild ergänzt: {count} von {len(asins)} eindeutigen ASINs angefragt")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True, help="Temporäres Ausgabeverzeichnis")
    args = parser.parse_args()
    run(args.root)
