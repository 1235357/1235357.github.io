"""Compare public project revisions with the versions reviewed for the portfolio.

Run manually with GitHub CLI. A new revision asks for an editorial review.
No generated files, site content or reference commits are changed here.
"""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

# Only public sources. Preserve prior case links when an example leaves the map.
REVIEWED = {
    "1235357/agent-delivery-handbook": ("16d1312b2e", "51 notes, Qwen counterexample, WeFlow replay and updated report links"),
    "Spartina-Technology/agent-continue": ("273528d3dc", "v6.8.3 optional SSH reconnection, multi-site scheduling and responsive diagrams"),
    "1235357/weflow-harness": ("c1d4c72d63", "keyword batch experiment, article reading and role permissions"),
    "1235357/nvidia-financial-rag": ("f5b2e34", "annual facts and generated answers"),
    "1235357/zebra-public-site-archive": ("0036a4407f", "practicum reports, version selection and historical replay"),
    "1235357/zebra-techdocs-practicum": ("1fbbca5071", "Dec 27 census: 1,439 screened individually, 905 in scope"),
    "1235357/zebra-techdocs-research-harness": ("b49c4cd46e", "v1.2.0 source; check the Chrome Web Store listing separately"),
    "1235357/cs496-evidence-agent": ("55c6c1b", "Python checks and side panel snapshot"),
    "1235357/debate-engine": ("b08289d833", "reply counts, readable critiques and verdicts"),
    "1235357/Interactive-Visual-Scheduler-Simulator": ("4de45e882b", "CPU intervals and team credits"),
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
