window.knowledgeNotes = [
 {
  "url": "01-two-lifecycles.html",
  "title": "Indexing a report once",
  "part": "Reading financial reports",
  "intro": "I built Financial RAG to answer questions over long SEC filings without sending an entire PDF to an AI model every time. When someone asks how much revenue NVIDIA earned in fiscal 2025, the service looks up a saved index, quotes a dollar figure, and links back to the right table row. If a second reader asks about fiscal 2024, search lands on that exact same row, so the system needs a way to reuse the report while still keeping neighboring year columns apart.",
  "next": [
   10,
   8,
   5,
   7,
   12,
   37,
   34,
   9
  ]
 },
 {
  "url": "02-contracts-before-services.html",
  "title": "A refusal and a timeout",
  "part": "Reading financial reports",
  "intro": "In my Financial RAG web dashboard, two readers both ended up staring at an empty answer box for completely different reasons. One reader’s search finished cleanly and found no supporting passage in the filings; the other search found the right financial table before the optional drafting model timed out. When an API flattens both outcomes into the same blank reply, the dashboard cannot tell either reader what to do next.",
  "next": [
   31,
   7
  ]
 },
 {
  "url": "03-ranking-is-not-confidence.html",
  "title": "Two percentages and four missing amounts",
  "part": "Reading financial reports",
  "intro": "In my interactive Browser RAG Notebook, an analyst asks for two years of first-quarter revenue for a sample company (Horizon Photonics) and its Compute division. Pure vector search puts an annual customer-concentration note saying 6% at rank 1. Filtering to the right quarter shifts rank 1 to a product note saying 14%. Neither percentage answers the question, so I traced why top-ranked similarity hits missed the four dollar amounts and how hybrid search plus reranking surfaces the right row.",
  "next": [
   4,
   12,
   7
  ]
 },
 {
  "url": "04-preserve-evidence-before-embedding.html",
  "title": "Keeping the column heading",
  "part": "Reading financial reports",
  "intro": "In my Browser PDF Inspector, a search for net income pulls up $5,310 and $3,020 aligned with the right years, yet the returned snippet begins awkwardly at millions) because a fixed character cut sliced right through the table heading. Here is how I trace where the missing words went and why recording exact page offsets before embedding keeps table units verifiable.",
  "next": [
   3,
   9
  ]
 },
 {
  "url": "05-generation-is-not-verification.html",
  "title": "When the citation changes the answer",
  "part": "Reading financial reports",
  "intro": "On page 4 of NVIDIA’s quarterly Form 10-Q, two different net income totals sit on the exact same row for periods ending July 28, 2024: $16,599 million for three months and $31,480 million for six months. When the local language model drafts an answer, its footnote points to the right page and passes every JSON format check, yet checking whether the number is right still depends on whether the excerpt sent to the model preserved which column meant “three months.”",
  "next": [
   38,
   32
  ]
 },
 {
  "url": "06-evaluation-labels-before-scores.html",
  "title": "Where a score hides a mistake",
  "part": "Reading financial reports",
  "intro": "In my 48-question Browser RAG Notebook benchmark, hybrid search passes every single evidence and refusal check and prints a green 48/48 badge, yet seven of those replies are still flagged as partial. Just like in a search for a support article, opening one individual question shows the real defect that an aggregate pass rate hides.",
  "next": [
   36,
   5,
   41,
   34
  ]
 },
 {
  "url": "07-operational-receipts.html",
  "title": "Cancelling a browser request",
  "part": "Reading financial reports",
  "intro": "In my Browser RAG Evidence Inspector (a local-first PDF search app I built for Northwestern CS 381), a reader can open a second report while the browser’s background Web Worker is still searching the first one. Two seconds later, the older search finishes and returns a citation for page 4. Because both reports have a page 4, the browser needs strict ownership IDs to decide which request may change the screen.",
  "next": [
   14,
   31,
   5
  ]
 },
 {
  "url": "08-source-bound-startup.html",
  "title": "A familiar filename, a different report",
  "part": "Reading financial reports",
  "intro": "In my Financial RAG Python service, a publisher corrects a financial table on page 4 and overwrites the PDF under the exact same filename. After a server restart, the keyword search API reports ready and happily serves a passage from yesterday’s table. This note walks through what the startup loader actually hashes when it boots the index, and why lexical search and statement lookup enforce different file checks.",
  "next": [
   1
  ]
 },
 {
  "url": "09-structured-data-rag.html",
  "title": "Arithmetic on the wrong rows",
  "part": "Reading financial reports",
  "intro": "In my Browser RAG Notebook’s Horizon Photonics filing, Data Center Compute generated $11,240 million in fiscal 2025 revenue. When an early table view displayed only two of the company’s three divisions, Compute looked like 83.69% of total sales. Restoring one missing division drops that share to 75.84%, showing why accurate financial math requires checking the full denominator and exact fiscal column before dividing.",
  "next": [
   5,
   3,
   8
  ]
 },
 {
  "url": "10-production-scalability.html",
  "title": "The cost of asking twice",
  "part": "Reading financial reports",
  "intro": "In my local LLM serving logs for Financial RAG, a quick check to list available models answered in 35 milliseconds while a short chat request timed out completely. At that exact moment, the same server was busy reading 236,798 tokens from one huge prompt. This note looks at why a fast health check can hide a saturated worker, where indexing bottlenecks actually sit, and how much work a follow-up question can safely reuse without returning the wrong fiscal year.",
  "next": [
   29,
   5,
   8,
   31
  ]
 },
 {
  "url": "blog-weflow-harness.html",
  "title": "A missing public answer",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness (a multi-agent chat and knowledge workspace shared by customers, welcoming bots, sales reps, and engineers), a customer asks the welcoming bot what the starter plan costs. The answer lives right there on a public onboarding FAQ, yet searching all four documents ranks three private memos ahead of it, drops the FAQ at the top-3 cutoff, and leaves the customer with an empty list.",
  "next": [
   12,
   13
  ]
 },
 {
  "url": "blog-weflow-02-rbac-ledger.html",
  "title": "Permissions before ranking",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness’s SQLite hybrid search engine, a customer opens a public delivery notice from a direct link and copies the word “Wednesday” into the search box. Even though “Wednesday” sits right inside that public notice, adding a fortieth private team memo ahead of it suddenly makes the results empty because a shared 40-row database scan filled up before permissions ran.",
  "next": [
   11
  ]
 },
 {
  "url": "blog-weflow-03-mcp-pruner-ast.html",
  "title": "The tools an assistant can see",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness, a read-only meeting assistant is allowed to check the time and read a project brief, never to send live messages. Because the workspace only had four tools total, an early-exit shortcut designed for small tool lists skipped filtering and handed the model a Send button anyway. Here is why a menu can never safely bypass the permission check, and how a second Python syntax check catches mismatched function calls across parallel agent branches.",
  "next": [
   22
  ]
 },
 {
  "url": "blog-weflow-04-production-ops.html",
  "title": "Two workers, one job",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness’s SQLite background job queue, Worker A claims job 42 and then stops responding. Once its 30-second timeout expires, Worker B takes over job 42 at second 31. One second later, Worker A wakes up and submits its delayed result for the exact same job ID. Without a per-attempt lease token, nothing stops the stalled worker from overwriting B’s work.",
  "next": [
   7,
   15,
   11,
   30
  ]
 },
 {
  "url": "blog-weflow-05-evidence-and-completion.html",
  "title": "The missing delivery confirmation",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness’s outbound messaging service, an agent sends a corrected total to the team chat and the network connection drops before any reply returns. A teammate still sees the old number and asks for a resend, yet retrying immediately could post a second copy if the server already saved the first one. An email reply hits the exact same unknown-outcome trap whenever a socket times out mid-send.",
  "next": [
   20,
   25,
   14
  ]
 },
 {
  "url": "blog-weflow-06-durable-draft.html",
  "title": "A draft survives a restart",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness’s SQLite review queue, the app crashes right as you save a weekly update draft. After restarting, you fix a typo and save again under the same campaign ID, yet the reviewer opens the draft and finds the original typo still sitting there. Because the queue treats a matching key as a network retry rather than an overwrite, you have to track which wording the reviewer approves.",
  "next": [
   26,
   15
  ]
 },
 {
  "url": "blog-weflow-07-context-in-a-real-workflow.html",
  "title": "A reply moves into a group chat",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness, Forge stores versioned project drafts while Grass answers questions inside team chat rooms. When the Packaging team asks in its group chat whether Thursday is confirmed, a global search surfaces a note reading “Thursday approved.” Only checking the source of that message reveals it came from a different team’s private thread, meaning an unscoped lookup both leaks a secret decision and misstates Packaging’s own pending schedule.",
  "next": [
   19,
   15,
   20
  ]
 },
 {
  "url": "blog-weflow-08-qualify-one-record.html",
  "title": "An empty score column",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness’s automated lead screener, a sales team asks a language model to score ten prospective buyer companies in one batch. When the response cuts off midway through the seventh company, strict JSON parsing rejects the whole list and leaves all ten score cells blank even though six companies finished cleanly. Once you split the run into one request per company, you still need to tell a genuine 0.0 rejection apart from a failed blank call so only unfinished records get another review.",
  "next": [
   40,
   32,
   17
  ]
 },
 {
  "url": "blog-weflow-09-project-hint-and-scope.html",
  "title": "Two teams, two release dates",
  "part": "Memory and permissions",
  "intro": "In WeFlow-Harness’s PowerContext search engine, a Packaging teammate searches for “release window” with a Packaging project boost enabled. Packaging’s Thursday announcement lands at rank 1 right where expected, yet result 2 quietly exposes Training’s private Tuesday onboarding schedule to someone who should read only the Packaging chat. This note explains why a soft ranking boost can never replace hard room-scope access filtering.",
  "next": [
   17
  ]
 },
 {
  "url": "blog-weflow-10-window-identity.html",
  "title": "The wrong chat after a restart",
  "part": "Memory and permissions",
  "intro": "Grass (WeFlow-Harness’s Windows desktop chat adapter) saves a window handle number so it knows where to paste approved replies into a team chat. After the chat client closes and restarts, Windows reuses window handle 101 for a completely different team’s conversation that happens to share the title “Support.” Just like a shared model name can hide which server answered, a recycled handle and matching window title can trick a desktop assistant into pasting a message into the wrong room.",
  "next": [
   33
  ]
 },
 {
  "url": "agent-continue-blog.html",
  "title": "Behind a connected badge",
  "part": "Browser and email agents",
  "intro": "Agent Continue lets web AI chats like ChatGPT or Claude run tools on your Windows PC through a local background helper called the Windows bridge. After a computer restart, the Chrome extension popup can still display a green Connected badge even while opening a local file fails. To find out why, check which version of the Windows bridge answered and whether it accepted this browser’s pairing key, or blocked the call because someone paused the bridge.",
  "next": [
   24,
   23,
   22
  ]
 },
 {
  "url": "blog-ac-02-security-relay.html",
  "title": "Two routes to one desktop",
  "part": "Browser and email agents",
  "intro": "Agent Continue gives AI assistants access to 26 Windows tools, including eight toggleable Computer Use controls that move the mouse and press keys. Suppose you allow desktop control at 9 a.m., switch it off at noon, and at 1 p.m. the assistant still asks for a click from the tool menu it cached that morning. To stop that click safely across both web and local clients, permissions have to be checked on the Windows host right before execution.",
  "next": [
   13,
   23
  ]
 },
 {
  "url": "blog-ac-03-l1-l6-recovery.html",
  "title": "A running bridge and a rejected key",
  "part": "Browser and email agents",
  "intro": "Agent Continue connects your Chrome extension to a local Windows helper service so web AI chats can call tools on your PC. After a computer restart, the Windows bridge can answer its open health check with HTTP 200 (OK) while rejecting the browser’s authenticated request with HTTP 403 (Forbidden). Reading the error label beside that status code pinpoints which check failed without restarting the service blindly.",
  "next": [
   21,
   31,
   24
  ]
 },
 {
  "url": "blog-ac-04-rollback-evidence.html",
  "title": "The version that boots tomorrow",
  "part": "Browser and email agents",
  "intro": "Agent Continue updates its Windows bridge by storing each build in its own versioned folder and tracking two JSON pointer files: one for startup and one for Rollback. When a new update fails startup, recovery leaves the app running on yesterday’s build, yet clicking Rollback later can silently restart yesterday’s build again unless the updater restores both pointers together instead of fixing only the startup file.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-universal-email-mcp.html",
  "title": "A draft and a missing reply",
  "part": "Browser and email agents",
  "intro": "Universal Email MCP lets AI assistants search inboxes, stage drafts, and send email after explicit approval. When the network drops mid-send on a reply to a supplier, the draft can stay visible while the Sent folder still looks empty. Just like a missing chat confirmation, blindly sending again risks delivering a duplicate email, because the mail server may already have accepted the first copy.",
  "next": [
   15,
   26,
   27
  ]
 },
 {
  "url": "blog-email-02-sha256-approval.html",
  "title": "One word after approval",
  "part": "Browser and email agents",
  "intro": "Universal Email MCP requires human approval before an AI assistant can send an email draft. Suppose you approve a draft reading “Rehearsal at noon,” and moments later a teammate edits “noon” to “one” inside the same draft. Because the draft ID never changed, approving by ID alone would mail the unreviewed time unless the approval is locked to a cryptographic fingerprint of the exact message content.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-email-03-oauth-cloud-deploy.html",
  "title": "A preview that writes to the wrong database",
  "part": "Browser and email agents",
  "intro": "Universal Email MCP runs hosted cloud previews on Vercel so we can test OAuth 2.1 sign-in and draft tools before deploying to production. Suppose two preview sites both pass login and both keep outbound sending turned off, yet on one of them saving a test draft would write straight into a live customer database. Inspecting each deployment’s active storage target catches that wiring bug before anyone writes a single row.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-strata-01-moe-offload.html",
  "title": "Where the model weights live",
  "part": "Running models locally",
  "intro": "Strata runs large open-weight language models locally on a workstation by splitting model weights across graphics card memory (VRAM), main system RAM, and disk. When the model file takes 163.3 GB and the graphics card holds only 24 GiB, even before a long conversation starts growing, you have to size whole-machine RAM and the GPU ceiling separately so the worker does not crash at startup.",
  "next": [
   29
  ]
 },
 {
  "url": "blog-strata-02-kv-mtp-262k.html",
  "title": "The cost of a longer conversation",
  "part": "Running models locally",
  "intro": "Strata runs long-context local language models up to 262,144 tokens on workstation hardware. When you paste a huge server log into chat and ask a five-word follow-up for a line number, that short question can still take nearly as long as the first turn if the server could not keep the earlier prompt state in memory. How much conversation fits without re-reading the log depends directly on the memory left after loading the model.",
  "next": [
   28,
   30
  ]
 },
 {
  "url": "qwen-serving-cutover.html",
  "title": "A fast reply from the standby model",
  "part": "Running models locally",
  "intro": "Strata exposes local language models behind a shared alias like local-default so apps keep working across model swaps and failover. On a single-slot standby server, a reply can stream smoothly at 55 tokens per second while the very next question hits a 30-second queue delay behind a long document. Before trusting a fast smoke test, check which worker and weight load answered and when that request actually left the queue.",
  "next": [
   33,
   29,
   28,
   31
  ]
 },
 {
  "url": "blog-strata-04-request-admission.html",
  "title": "A healthy service with a queue",
  "part": "Running models locally",
  "intro": "Strata exposes an OpenAI-compatible local model server where listing configured models (GET /v1/models) returns HTTP 200 in 35 milliseconds while actual chat replies share one busy GPU execution slot. When a short chat request times out even though health monitoring looks green, arrival and timeout logs alone cannot tell whether the request sat stuck in line or whether the model itself read the prompt too slowly. Only logging when the worker pulled the request out of the queue settles that difference.",
  "next": [
   2,
   30,
   32
  ]
 },
 {
  "url": "blog-strata-05-context-to-generation.html",
  "title": "The missing passage in a bad answer",
  "part": "Running models locally",
  "intro": "In a retrieval-augmented support pipeline where WeFlow’s Forge search worker feeds company policies to Strata’s local language model, a customer asks about the 2025 warranty and receives the wrong answer, “12 months.” Checking the assembled prompt and cited clause splits two very different root causes: either the filter dropped the 2025 policy before the model ever saw it, or the model read the right clause and got the number wrong anyway.",
  "next": [
   5,
   31,
   30,
   33
  ]
 },
 {
  "url": "blog-strata-06-serving-identity.html",
  "title": "Two servers sharing a model name",
  "part": "Running models locally",
  "intro": "When a router fails over between a primary LLM server and a local Strata standby GPU behind one shared model name, two usage reports can both sum to 270 tokens and still disagree on who did the work. One report credits the local standby server with 200 tokens and the primary with 70; the other credits the local GPU with all 270. Tracing each responder receipt reveals that those last 70 tokens came from a local failover retry after the primary timed out.",
  "next": [
   30,
   38,
   31
  ]
 },
 {
  "url": "blog-zebra-techdocs.html",
  "title": "From a forum report to a documentation change",
  "part": "Support and review",
  "intro": "In Zebra’s StageNow setup tool for warehouse Android barcode scanners, an upload field is labeled “Target URI” on screen, yet the official manual calls that exact box a source file. During our Northwestern Forge practicum auditing Zebra TechDocs, we saw that turning a developer’s confusion into a real documentation fix requires writers to match the manual to the software and trace one file upload from start to finish.",
  "next": [
   35,
   37
  ]
 },
 {
  "url": "blog-zebra-02-versioned-triage.html",
  "title": "One scanner, two manuals",
  "part": "Support and review",
  "intro": "In our Northwestern Forge practicum auditing Zebra DataWedge (the Android service that feeds scans into warehouse apps), a developer’s handheld scanner snapped a sharp photo of shipping label AB12 while the order form stayed blank. The developer wanted those four characters typed into the form automatically and cited the DataWedge 11.2 manual where text capture is missing, leaving support unable to advise until they confirm which software build is actually installed on the scanner.",
  "next": [
   37,
   34
  ]
 },
 {
  "url": "blog-zebra-03-rank-the-right-faq.html",
  "title": "An unchanged total hid a regression",
  "part": "Support and review",
  "intro": "While building an offline FAQ search prototype for Zebra’s DataWedge 15.0 scanner documentation during our Northwestern Forge practicum, I filtered out common words like “just” and “after.” That tweak lifted the Near Field Communication (NFC) tag guide into first place, yet quietly pushed the post-reboot troubleshooting guide down to second. Because two of the three test searches still put the right page first, the summary total stayed flat even though a real developer’s query got worse.",
  "next": [
   6,
   35,
   38
  ]
 },
 {
  "url": "blog-cs496-evidence-agent.html",
  "title": "The right fix for a different device",
  "part": "Support and review",
  "intro": "In our Forge × Zebra review, a missing scanner software version left a support question unresolved, so I built a separate individual Python prototype for Northwestern CS 496 to test when an AI support assistant should stop before drafting advice. In one test rule that sets a minimum release of 15.0.90, what can the assistant safely tell a caller who only reports “15.0”?",
  "next": [
   34,
   35,
   38
  ]
 },
 {
  "url": "blog-cs496-02-audit-the-receipt.html",
  "title": "Following a sentence back to its source",
  "part": "Support and review",
  "intro": "In the offline evidence verifier of my individual CS 496 support-agent prototype, a drafted repair reply tells a technician to “Recover over Bluetooth,” and every automated file hash and quote check turns green. Only when a human reviewer opens the cited instruction does the contradiction show up: the manual explicitly requires a USB cable.",
  "next": [
   5,
   37
  ]
 },
 {
  "url": "blog-debate-engine.html",
  "title": "The objection that disappeared",
  "part": "Support and review",
  "intro": "In DebateEngine, a co-authored multi-AI code review tool that turns language-model critiques into GitHub pull-request alerts, clicking an Export button twice triggers the race between the requests and creates two duplicate reports. One AI reviewer spotted that bug during peer critique, yet a teammate inspecting the GitHub scan summary saw no warning at all because the objection landed in a field the exporter never read.",
  "next": [
   14,
   40,
   41
  ]
 },
 {
  "url": "blog-debate-engine-02-quorum-and-partial-review.html",
  "title": "When a reviewer drops out",
  "part": "Support and review",
  "intro": "In DebateEngine (our co-authored multi-AI code review pipeline), three automated reviewers inspect a hospital roster edit affecting an overnight nursing shift from 10 p.m. Tuesday to 6 a.m. Wednesday. When the specialist assigned to check the hours after midnight times out, the remaining two replies still produce a finished summary, leaving engineers to ask what the review actually verified.",
  "next": [
   39,
   18
  ]
 },
 {
  "url": "blog-reviewreceipt-blind.html",
  "title": "The same answers in reverse order",
  "part": "Support and review",
  "intro": "In ReviewReceipt, a blind side-by-side human voting app I built to remove left-column habits and author bias, Reader 1 clicks button B and Reader 2 clicks button A, yet both actually voted for the exact same summary saying an internship starts in January. Because the server swapped screen positions between the two reviewers, interpreting their votes requires pairing every raw click with the screen order each person saw.",
  "next": [
   42
  ]
 },
 {
  "url": "blog-reviewreceipt-02-no-winner.html",
  "title": "Agreement without a winner",
  "part": "Support and review",
  "intro": "In ReviewReceipt, my solo blind side-by-side voting app for comparing candidate customer replies, two human reviewers read the same device-update ticket and the summary dashboard flashed a green agreement badge. Open their revealed ballots, however, and both people actually clicked “Cannot judge” because the ticket omitted the software version, leaving no winning draft to send to the customer.",
  "next": [
   41
  ]
 },
 {
  "url": "blog-osef-video-evidence.html",
  "title": "Finding the clip behind a plan",
  "part": "Video, data and writing",
  "intro": "In One-Step Evidence Fusion (OSEF), a first-author video-planning research study where a model reads a start state, goal state, and four instructional videos, our baseline picked clip bin 7 on both a soap tutorial and a salmon recipe. For soap, that clip landed on the right moment inside the right recording; for salmon, it pulled bin 7 from the wrong video altogether.",
  "next": [
   45,
   44
  ]
 },
 {
  "url": "blog-osef-02-benchmark-audit.html",
  "title": "Recounting the videos",
  "part": "Video, data and writing",
  "intro": "When our OSEF research team built a video-planning benchmark from 11 public instructional datasets, a single five-step tutorial could generate three sliding three-step evaluation clips: steps 1 to 3, steps 2 to 4, and steps 3 to 5. Scoring any predicted clip reliably depends on knowing when each step actually happens and verifying that the dataset does not leak answers from training.",
  "next": [
   43,
   45
  ]
 },
 {
  "url": "blog-osef-03-reference-sensitivity.html",
  "title": "Different scores for the same clips",
  "part": "Video, data and writing",
  "intro": "Suppose two video editors mark the exact same action step inside an instructional tutorial: one keeps a tight one-second cut while the other starts later and keeps two seconds. In our OSEF video-planning evaluation, keeping every model prediction frozen and changing only how the scorer rounded the human reference timestamps flipped which decoding method won.",
  "next": [
   44,
   43
  ]
 },
 {
  "url": "blog-llava-gi.html",
  "title": "A training image in the validation set",
  "part": "Video, data and writing",
  "intro": "In LLaVA-GI, a Wenzhou-Kean University student-faculty study fine-tuning the LLaVA-13B vision-language model on gastrointestinal endoscopy photos from the public Kvasir-VQA dataset (strictly for non-clinical research), 16 of the 322 validation questions all ask about a single photograph whose image ID also sits in the training split, while the other 306 questions cover 18 genuinely unseen image IDs.",
  "next": [
   47
  ]
 },
 {
  "url": "blog-llava-gi-02-question-through-inference.html",
  "title": "What did the second program receive?",
  "part": "Video, data and writing",
  "intro": "While auditing the Python batch-evaluation script for our Wenzhou-Kean LLaVA-GI medical vision-language study, a test table pairs “What color?” and “What shape?” with the same blue circle and logs both questions cleanly. Yet because the parent script spawns an interactive command-line tool without piping text into its input stream, how much of each question actually reaches the model?",
  "next": [
   46
  ]
 },
 {
  "url": "blog-newspulse-cs310.html",
  "title": "The last headline before the cutoff",
  "part": "Video, data and writing",
  "intro": "In NewsPulse, our Northwestern CS 310 serverless AWS pipeline that tests whether financial headlines predict short-term stock moves, an earnings story arrives in New York at 5:30 p.m., ninety minutes after the stock market closed at 4:00 p.m., yet both events carry the same calendar date. Any backtest that buckets news strictly by calendar date risks handing a simulated trader headlines from the future.",
  "next": [
   49
  ]
 },
 {
  "url": "blog-newspulse-02-keep-the-run-together.html",
  "title": "Keeping a backtest together",
  "part": "Video, data and writing",
  "intro": "In NewsPulse (our Northwestern CS 310 three-stage AWS stock-sentiment dashboard), an analyst runs Stage 1 on 90 days of Apple (AAPL) headlines and then edits the lookback box to 30 days before requesting stock prices. Even though the ticker still reads AAPL, changing the date window mid-run silently alters which headlines belong in the comparison unless every stage pins one shared run key.",
  "next": [
   48
  ]
 },
 {
  "url": "blog-academic-writing-skill.html",
  "title": "A shorter title, a harder choice",
  "part": "Video, data and writing",
  "intro": "In my solo zero-dependency Python academic writing toolkit, deleting the flagged hype word “novel” clears the final automated warning on a draft research paper title. Yet just like a sentence-length counter, a text script only sees surface words and never reads the paper’s experiments, leaving open which part of that shorter title a reader can actually verify.",
  "next": [
   51,
   45,
   43
  ]
 },
 {
  "url": "blog-academic-writing-02-sentence-count.html",
  "title": "The three words the checker skipped",
  "part": "Video, data and writing",
  "intro": "When two revisions of the prose-rhythm script inside my solo Python writing checker scan the exact same untouched LaTeX paragraph, the earlier version reports 5.8 words per sentence while the newer version reports 5.3, purely because lowering the word-count filter finally included a three-word concluding finding: “Transfer was weak.”",
  "next": [
   50
  ]
 }
];
