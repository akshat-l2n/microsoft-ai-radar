import datetime as dt
import unittest
from main import *

class DigestTests(unittest.TestCase):
    def test_feed_and_dedupe(self):
        now=dt.datetime(2026,12,23,tzinfo=UTC)
        s={'product':'Copilot','url':'https://github.blog/changelog/feed/','kind':'feed'}
        xml='''<rss><channel><item><title>New &amp; improved Copilot</title><link>https://github.blog/changelog/test/</link><pubDate>Tue, 22 Dec 2026 10:00:00 GMT</pubDate><description>Public preview of a new capability.</description></item></channel></rss>'''
        items=read_feed(xml,s,s['url']); self.assertEqual(len(items),1)
        updates,state,cov=collect([(s,items,'')],{},now); self.assertEqual(len(updates),1)
        self.assertEqual(len(collect([(s,items,'')],state,now)[0]),0)
        items[0]['body']='Now generally available.'
        self.assertEqual(len(collect([(s,items,'')],state,now)[0]),1)
        self.assertEqual(len(collect([(s,items,'')],{},now+dt.timedelta(days=10))[0]),0)
    def test_docs_baseline(self):
        s={'product':'Foundry','url':'https://learn.microsoft.com/test','kind':'docs'}
        now=dt.datetime.now(UTC)
        content='<main><h2 id="dec">December 2026</h2><ul><li>This is a substantial feature description for testing the baseline of documentation changes.</li></ul></main>'
        entries=read_docs(content,s,s['url']); self.assertEqual(len(entries),1)
        updates,state,_=collect([(s,entries,'')],{},now); self.assertFalse(updates)
        new=read_docs(content.replace('substantial','different'),s,s['url'])
        self.assertEqual(len(collect([(s,new,'')],state,now)[0]),1)
    def test_html(self):
        x=item('Copilot','<b>Test</b>','New & useful capability','https://github.blog/test',dt.datetime.now(UTC))
        x['change']='New article'
        _,plain,body=render([x],[],{},'No AI',dt.datetime.now(UTC))
        self.assertIn('New &amp; useful',body); self.assertIn('https://github.blog/test',plain)
    def test_official(self):
        self.assertFalse(official('https://microsoft.com.evil.example/a'))
        self.assertTrue(official('https://learn.microsoft.com/a'))

if __name__=='__main__': unittest.main()
