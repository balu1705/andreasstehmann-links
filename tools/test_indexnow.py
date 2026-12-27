import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

spec = importlib.util.spec_from_file_location("indexnow", Path(__file__).with_name("indexnow.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.key = self.root / ("a"*32 + ".txt")
        self.key.write_text("a"*32+"\n")
        urls = [m.BASE, m.BASE+"smart-home-licht/", m.BASE+"new/", m.BASE+"old/", "https://example.com/other/"]
        self.root.joinpath("sitemap.xml").write_text("<urlset>"+"".join(f"<url><loc>{u}</loc></url>" for u in urls)+"</urlset>")
        for f, u in [("index.html",m.BASE),("smart-home-licht/index.html",m.BASE+"smart-home-licht/"),("new/index.html",m.BASE+"new/"),("old/index.html",m.BASE+"new/"),("other/index.html","https://example.com/other/")]:
            p=self.root/f
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(f'<link rel="canonical" href="{u}">Test')
    def tearDown(self):
        self.temp.cleanup()
    def test_select_scope(self):
        result=m.select_pages(self.root,["new/index.html","old/index.html","other/index.html","README.md","new/index.html"],self.key)
        self.assertEqual(list(result),[m.BASE+"new/"])
    def test_initial_one(self):
        result=m.select_pages(self.root,[self.key.name,"tools/indexnow.py"],self.key,True)
        self.assertEqual(list(result),[m.BASE+"smart-home-licht/"])
        self.assertFalse(m.select_pages(self.root,[self.key.name],self.key,False))
    def test_noop(self):
        self.assertFalse(m.select_pages(self.root,["tools/indexnow.py"],self.key))
    def test_noindex(self):
        f=self.root/"new/index.html"
        f.write_text(f'<link rel="canonical" href="{m.BASE}new/"><meta name="robots" content="noindex,follow">')
        self.assertFalse(m.select_pages(self.root,["new/index.html"],self.key))
    def test_mismatch_and_match(self):
        data={m.BASE+self.key.name:self.key.read_bytes(),m.BASE+"new/":b"exact"}
        m.verify_deployment(m.BASE+self.key.name,self.key.read_bytes(), {m.BASE+"new/":b"exact"},
                            lambda u:(data[u],""), attempts=1, interval=0)
        with self.assertRaises(RuntimeError):
            m.verify_deployment(m.BASE+self.key.name,self.key.read_bytes(), {m.BASE+"new/":b"not deployed"},
                                lambda u:(data[u],""), attempts=1, interval=0)
    def test_response(self):
        class Response:
            def __init__(self,status): self.status=status
            def __enter__(self): return self
            def __exit__(self,*args): return False
        for expected in [200,202]:
            def fake(req,timeout):
                j=json.loads(req.data)
                self.assertEqual(req.full_url,m.ENDPOINT)
                self.assertEqual(j["host"],m.HOST)
                self.assertEqual(j["keyLocation"],m.BASE+self.key.name)
                self.assertEqual(j["urlList"],[m.BASE+"new/"])
                return Response(expected)
            self.assertEqual(m.submit("a"*32,m.BASE+self.key.name,[m.BASE+"new/"],fake),expected)
        f=lambda req,timeout: Response(429)
        with self.assertRaises(RuntimeError): m.submit("a"*32,m.BASE+self.key.name,[m.BASE+"new/"],f)
    def test_invalid_revision(self):
        with self.assertRaises(ValueError): m.get_changed(self.root,"0"*40,"a"*40)
    def test_scope(self):
        self.assertTrue(m.scope(m.BASE+"new/"))
        self.assertFalse(m.scope("https://balu1705.github.io/other/"))
        self.assertFalse(m.scope("https://example.com/andreasstehmann-links/new/"))
        self.assertFalse(m.scope(m.BASE+"new/?test=1"))
    def test_header_noindex(self):
        self.assertFalse(m.verify(m.BASE,b"exact",lambda u:(b"exact","noindex")))

if __name__=="__main__": unittest.main()
