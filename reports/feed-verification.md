# RSS feed verification

Verification date: **20 December 2026**. Each enabled URL was actually fetched
with an HTTP GET request, returned HTTP 200, and was parsed successfully as XML
in the development environment. The verified response can change later.

| Enabled source | Feed URL | Observed |
| --- | --- | --- |
| OpenAI | https://openai.com/news/rss.xml | 200, RSS with items |
| Google AI | https://blog.google/technology/ai/rss/ | 200, redirected to https://blog.google/innovation-and-ai/technology/ai/rss/, RSS with items |
| Hugging Face Blog | https://huggingface.co/blog/feed.xml | 200, RSS with items |
| arXiv artificial intelligence | https://rss.arxiv.org/rss/cs.AI | 200, valid RSS, no items on this Sunday |
| arXiv machine learning | https://rss.arxiv.org/rss/cs.LG | 200, valid RSS, no items on this Sunday |
| arXiv statistics — machine learning | https://rss.arxiv.org/rss/stat.ML | 200, valid RSS, no items on this Sunday |
| Import AI (Jack Clark) | https://jack-clark.net/feed/ | 200, RSS with items |

## Attempted but not enabled

- The Batch: `https://www.deeplearning.ai/the-batch/feed/` returned HTTP 404.
  This attempted URL is not a verified working feed. It is intentionally not
  present in the automation. Do not assume a replacement URL; find an official
  RSS link and test it first.

## Retest without changing data

Run `python3 scripts/update_news.py --check-feeds` from the repository root.
This requires Python 3 and internet access, but no libraries to install.
It fetches and parses enabled feeds and exits nonzero if any fail.
An arXiv feed with zero entries can be normal on a non-announcement day.

Without Python locally, use the daily workflow Run workflow action (with
refresh enabled), then inspect the Refresh RSS news step's logs. Alternatively,
open the exact feed URLs in a browser and inspect the RSS/XML content; a browser
may display or download XML. A successful response proves the feed is reachable,
not that the underlying articles have been individually read or fact-checked.

The four manual sample news article URLs and all resource URLs marked verified
in the shipped JSON files were actually fetched with HTTP GET (200) on this date.
Automated feed items deliberately use `verified: false`; an RSS item link is
not itself evidence that its target page was opened.
