# Learning Desk — personal data science & AI learning site

A static, data-driven personal learning workspace for an M.Sc. Mathematics &
Scientific Computing student preparing for a game Product Analyst internship,
and developing data science and AI skills.

**No npm, frameworks, database, API keys, build command or paid web hosting.**
The website consists of plain HTML, CSS and JavaScript. GitHub Pages serves it
as-is. Two GitHub Actions workflows use the Python standard library on GitHub's
runner; you do not need to install Python or run Git commands on your laptop.

## 1. First-time setup (web browser only)

### A. Extract the ZIP and create a repository

1. Download the ZIP. On Windows, right-click it, select **Extract All**, then
   open the extracted folder. The folder directly containing `index.html`
   is the one you need.
2. Visit [github.com](https://github.com/) and sign in or create a free account.
3. Click the **+** button at the top right, then **New repository**.
4. Choose a repository name such as `learning-desk`. Set visibility to
   **Public** (required for GitHub Pages on GitHub Free). Initialize with a README
   so GitHub creates the initial branch, then click **Create repository**.
5. The branch should be named **main**. Both workflows assume this name; check
   the branch selector or change the workflow references if you use another name.

**Privacy:** This is a public website and repository. All uploaded learning data,
including project ideas and news, is public. Do not upload personal secrets,
credentials, EA data, internal documentation, player data, offer details, or
confidential notes. Your own completion marks and theme are not sent to GitHub,
but they are stored locally in the browser.

### B. Upload files and folders (not the ZIP itself)

1. Open the new repository's **Code** tab. Select **Add file → Upload files**.
2. Drag the seven HTML files and the folders `assets`, `data`, `scripts`, and
   `reports` from the extracted folder into the upload area (you can use several
   uploads). Ensure the file/folder names are shown correctly, not inside an
   accidental extra `learning-site` folder. Choose **Commit changes** directly
   to the `main` branch, or create and merge a pull request.
3. Replace GitHub's placeholder README: open the existing `README.md`, click
   its pencil/Edit icon, paste the contents of this file, and commit. You can
   also upload the supplied README if GitHub accepts replacing it.
4. **Create/upload the two workflows.** Check whether the hidden
   `.github/workflows/` folder transferred correctly. If not, do this in the
   repository's Code tab:
   - **Add file → Create new file**.
   - Name it exactly `.github/workflows/news-and-deploy.yml` (typing slashes
     creates folders). Open that exact file from the extracted ZIP in a text
     editor, copy its full contents, paste, and commit.
   - Repeat for `.github/workflows/weekly-links.yml`.
   - You may also create the supplied `.gitignore` and empty `.nojekyll` file
     using the same method. The Actions deployment stages its own `.nojekyll`,
     so a missing root copy does not stop deployment.

   On Windows, show hidden items if a folder is not visible: File Explorer
   → **View → Show → Hidden items**. If folder drag-and-drop fails, use
   **Create new file** with the full relative path for every text file, e.g.
   `assets/app.js` or `data/topics.json`, paste the supplied contents, and
   commit. Do not upload `learning-site.zip` instead of extracting it.
5. Verify the repository root resembles this tree (no extra parent folder):

```text
index.html                    Overview and progress
topics.html                   Data Science & AI Learning Path
projects.html                 Project Library
project-ideas.html            Project Ideas
product-analyst.html          Product Analyst
ai-tools.html                 AI Tools Directory
news.html                     AI & Data News
README.md
.nojekyll
.gitignore
assets/
  app.js                      Shared renderer, filters, progress, theme
  styles.css
data/
  topics.json
  projects.json
  project_ideas.json
  product_analyst.json
  ai_tools.json
  news.json
scripts/
  update_news.py              Daily RSS/Atom reader
  check_links.py              Weekly link checker
  validate_data.py            JSON validation
  test_automation.py          Unit tests (optional)
  commit_generated.sh         Safely commits generated output
.github/workflows/
  news-and-deploy.yml
  weekly-links.yml
reports/
  feed-verification.md
  link-report.md
  testing.md
```

### C. Enable Actions and its write permissions

1. In your repository, click **Settings** → **Actions** → **General**.
2. Under **Actions permissions**, allow GitHub Actions. The simplest setting
   is **Allow all actions and reusable workflows**. The supplied workflows use
   only GitHub's official actions; you can also choose a more restrictive
   compatible policy allowing the referenced official actions.
3. Under **Workflow permissions**, select **Read and write permissions** and
   click **Save**. You do not need to enable permission for Actions to create
   or approve pull requests.
4. The workflows explicitly request minimum job permissions: the update/report
   commit jobs use `contents: write`; the Pages preparation job reads Pages
   settings; the final deployment job uses `pages: write` and `id-token: write`.
   The built-in `GITHUB_TOKEN` is supplied automatically. No personal access
   token, API key, or secret is needed.
5. If the read/write setting is unavailable due to account/organization policy,
   resolve that policy or use a personal public repository you control.
   If a branch-protection rule disallows bot pushes, the commits will fail
   safely; use this simple personal repo without a mandatory-PR rule for main
   or deliberately configure a compatible rule.

### D. Enable GitHub Pages and publish

1. In **Settings → Pages**, find **Build and deployment**.
2. Set **Source** to **GitHub Actions**, not Deploy from a branch.
3. Do not create another Pages template: this kit already includes a
   publishing workflow. Go to the **Actions** tab.
4. Click **Daily news and publish site** in the left workflow list.
   Select **Run workflow**, choose the **main** branch, and set
   **Fetch fresh RSS items before publishing** unchecked/false for a first
   test (this publishes only the four manually seeded articles). Click
   **Run workflow** again.
5. Wait for the `prepare` and `deploy` jobs to show green check marks. Then
   open **Settings → Pages → Visit site**. For a repository named
   `learning-desk`, the URL will have the form
   `https://YOUR-USERNAME.github.io/learning-desk/`. Replace YOUR-USERNAME
   with your actual GitHub username; this is a pattern, not a deployed URL.
6. Open each section, search, filter, mark a card done, reload, and switch the
   theme. Confirm that the overview reflects the updated completion count.
7. Test a real refresh: Run **Daily news and publish site** again with the
   refresh option checked. The workflow should write a commit to
   `data/news.json` if there is new content, upload the static artifact and
   deploy the updated news page in the same run.
8. Test **Weekly link report** from Actions → choose it → Run workflow.
   Its report appears in the repository at `reports/link-report.md`, and
   is also available as an artifact on the workflow run.

Initial upload may trigger a failed publishing workflow before Pages is
configured. That's normal: enable Pages, then manually rerun as above. If you
cannot see Run workflow, verify the workflow file is on the default `main`
branch, Actions are enabled, and you own or can write to the repo.

**Why the Actions source?** GitHub documents that commits made using a
workflow's built-in token do not automatically launch a Pages build. The
workflow therefore performs a direct Pages deployment after its own news
commit. Ordinary manual pushes to content files also trigger deployment.
No static-site generator or dependency-install step is used.

Official GitHub references:

- [Creating a GitHub Pages site](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)
- [Configuring the source for GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Using custom Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [Managing repository Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)
- [GITHUB_TOKEN behavior](https://docs.github.com/en/actions/concepts/security/github_token)
- [Adding/uploading files](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)

## 2. Maintain your learning library every month

Only the six JSON arrays under `data/` hold content displayed by the site.
The HTML and JS only implement layout, navigation and reading/rendering that
content. You do not need to edit them when adding a learning resource.

1. Open the relevant file in GitHub **Code → data → file name**.
2. Download or copy its current full JSON array. For example, take
   `topics.json` for learning materials.
3. Give ChatGPT the existing JSON, the schema below, and the number of new
   entries you want. A Free or Go plan is sufficient in principle for manual
   text edits, subject to your plan's current file/browsing limits. You do not
   need to link ChatGPT to GitHub or pay for an API. If browsing isn't available,
   supply links you checked yourself or mark generated URLs unverified.
4. In GitHub, click the pencil icon and replace the old JSON with the validated
   merged array, or edit it directly. Keep each existing item's unique ID.
   New IDs must differ, because completion is associated with each ID.
5. JSON is strict: keys and string values use double quotes; put commas between
   objects; do not include trailing commas, comments or code fences. Commit.
6. The publishing workflow will run after the commit. If the JSON is invalid,
   the validator stops deployment, keeping the previous live site available.
   Read the Actions log, correct the JSON and commit again.
7. Check the weekly report, review unverified links, and correct or remove old
   entries manually. Remove a resource only if you really no longer want it;
   removing it changes the progress denominator.

### Suggested monthly ChatGPT prompt

> I maintain Learning Desk, a plain HTML/CSS/JS site whose content comes from
> [paste the current JSON file]. Follow the schema in the supplied README.
> Add up to five high-quality entries targeted to an M.Sc. Mathematics &
> Scientific Computing student working in game product analytics and learning
> data science. Keep all existing objects and IDs unchanged. Avoid duplicates.
> Use primary or official resources; open each link before setting
> verified=true and set verified_on to the day opened. If browsing is
> unavailable, use only URLs I supply or leave URL null where permitted, and
> set verified=false and verified_on=null. Use today as date_added. Return the
> complete valid JSON array, no surrounding code fences or commentary. Check
> data types, unique IDs and JSON syntax. Never include confidential data.

For a new project idea or original practice exercise, use `url: null`,
`verified: false`, and `verified_on: null`. It can still be excellent content:
verification in this schema means opening a web link, not judging originality or
pedagogical quality.

## 3. Content schemas

Each file is a top-level **JSON array of objects**. Common fields below apply to
**every** item in all six files. All required fields must be present. Extra fields
can be added to JSON but are not rendered unless the interface supports them.

### Common fields (required)

| Field | JSON type | Meaning |
| --- | --- | --- |
| `id` | string | Stable unique ID within the file. Use a short slug or RSS-generated ID. Never reuse an ID for different content. |
| `title` | string | Short descriptive name. |
| `url` | string or null | HTTP(S) link to the original resource/repository/tool/article. Null for original exercises/ideas or unavailable links. Projects, tools and news require a URL. |
| `topic` | array of strings | At least one topic label, e.g. `["SQL", "Retention"]`. All labels appear in topic filters. Reuse label spelling. |
| `level` | string | Exactly `Beginner`, `Intermediate`, `Advanced`, or `All levels`. |
| `type` | string | Displayed content kind, e.g. `Learning path`, `Case study`, `Newsletter`. Reuse existing values to keep filters useful. |
| `description` | string | Short original summary of the entry. |
| `why_it_matters` | string | Learning or practical business relevance; do not overstate evidence. |
| `date_added` | string | Date added, ISO `YYYY-MM-DD`. |
| `verified` | boolean | True only if someone actually fetched/opened this exact external link successfully. Opening is not fact-checking, license validation or endorsement. |
| `verified_on` | string or null | Actual ISO verification date when verified is true; null otherwise. |

### topics.json — Data Science & AI Learning Path

Five seed stages collectively cover Python, pandas, SQL, statistics,
experimentation, ML, time series, deep learning, NLP, LLMs, generative AI, RAG,
agentic AI and MLOps. Add individual topics later as you expand.

| Additional required field | Type | Meaning |
| --- | --- | --- |
| `stage` | integer (1 or greater) | Learning order, ascending. |
| `practice` | string | Target practice task. |
| `learning_steps` | array of strings | Ordered learning checklist. |
| `resources` | array of resource objects | Additional links (can be empty). Each has `title` string, `url` string or null, `verified` boolean, `verified_on` date or null. |

Example entry structure (original exercise with no external link):

```json
{
  "id": "sql-window-practice",
  "title": "SQL window functions",
  "url": null,
  "topic": ["SQL", "Product Analytics"],
  "level": "Intermediate",
  "type": "Learning path",
  "description": "Analyze player sessions with ranking and rolling totals.",
  "why_it_matters": "Window functions let you compare each player to a cohort.",
  "date_added": "2026-12-20",
  "verified": false,
  "verified_on": null,
  "stage": 1,
  "practice": "Calculate rolling seven-day activity from synthetic sessions.",
  "learning_steps": ["Practice ROW_NUMBER", "Try LAG", "Validate totals"],
  "resources": []
}
```

### projects.json — Project Library

Required additional fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `teaches` | string | What skills or methods the repo teaches. |
| `tech` | array of strings | Relevant technologies. |
| `walkthrough` | array of strings | Ordered beginner-friendly guide for studying the repo. |

`url` must point to a real repository. `level` is the difficulty.
The shipped examples are learning repos/notebook collections, not claims about
work you completed. A repo itself may have optional dependencies or paid APIs.

### project_ideas.json — Project Ideas

Required additional fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `tech` | array of strings | Suggested technologies. |
| `deliverable` | string | What you should build and present. |
| `success_criteria` | string | How to evaluate whether it is useful and correct. |
| `steps` | array of strings | Ordered plan for implementation. |

### product_analyst.json — Product Analyst

Use `type: "Learning path"`, `"Practice question"` or `"Case study"`.
Original cases are synthetic, not based on confidential game data.

| Additional field | Type | Requirement and meaning |
| --- | --- | --- |
| `context` | string | Optional background information. |
| `learning_steps` | array of strings | Required for learning paths; ordered learning tasks. |
| `question` | string | Required for practice questions and case studies. |
| `answer` | string | Required for practice questions/case studies; hidden until the reader opens the worked answer. |
| `takeaway` | string | Optional actionable product takeaway. |

### ai_tools.json — AI Tools Directory

Required additional fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `purpose` | string | Grouping label, e.g. Learning & coding, Data analysis. |
| `best_use` | string | Example of when to use the tool. |
| `pricing` | string | Free/open source vs paid explanation; avoid unsupported specific prices. |
| `caveat` | string | Limitations, privacy or licensing note. |

### news.json — AI & Data News

Required additional fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `source` | string | Publisher or newsletter name. |
| `published_at` | string | UTC ISO timestamp ending in Z, or empty string if no valid publication date supplied. |
| `origin` | string | `manual` or `rss`. Manual articles are retained; RSS articles are capped. |

Automated records use an ID derived from a canonicalized link and
`verified: false` until a person actually opens the article. Feed-level tags
are broad labels, not guaranteed topic classifications. Company blogs may be
promotional, Hugging Face blogs may be community-authored, newsletters are
commentary, and arXiv preprints may not be peer reviewed. Read original sources.

## 4. How the website works

- Seven actual HTML pages share one JS/CSS pair. Every section reads its JSON
  relative to the page, so the repository-name subdirectory works.
- Search matches all text fields, including answers and walkthroughs. Topic,
  level and type filters combine (AND), and Hide completed is optional.
- A section progress bar displays completed / available items across the full
  section, independent of filters. The overview aggregates loaded sections.
- Completion keys are `section:id`; they and theme are saved with
  `localStorage`. Progress works across pages and browser reloads on the same
  GitHub Pages origin. It is not a login, server storage, cloud backup, or
  cross-device sync. Private mode, browser clearing, or disabling storage can
  erase it. Several sites under the same GitHub Pages origin can share browser
  storage; use distinct key prefixes in app.js if you host multiple independent
  copies under one GitHub account.
- The interface renders JSON as text, not executable markup, and accepts only
  HTTP(S) external links. Do not treat this as an authentication/security system.
- Dark/light preference persists. The layout adapts to small screens.
- Changing IDs or deleting/aging out entries changes the displayed progress.
  The news page measures articles read among currently retained articles.

## 5. Automation

### Daily RSS news and publish

`news-and-deploy.yml` is scheduled at **03:17 UTC (08:47 IST)** daily and also
runs on manual dispatch and pushes to specified site paths on main. Pushes
publish content without fetching RSS; manual dispatch can choose refresh or
publish-only. The Python script:

1. Fetches the seven verified RSS URLs from OpenAI, Google AI, Hugging Face,
   arXiv cs.AI/cs.LG/stat.ML and Import AI (see reports/feed-verification.md).
2. Parses RSS/Atom using standard-library XML with a size limit and timeout,
   strips markup, uses a short feed excerpt, and normalizes publication dates.
3. Collects up to 8 new items per feed each run, deduplicates normalized URLs,
   keeps original IDs and dates for existing entries, and retains up to 150
   automated records plus all manually curated entries. Empty arXiv feeds
   may be normal on weekends. URL-based deduplication may not identify every
   alternate link pointing to the same article.
4. If one feed fails, keeps past data and logs a warning while other sources
   continue. If all fail, the update stops without overwriting existing news.
5. Writes `data/news.json` atomically, validates it and commits only if changed.
   The workflow stages unchanged static files directly and deploys to Pages.

### Weekly link report

`weekly-links.yml` runs **Sunday 04:23 UTC (09:53 IST)** and on manual
dispatch. `check_links.py` recursively checks URL values in all six content
files (including nested resources), deduplicates requests, follows redirects and
writes `reports/link-report.md` in the repository. It marks 404/410 as broken;
403, 429, network failures, server errors and other ambiguous outcomes as
**REVIEW**. It does not erase links or change verified flags. HTTP 200 confirms
reachability, not that content has not moved to an unrelated page. The report
is a repository file, not a public site's rendered section.

Both workflows share a concurrency group, avoiding simultaneous automated
commits. A human edit during a run may still create a rebase conflict; the
script stops rather than force-pushing anything. Fix the conflict or rerun
against the latest main. GitHub can delay scheduled jobs; in public repositories
automated schedules may be disabled after 60 days without repository activity.
Go to Actions, select the workflow and re-enable it if necessary.

### Optional local testing (only if you already have Python 3)

Do not double-click HTML in File Explorer for testing: browsers generally block
fetching JSON through `file://`. The real GitHub Pages site needs no local server.
If you have Python, in a terminal in the folder containing index.html run:

```bash
python3 -m http.server 8000
```

On Windows use `py -m http.server 8000` if python3 is not recognized. Open
`http://localhost:8000/` in a browser. Stop the server with Ctrl+C.

Other commands (no third-party packages):

```bash
python3 scripts/validate_data.py
python3 -m unittest discover -s scripts -v
python3 scripts/update_news.py --check-feeds
python3 scripts/update_news.py --dry-run
python3 scripts/check_links.py
```

On Windows substitute `py` or `python` for `python3` if needed.
The dry run fetches feeds but does not edit the file. The weekly checker
writes a local report; see the report in the repo after the scheduled job.

## 6. Troubleshooting

| Problem | What to check |
| --- | --- |
| Pages returns 404 | Pages source is GitHub Actions; successful deploy run; root index.html exists; follow actual URL from Settings → Pages. |
| JSON fails to load | Open through HTTPS Pages or localhost, not file://. Verify data directory/file names exactly, check Actions validation, reload after deployment. |
| Workflow does not appear | Verify the two .yml files are under .github/workflows on main; enable Actions. |
| Bot cannot commit | Workflow permissions / contents:write, repository policy, branch rules; no personal token needed for default setup. |
| Generated news didn't change | No new unique source entries, no feed items, failed source, refresh unchecked, or schedule delayed; check logs. |
| Theme/progress lost | Local storage was cleared/blocked or a different browser/origin was used. Re-editing an ID also resets progress for that item. |
| Source returns 403/429 or 5xx | Try opening it manually later; not necessarily a broken or nonexistent link. |
| Need more learning content | Add entries with stable IDs to the relevant JSON; don't rewrite the renderer. |

## Assumptions and limitations

- Public GitHub Free repository with a `main` branch and ownership/permissions
  controlled by you.
- All sections begin with 4–5 curated examples, not exhaustive directories or
  a complete course. The 5-stage topic section spans the requested curriculum.
- There is no backend, user account, synchronized progress, API key or private
  employer data. Pricing labels are indicative rather than live plan quotes.
- Verification as of 2026-12-20 is documented in data and reports, including
  the failed The Batch RSS candidate. Daily RSS imports are not independently
  fact-checked and do not become verified links automatically.
- Repository creation and live GitHub deployment must be completed by you using
  the steps above. See reports/testing.md for the checks actually performed.
