"""Keep the line of open source projects in README.md up to date.

It names the projects that merged a pull request, newest first.
"""
import json
import os
import urllib.parse
import urllib.request

USER = "Aeriss99"
START = "<!-- contributions:start -->\n"
END = "<!-- contributions:end -->"
LIMIT = 6
# Names that read better than the repository name.
NAMES = {"PrismJS/prism": "Prism", "gomarkdown/markdown": "gomarkdown"}


def merged_pull_requests():
    query = f"type:pr is:merged is:public author:{USER} -user:{USER}"
    params = urllib.parse.urlencode({"q": query, "sort": "created", "order": "desc", "per_page": 100})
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


def project_line(items):
    newest_first = sorted(items, key=lambda item: item["pull_request"]["merged_at"], reverse=True)
    repos = list(dict.fromkeys(item["repository_url"].split("/repos/")[1] for item in newest_first))
    return " ·\n".join(
        f'<a href="https://github.com/{repo}/commits?author={USER}">{NAMES.get(repo, repo.split("/")[1])}</a>'
        for repo in repos[:LIMIT]
    )


def update(readme, items):
    before, rest = readme.split(START)
    after = rest.split(END)[1]
    return before + START + project_line(items) + "\n" + END + after


if __name__ == "__main__":
    with open("README.md", encoding="utf-8") as file:
        current = file.read()
    items = merged_pull_requests()
    if not items:
        raise SystemExit("No merged pull requests found, leaving README.md as it is")
    updated = update(current, items)
    if updated != current:
        with open("README.md", "w", encoding="utf-8") as file:
            file.write(updated)
