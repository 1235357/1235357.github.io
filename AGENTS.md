# Portfolio Contributor Contract (`1235357/1235357.github.io`)

This repository builds Tony Ye's public portfolio (`https://1235357.github.io/`), project case studies, interactive browser labs, and the Knowledge Universe linking into the 51 Engineering Notes (`1235357/agent-delivery-handbook`).

## 1. Identity & Employment Boundary Contract (P0)

Paid internships and employment MUST NEVER be conflated with open-source or GitHub organization projects. This is a strict honesty contract for recruiters, US OPT compliance, and background checks:

- **Paid Internship / Employment (ONLY):** `Artisk Inc.` (`Summer 2026 · Software Engineering Intern`).
- **Open-Source & GitHub Organization Projects (NOT Employment):** `Spartina Studio`, `Agent Continue`, `WeFlow-Harness`, `Universal Email MCP`, and `Heterogeneous Systems` are project contributions. Check repository owner, license and visibility separately. Studio has a public product and private source. WeFlow-Harness is a personal public repository with selected examples from a private deployment. NEVER list them under an employment heading or beside paid internships without an unmistakable structural boundary.
- **Typed Domain Enforcement (`visual_resume.py`):** Every entry in `<section id="background">` is modeled by `BackgroundEntry(kind: Literal["internship", "education", "org_project"])` and partitioned by `partition_background_entries()`:
  - `[data-background-group="internship-education"]` (`Internship & education`) holds ONLY `Artisk Inc.` and university education (`Northwestern University`, `Wenzhou-Kean University`).
  - `[data-background-group="org-projects"]` (`Open-source & GitHub organization projects`) explicitly states that `Spartina-Technology` projects are GitHub organization projects separate from employment.
- **Role Metadata & Forensic PR Attribution:**
  - Every `Spartina-Technology` project role label across `resume_case_studies.py`, `project_pages.py`, `portfolio.json`, and `visual_resume.py` MUST state **`GitHub organization project`** (or `GitHub org project`) and never imply paid employment.
  - Never claim open/unmerged PRs as live shipped code. On `Spartina-Technology/wallmock-storefront`, always distinguish self-authored merged PRs (`#97`, `#109–#110`), commits contributed into merged PRs opened by Yingda Yu (`#98–#99`), and **open PR `#170` (not yet merged)**.
- **Automated Gate:** `test_identity_boundaries.py` verifies all domain, HTML, and `portfolio.json` boundary invariants on every test run and CI build.

## 2. Synced Standalone Engineering Notes Contract

Every chapter linked from the Knowledge Universe or project case studies follows the standalone chapter contract enforced in [`1235357/agent-delivery-handbook/AGENTS.md`](https://github.com/1235357/agent-delivery-handbook/blob/main/AGENTS.md) and [`docs/STANDALONE-CHAPTER-CONTRACT.md`](https://github.com/1235357/agent-delivery-handbook/blob/main/docs/STANDALONE-CHAPTER-CONTRACT.md):

- Every Engineering Notes chapter (`1`..`51`) ships a validated `ChapterBrief` (`notes/chapter-context.json` checked by `chapter_domain.py`): plain-English system summary, concrete failure trigger, 3 to 4 annotated visual flow steps, 2 to 4 glossary definitions, and a 3-column engineering trade-off strip.
- Never write cryptic "riddle-bot" chapter leads, bare 3-word sequence pills, undefined insider error codes, em-dashes in briefs or chapter leads, AI filler clichés, or stale SVG release tags.
- Whenever a new `main` commit lands in `1235357/agent-delivery-handbook`, review the diff and pin the deployed commit SHA in `scripts/check-project-sources.py` (and refresh `showcase/sky-index.js` via `python refresh_sky.py <HANDBOOK_PATH>` whenever titles, leads, or shared diagrams change).

## 3. Sunlit-Paper Consistency Rules

- **Light-only palette:** Both the portfolio and Engineering Notes share the Sunlit Paper Klein default (`#fbfaf8` paper, `#002fa7` Klein blue, `#202734` ink, `#dfe2e4` hairline) and optional Forest Ink paper variant (`html[data-paper="forest"]`, synced via `localStorage['sunlit-paper-variant']`).
- **Forbidden tokens:** Never reintroduce dark mode (`prefers-color-scheme: dark`, `.night` classes, dark page backgrounds) or the retired warm beige `#f6f5f0` surface.
- **Honest attribution & sanitization:** Keep solo builds, team practicum projects, course prototypes, and synthetic benchmark demos clearly labeled. Never commit private client names, internal paths, or LAN addresses.

## 4. Verification Before Push

Run from the repository root:

```powershell
python -B scripts/check-project-sources.py
python -B -X utf8 -m unittest discover -p "test_*.py" -q
python build.py
```

Check `gh run list` or GitHub Pages build status after pushing to `origin/main` to confirm the live deployment is green.

## Product stories and interactive diagrams

The portfolio gives a hiring reader 30 to 90 seconds to see a product, change one condition and locate my contribution. Keep the product journey visible. Label a sketch, a recorded example and a proposal separately. Link to the Engineering Note for the full reasoning. Check both paper themes and keyboard access at desktop and phone widths. Compare the starting and changed states, then return to the start.

Keep a component map close to the product example. Label the data each part handles. A reader should be able to inspect a decision, then follow it into the corresponding sequence in Engineering Notes. Preserve links in both directions and the contribution boundary.

When a result looks plausible, show the original next to the changed input. Keep the value and the object it belongs to visible together. Link the specific outcome to the matching decision in the note. Check the initial state, one change and the return path on a phone as well as on desktop.

For file access, put the test file, reply and Windows log next to each other. Keep the answer fixed while the log changes. Link directly to Note 21 at #read-receipt. Check the rendered paths and the keyboard return on a phone-sized screen.
