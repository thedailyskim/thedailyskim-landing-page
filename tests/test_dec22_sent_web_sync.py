from pathlib import Path
import hashlib,json,re,unittest
from bs4 import BeautifulSoup as BS
R=Path(__file__).resolve().parents[1]
class Dec22SentWebSync(unittest.TestCase):
 def setUp(self):
  self.raw=(R/'docs/web-sync/27793494-source.html').read_text();self.source=BS(self.raw,'html.parser')
  self.page=BS((R/'editions/2026-12-22.html').read_text(),'html.parser');self.home=BS((R/'index.html').read_text(),'html.parser')
  self.receipt=json.loads((R/'docs/web-sync/27793494.json').read_text())
 def test_completed_source_digest(self):
  d=self.receipt;self.assertEqual(d['account_id'],3015629);self.assertEqual(d['status'],'completed');self.assertEqual(d['progress'],100);self.assertGreater(d['recipients'],0)
  self.assertEqual(hashlib.sha256(self.raw.encode()).hexdigest(),d['source_sha256'])
  self.assertEqual('sha256:'+hashlib.sha256(re.sub(r'\s+',' ',self.raw).strip().encode()).hexdigest(),d['content_digest'])
 def test_all_editorial_text_and_source_destinations(self):
  norm=lambda s:' '.join(s.split());text=norm(self.page.main.get_text(' ',strip=True))
  for p in self.source.find_all('p')[:63]+self.source.find_all(['h1','h2','h3']):
   self.assertIn(norm(p.get_text(' ',strip=True)),text)
  links=[a['href'] for a in self.page.select('a[href]')]
  for a in self.source.select('a[href]'):
   if '{{' not in a['href']:self.assertIn(a['href'],links)
  self.assertNotIn('{{',str(self.page))
  self.assertEqual(len(self.page.select('p[data-news-category]')),36)
 def test_latest_cover_metadata_and_neighbors(self):
  config=json.loads(re.search(r'const SITE_CONFIG = (\{.*?\});',str(self.home),re.S)[1])
  prior_index=next(i for i,x in enumerate(config['editions']) if x['url']=='editions/2026-12-22.html');prior=config['editions'][prior_index];self.assertEqual(prior['url'],'editions/2026-12-22.html');self.assertEqual(prior['date'],'Tue, Dec 22')
  self.assertEqual(config['editions'][prior_index+1]['url'],'editions/2026-12-21.html')
  self.assertEqual(prior['readingTime'],'15 min read')
  self.assertEqual(len(config['editions']),len({x['url'] for x in config['editions']}))
  photo=self.receipt['cover']['image_url']
  for doc in [self.page]:
   self.assertEqual(doc.find('meta',property='og:image')['content'],photo);self.assertEqual(doc.find('meta',attrs={'name':'twitter:image'})['content'],photo)
  self.assertEqual(prior['image'],photo);self.assertEqual(self.page.main.img['src'],photo)
  self.assertIn('Illustrative file photo',self.page.main.figcaption.get_text())
  self.assertEqual(self.page.select_one('.ednav a')['href'],'2026-12-21.html')
  prev=BS((R/'editions/2026-12-21.html').read_text(),'html.parser')
  self.assertIn('2026-12-22.html',[a['href'] for a in prev.select('.ednav a')])
  self.assertEqual(self.page.select_one('link[rel="canonical"]')['href'],'https://thedailyskim.com/editions/2026-12-22.html')
 def test_fragments_and_static_trivia(self):
  for a in self.page.select('a[href^="#"]'):self.assertIsNotNone(self.page.find(id=a['href'][1:]),a['href'])
  self.assertEqual(len(self.page.select('article.story')),4)
  self.assertIn('Answer: 600,000 parameters',self.page.select_one('#tri').get_text())
  self.assertFalse(self.page.select('#tri button, #tri form, #reader-poll'))
