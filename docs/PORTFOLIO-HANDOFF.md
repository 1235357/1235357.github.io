# Editing the portfolio and engineering notes

## December 26 · AI agents

The first three routes show how an agent runs a command, chooses material the reader can use and checks a tool result. Financial RAG, DebateEngine and Forge × Zebra complete the selection. Keep links from older résumés, including Studio and OSEF. Keep the 51 chapters in the reader even when a chapter is outside the current map.

Follow a selected condition into the case, refresh, then use Back. Check that a new visit starts with the default. Agent Continue keeps its local echo at `#case-state-2`. The SSH timeout is `#case-state-3`. After `python build.py --public`, run `node scripts/check-demo-state.cjs` with jsdom on the Node search path. It checks thirteen routes through the four examples, including the review lab on its own site.

Change a project in the source data, its demonstration and its diagrams together. Run `node scripts/check-sky-dynamics.cjs` and `node scripts/check-sky-projection.cjs`. Check both triple-star paths, reduced motion, selection, wheel zoom, keyboard focus and exit from full screen on a phone. The three stars interact through gravity. The project paths and note markers illustrate relationships.

After a notebook edit, rerun the independent value checks and try a question outside the sample. Edit the initial question, then select a period by hand and edit it again. Only the filter chosen by the reader should remain. The earlier entries below describe past releases.

## December 24 · What a visitor could verify

The home page opens with one interrupted command. Its three short links lead to different actions, including checking a source and turning a phone case. If the interactive map cannot start, readers can still open those projects and the book.

