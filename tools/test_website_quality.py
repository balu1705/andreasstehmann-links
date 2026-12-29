"""Offline regression fixtures: related-card counts and coffee classification."""
import ast
import json
import re
import tempfile
import unittest
from pathlib import Path

import website_pruefen

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "build_site.py"
BASE = "https://balu1705.github.io/andreasstehmann-links/"
PREFIX = "/andreasstehmann-links/"
CLEANER = "B09T38YNCZ"


def functions(name):
    """Extract only the generator functions; never execute build_site.main."""
    tree = ast.parse(GENERATOR.read_text(encoding="utf-8"))
    return [node for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == name]


def load_function(node, env=None):
    namespace = {} if env is None else dict(env)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(GENERATOR), "exec"), namespace)
    return namespace[node.name]


class GeneratorCounts(unittest.TestCase):
    def test_both_card_definitions(self):
        definitions = functions("generate_topic_world_card")
        self.assertEqual(len(definitions), 2)
        for node in definitions:
            card = load_function(node)
            with self.subTest(line=node.lineno):
                for invalid in (None, -1, True, 2.5, "0"):
                    markup = card({"slug": "fixture", "product_count": invalid})
                    self.assertNotIn("topic-card__count", markup)
                    self.assertNotIn("topic-card__meta", markup)
                self.assertNotIn("topic-card__count", card({"slug": "fixture"}))
                self.assertIn("0 Produkte", card({"slug": "fixture", "product_count": 0}))
                markup = card({"slug": "fixture", "product_count": 1, "niche_count": 1})
                self.assertIn(">1 Produkt<", markup)
                self.assertIn(">1 Kategorie<", markup)
                markup = card({"slug": "fixture", "product_count": 7, "niche_count": 3})
                self.assertIn(">7 Produkte<", markup)
                self.assertIn(">3 Kategorien<", markup)

    def test_both_related_page_generators(self):
        cards = functions("generate_topic_world_card")
        pages = functions("generate_niche_page_new")
        self.assertEqual(len(cards), 2)
        self.assertEqual(len(pages), 2)
        for c, p in zip(cards, pages):
            env = {
                "json": json,
                "NICHE_NAMES": {"target": "Ziel"},
                "generate_topic_world_card": load_function(c),
                "generate_product_card_v2": lambda *a: "<article>Produkt</article>",
                "generate_navigation": lambda *a: "",
                "generate_footer": lambda *a: "",
                "generate_page_header": lambda *a: "",
                "generate_newsletter_section": lambda *a: "",
            }
            rendered = load_function(p, env)(
                {"slug": "fixture", "name": "Fixture", "description": "Fixture"},
                [{"name": "Exactly one"}], ["target"]
            )
            with self.subTest(line=p.lineno):
                self.assertIn('href="' + PREFIX + 'target/"', rendered)
                self.assertIn("1 handverlesene Empfehlungen", rendered)
                self.assertNotIn("0 Produkte", rendered)
                self.assertNotIn("topic-card__count", rendered)

    def test_stale_source_cleaner_excluded_only_from_moka(self):
        nodes = functions("load_products")
        self.assertEqual(len(nodes), 1)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "products.json"
            fixture = {
                "kaffee-genuss": [{"asin": CLEANER}, {"asin": "B007830WAA"}],
                "kaffeevollautomat-bestseller": [{"asin": CLEANER}],
                "unrelated": [{"asin": CLEANER}],
            }
            source.write_text(json.dumps(fixture), encoding="utf-8")
            result = load_function(nodes[0], {"DATA_FILE": source, "json": json})()
            self.assertEqual(result["kaffee-genuss"], [{"asin": "B007830WAA"}])
            self.assertEqual(result["kaffeevollautomat-bestseller"], fixture["kaffeevollautomat-bestseller"])
            self.assertEqual(result["unrelated"], fixture["unrelated"])

    def test_coffee_source_and_page_match(self):
        data = json.loads((ROOT / "data/niche_products.json").read_text(encoding="utf-8"))
        source = data["kaffee-genuss"]
        markup = (ROOT / "kaffee-genuss/index.html").read_text(encoding="utf-8")
        cards = re.findall(r'data-asin="([A-Z0-9]{10})"', markup)
        self.assertEqual(len(cards), 4)
        self.assertEqual(set(cards), {p["asin"] for p in source})
        self.assertNotIn(CLEANER, cards)
        self.assertNotIn("amazon.de/dp/" + CLEANER, markup)
        self.assertIn('id="produkt-' + CLEANER + '"', markup)
        ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', markup, re.S).group(1))
        self.assertEqual([x["position"] for x in ld["itemListElement"]], [1, 2, 3, 4])
        self.assertEqual({x["url"].split("/dp/")[1].split("?")[0] for x in ld["itemListElement"]}, set(cards))
        self.assertIn('href="' + PREFIX + 'kaffeevollautomat-bestseller/#produkt-' + CLEANER + '"', markup)


class WebsiteCountWarning(unittest.TestCase):
    def test_only_direct_asin_targets_in_related_cards_warn(self):
        def card(slug, number):
            return ('<article class="topic-card"><a href="' + PREFIX + slug + '/">Ziel</a>'
                    '<span class="topic-card__count">' + str(number) + ' Produkte</span></article>')

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            slugs = ("source", "direct", "search", "empty", "actual")
            sitemap = "<urlset>" + "".join("<url><loc>" + BASE + s + "/</loc></url>" for s in slugs) + "</urlset>"
            (root / "sitemap.xml").write_text(sitemap, encoding="utf-8")
            source = ('<section class="related-niches">' + card("direct", 0) + card("search", 0)
                      + card("empty", 0) + card("actual", 1) + '</section>')
            # A zero outside related navigation is not an anomaly from this check.
            source += '<section class="other">' + card("actual", 0) + '</section>'
            direct = ('<article data-asin="B000000001"><a href="https://www.amazon.de/dp/B000000001?tag=fixture">Produkt</a></article>')
            search = ('<article data-asin="B000000002"><a href="https://www.amazon.de/s?k=fixture">Suche</a></article>')
            for slug, body in {"source": source, "direct": direct, "search": search,
                               "empty": "", "actual": direct}.items():
                folder = root / slug
                folder.mkdir()
                (folder / "index.html").write_text("<title>Fixture</title>" + body, encoding="utf-8")
            pages, errors, warnings = website_pruefen.check(root)
            self.assertEqual(pages, 5)
            self.assertEqual(errors, [])
            self.assertEqual(warnings, ["Irreführender Produktzähler 0: direct/ (von source/)"])


if __name__ == "__main__":
    unittest.main()
