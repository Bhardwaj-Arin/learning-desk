#!/usr/bin/env python3
"""Validate the six JSON arrays against the documented content schemas."""
import datetime as dt
import json
from pathlib import Path
from urllib.parse import urlsplit
import sys

ROOT=Path(__file__).resolve().parents[1]
COMMON_TEXT=("id","title","level","type","description","why_it_matters","date_added")
LEVELS={"Beginner","Intermediate","Advanced","All levels"}
EXTRAS={
    "topics.json": {"stage":int,"practice":str,"learning_steps":list,"resources":list},
    "projects.json": {"teaches":str,"tech":list,"walkthrough":list},
    "project_ideas.json": {"tech":list,"deliverable":str,"success_criteria":str,"steps":list},
    "product_analyst.json": {},
    "ai_tools.json": {"purpose":str,"best_use":str,"pricing":str,"caveat":str},
    "news.json": {"source":str,"published_at":str,"origin":str},
}
def valid_url(value):
    try:
        p=urlsplit(value)
        return p.scheme in {"http","https"} and bool(p.hostname) and p.username is None and p.password is None
    except (ValueError,TypeError,AttributeError):
        return False

def valid_date(value):
    try: return isinstance(value,str) and dt.date.fromisoformat(value).isoformat()==value
    except ValueError: return False

def text_list(value):
    return isinstance(value,list) and all(isinstance(v,str) and v.strip() for v in value)

def verify_fields(item,loc,errors):
    if "url" not in item or (item["url"] is not None and not valid_url(item["url"])):
        errors.append(f"{loc}: url must be HTTP(S) or null")
    if type(item.get("verified")) is not bool:
        errors.append(f"{loc}: verified must be a boolean")
    if item.get("verified") is True:
        if not valid_url(item.get("url")) or not valid_date(item.get("verified_on")):
            errors.append(f"{loc}: verified=true requires a URL and verified_on date")
    elif item.get("verified_on") is not None:
        errors.append(f"{loc}: unverified links require verified_on=null")

def validate(data_dir):
    errors=[]
    for filename,extras in EXTRAS.items():
        try: entries=json.loads((data_dir/filename).read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"{filename}: {e}")
            continue
        if not isinstance(entries,list):
            errors.append(f"{filename}: root must be an array")
            continue
        ids=set()
        for i,item in enumerate(entries):
            loc=f"{filename}[{i}]"
            if not isinstance(item,dict):
                errors.append(f"{loc}: expected object")
                continue
            for key in COMMON_TEXT:
                if not isinstance(item.get(key),str) or not item[key].strip():
                    errors.append(f"{loc}: {key} must be a non-empty string")
            ident=item.get("id")
            if isinstance(ident,str):
                if ident in ids: errors.append(f"{loc}: duplicate id {ident}")
                ids.add(ident)
            if not text_list(item.get("topic")) or not item["topic"]:
                errors.append(f"{loc}: topic must be a non-empty list of strings")
            if item.get("level") not in LEVELS:
                errors.append(f"{loc}: level must be one of {sorted(LEVELS)}")
            if not valid_date(item.get("date_added")):
                errors.append(f"{loc}: date_added must be YYYY-MM-DD")
            verify_fields(item,loc,errors)
            for key,typ in extras.items():
                if type(item.get(key)) is not typ:
                    errors.append(f"{loc}: {key} must be {typ.__name__}")
                elif typ is list and key!="resources" and not text_list(item[key]):
                    errors.append(f"{loc}: {key} must contain strings")
            if filename=="topics.json":
                if type(item.get("stage")) is int and item["stage"]<1: errors.append(f"{loc}: stage must be positive")
                for j,res in enumerate(item.get("resources",[]) if isinstance(item.get("resources"),list) else []):
                    if not isinstance(res,dict) or not isinstance(res.get("title"),str):
                        errors.append(f"{loc}.resources[{j}]: expected resource object with title")
                    else:
                        verify_fields(res,f"{loc}.resources[{j}]",errors)
            if filename=="projects.json" and not valid_url(item.get("url")): errors.append(f"{loc}: project needs repository URL")
            if filename=="ai_tools.json" and not valid_url(item.get("url")): errors.append(f"{loc}: tool needs URL")
            if filename=="product_analyst.json":
                if item.get("type")=="Learning path":
                    if not text_list(item.get("learning_steps")) or not item["learning_steps"]: errors.append(f"{loc}: learning path needs learning_steps")
                else:
                    for key in ("question","answer"):
                        if not isinstance(item.get(key),str) or not item[key].strip(): errors.append(f"{loc}: practice or case needs {key}")
            if filename=="news.json":
                if not valid_url(item.get("url")): errors.append(f"{loc}: news needs source URL")
                if item.get("origin") not in ("manual","rss"): errors.append(f"{loc}: origin must be manual or rss")
                stamp=item.get("published_at")
                if isinstance(stamp,str) and stamp:
                    try:
                        parsed=dt.datetime.fromisoformat(stamp.replace("Z","+00:00"))
                        if parsed.tzinfo is None: raise ValueError()
                    except ValueError: errors.append(f"{loc}: published_at must be timezone aware ISO datetime or empty")
    return errors

if __name__=="__main__":
    failures=validate(ROOT/"data")
    if failures:
        print("\n".join(failures),file=sys.stderr)
        sys.exit(1)
    print("Validated all six content JSON files.")
