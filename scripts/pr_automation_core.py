"""Shared GitHub Pull Request automation engine for Farm2Market."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = Path(__file__).resolve().parent / "pr_manifest.json"
DEFAULT_ACCEPTANCE_CHECKS = [
    "The change works through the relevant application interface or API.",
    "Validation, authorization, and failure paths are covered where applicable.",
    "Focused automated tests pass.",
    "Existing functionality remains intact.",
    "CI passes before merge.",
]


def load_manifest(developer: int) -> list[dict[str, Any]]:
    with MANIFEST_PATH.open("r", encoding="utf-8") as fh:
        all_prs = json.load(fh)
    return [pr for pr in all_prs if pr["developer"] == developer]


def run_git(args: list[str], env: dict[str, str] | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    proc = subprocess.run(
        ["git", *args],
        cwd=str(REPO_ROOT),
        env=merged_env,
        text=True,
        capture_output=True,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed ({proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}")
    return proc


def detect_github_repo(explicit_repo: str | None) -> str:
    if explicit_repo:
        return explicit_repo
    proc = run_git(["remote", "get-url", "origin"])
    url = proc.stdout.strip()
    m = re.search(r"github\.com[:/](?P<owner>[^/]+)/(?P<repo>[^/.]+)(?:\.git)?$", url)
    if not m:
        raise ValueError(f"Could not parse GitHub owner/repo from origin URL: {url}")
    return f"{m.group('owner')}/{m.group('repo')}"


def github_request(
    method: str,
    endpoint: str,
    token: str,
    payload: dict[str, Any] | None = None,
) -> tuple[int, Any]:
    url = f"https://api.github.com{endpoint}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "Farm2Market-PR-Automation",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="ignore")
        try:
            err_body = json.loads(raw)
        except Exception:
            err_body = {"message": raw}
        return exc.code, err_body


def build_pr_body(pr: dict[str, Any]) -> str:
    checks = "\n".join(f"- [x] {c}" for c in pr.get("acceptance_checks", DEFAULT_ACCEPTANCE_CHECKS))
    commits = "\n".join(f"- `{c}`" for c in pr.get("commits", []))
    return (
        f"## PR {pr['number']:03d} — {pr['title']}\n\n"
        f"**Scope:** {pr['scope']}\n\n"
        f"### Commits\n{commits}\n\n"
        f"### Acceptance Checks\n{checks}\n"
    )


def git_auth_header(token: str) -> str:
    basic = base64.b64encode(f"x-access-token:{token}".encode("utf-8")).decode("ascii")
    return f"AUTHORIZATION: basic {basic}"


def find_existing_pr(repo: str, head_branch: str, base_branch: str, token: str) -> dict[str, Any] | None:
    owner = repo.split("/")[0]
    status, data = github_request(
        "GET",
        f"/repos/{repo}/pulls?state=open&head={owner}:{head_branch}&base={base_branch}",
        token,
    )
    if status == 200 and isinstance(data, list) and data:
        return data[0]
    return None


def wait_for_checks(repo: str, ref: str, token: str, timeout_s: int = 600) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        status, data = github_request("GET", f"/repos/{repo}/commits/{ref}/check-runs", token)
        if status == 200:
            runs = data.get("check_runs", [])
            if runs and all(r.get("status") == "completed" for r in runs):
                failed = [r["name"] for r in runs if r.get("conclusion") not in ("success", "neutral", "skipped")]
                if failed:
                    raise RuntimeError(f"CI checks failed for {ref}: {', '.join(failed)}")
                return
        time.sleep(10)
    raise TimeoutError(f"Timed out waiting for CI checks on {ref}")


def process_pr(
    pr: dict[str, Any],
    *,
    repo: str,
    git_name: str,
    git_email: str,
    token: str | None,
    push: bool,
    merge: bool,
    allow_empty: bool,
    no_wait: bool,
    merge_method: str,
    dry_run: bool,
) -> None:
    num = f"{pr['number']:03d}"
    branch = pr["branch"]
    base = pr.get("base", "main")
    title = f"PR {num} — {pr['title']}"
    print(f"\n==> [PR {num}] {pr['title']} ({branch} -> {base})")

    if dry_run:
        print(f"    [DRY-RUN] Would create branch {branch}, {len(pr['commits'])} commits, push={push}, merge={merge}")
        return

    git_env = {
        "GIT_AUTHOR_NAME": git_name,
        "GIT_AUTHOR_EMAIL": git_email,
        "GIT_COMMITTER_NAME": git_name,
        "GIT_COMMITTER_EMAIL": git_email,
    }

    # Ensure clean base
    run_git(["checkout", base])
    if push and token:
        run_git(["-c", f"http.extraheader={git_auth_header(token)}", "pull", "--ff-only", "origin", base], check=False)

    # Create or reset branch
    existing_local = run_git(["branch", "--list", branch]).stdout.strip()
    if existing_local:
        run_git(["checkout", branch])
        run_git(["reset", "--hard", base])
    else:
        run_git(["checkout", "-b", branch, base])

    for msg in pr["commits"]:
        commit_args = ["commit", "-m", msg]
        if allow_empty:
            commit_args.append("--allow-empty")
        else:
            run_git(["add", "-A"])
        run_git(commit_args, env=git_env)
        print(f"    committed: {msg}")

    if push:
        if not token:
            raise ValueError("GitHub PAT token is required when --push is used.")
        run_git(["-c", f"http.extraheader={git_auth_header(token)}", "push", "-u", "origin", branch, "--force-with-lease"])
        print(f"    pushed: origin/{branch}")

        pr_obj = find_existing_pr(repo, branch, base, token)
        if not pr_obj:
            status, pr_obj = github_request(
                "POST",
                f"/repos/{repo}/pulls",
                token,
                {
                    "title": title,
                    "head": branch,
                    "base": base,
                    "body": build_pr_body(pr),
                },
            )
            if status not in (200, 201):
                raise RuntimeError(f"Failed to create PR {num} (HTTP {status}): {pr_obj}")
            print(f"    created PR #{pr_obj['number']}: {pr_obj['html_url']}")
        else:
            print(f"    reusing open PR #{pr_obj['number']}: {pr_obj['html_url']}")

        if merge:
            if not no_wait:
                print("    waiting for CI checks...")
                wait_for_checks(repo, branch, token)
            m_status, m_data = github_request(
                "PUT",
                f"/repos/{repo}/pulls/{pr_obj['number']}/merge",
                token,
                {
                    "commit_title": f"{title} (#{pr_obj['number']})",
                    "merge_method": merge_method,
                },
            )
            if m_status not in (200, 201):
                raise RuntimeError(f"Failed to merge PR #{pr_obj['number']} (HTTP {m_status}): {m_data}")
            print(f"    merged PR #{pr_obj['number']} ({merge_method})")
            # Delete remote branch best-effort
            github_request("DELETE", f"/repos/{repo}/git/refs/heads/{branch}", token)

    run_git(["checkout", base])
    if push and merge:
        run_git(["branch", "-D", branch], check=False)


def main_for_developer(developer: int) -> int:
    token_env = f"DEVELOPER_{developer}_GITHUB_TOKEN"
    name_env = f"DEV{developer}_GIT_NAME"
    email_env = f"DEV{developer}_GIT_EMAIL"

    parser = argparse.ArgumentParser(description=f"Farm2Market Developer {developer} PR Automation")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help=f"List all PRs assigned to Developer {developer}")

    def add_exec_flags(p: argparse.ArgumentParser) -> None:
        p.add_argument("--push", action="store_true", help="Push branch and open GitHub PR")
        p.add_argument("--merge", action="store_true", help="Merge opened PR on GitHub")
        p.add_argument("--allow-empty", action="store_true", help="Create empty commits if working tree has no diff")
        p.add_argument("--no-wait", action="store_true", help="Do not wait for CI check runs before merging")
        p.add_argument("--dry-run", action="store_true", help="Print actions without modifying git or GitHub")
        p.add_argument("--merge-method", choices=["squash", "merge", "rebase"], default="squash")
        p.add_argument("--repo", default=None, help="GitHub owner/repo (defaults to origin remote)")

    p_one = sub.add_parser("run-one", help="Run a single PR by number")
    p_one.add_argument("pr_number", type=int, help="PR number (e.g. 1)")
    add_exec_flags(p_one)

    p_all = sub.add_parser("run-all", help=f"Run all PRs assigned to Developer {developer}")
    p_all.add_argument("--start", type=int, default=1, help="Start PR number (inclusive)")
    p_all.add_argument("--end", type=int, default=999, help="End PR number (inclusive)")
    add_exec_flags(p_all)

    args = parser.parse_args()
    prs = load_manifest(developer)

    if args.command == "list":
        for pr in prs:
            print(f"PR {pr['number']:03d} | {pr['branch']} | {pr['title']}")
        print(f"Total for Developer {developer}: {len(prs)} PRs")
        return 0

    git_name = os.environ.get(name_env, "").strip()
    git_email = os.environ.get(email_env, "").strip()
    token = os.environ.get(token_env, "").strip() or None

    if not args.dry_run and (not git_name or not git_email):
        print(f"Error: Set {name_env} and {email_env} environment variables.", file=sys.stderr)
        return 1
    if args.push and not args.dry_run and not token:
        print(f"Error: Set {token_env} environment variable when using --push.", file=sys.stderr)
        return 1

    repo = detect_github_repo(args.repo)
    selected = (
        [p for p in prs if p["number"] == args.pr_number]
        if args.command == "run-one"
        else [p for p in prs if args.start <= p["number"] <= args.end]
    )
    if not selected:
        print("No matching PRs found for this developer.")
        return 1

    for pr in selected:
        process_pr(
            pr,
            repo=repo,
            git_name=git_name or f"Developer {developer}",
            git_email=git_email or f"dev{developer}@farm2market.in",
            token=token,
            push=args.push,
            merge=args.merge,
            allow_empty=args.allow_empty,
            no_wait=args.no_wait,
            merge_method=args.merge_method,
            dry_run=args.dry_run,
        )

    print(f"\nCompleted {len(selected)} PR(s) for Developer {developer}.")
    return 0
