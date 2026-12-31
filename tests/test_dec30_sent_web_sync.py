from pathlib import Path
import hashlib,json,re,unittest,copy
from bs4 import BeautifulSoup as BS
R=Path(__file__).resolve().parents[1]
class Dec30SentWebSync(unittest.TestCase):
 def setUp(self):
  self.raw=(R/'docs/web-sync/27937444-source.html').read_text();self.source=BS(self.raw,'html.parser');self.page=BS((R/'editions/2026-12-30.html').read_text(),'html.parser');self.home=BS((R/'index.html').read_text(),'html.parser');self.receipt=json.loads((R/'docs/web-sync/27937444.json').read_text())
 def test_completed_source_digest(self):
  d=self.receipt;self.assertEqual(d['account_id'],3015629);self.assertEqual(d['status'],'completed');self.assertEqual(d['stats_status'],'completed');self.assertEqual(d['progress'],100);self.assertGreater(d['recipients'],0)
  self.assertEqual(d['send_at'],'2026-12-30T14:00:00Z');self.assertEqual(hashlib.sha256(self.raw.encode()).hexdigest(),d['source_sha256']);self.assertEqual('sha256:'+hashlib.sha256(re.sub(r'\s+',' ',self.raw).strip().encode()).hexdigest(),d['content_digest'])
 def test_editorial_conservation(self):
  norm=lambda s:' '.join(s.split()).rstrip(' ·');text=norm(self.page.main.get_text(' ',strip=True))
  for p in self.source.select('h1,h2,h3,p,span'):
   if p.name=='span' and not (p.get('data-source-index') in ['68','69','70','71']):continue
   if p.get_text() in ['01','02','03'] or "You're receiving this because" in p.get_text():continue
   p=copy.deepcopy(p)
   for a in p.select('a[href]'):
    if '{{' in a['href']:a.decompose()
   self.assertIn(norm(p.get_text(' ',strip=True)),text)
  for a in self.source.select('a[href]'):
   if '{{' not in a['href']:self.assertIn(a['href'],[x['href'] for x in self.page.select('a[href]')])
  self.assertNotIn('{{',str(self.page));self.assertEqual(self.page.h1.get_text(),self.source.title.get_text())
 def test_latest_cover_navigation(self):
  c=json.loads(re.search(r'const SITE_CONFIG = (\{.*?\});',str(self.home),re.S)[1])
  prior_index=next(i for i,x in enumerate(c['editions']) if x['url']=='editions/2026-12-30.html');prior=c['editions'][prior_index];self.assertEqual(prior['url'],'editions/2026-12-30.html');self.assertEqual(c['editions'][prior_index+1]['url'],'editions/2026-12-28.html');self.assertEqual(prior['readingTime'],'6 min read');self.assertEqual(prior['date'],'Wed, Dec 30');self.assertEqual(len(c['editions']),len({x['url'] for x in c['editions']}))
  photo=self.receipt['cover']['image_url']
  for d in [self.page]:
   for attr,key in [('property','og:image'),('name','twitter:image')]:self.assertEqual(d.find('meta',attrs={attr:key})['content'],photo)
  self.assertEqual(self.page.main.img['src'],photo);self.assertIn('Illustrative file photo',self.page.main.figcaption.get_text());self.assertEqual(self.page.select_one('.ednav a')['href'],'2026-12-28.html')
  self.assertIn('2026-12-30.html',[a['href'] for a in BS((R/'editions/2026-12-28.html').read_text(),'html.parser').select('.ednav a')]);self.assertEqual(self.page.select_one('link[rel="canonical"]')['href'],'https://thedailyskim.com/editions/2026-12-30.html')
 def test_actual_anchors_and_source_interactions(self):
  for a in self.page.select('a[href^="#"]'):self.assertIsNotNone(self.page.find(id=a['href'][1:]),a['href'])
  self.assertEqual(len(self.page.select('article.story')),3)
  self.assertIn('Answer: C',self.page.select_one('#tri details').get_text())
  self.assertEqual(self.page.select_one('#reader-poll p').get_text(),next(p.get_text() for p in self.source.select('p') if p.get_text().startswith('Should popes')))
  self.assertFalse(self.page.select('#reader-poll form, #reader-poll button'))
 def test_switcher_count_and_direct_controls(self):
  for d in [self.page]:
   self.assertEqual(len(d.select('.sw-item')),3);self.assertEqual(len(d.select('.sw-dots button')),3);self.assertIn('of 3',d.select_one('.sw-label').get_text())

 def test_no_visible_raw_news_urls(self):
  for a in self.page.main.select('a[href^="http"]'):
   self.assertFalse(re.match(r'https?://',a.get_text(strip=True)),a)

 def test_toc_has_no_double_numbers(self):
  for a in self.page.select(".toc a"):
   self.assertFalse(re.match(r"[0-9]+[.]",a.get_text(strip=True)))
