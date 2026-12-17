from pathlib import Path
import hashlib
import json
import re
import unittest
from bs4 import BeautifulSoup as BS

ROOT = Path(__file__).resolve().parents[1]

class SentWebSync(unittest.TestCase):
    def setUp(self):
        self.receipt = json.loads((ROOT/"docs/web-sync/27658818.json").read_text())
        self.source = BS((ROOT/"docs/web-sync/27658818-source.html").read_text(),"html.parser")
        self.page = BS((ROOT/"editions/2026-12-15.html").read_text(),"html.parser")
        self.home = (ROOT/"index.html").read_text()

    def test_sent_evidence_and_source_hash(self):
        self.assertEqual(self.receipt["status"],"completed")
        self.assertEqual(self.receipt["progress"],100)
        self.assertEqual(hashlib.sha256((ROOT/"docs/web-sync/27658818-source.html").read_bytes()).hexdigest(),self.receipt["source_sha256"])

    def test_all_editorial_paragraphs_and_source_links_preserved(self):
        normalize = lambda t: " ".join(t.replace("—","-").split())
        body = normalize(self.page.main.get_text(" ",strip=True))
        for p in self.source.div.find_all("p",recursive=False)[2:]:
            self.assertIn(normalize(p.get_text(" ",strip=True)),body)
        links = [a["href"] for a in self.page.main.select("a[href]")]
        for a in self.source.select("a[href]"):
            if a.find("img") is None:
                self.assertIn(a["href"],links)
        self.assertNotIn("Read the full story in your inbox",body)
        self.assertNotIn("Jeremiah Smith wins the Heisman",body)

    def test_homepage_latest_cover_archive_and_metadata(self):
        config=json.loads(re.search(r"const SITE_CONFIG = (\{.*?\});",self.home,re.S)[1])
        # The Dec15 release remains conserved in the archive as newer sent editions arrive.
        prior=next(x for x in config["editions"] if x["url"]=="editions/2026-12-15.html")
        self.assertEqual(prior["url"],"editions/2026-12-15.html")
        self.assertEqual(prior["date"],"Tue, Dec 15")
        self.assertNotIn("2026-12-16.html",self.home)
        self.assertEqual(len(config["editions"]),len(set(x["url"] for x in config["editions"])))
        photo=self.receipt["cover"]["image_url"]
        self.assertEqual(self.page.find("meta",property="og:image")["content"],photo)
        self.assertEqual(self.page.main.img["src"],photo)
        self.assertEqual(prior["image"],photo)
        self.assertEqual(prior["image"],photo)

    def test_local_fragment_targets_and_stories(self):
        for a in self.page.select('a[href^="#"]'):
            self.assertIsNotNone(self.page.find(id=a["href"][1:]),a["href"])
        self.assertEqual(len(self.page.select("article.story")),3)
        self.assertEqual([x.get_text() for x in self.page.select("article.story h3")],
                         [x.get_text() for x in self.source.find_all("h3")[:3]])
