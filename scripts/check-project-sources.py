"""Compare public project revisions with the versions reviewed for the portfolio.

Run manually with GitHub CLI. A new revision asks for an editorial review.
No generated files, site content or reference commits are changed here.
"""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

# Only public sources. Preserve prior case links when an example leaves the map.
REVIEWED = {
    "Spartina-Technology/spartina-tech-preview": ("b3ecfba393", "bilingual advisor card and public portfolio return link"),
    "1235357/agent-delivery-handbook": ("2920d56993", "51 notes synced to V26 cinema/curator QA, 8-GPU mode switch, append-only DAG+FTS5 ledger, Agent Continue v6.8.6 and Email MCP"),
    "Spartina-Technology/agent-continue": ("17d6cfaec3", "v6.8.6 no-composer TDZ fix, zero-PII pre-write telemetry, live /ui locale sync, pre-write unknown guard, Gemini deadlock fix and final MCP rejection code after retry"),
    "1235357/weflow-harness": ("cc72b38016", "append-only DAG+FTS5 memory ledger, PreparedContext sanitizer, scoped memory, sample review, keyword search and access control"),
    "1235357/nvidia-financial-rag": ("d7f7333859", "same-row fiscal verification, annual facts and generated answers"),
    "1235357/zebra-public-site-archive": ("03f746a93d", "v1.2.2 extension packages, 0-dash 2-page PDF and 338 Git-blob checksums"),
    "1235357/zebra-techdocs-practicum": ("8b37e164f1", "v1.2.2 portal UX, 6 root patterns and 4 writer checklists, mobile PDF modal fix and unslop polish"),
    "1235357/zebra-techdocs-research-harness": ("fe727ea24f", "v1.2.2 source (226/226 tests); CWS v1.2.0 Published · v1.2.1 in review · v1.2.2 on GitHub Release"),
    "1235357/cs496-evidence-agent": ("bb5d08cfc4", "Kleene precondition gate diagram, Python checks and side panel snapshot"),
    "1235357/debate-engine": ("6cebffb61c", "quorum-vs-readable gate diagram, reply counts, readable critiques and verdicts"),
    "1235357/Interactive-Visual-Scheduler-Simulator": ("5886c2f597", "HEFT task placement, dispatch choice, mean wait comparison, CPU intervals and team credits"),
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
