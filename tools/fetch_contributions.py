"""Fetch 52-week GitHub contribution calendar via GraphQL API into data/contrib.json."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

from svg_common import DATA_DIR, load_profile

GRAPHQL_URL = "https://api.github.com/graphql"
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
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


def main() -> int:
    profile = load_profile()
    username = profile.get("github_username", "")
    if not username:
        print("Skipping fetch: github_username is not set in data/profile.json.", file=sys.stderr)
        return 0

    token = os.environ.get("GH_TOKEN", "").strip()
    if not token:
        print("Skipping fetch: GH_TOKEN environment variable is not set.", file=sys.stderr)
        return 0

    payload = json.dumps({"query": QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "wizardcoder2005-scope-fetcher",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        print(f"GitHub API HTTP error {exc.code}: {exc.reason}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Network error contacting GitHub API: {exc.reason}", file=sys.stderr)
        return 1

    if "errors" in body:
        print(f"GraphQL errors: {body['errors']}", file=sys.stderr)
        return 1

    cal = (
        body.get("data", {})
        .get("user", {})
        .get("contributionsCollection", {})
        .get("contributionCalendar")
    )
    if not cal:
        print("Unexpected GraphQL response structure.", file=sys.stderr)
        return 1

    weeks_out = []
    for w in cal.get("weeks", [])[-52:]:
        days_out = [
            {"date": d["date"], "count": int(d["contributionCount"])}
            for d in w.get("contributionDays", [])
        ]
        weeks_out.append({"days": days_out})

    out_data = {
        "is_sample": False,
        "total": int(cal.get("totalContributions", 0)),
        "weeks": weeks_out,
    }
    out_path = DATA_DIR / "contrib.json"
    out_path.write_text(json.dumps(out_data, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} ({out_data['total']} total contributions)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
