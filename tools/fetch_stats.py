"""Fetch real GitHub stats & contribution streak for data/stats.json.

Uses GitHub GraphQL API when GH_TOKEN is set (e.g. in GitHub Actions), and falls
back to GitHub's public REST API + public contributions calendar when run locally
without a token so real original profile data is always used.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request

from svg_common import DATA_DIR, load_profile

GRAPHQL_URL = "https://api.github.com/graphql"
GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        stargazerCount
      }
    }
    pullRequests(first: 1) {
      totalCount
    }
    issues(first: 1) {
      totalCount
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def _compute_streaks(days: list[tuple[str, int]]) -> tuple[int, int]:
    """Compute (current_streak, longest_streak) from chronological (date, count) list."""
    longest = 0
    cur = 0
    for _, cnt in days:
        if cnt > 0:
            cur += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0

    # Current streak: count backwards from today (or yesterday if today has 0 so far)
    current_streak = 0
    if days:
        idx = len(days) - 1
        if days[idx][1] == 0 and idx > 0:
            idx -= 1
        while idx >= 0 and days[idx][1] > 0:
            current_streak += 1
            idx -= 1
    return current_streak, longest


def _fetch_graphql(username: str, token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "wizardcoder2005-serial-monitor",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL errors: {body['errors']}")
    user = body["data"]["user"]
    stars = sum(int(n["stargazerCount"]) for n in user["repositories"]["nodes"])
    repos = int(user["repositories"]["totalCount"])
    prs = int(user["pullRequests"]["totalCount"])
    issues = int(user["issues"]["totalCount"])
    cc = user["contributionsCollection"]
    commits = int(cc["totalCommitContributions"]) + int(cc["restrictedContributionsCount"])
    cal = cc["contributionCalendar"]
    total_contrib = int(cal["totalContributions"])
    days: list[tuple[str, int]] = []
    for w in cal["weeks"]:
        for d in w["contributionDays"]:
            days.append((d["date"], int(d["contributionCount"])))
    cur_s, long_s = _compute_streaks(days)
    return {
        "username": username,
        "stars": stars,
        "commits": commits,
        "prs": prs,
        "issues": issues,
        "repos": repos,
        "total_contributions": total_contrib,
        "current_streak": cur_s,
        "longest_streak": long_s,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def _get_json(url: str, token: str = "") -> dict | list:
    headers = {"User-Agent": "wizardcoder2005-serial-monitor"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_public(username: str, token: str = "") -> dict:
    repos_list = _get_json(f"https://api.github.com/users/{username}/repos?per_page=100&type=owner", token=token)
    own_repos = [r for r in repos_list if not r.get("fork")]
    stars = sum(int(r.get("stargazers_count", 0)) for r in own_repos)
    repos = len(own_repos)

    prs_data = _get_json(f"https://api.github.com/search/issues?q=author:{username}+type:pr&per_page=1", token=token)
    prs = int(prs_data.get("total_count", 0))

    issues_data = _get_json(f"https://api.github.com/search/issues?q=author:{username}+type:issue&per_page=1", token=token)
    issues = int(issues_data.get("total_count", 0))

    # Parse public GitHub contributions calendar HTML
    req = urllib.request.Request(
        f"https://github.com/users/{username}/contributions",
        headers={"User-Agent": "wizardcoder2005-serial-monitor"},
    )
    html_text = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")

    m_total = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html_text, re.I)
    total_contrib = int(m_total.group(1).replace(",", "")) if m_total else 0

    # Extract data-date="YYYY-MM-DD" and tooltip count ("No contributions" or "N contributions")
    # Tooltips follow <td ... data-date="YYYY-MM-DD" id="contribution-day-component-...">
    day_pairs: list[tuple[str, int]] = []
    cells = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"', html_text)
    for dt, cid in cells:
        tip_m = re.search(rf'for="{re.escape(cid)}"[^>]*>([^<]+)<', html_text)
        cnt = 0
        if tip_m:
            t_txt = tip_m.group(1)
            n_m = re.search(r"^(\d+)\s+contribution", t_txt.strip())
            if n_m:
                cnt = int(n_m.group(1))
        day_pairs.append((dt, cnt))

    day_pairs.sort(key=lambda x: x[0])
    if total_contrib == 0 and day_pairs:
        total_contrib = sum(c for _, c in day_pairs)

    cur_s, long_s = _compute_streaks(day_pairs)
    return {
        "username": username,
        "stars": stars,
        "commits": total_contrib,
        "prs": prs,
        "issues": issues,
        "repos": repos,
        "total_contributions": total_contrib,
        "current_streak": cur_s,
        "longest_streak": long_s,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    profile = load_profile()
    username = profile.get("github_username", "")
    if not username:
        print("Error: github_username not set in data/profile.json", file=sys.stderr)
        return 1

    profile_token = os.environ.get("PROFILE_TOKEN", "").strip()
    gh_token = os.environ.get("GH_TOKEN", "").strip()
    rest_token = os.environ.get("GITHUB_REST_TOKEN", "").strip()
    api_token = profile_token or gh_token
    try:
        if api_token:
            stats = _fetch_graphql(username, api_token)
        else:
            stats = _fetch_public(username, token=rest_token)
    except (urllib.error.URLError, RuntimeError, KeyError) as exc:
        print(f"Failed to fetch stats: {exc}", file=sys.stderr)
        return 1

    out_path = DATA_DIR / "stats.json"
    out_path.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}: {stats}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
