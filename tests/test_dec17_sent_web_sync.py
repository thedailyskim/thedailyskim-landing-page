from pathlib import Path
import hashlib,json,re,unittest
from bs4 import BeautifulSoup as BS
R=Path(__file__).resolve().parents[1]
class Dec17SentWebSync(unittest.TestCase):
    def setUp(self):
        self.raw=(R/"docs/web-sync/27702990-source.html").read_text()
        self.source=BS(self.raw,"html.parser")
        self.page=BS((R/"editions/2026-12-17.html").read_text(),"html.parser")
        self.home=BS((R/"index.html").read_text(),"html.parser")
        self.receipt=json.loads((R/"docs/web-sync/27702990.json").read_text())
    def test_completed_and_exact_collector_digest(self):
        self.assertEqual(self.receipt["status"],"completed")
        self.assertEqual(self.receipt["progress"],100)
        self.assertGreater(self.receipt["recipients"],0)
        self.assertEqual(hashlib.sha256(self.raw.encode()).hexdigest(),self.receipt["source_sha256"])
        self.assertEqual("sha256:"+hashlib.sha256(re.sub(r"\s+"," ",self.raw).strip().encode()).hexdigest(),self.receipt["content_digest"])
    def test_every_paragraph_heading_source_link_and_image(self):
        norm=lambda s:" ".join(s.replace("—","-").split())
        text=norm(self.page.main.get_text(" ",strip=True))
        for p in self.source.find_all("p"):
            self.assertIn(norm(p.get_text(" ",strip=True)),text)
        links=[a["href"] for a in self.page.main.select("a[href]")]
        for a in self.source.select("a[href]"):
            self.assertIn(a["href"],links)
        self.assertEqual([i["src"] for i in self.source.find_all("img")[1:]],[i["src"] for i in self.page.main.find_all("img")])
        self.assertNotRegex(str(self.page),r"\{\{.*?(unsubscribe|subscriber)")
    def test_latest_archive_cover_and_chronological_neighbors(self):
        config=json.loads(re.search(r"const SITE_CONFIG = (\{.*?\});",str(self.home),re.S)[1])
        prior=next(x for x in config["editions"] if x["url"]=="editions/2026-12-17.html")
        self.assertEqual(prior["url"],"editions/2026-12-17.html")
        self.assertEqual(prior["date"],"Thu, Dec 17")
        self.assertEqual(config["editions"][next(i for i,x in enumerate(config["editions"]) if x["url"]=="editions/2026-12-17.html")+1]["url"],"editions/2026-12-15.html")
        self.assertEqual(len(config["editions"]),len({x["url"] for x in config["editions"]}))
        self.assertNotIn("2026-12-16.html",str(self.home))
        photo=self.receipt["cover"]["image_url"]
        for doc in [self.page]:
            self.assertEqual(doc.find("meta",property="og:image")["content"],photo)
            self.assertEqual(doc.find("meta",attrs={"name":"twitter:image"})["content"],photo)
        self.assertEqual(prior["image"],photo)
        self.assertEqual(self.page.main.img["src"],photo)
        self.assertEqual(self.page.select_one(".ednav a")["href"],"2026-12-15.html")
        prev=BS((R/"editions/2026-12-15.html").read_text(),"html.parser")
        self.assertIn("2026-12-17.html",[a["href"] for a in prev.select(".ednav a")])
        self.assertEqual(self.page.select_one('link[rel="canonical"]')["href"],"https://thedailyskim.com/editions/2026-12-17.html")
    def test_fragments_stories_and_static_source_interactions(self):
        for a in self.page.select('a[href^="#"]'):
            self.assertIsNotNone(self.page.find(id=a["href"][1:]),a["href"])
        self.assertEqual(len(self.page.select("article.story")),5)
        self.assertIn("Answer: A.",self.page.select_one("#tri").get_text())
        self.assertIn("Reply YES or NO to this email.",self.page.select_one("#reader-poll").get_text())
        self.assertFalse(self.page.select("#reader-poll button, #reader-poll form"))
