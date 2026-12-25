#!/usr/bin/env python3
"""Refresh the static news array from verified RSS/Atom feeds. Standard library only."""
import argparse
import datetime as dt
import email.utils
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
# Each URL returned HTTP 200 and parseable XML on 2026-12-20.
# Empty arXiv weekend feeds are valid. See reports/feed-verification.md.
FEEDS = [
    ("OpenAI", "https://openai.com/news/rss.xml", "Company research", ["AI Research", "Generative AI"]),
    ("Google AI", "https://blog.google/technology/ai/rss/", "Company research", ["AI Research", "Generative AI"]),
    ("Hugging Face Blog", "https://huggingface.co/blog/feed.xml", "Technical blog", ["Machine Learning", "LLMs"]),
    ("arXiv cs.AI", "https://rss.arxiv.org/rss/cs.AI", "Research preprint", ["AI Research"]),
    ("arXiv cs.LG", "https://rss.arxiv.org/rss/cs.LG", "Research preprint", ["Machine Learning"]),
    ("arXiv stat.ML", "https://rss.arxiv.org/rss/stat.ML", "Research preprint", ["Statistics", "Machine Learning"]),
    ("Import AI", "https://jack-clark.net/feed/", "Newsletter", ["AI Research"]),
]
MAX_BYTES = 8 * 1024 * 1024
PER_FEED = 8
MAX_AUTOMATED = 150
USER_AGENT = "LearningDeskRSS/1.0 (personal learning site)"
ATOM = "{http://www.w3.org/2005/Atom}"
DC = "{http://purl.org/dc/elements/1.1/}"

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip += 1
        if tag in {"p", "br", "li", "div"} and not self.skip:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.skip:
            self.skip -= 1
        if tag in {"p", "li", "div"} and not self.skip:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def plain(value):
    parser = TextExtractor()
    parser.feed(value or "")
    parser.close()
    return re.sub(r"\s+", " ", html.unescape("".join(parser.parts))).strip()


def short_excerpt(value, limit=24):
    words = plain(value).split()
    excerpt = " ".join(words[:limit])
    if len(excerpt) > 220:
        return excerpt[:217] + "…"
    return excerpt + ("…" if len(words) > limit else "")


def canonical(url):
    try:
        p = urllib.parse.urlsplit(url.strip())
        if p.scheme.lower() not in ("http", "https") or not p.hostname or p.username or p.password:
            return None
        # Preserve non-tracking parameters; discard fragments.
        query = urllib.parse.urlencode(sorted((k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True)
                                               if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid"}))
        path = p.path.rstrip("/") or "/"
        return urllib.parse.urlunsplit(("https" if p.hostname.lower() == "arxiv.org" else p.scheme.lower(),
                                       p.netloc.lower(), path, query, ""))
    except (ValueError, AttributeError):
        return None


def iso_date(value):
    if not value:
        return ""
    try:
        stamp = email.utils.parsedate_to_datetime(value)
    except (ValueError, TypeError):
        try:
            stamp = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return ""
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=dt.timezone.utc)
    return stamp.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def utc_today():
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


def first_text(node, *tags):
    for tag in tags:
        value = node.findtext(tag)
        if value and value.strip():
            return value
    return ""


def parse_feed(xml, feed):
    source, _, kind, topics = feed
    root = ET.fromstring(xml)
    # Reject HTML error pages, even if they happen to be well-formed XML.
    if root.tag not in {"rss", ATOM + "feed", "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}RDF"}:
        raise ValueError(f"Unexpected feed root {root.tag!r}")
    nodes = root.findall(".//item") or root.findall(".//" + ATOM + "entry") or root.findall(".//{http://purl.org/rss/1.0/}item")
    result = []
    for node in nodes:
        title = plain(first_text(node, "title", ATOM+"title", "{http://purl.org/rss/1.0/}title"))
        link = first_text(node, "link", "{http://purl.org/rss/1.0/}link")
        if not link:
            atom_links = node.findall(ATOM+"link")
            link = next((e.get("href", "") for e in atom_links if e.get("rel", "alternate") == "alternate"), "")
        key = canonical(link)
        if not title or not key:
            continue
        published = iso_date(first_text(node, "pubDate", ATOM+"published", ATOM+"updated", DC+"date"))
        description = short_excerpt(first_text(node, "description", ATOM+"summary", ATOM+"content",
                                               "{http://purl.org/rss/1.0/}description"))
        if kind == "Research preprint":
            why = "Read the original paper for methods and evidence; a preprint may not be peer reviewed."
        elif kind == "Newsletter":
            why = "Use this commentary to discover primary sources and compare perspectives."
        else:
            why = "Read the original source and assess the evidence and relevance to your learning goals."
        # A feed link is not a verified article. A weekly status check does not change this field.
        result.append(dict(
            id="rss-"+hashlib.sha256(key.encode("utf-8")).hexdigest()[:20],
            title=title[:350], url=link.strip(), topic=list(topics), level="All levels", type=kind,
            description=description or f"Read this item from {source}.",
            why_it_matters=why, date_added=utc_today(), verified=False, verified_on=None,
            source=source, published_at=published, origin="rss",
        ))
    return sorted(result, key=lambda x:x["published_at"], reverse=True)[:PER_FEED]


def fetch_xml(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
        "Accept":"application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9,*/*;q=0.1"})
    with urllib.request.urlopen(request, timeout=25) as response:
        payload = response.read(MAX_BYTES + 1)
        if len(payload) > MAX_BYTES:
            raise ValueError("Feed exceeds 8 MiB limit")
        return payload


