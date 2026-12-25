"""Small standard-library regression tests; run python3 -m unittest discover -s scripts."""
import copy
import unittest
from pathlib import Path
import tempfile
import json
from unittest.mock import patch
from update_news import parse_feed, merge, canonical, iso_date, FEEDS, short_excerpt
from check_links import iter_urls, build_report, check_url
from validate_data import validate

class FeedTests(unittest.TestCase):
    def test_rss(self):
        xml=b'''<rss version="2.0"><channel><item><title>Test item</title>
          <link>https://example.com/post?utm_source=newsletter</link>
          <description>&lt;b&gt;Some words&lt;/b&gt;&lt;script&gt;bad&lt;/script&gt;</description>
          <pubDate>Sun, 20 Dec 2026 10:00:00 +0530</pubDate></item></channel></rss>'''
        entry=parse_feed(xml,FEEDS[0])[0]
        self.assertEqual(entry["published_at"],"2026-12-20T04:30:00Z")
        self.assertEqual(entry["description"],"Some words")
        self.assertFalse(entry["verified"])
        self.assertEqual(entry["origin"],"rss")

    def test_atom(self):
        xml=b'''<feed xmlns="http://www.w3.org/2005/Atom"><entry>
           <title>New paper</title><link rel="alternate" href="https://example.com/paper"/>
           <updated>2026-12-20T01:00:00Z</updated><summary>A short summary.</summary>
           </entry></feed>'''
        self.assertEqual(parse_feed(xml,FEEDS[3])[0]["url"],"https://example.com/paper")

    def test_empty_and_reject_html(self):
        self.assertEqual(parse_feed(b"<rss><channel/></rss>",FEEDS[0]),[])
        with self.assertRaises(ValueError):
            parse_feed(b"<html/>",FEEDS[0])

    def test_dedup_and_manual_priority(self):
        manual={"id":"original", "url":"https://example.com/article/", "origin":"manual","verified":True,
                "date_added":"2026-12-01","published_at":"2026-12-01T04:00:00Z"}
        auto={"id":"rss-1","url":"https://example.com/article?utm_medium=rss","origin":"rss","verified":False,
              "date_added":"2026-12-20","published_at":"2026-12-01T04:00:00Z"}
        self.assertEqual(merge([manual],[auto]),[manual])
        self.assertEqual(merge([auto],[dict(auto,date_added="2026-12-21")]),[auto])

    def test_retention_and_stability(self):
        rows=[{"id":f"rss-{i}","url":f"https://example.com/{i}","origin":"rss",
               "published_at":f"2026-12-20T00:{i%60:02d}:00Z","date_added":"2026-12-20"} for i in range(160)]
        self.assertEqual(len(merge([],rows)),150)
        self.assertEqual(merge(merge([],rows),rows),merge([],rows))

    def test_canonical_and_date(self):
        self.assertEqual(canonical("https://example.com/a/?utm_source=x&y=1#test"),"https://example.com/a?y=1")
        self.assertIsNone(canonical("javascript:alert(1)"))
        self.assertEqual(iso_date("not a date"),"")
        self.assertTrue(short_excerpt(" ".join(["word"]*30)).endswith("…"))

class LinkTests(unittest.TestCase):
    def test_nested_links(self):
        data=[{"url":"https://example.com","resources":[{"url":"https://example.org"}]}]
        self.assertEqual(len(list(iter_urls(data,"test"))),2)
        report=build_report({"https://example.com":["file[0].url"]},{"https://example.com":("BROKEN","HTTP 404")})
        self.assertIn("BROKEN",report)
        self.assertIn("Broken (404/410): 1",report)

    def test_http_errors(self):
        import urllib.error
        with patch("urllib.request.urlopen",side_effect=urllib.error.HTTPError("https://example.com",404,"Not found",{},None)):
            self.assertEqual(check_url("https://example.com")[0],"BROKEN")
        with patch("urllib.request.urlopen",side_effect=urllib.error.HTTPError("https://example.com",403,"Blocked",{},None)):
            self.assertEqual(check_url("https://example.com")[0],"REVIEW")

class SchemaTests(unittest.TestCase):
    def test_shipped_content(self):
        self.assertEqual(validate(Path(__file__).resolve().parents[1]/"data"),[])

if __name__=="__main__":
    unittest.main()
