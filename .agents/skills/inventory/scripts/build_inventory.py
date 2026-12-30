from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import TypedDict

_THIS = Path(__file__).resolve()
REPO_ROOT = _THIS.parents[4]
AGENTS_DIR = _THIS.parents[3]
SKILL_DIR = _THIS.parents[1]

sys.path.insert(0, str(AGENTS_DIR / "scripts"))
from batch import run_batch
from ghrepo import RepoInfo, has_ci, list_personal_repos, require_auth

CATEGORIES_FILE = SKILL_DIR / "categories.json"
WORKSPACE_FILE = SKILL_DIR / "workspace.json"
EXCLUDE_PREFIXES = ("saas",)

KEYWORD_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("Obsidian Plugins", ("obsidian",)),
    ("Browser Extensions", ("browser extension", "extention", "clanker-")),
    (
        "AI & Agents",
        ("llama", "llm", "mcp", "ollama", "stable diffusion", "roleplay", "clanker"),
    ),
    ("Docker & Self-Hosting", ("docker", "compose", "self-host", "selfhost")),
]


def guess_category(repo: RepoInfo) -> str:
    haystack = f"{repo.name} {repo.description}".lower()
    for category, keywords in KEYWORD_RULES:
        if any(keyword in haystack for keyword in keywords):
            return category
    if repo.language in {"Rust", "Shell", "QML", "Dockerfile"}:
        return "Linux Utils"
    return "Misc"


def load_categories() -> tuple[list[str], dict[str, str]]:
    if not CATEGORIES_FILE.exists():
        return [], {}
    data = json.loads(CATEGORIES_FILE.read_text())
    return list(data.get("order", [])), dict(data.get("assignments", {}))


def save_categories(order: list[str], assignments: dict[str, str]) -> None:
    payload = {"order": order, "assignments": dict(sorted(assignments.items()))}
    CATEGORIES_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


class Workspace(TypedDict):
    stacks: dict[str, str]
    arch: dict[str, str]


def fetch_ci_map(login: str, repos: list[RepoInfo], *, max_workers: int = 6) -> dict[str, str]:
    names = [r.name for r in repos]
    results = run_batch(names, lambda name: has_ci(login, name), max_workers=max_workers)
    return {r.repo: ("Yes" if r.value else "No") for r in results if r.ok}


def cell(value: str) -> str:
    return " ".join(value.splitlines()).replace("|", r"\|")


def render(
    login: str,
    order: list[str],
    grouped: dict[str, list[RepoInfo]],
    ci_map: dict[str, str],
    workspace: Workspace,
) -> str:
    lines = [
        "# Repository Inventory",
        "",
        "[Rust build and CI policy](just.md) · [AI assistance disclaimer](disclaimer.md)",
        "",
        f"Personal, non-fork, non-archived repositories owned by "
        f"[`{login}`](https://github.com/{login}).",
        "",
        "Regenerate this file with the `inventory` skill (`.agents/skills/inventory`) "
        "rather than editing it by hand.",
        "",
        "Arch Pkg indicates whether an Arch package recipe is recorded. "
        "Actions indicates workflow presence.",
        "",
        f"_Last generated: {date.today().isoformat()}_",
        "",
    ]
    for category in order:
        repos_in_category = grouped.get(category)
        if not repos_in_category:
            continue
        lines.append(f"## {category}")
        lines.append("")
        lines.append("| Name | Language / stack | Arch Pkg | Actions | Purpose |")
        lines.append("| --- | --- | --- | --- | --- |")
        for repo in sorted(repos_in_category, key=lambda r: r.name.lower()):
            stack = workspace["stacks"].get(repo.name, repo.language)
            fields = [
                f"[`{repo.name}`]({repo.url})",
                stack,
                "Yes" if repo.name in workspace["arch"] else "No",
                ci_map.get(repo.name, "Unknown"),
                repo.description or "—",
            ]
            lines.append("| " + " | ".join(map(cell, fields)) + " |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build(login: str, output: Path) -> list[str]:
    require_auth()
    repos = list_personal_repos(login, exclude_prefixes=EXCLUDE_PREFIXES)
    order, assignments = load_categories()

    newly_guessed: list[str] = []
    grouped: dict[str, list[RepoInfo]] = {}
    for repo in repos:
        category = assignments.get(repo.name)
        if category is None:
            category = guess_category(repo)
            assignments[repo.name] = category
            newly_guessed.append(f"{repo.name} -> {category}")
        grouped.setdefault(category, []).append(repo)

    for category in grouped:
        if category not in order:
            order.append(category)

    save_categories(order, assignments)
    ci_map = fetch_ci_map(login, repos)
    workspace: Workspace = json.loads(WORKSPACE_FILE.read_text())
    output.write_text(render(login, order, grouped, ci_map, workspace))
    return newly_guessed


def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate docs/README.md")
    parser.add_argument("--login", default="delfianto", help="GitHub login (default: delfianto)")
    parser.add_argument("--output", type=Path, default=REPO_ROOT / "docs" / "README.md")
    args = parser.parse_args()

    guesses = build(args.login, args.output)
    print(f"Wrote {args.output}")
    if guesses:
        print(f"New repos auto-categorized (review {CATEGORIES_FILE}):")
        for guess in guesses:
            print(f"  - {guess}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