Five chapter openings were edited together in [the handbook](https://github.com/1235357/agent-delivery-handbook/commit/b3139c003012266998a1263d01fba57e08c389bd). The first chapter follows a revenue figure to its column heading. The next four changes cover a missing public price, a warning dropped from a review, contradictory scanner instructions and a green status light after a reboot. Six diagrams and their editable files were aligned with these explanations. The earlier count below describes a different review of the legacy articles.

The 54 developer posts informed the Forge team’s questions. Its nine documentation findings came from a separate review. Keep those groups distinct in profiles, captions, résumés and presentations.

## Interactive orbits

Open [the project map](https://1235357.github.io/#universe). The three stars group the work by theme. The homepage also has direct links to six featured projects. Keep all 16 case URLs, including the historical destination outside the active map.

After editing the book, run `python network.py` in the handbook and `python refresh_sky.py PATH_TO_HANDBOOK` here. Review `showcase/sky-index.js` and `showcase/universe-graph.js` together. Check links, keyboard access, zoom, reduced motion and the two side panels.

A recruiter can land halfway down a case study from a résumé. A student can arrive from search without access to the software. Show each reader the problem, the author’s contribution and a way to check the result.

## December 22 · Two independent releases

[Design](visual-resume/design.md) · [Cold read](visual-resume/audit.md) · [Book](https://github.com/1235357/agent-delivery-handbook/tree/main/notes)

1. Edit the six featured entries in visual_resume.py. Replace the weakest example for a particular skill when a more convincing project is ready. Keep historical case URLs, paper exhibits and anchors. Keep team and individual work distinguishable.
2. Publish chapters from the handbook, run its network.py and check.py, then verify the destination before changing a portfolio link. Preserve publication filenames. No private imports, training prompts or quiz widgets. The separate lab can be explored on its own.
3. Run python build.py for the composed local edition, python -m unittest discover and the lab tests. The release workflow builds with --public, checks the artifact, then publishes. Calling build.render_site directly only renders the underlying compatibility layer.
4. Review desktop, narrow screens, Back and Forward, focus and each state. Keep source scenes beside their exported SVGs. The portfolio loads no drawing editor. The detailed figures and paper originals retain their own formats.

Previous entries describe earlier releases. This section supersedes old publishing directions.

## December 21 - 33 of 51 articles reviewed

[LLaVA-GI 1](../project_blogs/blog-llava-gi.md) uses both dataset.json files and validation/answer1.jsonl at a856fa5. Python returned 322 19 0 and 1 16. The remaining 306 rows are a count, not a rescored model. Keep the distinction between matching an ID and matching pixels.

## December 21 - 32 of 51 articles reviewed

[LLaVA-GI 2](../project_blogs/blog-llava-gi-02-question-through-inference.md) separates executable lookup from missing question input at a856fa5. The Python echo demo matches all four printed lines. Empty input is deliberate in the demo only. When measuring AI usage, count requests at the receiving end and check outcomes separately. Next, compare the image split in chapter 1.

## December 21 - 31 of 51 articles reviewed

[ReviewReceipt 1](../project_blogs/blog-reviewreceipt-blind.md) uses a fictional January start with a summer extension. When testing summaries, change only the required start month and check whether the recommendation changes for a June applicant. Keep the source sentence beside the verdict. The JS illustration reproduces order mapping at b123d67. It does not run the room server.

## December 21 - 30 of 51 articles reviewed

[ReviewReceipt 2](../project_blogs/blog-reviewreceipt-02-no-winner.md) runs reviewOutcome at b123d67 with four invented vote pairs on Node 24. The snippet supplies mapped IDs. It tests the decision function, not the server mapping. One vote and an abstention produce disagreement even though nobody chose the other draft.

## December 21 - Why a balanced total can hide a posting error

A [Fanatics accounting internship](https://job-boards.greenhouse.io/fanaticscollectibles/jobs/4507797009) combines sales extraction with month-end reconciliation. Try this after the repeated-file exercise below. This fictional store sells through two channels. Each receipt has one line. Both systems report $150. Would you close the month?

| Receipt | Store | Ledger |
|---|---:|---:|
| Web 17 | $80 | $70 |
| Retail 17 | $70 | $80 |

The two differences cancel. Even comparing totals by receipt number misses the error because each channel issues its own receipt 17. Ask whoever runs the store how they identify a sale before writing the join.

Run this with Python 3. Amounts are integer cents. The query groups each side before comparing them, so a second posting cannot multiply the rows on the other side.

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE entries(side TEXT, channel TEXT, receipt TEXT, cents INTEGER)")
db.executemany("INSERT INTO entries VALUES(?,?,?,?)", [
    ("store", "web", "17", 8000), ("store", "retail", "17", 7000),
    ("ledger", "web", "17", 7000), ("ledger", "retail", "17", 8000),
])

def exceptions():
    return db.execute("""
        SELECT channel, receipt,
               SUM(CASE WHEN side='ledger' THEN cents ELSE -cents END) AS delta,
               SUM(side='store') AS sales, SUM(side='ledger') AS postings
        FROM entries GROUP BY channel, receipt
        HAVING delta <> 0 OR sales <> 1 OR postings <> 1
        ORDER BY channel, receipt
    """).fetchall()

print(exceptions())
db.executemany("UPDATE entries SET cents=? WHERE side='ledger' AND channel=? AND receipt='17'",
               [(8000, "web"), (7000, "retail")])
assert exceptions() == []
db.execute("INSERT INTO entries VALUES('ledger','web','17',0)")
print(exceptions())
```

The first run shows retail over by 1,000 cents and web short by 1,000. The update swaps the two amounts for this fixture only. In a real close, ask for the source receipts before correcting anything. The final run returns `[('web', '17', 0, 1, 2)]`. The amount now matches, but one sale has two postings.

**Interview follow-up.** What if split payments are allowed? Ask for the payment identifiers and reconcile at that level before treating a second posting as an error. An assistant can collect the source records and explain the difference. Leave the decision to post a correction with the accountant.

## December 21 - 29 of 51 articles reviewed

[DebateEngine 1](../project_blogs/blog-debate-engine.md) now calls compute_cis and consensus_to_sarif at 6c3122f. Local output was 0.5, 1.0, [], ['warning']. The revisions and judge record are fixtures. The two-request test is a proposed exercise. Keep the existing URL and anchors.

## December 21 - 28 of 51 articles reviewed

[DebateEngine 2](../project_blogs/blog-debate-engine-02-quorum-and-partial-review.md) uses the actual v0.2.0 counter with simulated calls. A malformed reply counts even when the parser returns no comment. The overnight shift is an exercise. Only the counter runs in the snippet.

A [product builder role](https://boards.greenhouse.io/opensesame/jobs/8313424) asks for examples and what changed in the builder’s thinking. Try the annual report demo with a reader. Ask them to verify a year without prompting them to look at the column heading. Record where they get stuck before changing the interface. This is a proposed usability test.

## December 21 - 27 of 51 articles reviewed

[Zebra 1](../project_blogs/blog-zebra-techdocs.md) asks which problem a writer can verify without hearing back from the developer. The 54 forum posts and nine examples came from separate reviews. Never calculate a defect rate from those counts. The support pilot remains a proposal.

## December 21 - 26 of 51 articles reviewed

[Zebra 2](../project_blogs/blog-zebra-02-versioned-triage.md) now asks whether a capture setting must survive a profile switch. The exercise sends a listed field with unconfirmed patch support to the release notes. Keep the example separate from the practicum deliverables.

### Would an order assistant save anyone time?

A [Riddell internship](https://riddell.rec.pro.ukg.net/RID1500RIDD/JobBoard/3b55870f-22d3-4912-8882-1f10958c70f8/OpportunityDetail?opportunityId=b0a3617a-6af0-4898-9df1-891b07f24081) asks an intern to measure hours saved in a pilot. Try these invented numbers in the handbook.

A clerk spends six minutes on each of 100 order exceptions. With assistance, 80 cases take two minutes of review each and 20 take nine minutes each including correction. The team also spends 40 minutes maintaining the workflow. That leaves 600 − 160 − 180 − 40 = 220 minutes saved, or 3 hours 40 minutes.

What if 52 cases need correction? Now 48 × 2 + 52 × 9 + 40 = 604 minutes. The team loses four minutes. In a pilot, match case difficulty and track reopened orders and wrong shipments alongside time. Keep this arithmetic out of personal performance claims.

## December 21 - Turn a merchant question into an agent test

A [retail agent role](https://shopline.applytojob.com/apply/Ujgi4rGMS1/AI-Skill-Agent-Skill-Builder-Intern) asks for written decision rules, realistic merchant questions and checks against actual tool behavior. Use the following invented exercise in the learning handbook. Keep it out of the portfolio until there is a working implementation.

A merchant asks, "Can I promise five units of SKU A today?" Ask the operations lead which stock counts as available, how reservations work and how long a stock reading stays valid. For this exercise only, subtract reservations from on-hand stock and reject readings older than ten minutes.

| Tool response | Expected behavior |
| --- | --- |
| 8 on hand, 3 reserved, age 2 minutes | Show 5 available as of the reading. Do not place an order. |
| Same counts, age 11 minutes | Ask for a refresh before quoting stock. |
| 8 on hand, reservations absent | Explain what is missing. Do not assume zero. |
| Timeout | Report that stock could not be checked. Do not say sold out. |

Test both the answer and the tool log. A correct number paired with an unauthorized reservation fails. Repeat with the same SKU in a different channel and check which channel the agent queried.

## December 21 - 25 of 51 articles reviewed

[Zebra 3](../project_blogs/blog-zebra-03-rank-the-right-faq.md) follows one developer through a ranking regression. The stored lists stop at three. Use MRR@3 with zero for a miss. The timeout and empty list are teaching cases. Only the evaluator knows which page was expected.

## December 21 - A forecast exercise for the next dashboard lesson

Can a forecast look more accurate just because someone refreshed a dashboard? Try this fictional example. On Monday a planner predicts 100 arrivals for Friday. On Thursday the planner revises the forecast to 118. Friday ends with 120 arrivals. A dashboard that keeps only the latest revision shows an absolute error of 2. The team that scheduled staff on Monday faced an error of 20.

Ask the planner when the staffing decision became final. Store the target date and time each revision became available. For each decision, select the last revision available by that cutoff. Show its timestamp next to the forecast and actual count. Leave the comparison empty if no forecast was available.

For a regression test, add Thursday's revision after scoring Monday. Monday's error must stay at 20. Connect this exercise to [the NewsPulse cutoff example](../project_blogs/blog-newspulse-cs310.md). Keep it labeled as a practice problem.

## December 21 - 24 of 51 articles reviewed

[NewsPulse 1](../project_blogs/blog-newspulse-cs310.md) separates the UTC news bucket from the market close. Change Tuesday in the Python example. Monday stays at 2.0. Using the full series trips the assertion. The test checks normalization only. A historical cutoff also needs arrival times.

## December 21 - 23 of 51 articles reviewed

[NewsPulse 2](../project_blogs/blog-newspulse-02-keep-the-run-together.md) contrasts a changed time window with two equal headcounts that hide different IDs. Both JS exercises run in Node. The second is synthetic practice inspired by a reporting task. Keep it separate from the course implementation.

## December 21 - 22 of 51 articles reviewed

[Email MCP 2](../project_blogs/blog-email-02-sha256-approval.md) follows a rehearsal time change through approval. Compare the two possible outcomes after a timeout. The Python example uses two fields for teaching. Preserve the server author's credit and the distinction between local approval, provider acceptance and inbox delivery.

## December 21 - 21 of 51 articles reviewed

[Strata 6](../project_blogs/blog-strata-06-serving-identity.md) separates the December engine snapshot from a simulated retry. Run the example once with usage and once without. Keep the teaching ledger distinct from the SQLite regression test.

## December 21 - 20 of 51 articles reviewed

[Strata 5](../project_blogs/blog-strata-05-context-to-generation.md) checks duration, start event and citation in a simulated warranty answer. Change just the event to test a plausible wrong answer. Continue with chapter 6.

## December 21 - 19 of 51 articles reviewed

[Strata 4](../project_blogs/blog-strata-04-request-admission.md) separates the two possible timeout causes in a simulated replay. The original logs lack matched worker start times. Keep all four cases when editing the example. Continue with chapter 5.

## December 21 - 18 of 51 articles reviewed

[Strata 3](../articles/qwen-serving-cutover.md) traces one request to a worker load event. The offline examples use invented records and a three-value sum. Keep the CS 461 scores separate from the server observations. Continue with request admission.

## December 21 - 17 of 51 articles reviewed

[Strata 2](../project_blogs/blog-strata-02-kv-mtp-262k.md) compares a raw cache calculation with a separate two-tier simulation. Check the Latest links after date edits. Equal dates favor the later chapter in reading order. Continue with the serving cutover.

## December 21 - 16 of 51 articles reviewed

[Strata 1](../project_blogs/blog-strata-01-moe-offload.md) separates the whole-machine estimate from the GPU allocation. Recheck 192, 240, 241 and 256 slots against computeStrataMoe when changing the simulator. The 16 GiB reserve is an exercise assumption. Continue with the KV cache in chapter 2.

## December 21 - 15 of 51 articles reviewed

[WeFlow chapter 10](../project_blogs/blog-weflow-10-window-identity.md) follows a draft to a recycled window. Run the timing exercise with a changed, unchanged and missing target. The expected decisions are wait, ready and wait. Keep this teaching example separate from the adapter tests. Continue with Strata.

## December 21 - 14 of 51 articles reviewed

[WeFlow chapter 9](../project_blogs/blog-weflow-09-project-hint-and-scope.md) follows a release question through ranking, permissions and the final reply. Keep the two messages aligned with systems-lab.mjs. Removing the pending sentence is a paper exercise. Chapter 10 follows the reply to its destination.

## December 21 - 13 of 51 articles reviewed

[WeFlow chapter 8](../project_blogs/blog-weflow-08-qualify-one-record.md) separates a missing score from a real zero. Run the Python example twice, changing the third score to zero. The retry list should empty. Next, check how chapter 9 explains project hints and access.

## December 21 - 12 of 51 articles reviewed

[WeFlow chapter 7](../project_blogs/blog-weflow-07-context-in-a-real-workflow.md) asks whether a changed deadline means approval. Keep the private note visible only to the reader of the fictional exercise. Change the decision, then change the room, and check that only the appropriate reply changes. Continue with chapter 8.

## December 21 - 11 of 51 articles reviewed

[WeFlow chapter 6](../project_blogs/blog-weflow-06-durable-draft.md) includes a standalone SQLite model. Reopen the file between saves. Change only the third campaign ID to see the corrected draft take the second slot. The model covers sequential saves, with every row pending. Continue with chapter 7.

## December 21 - 10 of 51 articles reviewed

[WeFlow chapter 5](../project_blogs/blog-weflow-05-evidence-and-completion.md) distinguishes a repeated row from two posts. The standalone Python exercise checks missing, wrong-room, duplicate and repeated events. Changing the operation key alone also leaves delivery unresolved. Continue with chapter 6.

## December 21 - 9 of 51 articles reviewed

[WeFlow chapter 4](../project_blogs/blog-weflow-04-production-ops.md) now includes a standalone Promise experiment. Run the snippet in a fresh console. The notes must appear before the catalog finishes. The example simulates timing. Next, follow an uncertain delivery in chapter 5.

## December 21 - 8 of 51 articles reviewed

[WeFlow chapter 3](../project_blogs/blog-weflow-03-mcp-pruner-ast.md) asks readers to predict which tools appear for a reviewer. Follow the cached request into Agent Continue chapter 2 to test whether readers can explain why a hidden tool still needs a permission check. Next up is WeFlow chapter 4.

## December 21 - First reading pass, 7 of 51 articles

Keep the examples linked across chapters. In Agent Continue, follow the same click from permission to pairing to the running release. In WeFlow, ask where the public result disappeared before calculating its rank. In CS 496, check the version first and then compare the proposed fix with its source.

- [blog-ac-02-security-relay](../project_blogs/blog-ac-02-security-relay.md)
- [blog-ac-03-l1-l6-recovery](../project_blogs/blog-ac-03-l1-l6-recovery.md)
- [blog-ac-04-rollback-evidence](../project_blogs/blog-ac-04-rollback-evidence.md)
- [blog-cs496-02-audit-the-receipt](../project_blogs/blog-cs496-02-audit-the-receipt.md)
- [blog-cs496-evidence-agent](../project_blogs/blog-cs496-evidence-agent.md)
- [blog-weflow-02-rbac-ledger](../project_blogs/blog-weflow-02-rbac-ledger.md)
- [blog-weflow-harness](../project_blogs/blog-weflow-harness.md)

Next, read the remaining WeFlow chapters in order. Check each example against the implementation before describing a result as observed.

## From a product interview to a project page

A product team needs to decide what the user should see when information arrives late or incomplete. Give the reader that decision before naming the code.

* [PDF viewer](https://1235357.github.io/projects/browser-rag-evidence-inspector.html) - Start a search in A, open B, then let A finish. B should keep its own highlights. Ask which IDs the viewer checks. An empty B alone cannot distinguish correct filtering from a broken search. Run a matching query in B too.
* [Support assistant](https://1235357.github.io/projects/cs496-support-evidence-gate.html) - Compare an unknown version with a known incompatible version. Ask a follow-up in the first case and withhold the fix in the second.
* [Tool selection](https://1235357.github.io/projects/qwen-tool-call-controller.html) - Keep the original seven tests separate from the ten new tasks. Ask what a valid JSON call can still get wrong.

When a job description suggests a useful test, write it as an exercise until someone runs it. Keep applicant details in the recruiting tracker. Check each rendered page by slug after editing shared copy. Two course descriptions can start with the same words and describe entirely different projects.

## December 21 - What can a reviewer check in a minute?

An applied AI posting asked for a project, the problem behind it and a lesson from building it. In [Agent Continue](../agent-continue-blog.md), compare a paused bridge (HTTP 423) with an unconfigured endpoint (publicDiscovery.skipped). Ask the reader which connection remains untested. Link each result to the probe that produced it. Include a speed claim only with the timing method, environment and measurements.

## December 21 - Testing agent memory after a change

Product roles ask candidates to reproduce a failure and compare behavior after a fix. [The room access exercise](../project_blogs/blog-weflow-09-project-hint-and-scope.md) models that task. Preserve the allowed-only query as a control. A filter that returns nothing can otherwise look perfect. The table gives predictions for sample passages. Record actual observations separately when testing a new implementation.

## December 21 · Follow one failure from the homepage to the fix

The old introduction sent people looking for a financial report or a video. The first project was a browser extension. Its main link said “Read Part III”. Both entry points made readers guess where to start.

Open [Agent Continue](https://1235357.github.io/projects/agent-continue.html) directly from a résumé, then [read the diagnosis](https://1235357.github.io/agent-continue-blog.html). A reader should be able to explain why a green indicator and a failed command can coexist. Ask what they would do if pairing failed. Then restore pairing and pause commands. If they still suggest pairing again, show exactly which observation changed.

### How to use a finding from recruiting

1. Extract a task from a role, such as testing an AI-generated report. Keep application records and correspondence private.
2. Find a matching artifact. For a report, ask whether the cited passage supports the number **and the year**. For automation, distinguish a reachable helper from permission to run a command.
3. Give the reader an input, a prediction and an observable result. Switch one condition and explain why the remedy changes. Label hypothetical examples where they appear.
4. State personal contributions once. Keep qualifications beside the specific result they limit. Cut repeated disclaimers and lists of acronyms from the opening.
5. Check both entry paths on a narrow screen. Keep résumé URLs and anchors stable. Run the build and tests, then read the deployed copy. Record the next unresolved question here.

Next review: can a reader open the financial report example, locate two similar figures from different years and explain which one answers the question?

## December 21 follow-up for the next editor

A recruiter following a resume link can start at Part III without ever seeing Part I. Use the task as the card label (Browser automation, Chat permissions). Keep the part numbers in the reading sequence. A link should tell readers what they will see or do.

Two readers tripped over the same Windows example. One wanted to know where the command went. The other could not tell installation from troubleshooting. Walk through one failure before naming the components. A skipped remote check leaves the remote state unknown. The endpoint manager retires a backup connection independently of the diagnostic test. Give those actions separate subjects and sentences.

When a job calls for reconciling reports, turn that task into a small exercise. Ask what error could survive the obvious check. Run it, show the differing rows and change one input. Keep employer details and personal correspondence out of examples. Label simulated data once beside the example. Link a case study only when it documents the author's actual contribution.

Before publishing, read the homepage, one resume deep link and one article on a phone. Can a new reader explain the problem and point to the next click? Check the public build before reporting a local review badge as a production issue.

## Lessons from the December 21 edit

The previous handoff asked for a stock attribution line. Fifteen projects ended up with the same preamble. State the contribution directly. Credit the original WeFlow developers before naming the test harness I built. Keep the team Zebra practicum distinct from my individual CS 496 prototype.

| What got in the way | What to do next time |
| --- | --- |
| Ten headings said “Applied in my project”. | Name the failure. [Right number, wrong year](https://1235357.github.io/05-generation-is-not-verification.html#applied-in-my-project) asks the reader to search FY2024 for a FY2025 answer. Preserve the old fragment. |
| Readers needed to understand window handles before seeing the risk. | Open with [two chats named Support](https://1235357.github.io/blog-weflow-10-window-identity.html). Ask where the next reply will go. Keep this illustrative scenario distinct from an observed incident. |
| A large check count looked like an accuracy score. | [Describe the checks](https://1235357.github.io/06-evaluation-labels-before-scores.html#applied-in-my-project) against four filings and 35 queries. Put the unsupported annual layouts next to that result. |
| Repetition made the chapters sound mechanical. | Vary the headings. Keep controls like “Check yourself” consistent so readers can find the answer. |

## When a job posting suggests an engineering problem

1. Save the public posting, date, task and open question in the private learning repository. Keep applications, correspondence and customer records out of the public site.
2. Build an exercise in the teaching handbook. Change “May could work” to “May was approved”. Which sentence supports a decision in meeting minutes? Label the input as simulated.
3. Run the exercise. Keep the input, expected output, actual output and a regression case. Record who implemented each change.
4. Publish only the work the author can demonstrate. Link the example to the implementation. If a new result changes a conclusion, edit the affected paragraph and say which condition changed.
5. Read the deployed page from a résumé link on narrow and wide screens. Try the example without private tools. Follow its source. Document any gap for the next editor.

The Markdown renderer and reference parser both need `attr_list` for explicit IDs. Compare generated IDs with the previous build too. Both parsers can agree on a broken link. Check the rendered text for labels injected by templates.

Style references include [Google’s writing guide](https://developers.google.com/style/tone) and [Anyscale’s RAG guide](https://docs.anyscale.com/rag).

## Selected paths

| Selected work | GitBook Part | Reader check |
| --- | --- | --- |
| Agent Continue v5.9.1 | Part III · Tunnels & MCP Bridges | Isolate the exact failing layer (L1–L6) via `/ext/self-test`. |
| NVIDIA Financial RAG | Part I · Document RAG | Trace citations back to exact PDF pages and UTF-16 spans. |
| WeFlow-Harness | Part II · Context & Harnesses | Verify pre-fusion SQL role filters and two-way scope ledgers. |
| OSEF (arXiv v3) | Part VI · Multimodal & Craft | Check compatible-mass pooling and endpoint scoring on original figures. |

## Update the site

1. **Homepage & briefs**: Edit [portfolio.json](../portfolio.json), [project_pages.py](../project_pages.py), or [resume_case_studies.py](../resume_case_studies.py). Preserve the project-scope anchor and specific contributor credits.
2. **6-Part Learning Notes GitBook**: Register new notes in [project_paths.py](../project_paths.py) (`GITBOOK_PARTS` and `PROJECT_PATHS`) so the embedded GitBook hub (`blog.html`), sidebar tree ([rag_reading.py](../rag_reading.py)), and Project Map ([atlas.py](../atlas.py)) stay synchronized automatically.
3. **URL & privacy invariants**: Preserve all résumé deep-link URLs and anchors (`projects/*.html`, `#cs496-precondition-gate`, `#reviewreceipt-blind`). Keep sibling teaching repos separate and exclude internal IPs, hostnames, credentials, and private client data.
4. **Theme invariant**: Preserve Qingzhi ("晴纸") Sunlit Paper (`#fafaf8` / `#ffffff` / `#002fa7`) in [style.css](../style.css) and verify layouts at 390px and 1280px.

## Build & verify

```powershell
python build.py
python -B -X utf8 -m unittest test_layout test_methodology test_agent_continue_showcase test_project_pages test_rag_reading test_build -q
npm test --prefix browser-rag
python -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Local builds can omit public model weights; GitHub Actions ([pages.yml](../.github/workflows/pages.yml)) runs `materialize-browser-assets.py`, `build.py --public`, and `scripts/release-manifest.py` before deployment.

## When a technically accurate edit makes the page harder to read

Read the first paragraph aloud with the architecture diagram hidden. If you have to explain three acronyms before the reader can picture the task, move the implementation details beside the diagram.

| Page | Opening to try | Detail to keep near the relevant action |
| --- | --- | --- |
| Agent Continue | I can run a shell command on a locked PC. What happens when I ask the same tool to click a button? | Explain the desktop requirement at the click step. Show how to diagnose it with the self-test. |
| Financial reports | A search for this year’s revenue can turn up last year’s figure. Open the cited page and check the column heading. | Describe model versions in the reproduction instructions. Show the missing-period behavior beside the query. |
| Grass | Two windows say “Support.” Which one should get the reply? | Label the example. Put the expected conversation ID beside each candidate and credit upstream work where the harness is introduced. |

For each edit, ask a reader to predict the outcome of one changed input. A reader who can name the framework but cannot predict what happens when the matching window disappears still needs a clearer explanation.

## From an interview question to a project page

A hiring manager asks what happens if a desktop assistant loses its target. A list of frameworks leaves them guessing. Show the original choice, change one input, and let them predict the outcome.

In Grass, chat A used window 101. Windows later assigns 101 to B. The title still matches. Ask the reader to choose between 101 and a renamed window 103 with ID A. Now close 103. The assistant must stop before sending. The [diagram and exercise](https://1235357.github.io/blog-weflow-10-window-identity.html#chat-window-rediscovery) give the reader a way to check both answers.

For the next edit, take one task from a job description and find an existing implementation that illustrates it. Keep the employer and application history private. If the project lacks the behavior, add a practice task to the handbook. Publish a personal result only after reproducing it.

Review the rendered page with the project name hidden. Can a newcomer identify the failure, the decision and its consequence? Test the link and the expected outcome. Avoid tests that preserve an awkward sentence just because an earlier draft used it.

## Reviewing a search feature in an engineering interview

When a role calls for SQL, Python and reporting, try asking who can see the second row. A top-result test misses a permissions bug even when it correctly predicts the first row.

In [Grass 9](https://1235357.github.io/blog-weflow-09-project-hint-and-scope.html), increase the sample project multiplier from 2 to 4. Packaging moves from 4 to 8 points and beats Training at 6. Training still leaks into the list. Check the full result set against the allowed rooms. Then use a query found only in Training and expect an empty list. Keep these numbers labeled as examples.

Give each element a job. Let the paragraph pose the counterexample, the diagram show where filtering occurs, and the table explain why an allowed passage can still be absent. Skip captions that repeat the arithmetic. Link to [Grass 10](https://1235357.github.io/blog-weflow-10-window-identity.html) for the separate question of where a reply would go.

For future recruiting updates, record the public engineering task, one changed input and the observable outcome here. Keep private correspondence and application details out of the site.

## Interview practice: which timestamps changed?

[Autonomy data engineering](https://www.linkedin.com/jobs/view/4501040265/) asks how to line up sensor recordings with vehicle signals. For a practice exercise, shift one stream by a second and check whether a braking event still lines up with the video. Keep this hypothetical exercise separate from the author's work.

The [OSEF Figure S3 walkthrough](https://1235357.github.io/blog-osef-03-reference-sensitivity.html) provides a useful comparison. Each decoder kept its predictions. The scorer changed the reference boundaries. Ask the reader to identify what moved in each case and which comparison would reveal it. Always name the evaluation set before quoting an aggregate score.

## Forecasting and evaluation interviews

Two questions turn a list of techniques into a case a reader can discuss.

1. [What does zero sales mean?](https://1235357.github.io/projects/wku-ecommerce-agent.html) Ask what a customer could buy after the last unit sold. The example is hypothetical. The audit found nine repeated IDs. Publish measured coverage only once there are dated forecasts, observable outcomes and a rule for stockouts.
2. [What changed the ranking?](https://1235357.github.io/blog-osef-03-reference-sensitivity.html) Keep predictions fixed and change the reference intervals. Ask the reader to identify the winner under each reference before interpreting the difference.

Use job descriptions to find questions the project can answer. Keep applications, correspondence and partner data private. Open the exact resume link and check whether a new reader can explain the decision without hearing the interview story.

## When a store sends the same sales file twice

A [data engineering role](https://www.linkedin.com/jobs/view/4428143266/) asks for transformations in Python and SQL. A [related AI role](https://www.linkedin.com/jobs/view/4428137441/) adds automated workflows. Give both teams the same small exercise before adding anything to the [catalog case](https://1235357.github.io/projects/wku-ecommerce-agent.html).

Suppose a store sells two units on receipt R1 and three on R2. Both receipts refer to the same product. The upload finishes, but the store loses its connection before it sees the confirmation. It sends the file again. What should the assistant tell the manager?

| Input in this synthetic exercise | Expected units sold | What to check |
| --- | ---: | --- |
| R1 and R2 | 5 | Both purchases survive even though the product ID matches. |
| Same file again | 5 | Use store, receipt and line number to recognize a replay. |
| R2 now says four, with no revision number | 5 pending review | Keep the accepted value and surface the conflict to the manager. |
| A verified correction replaces three with four | 6 | Keep both versions and count only the accepted revision. |

Implement the four cases as a fixture and run them through the actual import code. Before connecting an agent, inspect the accepted rows and the conflict log. Then ask the agent how many units sold and which receipt changed. Check the cited rows as well as the number. A correct total with the wrong receipt is still a failed explanation.

This is a proposed exercise. The nine duplicate catalog IDs in the original project concern product identity. A repeated sales event is a separate problem. Link a runnable example and its output before describing implementation results on the public site.

## December 21 · From an interview question to a readable project page

A visitor who opens Technical details on Agent Continue used to see a port range before learning why a connected extension could still hang. Start with the stalled task. Trace extension, bridge and host in order. Keep port numbers in the diagnostic guide where someone can use them.

The [shop exercise](https://1235357.github.io/projects/wku-ecommerce-agent.html#decisions-title) now lets a reader commit to a count before revealing the explanation. Ask them to explain why an identical upload and a conflicting quantity require different decisions. This is a worked example. The import fixture above remains open.

For each new recruiting insight, record the recurring task, a concrete failure and one changed condition that would alter the answer. Keep employer correspondence private. Put training exercises in the handbook. Update this site when a project illustrates the decision, with a direct link to the relevant section. Preserve the difference between a team result, a personal contribution and a hypothetical example.

Next review: open the four featured projects from a phone. Can a visitor explain why the number changed in OSEF, or which message a search must exclude in WeFlow? If the answer requires opening a glossary first, revise the example before adding another label.

## December 21 · Can two reports agree and still be wrong?

A [modeling and visualization internship](https://www.linkedin.com/jobs/view/4428122696/) asks engineers to compare existing Snowflake reports with new Databricks reports and choose between Power BI Import and DirectQuery. Use that task to extend the shop exercise in the training handbook.

Suppose the old report shows 2 mugs at store A and 3 at B. The new report shows 3 at A and 2 at B. Both dashboards say 5. Would you sign off on the migration?

First match the reporting day, time zone and refresh cutoff. Compare rows by store, receipt and line, including missing rows on either side. A swap can leave the total intact while sending inventory to the wrong store. Show exactly which rows disagree before guessing why.

Then change one condition. A correction arrives at 10:05. Import last refreshed at 10:00 and DirectQuery reads at 10:10. Compare both at the same cutoff before changing the SQL. Repeat after refresh. Which difference disappears?

Run the [synthetic SQLite exercise](reconcile.sql) in an empty database. The output shows both totals and each differing line at the stated times. Check that a swapped store fails even when totals match and a late correction reconciles after refresh. This is an interview exercise, separate from the original catalog audit.

## From workflow discovery to a test a sales teammate can run

[Planet's GTM automation internship](https://job-boards.greenhouse.io/planetlabs/jobs/8448331) asks for workflow mapping, user acceptance testing and measurement after launch. [WeFlow chapter 8](../project_blogs/blog-weflow-08-qualify-one-record.md) applies those questions to a fictional sales queue.

Run `python docs/lead_retry.py`. Ask a reviewer to identify unfinished records, retry twice and compare the queue with the dashboard. A valid zero counts toward coverage. A missing score stays visible. A claim without a matching source goes to manual review. In a real trial, time the same task before and after the change and record how often reviewers correct a result. Report time saved only after measuring it.

## Interview review: what would change your answer?

A support engineer finds the right setting in a manual for another device. Ask the candidate to explain where they would catch that error. In the [Zebra case](https://1235357.github.io/projects/zebra-techdocs.html), keep the question fixed and change the device. Identify the passage that should drop out before drafting. Ask which source a teammate could use to challenge that decision.

- Count the right unit. The 54 forum cases guided the review. The nine findings came from checking documentation separately. Never turn them into a failure rate. Credit the practicum team and the independent CS 496 prototype separately.
- Change only the role in [Grass](https://1235357.github.io/projects/weflow-harness.html). Name a conversation that should disappear and one that should remain. A blank result alone also fits a broken search.
- In [Agent Continue](https://1235357.github.io/projects/agent-continue.html), ask which check ran and what a skipped check leaves unknown. Keep that distinction next to the result.

For the next job description, bring one recurring work task to this file with a public source. Write a small test with a changed input and an expected observation. Publish the observed result on the project page only after running it. Keep applicant records and employer correspondence private. Before merging, read the page from its resume link on a phone and try answering the question from the page alone.

### Aemon internship, 21 Dec 2026

[Aemon asks interns to design evaluations for agents that run experiments in real repositories](https://www.workatastartup.com/jobs/97531). Practice the decision between two runs. An agent reports fewer failures after a patch. Did it fix anything?

| Check | Before | After |
| --- | --- | --- |
| Echo | Pass | Pass |
| Paused bridge returns HTTP 423 | Fail | Skipped |

This is a practice example. The failure count fell from one to zero because the second run omitted the only failing check. Ask for the same paused state on both revisions, rerun the missing check and compare its response. A timeout and HTTP 423 tell different stories. The latter shows that the server answered while paused. Ask the reader what to try next if the echo check also times out.

### 21 Dec 2026 | From a job requirement to a readable project page

The Aemon exercise above exposed a writing problem too. A reader could see the same stalled command in the introduction, project summary and details and still have no idea which connection the green light checked.

1. Give the introduction two concrete examples of the work. A stalled command and a citation in a financial report show the range without a list of frameworks.
2. Put the puzzle on the project card. Explain that Windows answers the browser locally and opens SSH separately. Ask the reader to predict what happens if Linux is unreachable.
3. Give the resume visitor a way to check the answer on the [case page](https://1235357.github.io/projects/agent-continue.html). A local echo can pass while public discovery is skipped. Public relay discovery and Linux command execution answer different questions.
4. On the technical page, explain why a refusal can be the expected result. A paused bridge that returns 423 has replied. A timeout leaves the cause open.

For the next edit, read the first screen and then enter through the resume link directly. Can a newcomer name the symptom, explain one cause and choose the next check without opening the repository? If two paragraphs answer the same question, keep the clearer one. Keep private hiring records out of the example.

### 21 Dec 2026 | Give a hiring manager a one-minute demo

[Griffin Funding's AI Builder listing](https://app.joinhandshake.com/jobs/12161918) asks applicants to show something they built and explain the problem, their approach and what they learned. A class project or working prototype qualifies. Use this as a rehearsal prompt.

Open [Financial RAG](https://1235357.github.io/projects/financial-rag.html). Pick a figure in an annual report. Before opening the citation, ask the viewer which reporting period they expect to see.

> Two reports can use the same heading for different years. I wanted someone reading an answer to be able to check the year as easily as the number. I saved the page and character positions of each passage. Let me open the source so we can check the column heading together. The detail that matters here is the period attached to the figure. Even the right page can contain several years.

Then change the year in the question. Does the selected passage support the new answer? If the result is wrong, show where it goes wrong. Check the retrieved text first, then the selected column, then the generated answer. Record the actual outcome before publishing a comparison. This is a suggested demonstration, not a reported experiment.

### 21 Dec 2026 | Keep the question intact across pages

The Financial RAG project asked about revenue in 2024. Its first link asked about net income in 2025. We changed the opening so a reader can carry one question from the [project](https://1235357.github.io/projects/financial-rag.html) into the [worked example](https://1235357.github.io/browser-rag/index.html#source-exercise-title).

For the next edit, follow the first link with the question still in mind. Keep the metric, date and units fixed until the reader can answer. Then vary one detail. In this fictional table, changing only the year changes the answer from $240 million to $180 million. Both answers cite the same page.

The same distinction comes up in recruiting software. A job board can show a submission notice when it opens an external form. To practice event tracking, model two visits to one listing and one acknowledgement from the employer. Count one application. Keep the original acknowledgement date. Use synthetic events in public examples.

### 21 Dec 2026 | What would a customer learn from a faster answer?

[Brown Technologies, AI Applications Intern](https://app.joinhandshake.com/jobs/12270221) combines customer walkthroughs with experiments on accuracy, latency and cost. Try this rehearsal with the [two-year table](https://1235357.github.io/browser-rag/index.html#source-exercise-title).

A customer asks whether removing the header will make the report assistant faster. Before timing it, ask which answer they would trust if both years shared a citation.

1. Keep the model, prompt and row fixed. Run both year questions with the dates and unit present. Repeat with just the dates removed.
2. For each run, record the input, answer, elapsed milliseconds and token count. Record price only if the runtime supplies a rate. Separate a cold start from repeated calls.
3. Check amount, unit and year together. With the dates missing, ask the assistant to flag the missing dates. A lucky guess deserves its own label.
4. Show the customer the two inputs side by side. Can they tell which change caused the assistant to lose the year?

Publish measurements only after running the comparison. The interactive table supplies the example data.

### 21 Dec 2026 | Can a customer spot a private message in second place?

The customer walkthrough exercise above exposed a gap in the [chat search lesson](https://1235357.github.io/blog-weflow-09-project-hint-and-scope.html). It asked readers to switch modes and quadruple a bonus. The lab showed two columns at once and fixed the bonus at two. A reader following the instructions could easily change the allowed room instead. That changes the question.

Open the [two-chat experiment](https://1235357.github.io/browser-rag/systems-lab.html#sl-context-scope). Keep both rooms on Packaging. Ask the reader to predict what will disappear when the bonus goes from 2× to 4×. Click Compare searches. P1 jumps from 4 to 8 points. T1 keeps all 6 points and drops to second place. Anyone reading the ranked list can still see Tuesday. Only the room restriction excludes T1.

For an interview, show the second row before discussing the algorithm. Then search for `rollback`. P2 appears in both lists. Ask the reader to explain how a missing keyword differs from a missing permission. These are invented chats in a browser exercise.

For the next edit, follow the résumé link as a new visitor. Match every verb to a visible control, change one input, and point to the result. Keep the project owner's contribution near the start and put implementation details next to the decision they explain. Record the job requirement and public source here. Keep candidate correspondence private.

### 21 Dec 2026 | What changed for the person using the automation?

The [SyntheticFi growth engineering posting](https://www.linkedin.com/jobs/view/4504002943/) asks for a system, the problem it solved and the result. Use the [buyer review case](https://1235357.github.io/projects/wku-overseas-lead-qualification.html) to practice that explanation.

Start with a hypothetical buyer and an expired address. Ask which part of the record changes when the reviewer finds a current address. Contact quality changes. Product fit stays fixed. Walk through the source, export and draft approval in that order.

The previous page listed the scorecard three times. Keep one comparison and spend the remaining space showing what the reviewer can decide. Credit the founder for the demonstration. The five providers describe the size of the comparison. A conversion rate would need separate sales records.

### Editing the case studies after a recruiting conversation

Read the first question aloud. Cover the rest of the page and predict what the next paragraph should explain. If the answer is a list of tools, look for the decision those tools helped someone make.

- Agent Continue. Put two Allow buttons on the same imaginary screen. Explain how the extension distinguishes the permission prompt from the toolbar. Keep the test case separate from a report of a real incident.
- WeFlow. Pick one message and change who can read it. Show when it leaves the search results. Name the original authors and identify the tests and lab I contributed.
- OSEF. Explain the 71.87% and 8.01% scores as two different success criteria. Then hold the predictions fixed and compare the two ways of marking time. A reader should be able to explain why the ranking changes.
- Local inference. Ask what happens when the model needs data sitting in system memory. Keep configuration numbers separate from measured response times.
- ReviewReceipt. Swap two answers. Ask whether the reviewer still chooses the same one. State who built each tool.

For future job leads, save a public job link and the engineering question it raises here. Publish a project change when there is a concrete test, design decision or result to explain. Keep personal correspondence and unfinished interview exercises out of the public site.

### 21 Dec 2026 | How would you know a guardrail works?

[Samsung Research America, opening 8971522002](https://app.joinhandshake.com/jobs/12254699) asks candidates to evaluate detection rate, false alarms and time to detection for on-device agents. The [WeFlow exercise](https://1235357.github.io/blog-weflow-09-project-hint-and-scope.html) gives us a smaller question to practice. Can a search filter keep a private message out while letting a coworker find a useful one?

Try this in an interview. Search for `rollback` and point to P2. Ask what would happen if the filter hid every message. That would prevent leaks and make the search useless. How would you catch both mistakes?

Proposed test for the next contributor

1. Label each query, reader and message combination before running the filter. Include a permitted message and a forbidden message with the same keyword.
2. Count forbidden matches that slipped through out of all forbidden matches. Separately count permitted matches the filter removed out of all permitted matches. Report the two fractions with their denominators.
3. Record when the filter runs relative to ranking. If a forbidden row reaches ranking and disappears only at display time, the final screen conceals that mistake. Add a test at the ranking input.
4. For a separate timing experiment, record elapsed time from a permission change to the first correctly filtered result. Repeat with cached results and a fresh query.

This exercise tests search permissions. Detecting collusion between agents would require labeled sequences of actions and a separate evaluation. Keep the timing experiment in the backlog until someone runs it.

### 21 Dec 2026 | Writing for someone opening a project for the first time

A candidate can say "I tested retrieval" and still leave an interviewer wondering what broke. The DataWedge example gives them a better conversation. The number of correct first results stayed flat while one question got a worse answer. Show the individual queries before giving the aggregate.

For a new chapter, write down the observation a reader could make on their own screen. A model appears online while a request waits. A PDF keeps its filename after someone replaces it. Give the reader one thing to inspect next. Keep specialist search terms in CHAPTER_SEARCH_TERMS in project_paths.py so beginners can pick a story and experienced readers can still find it by name.

Before publishing, open blog.html, search for "scoped recall" and "token accounting", then follow each result. Check that the article actually answers the question on the card. Keep team and individual work distinct. The Zebra team reviewed 54 posts and checked nine live examples. Those counts describe different activities.

### 21 Dec 2026 | A project became an employer and two confirmations shared a thread

A resume importer put a hardware vendor in the employer field and a paper title in work history. It also took "accounting" from "token accounting" and listed it as a skill. The PDF looked fine. The structured profile told a different story.

For the next resume edit, try one change at a time. Keep the one-page layout and links. Put the organization and role on a separate line for each job. Label coursework and papers where their titles appear. Compare each imported employer, role and date with the original before judging whether the change helped. If the profile is already correct, attach a role-specific PDF in the documents section when the form allows it. Check which file is selected.

A second observation matters for anyone building an email assistant. Two applications produced two messages with the same subject in one conversation. Counting conversations would miss a submission. Counting every message would also count reminders.

Try a small test with invented data. Put two confirmations for different positions and a reminder for the first in one thread. Expect two distinct positions, each linked to its own confirmation. Remove the title and job number from the second confirmation. The system should leave it unmatched until it has enough information. Keep the actual messages and application records private.

### 21 Dec 2026 | Would you click Send again?

[Universal Email MCP, chapter 1](../project_blogs/blog-universal-email-mcp.md) follows one draft through two possible crashes. Move the crash across provider acceptance and explain why the worker sees the same state. Keep mock results separate from provider receipts. The integration and the offline checks are part of Tony Ye’s work. Follow the actual server changes and preserve credits for upstream dependencies. Count this path once.

### 21 Dec 2026 | Can I save this test draft?

[Email MCP 3](../project_blogs/blog-email-03-oauth-cloud-deploy.md) compares two fictional previews with identical login and send settings. Ask readers to identify the database before writing, then change the deployment and ask which observation has expired. Keep these examples separate from live deployment results. Count this article once.

### 21 Dec 2026 | Same draft, different counts

[Writing guide 2](../project_blogs/blog-academic-writing-02-sentence-count.md) asks the reader to find the missing sentence. Reproduced with 036777d and ee478d9 on the six-sentence fixture. Counts were 5 and 6, CV 0.129 and 0.234. Adding “surprisingly” gave 6 and 0.174 in both revisions. Keep the input fixed when comparing instruments and the instrument fixed when comparing edits.

### 21 Dec 2026 | What disappeared with one word?

[Writing guide 1](../project_blogs/blog-academic-writing-skill.md) changes only “novel” and checks seven versus six words. Compare the two reference choices in OSEF §6.5. One aggregate cannot establish consistency across runs. Keep the two scoring conditions together when quoting the result.

### 22 Dec 2026 | One payment, two teams

[NewsPulse 2](../project_blogs/blog-newspulse-02-keep-the-run-together.md) extends the synthetic exercise. Three people survive the join, but 300 becomes 400. Ask what one row represents before choosing a key. Count this as a revision only.
