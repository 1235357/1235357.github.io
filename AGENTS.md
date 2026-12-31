# Portfolio Contributor Contract (`1235357/1235357.github.io`)

This repository builds Tony Ye's public portfolio (`https://1235357.github.io/`), project case studies, interactive browser labs, and the Knowledge Universe linking into the 51 Engineering Notes (`1235357/agent-delivery-handbook`).

## 1. Synced Standalone Engineering Notes Contract

Every chapter linked from the Knowledge Universe or project case studies follows the standalone chapter contract enforced in [`1235357/agent-delivery-handbook/AGENTS.md`](https://github.com/1235357/agent-delivery-handbook/blob/main/AGENTS.md) and [`docs/STANDALONE-CHAPTER-CONTRACT.md`](https://github.com/1235357/agent-delivery-handbook/blob/main/docs/STANDALONE-CHAPTER-CONTRACT.md):

- Every Engineering Notes chapter (`1`..`51`) ships a validated `ChapterBrief` (`notes/chapter-context.json` checked by `chapter_domain.py`): plain-English system summary, concrete failure trigger, 3 to 4 annotated visual flow steps, 2 to 4 glossary definitions, and a 3-column engineering trade-off strip.
- Never write cryptic "riddle-bot" chapter leads, bare 3-word sequence pills, undefined insider error codes, em-dashes in briefs or chapter leads, AI filler clichés, or stale SVG release tags.
- Whenever a new `main` commit lands in `1235357/agent-delivery-handbook`, review the diff and pin the deployed commit SHA in `scripts/check-project-sources.py` (and refresh `showcase/sky-index.js` via `python refresh_sky.py <HANDBOOK_PATH>` whenever titles, leads, or shared diagrams change).

## 2. Sunlit-Paper Consistency Rules

- **Light-only palette:** Both the portfolio and Engineering Notes share the Sunlit Paper Klein default (`#fbfaf8` paper, `#002fa7` Klein blue, `#202734` ink, `#dfe2e4` hairline) and optional Forest Ink paper variant (`html[data-paper="forest"]`, synced via `localStorage['sunlit-paper-variant']`).
- **Forbidden tokens:** Never reintroduce dark mode (`prefers-color-scheme: dark`, `.night` classes, dark page backgrounds) or the retired warm beige `#f6f5f0` surface.
- **Honest attribution & sanitization:** Keep solo builds, team practicum projects, course prototypes, and synthetic benchmark demos clearly labeled. Never commit private client names, internal paths, or LAN addresses.

## 3. Verification Before Push

Run from the repository root:

```powershell
python -B scripts/check-project-sources.py
python -B -X utf8 -m unittest discover -p "test_*.py" -q
python build.py
```

Check `gh run list` or GitHub Pages build status after pushing to `origin/main` to confirm the live deployment is green.
