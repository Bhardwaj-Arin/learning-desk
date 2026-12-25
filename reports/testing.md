# Testing and verification report

Tested 20 December 2026.

- **JSON:** all six content arrays passed the included schema validator.
- **Seed content:** 28 entries (5 learning stages, 5 repositories, 4 project
  ideas, 5 product analyst entries, 5 AI tools and 4 news articles).
- **Links:** actual HTTP GET checks of all 27 unique sample resource/article
  URLs succeeded (27 OK, no broken or review results). See link-report.md.
- **RSS:** all seven enabled feeds returned valid XML. A live dry run fetched
  32 selected articles (the three arXiv weekend feeds were empty). A live
  update to a **temporary copy** produced 32 merged articles, preserved the
  4 manually curated items, and passed JSON validation. The shipped
  news.json remains the requested 4-item seed sample, and all imported RSS
  records remain verified=false until opened.
- **Unit tests:** 9 standard-library Python tests passed: RSS/Atom parsing,
  empty feed handling, HTML rejection, date handling, URL normalization,
  deduplication and manual priority, retention/stability, nested link
  extraction, status classification and schema validation.
- **Workflows:** both workflow files passed YAML parsing; the shell helper
  and JS passed syntax checks. No GitHub repository was created and neither
  workflow was run on GitHub in this development environment.
- **Browser:** all seven pages loaded over a local HTTP server at a
  repository-style subdirectory in Chromium. Automated browser tests
  exercised search, combined topic/level/type filters, clear filters,
  mark done, reload persistence, hide completed, home/section progress,
  persistent dark/light selection and working answer reveal. At a 375px
  viewport all seven pages fit without horizontal overflow. Desktop and
  mobile screenshots were inspected; no browser JS errors were reported.
  The headless browser was a development-only testing tool — no dependency,
  browser install, Node package or build step is needed by the site.

## Post-deployment checks for the site owner

1. Visit the actual GitHub Pages URL and open each section.
2. Run Daily news and publish site (first with refresh disabled to test
   deployment, then with refresh enabled); verify news.json commit and
   the live News page after the workflow finishes.
3. Run Weekly link report; verify reports/link-report.md is committed.
4. Update a small learning JSON entry, commit, and confirm the new content
   is visible after the publish run.
5. Check on your phone and in your preferred browser.

These steps are necessary to verify repository permissions, GitHub-hosted
workflow execution and the live deployment, which cannot be exercised
without your own repository.