def merge(existing, incoming):
    # Manual entries win. Keep their original IDs. New feed entries stay unverified,
    # and existing feed entries/IDs/date_added are retained for stable local progress.
    by_url = {}
    manual = []
    for item in existing:
        if item.get("origin") != "rss":
            manual.append(item)
            key = canonical(item.get("url"))
            if key:
                by_url[key] = item
    for item in existing:
        key = canonical(item.get("url"))
        if item.get("origin") == "rss" and key and key not in by_url:
            by_url[key] = item
    for item in incoming:
        key = canonical(item.get("url"))
        if key and key not in by_url:
            by_url[key] = item
    auto = sorted((i for i in by_url.values() if i.get("origin") == "rss"),
                  key=lambda x:(x.get("published_at",""),x.get("date_added",""),x["id"]), reverse=True)[:MAX_AUTOMATED]
    return sorted(manual + auto, key=lambda x:(x.get("published_at",""),x.get("date_added",""),x["id"]), reverse=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-feeds",action="store_true",help="Fetch and parse each configured feed, without editing JSON")
    parser.add_argument("--dry-run",action="store_true",help="Collect and merge without writing JSON")
    parser.add_argument("--output",type=Path,default=ROOT/"data/news.json",help="Optional alternate JSON file for testing")
    args = parser.parse_args()
    incoming, failures = [], 0
    for feed in FEEDS:
        try:
            items = parse_feed(fetch_xml(feed[1]), feed)
            incoming.extend(items)
            print(f"OK {feed[0]}: {len(items)} selected entries (empty is valid)")
        except Exception as error:
            failures += 1
            print(f"FAILED {feed[0]}: {error}",file=sys.stderr)
    if args.check_feeds:
        return int(failures > 0)
    if failures == len(FEEDS):
        print("All feeds failed; existing news file left untouched.", file=sys.stderr)
        return 1
    existing = json.loads(args.output.read_text(encoding="utf-8")) if args.output.exists() else []
    if not isinstance(existing, list):
        raise ValueError("news.json must be an array")
    combined = merge(existing,incoming)
    print(f"{len(existing)} existing, {len(incoming)} fetched, {len(combined)} after deduplication / retention.")
    if failures:
        print(f"Warning: {failures} feed(s) unavailable; retained existing entries.")
    if not args.dry_run and combined != existing:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        tmp = args.output.with_suffix(".tmp")
        tmp.write_text(json.dumps(combined,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        tmp.replace(args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
