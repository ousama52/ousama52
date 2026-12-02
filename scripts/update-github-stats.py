"""Render public-only statistics from the official GitHub REST API."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from xml.etree import ElementTree

API = "https://api.github.com"
USER = "ousama52"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
DARK, METAL, GREY, ICE = "#101318", "#242930", "#858F9D", "#E4EBF5"
CONTRIBUTIONS = {
    "PushEvent", "PullRequestEvent", "PullRequestReviewEvent", "IssuesEvent",
    "CommitCommentEvent", "ReleaseEvent", "CreateEvent",
}

def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "nexus-archive",
               "X-GitHub-Api-Version": "2022-11-28"}
    token = os.getenv("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(API + path, headers=headers), timeout=20) as response:
        return json.load(response), response.headers.get("Link", "")

def pages(path, maximum=10):
    rows = []
    for page in range(1, maximum + 1):
        data, links = get(f"{path}?per_page=100&page={page}")
        if not isinstance(data, list):
            raise ValueError("Expected a list from GitHub")
        rows.extend(data)
        if 'rel="next"' not in links:
            return rows
    if maximum == 10:
        raise ValueError("Repository pagination limit reached")
    return rows

def label(value, x, y, size=19, fill=ICE, align="start"):
    return f'<text x="{x}" y="{y}" fill="{fill}" text-anchor="{align}" font-size="{size}">{escape(str(value))}</text>'

def panel(title, description, height, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{height}" viewBox="0 0 800 {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>
<rect width="800" height="{height}" fill="{DARK}"/>
<path d="M33 12H767L788 33V{height-33}L767 {height-12}H33L12 {height-33}V33Z" fill="none" stroke="{GREY}"/>
<path d="M38 89H762" stroke="{GREY}" opacity=".55"/>
<g font-family="monospace">{label(title.upper(),38,65,31)}{body}</g></svg>
'''

def diagnostics(profile, repos, counts):
    stars = sum(repo["stargazers_count"] for repo in repos)
    languages = Counter(repo["language"] for repo in repos if repo["language"] and not repo["fork"])
    leaders = sorted(languages.items(), key=lambda item: (-item[1], item[0]))[:5]
    recent = sorted(repos, key=lambda repo: (repo["updated_at"], repo["name"]), reverse=True)[:4]
    metrics = [("PUBLIC REPOS", profile["public_repos"]), ("FOLLOWERS", profile["followers"]),
               ("STARS RECEIVED", stars), ("EVENTS / 84D", sum(counts.values()) if counts is not None else "N/A")]
    body = ""
    for i, (name, value) in enumerate(metrics):
        x = 37 + 184*i
        body += f'<rect x="{x}" y="112" width="173" height="90" fill="{METAL}"/>'
        body += label(value,x+12,157,32) + label(name,x+12,183,16)
    body += label("PRIMARY LANGUAGES",40,250,19) + label("RECENTLY UPDATED",393,250,19)
    for i, (language, count) in enumerate(leaders):
        y = 292 + 33*i
        body += label(language,40,y,17) + label(count,340,y,17,ICE,"end")
    for i, repo in enumerate(recent):
        y = 288 + 41*i
        name = repo["name"]
        body += label(name if len(name) <= 35 else name[:34]+"…",393,y,17)
        body += label(repo["updated_at"][:10]+" UTC",393,y+19,15,GREY)
    desc = ". ".join(f"{name}: {value}" for name,value in metrics)
    desc += ". Primary languages: " + ", ".join(f"{name} {count}" for name,count in leaders)
    desc += ". Recently updated: " + ", ".join(r["name"] for r in recent)
    return panel("System Diagnostics",desc,470,body)

def matrix(counts, today):
    if counts is None:
        return panel("Contribution Matrix","Public event data unavailable.",220,
                     label("PUBLIC EVENT DATA UNAVAILABLE",40,149,23))
    start = today - timedelta(days=83)
    shades = (METAL, GREY, ICE, ICE)
    body = '<style>@media (prefers-reduced-motion: reduce) { .sentinel { display:none } }</style>'
    body += label(f"{start.isoformat()}  →  {today.isoformat()} UTC",42,122,17,GREY)
    for i in range(84):
        day = start + timedelta(days=i)
        count = counts[day]
        x, y = 58+(i//7)*58, 153+(i%7)*23
        level = min(3,count)
        body += (f'<rect x="{x}" y="{y}" width="50" height="17" rx="2" fill="{shades[level]}" '
                 f'opacity="{.66 if level==2 else 1}"><title>{day}: {count} observed events</title></rect>')
    body += f'<circle class="sentinel" cx="58" cy="142" r="3" fill="{ICE}"><animate attributeName="cx" from="58" to="744" dur="18s" repeatCount="indefinite"/></circle>'
    for i, (x, text) in enumerate([(42,"0 OBSERVED"),(229,"1 EVENT"),(414,"2 EVENTS"),(599,"3+ EVENTS")]):
        body += f'<rect x="{x}" y="329" width="16" height="12" fill="{shades[i]}" opacity="{.66 if i==2 else 1}"/>'
        body += label(text,x+23,341,15)
    return panel("Contribution Matrix",f"{sum(counts.values())} public events observed in 84 UTC days.",369,body)

def save(name, svg, preserve=False):
    path = ASSETS / name
    if preserve and path.exists():
        try:
            ElementTree.parse(path)
            return
        except ElementTree.ParseError:
            pass
    ElementTree.fromstring(svg)
    if not path.exists() or path.read_text(encoding="utf-8") != svg:
        temp = path.with_suffix(".tmp")
        temp.write_text(svg,encoding="utf-8")
        temp.replace(path)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, help="Override the final UTC date")
    args = parser.parse_args()
    today = args.date or datetime.now(timezone.utc).date()
    try:
        profile, _ = get(f"/users/{USER}")
        repositories = pages(f"/users/{USER}/repos")
        repos = [r for r in repositories if r.get("visibility") == "public" and r.get("private") is False
                 and r["owner"]["login"].lower() == USER]
        owned_ids = {r["id"] for r in repos}
        events = pages(f"/users/{USER}/events/public",3)
        unique = {e["id"]: e for e in events if e.get("public") is True
                  and e["actor"]["login"].lower() == USER and e["repo"]["id"] in owned_ids
                  and e["type"] in CONTRIBUTIONS}
        days = [date.fromisoformat(e["created_at"][:10]) for e in unique.values()]
        counts = Counter(day for day in days if today-timedelta(days=83) <= day <= today)
        statistics = diagnostics(profile, repos, counts)
        contribution = matrix(counts, today)
    except (OSError, ValueError, KeyError) as error:
        reason = f"HTTP {error.code}" if isinstance(error, HTTPError) else type(error).__name__
        print(f"GitHub data unavailable ({reason}). Preserving existing assets.",file=sys.stderr)
        save("system-diagnostics.svg",panel("System Diagnostics","Public metrics unavailable.",220,
             label("PUBLIC METRICS UNAVAILABLE",40,149,23)),preserve=True)
        save("contribution-matrix.svg",matrix(None,today),preserve=True)
        return 1
    save("system-diagnostics.svg",statistics)
    save("contribution-matrix.svg",contribution)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
