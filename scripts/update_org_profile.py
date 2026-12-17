#!/usr/bin/env python3
"""Update Frostmas Studios org profile README with live contributors and milestones."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

ORG = os.environ.get("ORG_NAME", "Frostmas-Studios")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
README_PATH = Path(__file__).resolve().parent.parent / "profile" / "README.md"

IGNORED_REPOS = {".github", "mod-template"}


def api_get(path: str):
    url = f"https://api.github.com{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "frostmas-org-profile-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        if err.code in (204, 404):
            return None
        raise


def progress_bar(closed: int, total: int, width: int = 10) -> str:
    if total <= 0:
        return "[----------] 0%"
    pct = round((closed / total) * 100)
    filled = round((closed / total) * width)
    return f"[{'#' * filled}{'-' * (width - filled)}] {pct}%"


def build_milestones_section(repos: list[dict]) -> str:
    rows: list[str] = []
    for repo in repos:
        name = repo["name"]
        if name in IGNORED_REPOS or repo.get("archived"):
            continue
        milestones = api_get(f"/repos/{ORG}/{name}/milestones?state=open&per_page=10") or []
        latest_rel = api_get(f"/repos/{ORG}/{name}/releases/latest")
        rel_tag = f"`{latest_rel['tag_name']}`" if isinstance(latest_rel, dict) and latest_rel.get("tag_name") else "Unreleased"

        if milestones:
            for ms in milestones:
                open_cnt = int(ms.get("open_issues", 0))
                closed_cnt = int(ms.get("closed_issues", 0))
                total = open_cnt + closed_cnt
                bar = progress_bar(closed_cnt, total)
                ms_url = ms.get("html_url", repo["html_url"])
                rows.append(
                    f"| [**{name}**]({repo['html_url']}) | [{ms['title']}]({ms_url}) | `{bar}` ({closed_cnt}/{total}) | {rel_tag} |"
                )
        else:
            rows.append(
                f"| [**{name}**]({repo['html_url']}) | Active Development | In Progress | {rel_tag} |"
            )

    if not rows:
        return (
            "_Waiting for mod repository transfers (`Buildscape`, `Buildscape Field Notes`, `Frostmas`, `Firefly`). "
            "Once transferred, open GitHub Milestones and Releases will appear here automatically._"
        )

    header = "| Repository | Active Milestone | Progress | Latest Release |\n| :--- | :--- | :--- | :--- |"
    return header + "\n" + "\n".join(rows)


def build_contributors_section(repos: list[dict]) -> str:
    stats: dict[str, dict] = {}
    for repo in repos:
        name = repo["name"]
        if repo.get("archived"):
            continue
        contribs = api_get(f"/repos/{ORG}/{name}/contributors?per_page=50") or []
        for c in contribs:
            login = c.get("login", "")
            if not login or c.get("type") == "Bot" or login.endswith("[bot]"):
                continue
            entry = stats.setdefault(
                login,
                {
                    "login": login,
                    "avatar_url": c.get("avatar_url", ""),
                    "html_url": c.get("html_url", f"https://github.com/{login}"),
                    "contributions": 0,
                    "repos": set(),
                },
            )
            entry["contributions"] += int(c.get("contributions", 0))
            if name not in IGNORED_REPOS:
                entry["repos"].add(name)

    if not stats:
        return "_Contributor stats will populate automatically once repositories are transferred._"

    ordered = sorted(stats.values(), key=lambda x: (-x["contributions"], x["login"].lower()))
    cells: list[str] = []
    for item in ordered[:18]:
        repo_list = ", ".join(sorted(item["repos"])) if item["repos"] else "Org Infra"
        cells.append(
            f'<td align="center" width="160">'
            f'<a href="{item["html_url"]}">'
            f'<img src="{item["avatar_url"]}&s=72" width="64" alt="{item["login"]}" /><br />'
            f'<sub><b>{item["login"]}</b></sub>'
            f"</a><br />"
            f'<sub>{item["contributions"]} commits · {repo_list}</sub>'
            f"</td>"
        )

    rows_html: list[str] = []
    for i in range(0, len(cells), 4):
        rows_html.append("  <tr>\n    " + "\n    ".join(cells[i : i + 4]) + "\n  </tr>")
    return "<table>\n" + "\n".join(rows_html) + "\n</table>"


def replace_block(text: str, marker: str, replacement: str) -> str:
    pattern = re.compile(
        rf"(<!-- {re.escape(marker)}:START -->).*?(<!-- {re.escape(marker)}:END -->)",
        re.DOTALL,
    )
    if not pattern.search(text):
        raise ValueError(f"Missing marker <!-- {marker}:START/END --> in {README_PATH}")
    return pattern.sub(rf"\1\n{replacement}\n\2", text)


def main() -> None:
    repos = api_get(f"/orgs/{ORG}/repos?type=public&per_page=100") or []
    repos = sorted(repos, key=lambda r: r["name"].lower())

    milestones_md = build_milestones_section(repos)
    contributors_md = build_contributors_section(repos)

    original = README_PATH.read_text(encoding="utf-8")
    updated = replace_block(original, "MILESTONES", milestones_md)
    updated = replace_block(updated, "CONTRIBUTORS", contributors_md)

    if updated != original:
        README_PATH.write_text(updated, encoding="utf-8")
        print("Updated profile/README.md")
    else:
        print("No changes to profile/README.md")


if __name__ == "__main__":
    main()
