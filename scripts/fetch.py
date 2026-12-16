#!/usr/bin/env python3
"""Refresh data/stats.json from the GitHub GraphQL API (run by the daily workflow).

Needs GITHUB_TOKEN in the environment. Only public data is read.
"""
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
content = json.loads((ROOT / "data" / "content.json").read_text(encoding="utf-8"))
login = content["login"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        name
        primaryLanguage { name }
        defaultBranchRef { target { ... on Commit { abbreviatedOid } } }
      }
    }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
    headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=30) as r:
    res = json.load(r)
if "errors" in res:
    raise SystemExit(json.dumps(res["errors"], indent=2))

user = res["data"]["user"]
cal = user["contributionsCollection"]["contributionCalendar"]
repos = user["repositories"]
langs, heads = {}, {}
for n in repos["nodes"]:
    if n["primaryLanguage"]:
        langs[n["primaryLanguage"]["name"]] = langs.get(n["primaryLanguage"]["name"], 0) + 1
    if n["defaultBranchRef"]:
        heads[n["name"]] = n["defaultBranchRef"]["target"]["abbreviatedOid"][:7]

stats = {
    "updated": dt.date.today().isoformat(),
    "total": cal["totalContributions"],
    "repos": repos["totalCount"],
    "languages": langs,
    "heads": heads,
    "calendar": {d["date"]: d["contributionCount"]
                 for w in cal["weeks"] for d in w["contributionDays"] if d["contributionCount"]},
}
(ROOT / "data" / "stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
print(f'{stats["total"]} contributions, {stats["repos"]} repos')
