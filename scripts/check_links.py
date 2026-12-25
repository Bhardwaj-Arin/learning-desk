#!/usr/bin/env python3
"""Check all HTTP(S) URL fields throughout the six content JSON files."""
import argparse
import concurrent.futures
import datetime as dt
import json
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DATA_FILES = ("topics.json", "projects.json", "project_ideas.json", "product_analyst.json", "ai_tools.json", "news.json")


def iter_urls(value, location):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from iter_urls(child, f"{location}.{key}")
    elif isinstance(value,list):
        for index, child in enumerate(value):
            yield from iter_urls(child,f"{location}[{index}]")
    elif isinstance(value,str):
        p = urllib.parse.urlsplit(value.strip()) if value.strip().startswith(("http://","https://")) else None
        if p and p.hostname and not p.username and not p.password:
            yield value.strip(), location


def check_url(url):
    req = urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; LearningDeskLinkCheck/1.0)", "Accept":"*/*"})
    try:
        with urllib.request.urlopen(req,timeout=18) as response:
            # GET rather than HEAD: many working websites reject HEAD. Do not download the full body.
            response.read(1024)
            status = response.status
            final = response.geturl()
            if 200 <= status < 300:
                return "OK", f"HTTP {status}" + ("; redirected" if final != url else "")
            return "REVIEW", f"Unexpected HTTP {status}"
    except urllib.error.HTTPError as error:
        if error.code in (404,410):
            return "BROKEN",f"HTTP {error.code}"
        return "REVIEW",f"HTTP {error.code} (blocked, restricted or temporary; check manually)"
    except Exception as error:
        return "REVIEW",str(error)[:200]


def cell(value):
    return str(value).replace("|","\\|").replace("\n"," ").replace("<","&lt;").replace(">","&gt;")


def build_report(urls, results):
    now=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    counts={state:sum(1 for s,_ in results.values() if s==state) for state in ("OK","BROKEN","REVIEW")}
    lines=["# Weekly link report","",f"Checked (UTC): {now}","",
           f"- Unique URLs: {len(urls)}","- Working: "+str(counts["OK"]),
           "- Broken (404/410): "+str(counts["BROKEN"]),"- Needs manual review: "+str(counts["REVIEW"]),"",
           "HTTP 403/429, timeouts, redirects that fail, and transient/server errors are not proof a link is permanently broken.",
           "This report does not modify content or toggle verified flags.","",
           "| Status | URL | Result | JSON location(s) |","| --- | --- | --- | --- |"]
    for url,(status,detail) in sorted(results.items(),key=lambda x:({"BROKEN":0,"REVIEW":1,"OK":2}[x[1][0]],x[0])):
        lines.append("| "+" | ".join(map(cell,(status,url,detail,", ".join(urls[url]))))+" |")
    return "\n".join(lines)+"\n"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",type=Path,default=ROOT/"data")
    parser.add_argument("--output",type=Path,default=ROOT/"reports/link-report.md")
    args=parser.parse_args()
    urls={}
    for filename in DATA_FILES:
        with (args.data_dir/filename).open(encoding="utf-8") as file:
            for url,location in iter_urls(json.load(file),filename):
                urls.setdefault(url,[]).append(location)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        results=dict(zip(urls,pool.map(check_url,urls)))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(build_report(urls,results),encoding="utf-8")
    print(f"Checked {len(urls)} unique URLs; report: {args.output}")
    # Broken links are reported and committed, not treated as a failed workflow.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
