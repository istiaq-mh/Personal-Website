#!/usr/bin/env python3
"""Monthly, publisher-attributed external links for a static GitHub Pages site.

Sources are editorial feeds, not a proof that an article describes a verified breakthrough.
The site shows linked original headlines only; no article bodies or images are copied.
"""
from __future__ import annotations
import datetime as dt
import email.utils
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "assets" / "math-news.json"
FEEDS = [
    ("Quanta Magazine", "https://www.quantamagazine.org/mathematics/feed/", "quantamagazine.org"),
    ("MIT News", "https://news.mit.edu/rss/topic/mathematics", "news.mit.edu"),
    ("Phys.org", "https://phys.org/rss-feed/science-news/mathematics/", "phys.org"),
]
MAX_AGE_DAYS = 105  # tolerate occasional sparse updates; prefer recent stories
MAX_PER_SOURCE = 3
TARGET = 5
GOOD = {"proof":5,"proves":6,"proved":6,"conjecture":6,"solves":5,"solved":5,
 "breakthrough":5,"discovery":4,"discovered":4,"theorem":5,"new":2,"prime":2,
 "geometry":2,"mathematics":2,"mathematicians":3,"algorithm":2,"researchers":1,
 "number theory":3,"dynamical":2,"equation":2,"graph theory":3,"topology":2,
 "mathematical":3,"finding":2,"find":1,"reveals":2,"discovery":4}
WEAK = {"student":3,"campus":3,"career":3,"award":4,"wins":4,"prize":3,"conference":3,
 "lecture":3,"graduation":3,"course":2,"faculty":2,"education":2,"interview":2}


def localname(tag: str) -> str:
    return tag.split("}")[-1].lower()


def extract_text(parent: ET.Element, names: set[str]) -> str:
    for child in parent:
        if localname(child.tag) in names:
            value = "".join(child.itertext()).strip()
            if value: return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", value)))
    return ""


def entry_link(node: ET.Element) -> str:
    for c in node:
        if localname(c.tag) == "link":
            href = c.get("href", "")
            if href and c.get("rel", "alternate") in ("alternate", ""): return href.strip()
            if not href and (c.text or "").strip(): return c.text.strip()
    return ""


def parse_date(value: str) -> dt.datetime | None:
    if not value: return None
    try:
        date = email.utils.parsedate_to_datetime(value)
        if date is not None: return date.replace(tzinfo=date.tzinfo or dt.timezone.utc).astimezone(dt.timezone.utc)
    except (ValueError, TypeError, OverflowError): pass
    try:
        date=dt.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return date.replace(tzinfo=date.tzinfo or dt.timezone.utc).astimezone(dt.timezone.utc)
    except (ValueError, TypeError): return None


def parse_feed(xml: bytes, source: str, hostname: str, now: dt.datetime) -> list[dict]:
    root = ET.fromstring(xml)
    items=[x for x in root.iter() if localname(x.tag) in {"item","entry"}]
    output=[]
    for item in items:
        title=extract_text(item,{"title"})[:220]
        url=entry_link(item)
        desc=extract_text(item,{"description","summary","content"})[:800]
        published=parse_date(extract_text(item,{"pubdate","published","updated","date","issued"}))
        if not (title and url and published): continue
        parsed=urllib.parse.urlsplit(url)
        if parsed.scheme != "https" or not (parsed.hostname or "").lower() in (hostname, "www."+hostname): continue
        if published > now+dt.timedelta(days=1) or published < now-dt.timedelta(days=MAX_AGE_DAYS): continue
        text=(title+" "+desc).lower()
        score=0
        for term,weight in GOOD.items():
            if re.search(r"(?<![a-z])"+re.escape(term)+r"(?![a-z])", text):score+=weight
        for term,weight in WEAK.items():
            if re.search(r"(?<![a-z])"+re.escape(term)+r"(?![a-z])", title.lower()):score-=weight
        # Emphasize recent reporting and Quanta's focused mathematics coverage.
        age=(now-published).days
        score+=max(0,50-age)//3
        if source=="Quanta Magazine":score+=3
        output.append({"title":title,"url":url,"source":source,"published":published.date().isoformat(),"score":score,"age":age})
    return output


def fetch_feed(url: str) -> bytes:
    req=urllib.request.Request(url,headers={"User-Agent":"AcademicMathematicsSite/1.0 (RSS headline aggregator)",
                                              "Accept":"application/rss+xml, application/atom+xml, text/xml, application/xml;q=0.9"})
    with urllib.request.urlopen(req,timeout=18) as res:
        return res.read(2_000_001)[:2_000_000]


def choose(items: list[dict]) -> list[dict]:
    seen=set(); counts=Counter(); selected=[]
    for item in sorted(items,key=lambda a:(a["score"],a["published"]),reverse=True):
        key=item["url"].split("?")[0].rstrip("/")
        if key in seen or counts[item["source"]]>=MAX_PER_SOURCE:continue
        counts[item["source"]]+=1;seen.add(key)
        selected.append({k:item[k] for k in ("title","url","source","published")})
        if len(selected)>=TARGET:break
    return selected


def main() -> int:
    now=dt.datetime.now(dt.timezone.utc)
    candidates=[]; failures=[]
    for source,url,host in FEEDS:
        try:
            matches=parse_feed(fetch_feed(url),source,host,now)
            print(f"{source}: {len(matches)} eligible recent stories")
            candidates.extend(matches)
        except (urllib.error.URLError,ET.ParseError,TimeoutError,OSError,ValueError) as exc:
            failures.append(f"{source}: {type(exc).__name__}: {exc}")
    for failure in failures:print("Feed warning:",failure,file=sys.stderr)
    selected=choose(candidates)
    # Do not replace a good prior list with an incomplete result due to upstream outages.
    if len(selected)<TARGET:
        print(f"Insufficient eligible stories ({len(selected)}/{TARGET}); previous list retained.",file=sys.stderr)
        return 1
    try: old=json.loads(OUTPUT.read_text())
    except (FileNotFoundError,ValueError):old={}
    if old.get("articles")==selected:
        print("Selection unchanged; no new commit needed")
        return 0
    payload={"updated":now.date().isoformat(),"articles":selected}
    OUTPUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Updated {OUTPUT} with {len(selected)} linked stories")
    return 0

if __name__ == "__main__":raise SystemExit(main())
