"""Compare public project revisions with the versions reviewed for the portfolio.

Run manually with GitHub CLI. A new revision asks for an editorial review.
No generated files, site content or reference commits are changed here.
"""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

# Only public sources. Team storefront work is scoped to our original viewer PRs.
REVIEWED = {
    "1235357/agent-delivery-handbook": ("b3139c0030", "note previews, redirects and sky data"),
    "Spartina-Technology/agent-continue": ("c8baa9f8a9", "v6.7.0 cross-browser scheduling, bridge checks and earlier scheduler diagrams"),
    "1235357/weflow-harness": ("24577b5", "permissions, keyword cutoff and the browser sample"),
    "1235357/nvidia-financial-rag": ("fd9bf42", "query responses and notebook examples"),
    "1235357/zebra-public-site-archive": ("ac6de23c60", "Dec 26 forum census, TechDocs page scan and curated cases"),
    "1235357/cs496-evidence-agent": ("55c6c1b", "Python checks and side panel snapshot"),
    "1235357/debate-engine": ("e39cc22", "web demo, job API and review export"),
    "1235357/Interactive-Visual-Scheduler-Simulator": ("679cd22", "scheduler demo and project links"),
}


def compare(repo):
    baseline, scope = REVIEWED[repo]
    result = subprocess.run(
        ["gh", "api", f"repos/{repo}/commits/main", "--jq", ".sha"],
        text=True, capture_output=True, timeout=30, check=False,
    )
    current = result.stdout.strip()
    if result.returncode or len(current) != 40:
        return 2, f"UNKNOWN  {repo}  Check GitHub CLI access."
    if current.startswith(baseline):
        return 0, f" MATCH   {repo}  {current[:10]}"
    url = f"https://github.com/{repo}/compare/{baseline}...{current}"
    return 1, f" REVIEW  {repo}  {scope}\n         {url}"


def main():
    status = 0
    try:
        with ThreadPoolExecutor(max_workers=3) as pool:
            for code, message in pool.map(compare, REVIEWED):
                print(message)
                status = max(status, code)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"GitHub CLI unavailable or timed out. {exc}", file=sys.stderr)
        return 2
    return status


if __name__ == "__main__":
    raise SystemExit(main())
