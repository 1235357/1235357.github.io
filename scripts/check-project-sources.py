"""Compare public project revisions with the versions reviewed for the portfolio.

Run manually with GitHub CLI. A new revision asks for an editorial review.
No generated files, site content or reference commits are changed here.
"""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

# Only public sources. Preserve prior case links when an example leaves the map.
REVIEWED = {
    "1235357/agent-delivery-handbook": ("08a6545549", "51 notes, Qwen counterexample, WeFlow replay and updated report links"),
    "Spartina-Technology/agent-continue": ("8a987e4005", "v6.8.3 optional SSH reconnection, multi-site scheduling and responsive diagrams"),
    "1235357/weflow-harness": ("fd01fb90f5", "operator guards, keyword batch experiment, article reading and role permissions"),
    "1235357/nvidia-financial-rag": ("d7f7333859", "same-row fiscal verification, annual facts and generated answers"),
    "1235357/zebra-public-site-archive": ("2a4c8a4481", "practicum reports, visual decision strips, client de-branding and v1.2.0 checksums"),
    "1235357/zebra-techdocs-practicum": ("71033a9fd0", "Dec 27 census, table-row intake, Step-5 speed, Copy Reply fix & refreshed gallery"),
    "1235357/zebra-techdocs-research-harness": ("a38039dae7", "v1.2.0 source (219/219 tests); check the Chrome Web Store listing separately"),
    "1235357/cs496-evidence-agent": ("bb5d08cfc4", "Kleene precondition gate diagram, Python checks and side panel snapshot"),
    "1235357/debate-engine": ("cb19f76c91", "quorum-vs-readable gate diagram, reply counts, readable critiques and verdicts"),
    "1235357/Interactive-Visual-Scheduler-Simulator": ("82ad2dce06", "dispatch contrast diagram, CPU intervals and team credits"),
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
