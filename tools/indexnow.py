"""Notify participating search engines about changed, deployed canonical pages.

Only the GitHub Pages project below is eligible. No external page requests,
affiliate link visits, secrets, or notifications on a no-op are made.
"""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import re
import subprocess
import time
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import xml.etree.ElementTree as ET

BASE = "https://balu1705.github.io/andreasstehmann-links/"
HOST = "balu1705.github.io"
ENDPOINT = "https://api.indexnow.org/indexnow"
INITIAL_PAGE = "smart-home-licht/index.html"
LIMIT = 25
TIMEOUT = 8
ATTEMPTS = 10
INTERVAL = 15


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href"))
        if tag == "meta" and a.get("name", "").lower() in {"robots", "bingbot"}:
            directives = re.split("[,;\\s]+", a.get("content", "").lower())
            self.noindex |= "noindex" in directives or "none" in directives


def scope(url):
    p = urlsplit(url)
    return (p.scheme == "https" and p.netloc == HOST and
            p.path.startswith(urlsplit(BASE).path) and
            not p.query and not p.fragment)


def read_allowlist(root):
    xml = ET.parse(root / "sitemap.xml")
    return {e.text.strip() for e in xml.findall(".//{*}loc")
            if e.text and scope(e.text.strip())}


def path_url(path):
    if path == "index.html":
        return BASE
    if path.endswith("/index.html"):
        return BASE + quote(path[:-len("index.html")], safe="/-._~")
    if path.endswith(".html"):
        return BASE + quote(path, safe="/-._~")
    return None


def select_pages(root, changed, key_file, initial=False):
    candidates = sorted(set(changed))
    if initial and key_file.name in candidates:
        # Only the initial key installation can add one already improved page.
        candidates.append(INITIAL_PAGE)
    allowlist = read_allowlist(root)
    pages = {}
    for path in candidates:
        url = path_url(path)
        if url is None or url not in allowlist or not scope(url):
            continue
        file = root / path
        if not file.is_file():
            continue
        data = file.read_bytes()
        page = Page()
        page.feed(data.decode("utf-8-sig"))
        if page.noindex or page.canonicals != [url]:
            print("Skip noncanonical or nonindexable URL:", url)
            continue
        pages[url] = data
    if len(pages) > LIMIT:
        raise RuntimeError(f"Too many changed canonical pages ({len(pages)}); no batch sent")
    return pages


def get_changed(root, before, head):
    if not all(re.fullmatch(r"[a-f0-9]{40}", x) and x != "0"*40 for x in (before, head)):
        raise ValueError("Invalid change range; refusing a repository-wide submission")
    p = subprocess.run(
        ["git", "diff", "--name-only", "-z", "--diff-filter=AM", "--no-renames", before, head],
        cwd=root, check=True, stdout=subprocess.PIPE,
    )
    return [s.decode("utf-8") for s in p.stdout.split(b"\0") if s]


def is_new_file(root, before, key_file):
    result = subprocess.run(["git", "cat-file", "-e", f"{before}:{key_file}"],
                            cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return result.returncode != 0


def normalize(data):
    return data.replace(b"\r\n", b"\n")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url):
    if not scope(url):
        raise ValueError("URL outside project")
    req = Request(url, headers={"User-Agent": "Andreas-Website-IndexNow/1.0", "Cache-Control": "no-cache"})
    with build_opener(NoRedirect()).open(req, timeout=TIMEOUT) as response:
        if response.status != 200 or response.geturl() != url:
            raise RuntimeError("Unexpected response or redirect")
        return response.read(4_000_001), response.headers.get("X-Robots-Tag", "")


def verify(url, expected, fetcher=fetch):
    try:
        actual, robots = fetcher(url)
        return ("noindex" not in robots.lower()
                and normalize(actual) == normalize(expected))
    except (HTTPError, URLError, TimeoutError, OSError, RuntimeError):
        return False


def verify_deployment(key_url, key_data, pages, fetcher=fetch, attempts=ATTEMPTS, interval=INTERVAL):
    for attempt in range(attempts):
        if verify(key_url, key_data, fetcher):
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                matches = list(pool.map(lambda item: verify(*item, fetcher), pages.items()))
            if all(matches):
                return
        if attempt + 1 < attempts:
            print("Waiting for matching deployed key and page content.")
            time.sleep(interval)
    raise RuntimeError("Public deployment does not match this revision; no notification sent")


def submit(key, key_url, urls, opener=None):
    if not urls or len(urls) > LIMIT or not scope(key_url) or not all(scope(u) for u in urls):
        raise ValueError("Invalid IndexNow submission scope")
    if opener is None:
        opener = build_opener(NoRedirect()).open
    body = json.dumps({
        "host": HOST, "key": key, "keyLocation": key_url,
        "urlList": sorted(urls),
    }).encode("utf-8")
    req = Request(ENDPOINT, data=body, method="POST",
                  headers={"Content-Type": "application/json; charset=utf-8",
                           "User-Agent": "Andreas-Website-IndexNow/1.0"})
    try:
        with opener(req, timeout=20) as res:
            status = res.status
    except HTTPError as exc:
        # Never retry automatically: 429, validation failures, or an ambiguous delivery.
        raise RuntimeError(f"IndexNow HTTP {exc.code}; no automatic retry") from exc
    if status == 200:
        print(f"IndexNow received {len(urls)} URL(s): HTTP 200; indexing is not confirmed.")
    elif status == 202:
        print(f"IndexNow received {len(urls)} URL(s): HTTP 202; key validation pending.")
    else:
        raise RuntimeError(f"Unexpected IndexNow HTTP {status}; no automatic retry")
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--key-file", required=True)
    parser.add_argument("--before", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    if not re.fullmatch(r"[a-f0-9]{32}\.txt", args.key_file):
        raise ValueError("Expected project-root public key file")
    key_file = root / args.key_file
    key_data = key_file.read_bytes()
    key = key_file.stem
    if key_data.strip().decode("utf-8") != key:
        raise ValueError("Verification file does not match its name")
    changed = get_changed(root, args.before, args.head)
    pages = select_pages(root, changed, key_file,
                         initial=is_new_file(root, args.before, args.key_file))
    if not pages:
        print("No changed eligible canonical HTML pages; no notification.")
        return
    print("Eligible changed/deployment-test URLs:", *sorted(pages), sep="\n")
    if args.dry_run:
        print("Dry run: no network requests or notification.")
        return
    key_url = BASE + key_file.name
    verify_deployment(key_url, key_data, pages)
    submit(key, key_url, list(pages))


if __name__ == "__main__":
    main()
