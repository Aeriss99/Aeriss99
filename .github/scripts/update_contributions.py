"""Add newly merged pull requests to the contribution list in README.md.

Lines that are already there are never changed, so descriptions can be edited by hand.
"""
import json
import os
import re
import urllib.parse
import urllib.request

USER = "Aeriss99"
START = "<!-- contributions:start -->\n"
END = "<!-- contributions:end -->"
BADGE = "![merged](https://img.shields.io/badge/merged-8250df)"


def merged_pull_requests():
    query = f"type:pr is:merged is:public author:{USER} -user:{USER}"
    params = urllib.parse.urlencode({"q": query, "sort": "created", "order": "asc", "per_page": 100})
    request = urllib.request.Request(
        f"https://api.github.com/search/issues?{params}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": USER},
    )
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result["incomplete_results"]:
        raise SystemExit("GitHub returned incomplete results, try again later")
    return result["items"]


def entry(item):
    repo_url = item["html_url"].split("/pull/")[0]
    name = repo_url.rsplit("/", 1)[1]
    title = re.sub(r"([\\`*_\[\]<>&#|~])", r"\\\1", " ".join(item["title"].split()))
    return (
        f"- **[{name}]({repo_url})** · [Pull request #{item['number']}]({item['html_url']}) {BADGE}<br>\n"
        f"  {title}\n"
    )


def update(readme, items):
    before, rest = readme.split(START)
    listed, after = rest.split(END)
    for item in items:
        if f"({item['html_url']})" not in listed:
            listed = entry(item) + listed
    return before + START + listed + END + after


if __name__ == "__main__":
    with open("README.md", encoding="utf-8") as file:
        current = file.read()
    updated = update(current, merged_pull_requests())
    if updated != current:
        with open("README.md", "w", encoding="utf-8") as file:
            file.write(updated)
