window.knowledgeNotes = [
 {
  "url": "01-two-lifecycles.html",
  "title": "Indexing a report once",
  "part": "Reading financial reports",
  "intro": "You ask a financial assistant how much revenue NVIDIA earned in fiscal 2025. Then you ask about 2024. Both answers sit in the same row of the annual report. How can the assistant reuse that row and still pick the right number each time?",
  "next": [
   10,
   8,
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
  "intro": "A dashboard shows two empty answers. One search found no evidence. The other found a passage and then timed out. A reader needs to know which happened before trying again.",
  "next": [
   31,
   7
  ]
 },
 {
  "url": "03-ranking-is-not-confidence.html",
  "title": "The top hit had the wrong year",
  "part": "Reading financial reports",
  "intro": "How did first-quarter revenue change from fiscal 2025 to fiscal 2026 for Horizon Photonics and its Compute division? Search turns up an annual note first. Even after we find the right quarter, the row label still matters.",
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
  "intro": "The search result shows $5,310 and $3,020 under the right year headings. The line above them starts with millions). Where did the rest of that line go?",
  "next": [
   3,
   9
  ]
 },
 {
  "url": "05-generation-is-not-verification.html",
  "title": "When the citation changes the answer",
  "part": "Reading financial reports",
  "intro": "NVIDIA reports two net income figures for periods ending July 28, 2024. The footnote leads to the right page. Does the passage the model saw include the words “three months”?",
  "next": [
   38,
   32
  ]
 },
 {
  "url": "06-evaluation-labels-before-scores.html",
  "title": "Where a score hides a mistake",
  "part": "Reading financial reports",
  "intro": "All 48 search checks passed after reranking. Looking at the individual results raises a narrower question. Would a check that accepts the right filing also catch a number from the wrong column?",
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
  "intro": "You switch to a second report while the first search is running. Two seconds later, the old answer arrives. The browser needs a rule for which request can still update the page.",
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
  "intro": "A revised report lands in yesterday’s folder under yesterday’s filename. The search index still contains the old numbers. How can the reader detect the change before answering?",
  "next": [
   1
  ]
 },
 {
  "url": "09-structured-data-rag.html",
  "title": "Arithmetic on the wrong rows",
  "part": "Reading financial reports",
  "intro": "How much of Horizon Photonics’ revenue came from Data Center Compute in fiscal 2025? With two divisions in view, the answer looks like 83.69%. Include a third row and it falls to 75.84%. Every sale in this fictional report stays the same.",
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
  "intro": "A model server lists its models in 35 milliseconds while short questions time out. The active worker is still reading a prompt of 236,798 tokens. How much of that work can the next question reuse?",
  "next": [
   29,
   31
  ]
 },
 {
  "url": "blog-weflow-harness.html",
  "title": "A missing public answer",
  "part": "Memory and permissions",
  "intro": "“What does the starter plan cost?” The public FAQ has the answer, yet in a four-document index three private memos outrank it and the customer sees an empty result.",
  "next": [
   12,
   13
  ]
 },
 {
  "url": "blog-weflow-02-rbac-ledger.html",
  "title": "Permissions before ranking",
  "part": "Memory and permissions",
  "intro": "Imagine a customer who can open a delivery notice from a link. They copy the word “Wednesday” into search. The results are empty. Where did the notice go?",
  "next": [
   11
  ]
 },
 {
  "url": "blog-weflow-03-mcp-pruner-ast.html",
  "title": "The tools an assistant can see",
  "part": "Memory and permissions",
  "intro": "A meeting assistant has permission to read a brief and check the time. Why does its menu also offer Send? A shortcut for small menus skips the permission check.",
  "next": [
   22
  ]
 },
 {
  "url": "blog-weflow-04-production-ops.html",
  "title": "Two workers, one job",
  "part": "Memory and permissions",
  "intro": "Worker A goes silent. Worker B takes over job 42 after 31 seconds. One second later A finishes. What stops its late result from overwriting B’s work?",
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
  "intro": "You post a corrected total to the team chat and the request times out. Did the team get the correction? Email poses the same problem when a reply goes missing.",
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
  "intro": "An app restarts while saving a weekly update. You fix a typo and save again. The reviewer still sees the typo. How can you tell which version was approved?",
  "next": [
   26,
   15
  ]
 },
 {
  "url": "blog-weflow-07-context-in-a-real-workflow.html",
  "title": "A reply moves into a group chat",
  "part": "Memory and permissions",
  "intro": "“Thursday approved” sounds like good news for Packaging, except the room that supplied that message belongs to another project.",
  "next": [
   19,
   15
  ]
 },
 {
  "url": "blog-weflow-08-qualify-one-record.html",
  "title": "An empty score column",
  "part": "Memory and permissions",
  "intro": "A sales report shows ten blank scores. The model had already written six when its reply cut off. Which companies actually need another review?",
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
  "intro": "A search for “release window” puts Packaging’s Thursday date first. The second result reveals Training’s private plans for Tuesday to someone who can read only the Packaging chat.",
  "next": [
   17
  ]
 },
 {
  "url": "blog-weflow-10-window-identity.html",
  "title": "The wrong chat after a restart",
  "part": "Memory and permissions",
  "intro": "A desktop assistant finds the same window number and the same title after a restart. The window now belongs to a different team. As with two servers sharing a model name, the label alone can mislead.",
  "next": [
   33
  ]
 },
 {
  "url": "agent-continue-blog.html",
  "title": "Behind a connected badge",
  "part": "Browser and email agents",
  "intro": "After a restart, the status light turns green. The browser still cannot open a local file. Two separate checks identify the running bridge version and show whether it accepted the browser’s key.",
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
  "intro": "At nine you allow desktop control. At noon you turn it off. At one, the assistant tries to click using its morning menu. Which component can still stop the click?",
  "next": [
   13,
   23
  ]
 },
 {
  "url": "blog-ac-03-l1-l6-recovery.html",
  "title": "A running bridge and a rejected key",
  "part": "Browser and email agents",
  "intro": "After a restart, the Windows bridge returns 200 on its health check and 403 on the browser’s status request. The second response says the bridge rejected the browser’s key.",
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
  "intro": "An installer restores yesterday’s working build after an update fails. A week later, clicking Rollback brings up that same build. Two saved paths explain what boots next.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-universal-email-mcp.html",
  "title": "A draft and a missing reply",
  "part": "Browser and email agents",
  "intro": "The connection drops while a supplier reply is on its way. The draft remains and Sent looks empty. As with a chat message that times out, a second attempt could deliver a duplicate.",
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
  "intro": "You approve “Rehearsal at noon.” A teammate changes “noon” to “one” in the same saved draft. Should the earlier approval still let the assistant send it?",
  "next": [
   16
  ]
 },
 {
  "url": "blog-email-03-oauth-cloud-deploy.html",
  "title": "A preview that writes to the wrong database",
  "part": "Browser and email agents",
  "intro": "Two email previews accept sign-in and disable sending. In one, saving a draft would still change a real mailbox. The difference lies in which database the preview opens.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-strata-01-moe-offload.html",
  "title": "Where the model weights live",
  "part": "Running models locally",
  "intro": "A 163.3 GB model file cannot fit on a graphics card with 24 GiB of memory. The machine also needs space for a growing conversation. Where does each part go?",
  "next": [
   29
  ]
 },
 {
  "url": "blog-strata-02-kv-mtp-262k.html",
  "title": "The cost of a longer conversation",
  "part": "Running models locally",
  "intro": "You paste a long server log into chat. Asking for the line number takes almost as long as the first search. Whether the server can reuse its earlier work depends partly on memory left after loading the model.",
  "next": [
   28,
   30
  ]
 },
 {
  "url": "qwen-serving-cutover.html",
  "title": "A fast reply from the standby model",
  "part": "Running models locally",
  "intro": "local-default streams at 55 tokens a second, yet the next question waits half a minute for its first word. Before comparing speeds, check which model answered each request.",
  "next": [
   33,
   28,
   29,
   31
  ]
 },
 {
  "url": "blog-strata-04-request-admission.html",
  "title": "A healthy service with a queue",
  "part": "Running models locally",
  "intro": "The model list loads in 35 milliseconds. A short chat times out. The logs show when the question arrived and when the client gave up. When did a worker start reading it?",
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
  "intro": "A customer asks about the 2025 warranty. The assistant says “12 months” and cites last year’s policy. Did search choose the wrong passage, or did the model ignore the right one?",
  "next": [
   5,
   30,
   31,
   33
  ]
 },
 {
  "url": "blog-strata-06-serving-identity.html",
  "title": "Two servers sharing a model name",
  "part": "Running models locally",
  "intro": "Two reports agree on 270 tokens. One credits the standby model with 200. The other credits it with all 270. Only the record of each reply shows where the work ran.",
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
  "intro": "The scanner asks where to send a file. The manual describes the same field as the source. Before proposing a correction, a writer needs to match the manual to the software and trace the file’s journey.",
  "next": [
   35,
   37
  ]
 },
 {
  "url": "blog-zebra-02-versioned-triage.html",
  "title": "One scanner, two manuals",
  "part": "Support and review",
  "intro": "Imagine a shipping label marked AB12. The operator can see those four characters in a photo. Can the scanner put them into an order form? A developer’s forum post names the manual they read. We still need the software version on the scanner.",
  "next": [
   37,
   34
  ]
 },
 {
  "url": "blog-zebra-03-rank-the-right-faq.html",
  "title": "An unchanged total hid a regression",
  "part": "Support and review",
  "intro": "After a search update, a guide to reading NFC tags moves into first place. A reboot guide slips to second. The score stays at two correct first results out of three.",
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
  "intro": "In our Forge × Zebra review, a missing version left a support question open. I built a separate prototype for CS 496. One test sets a minimum version of 15.0.90. What should the assistant do when a caller reports only “15.0”?",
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
  "intro": "A draft tells a technician to recover a scanner over Bluetooth. The source file passes the integrity checks. Reading the cited step reveals a USB cable.",
  "next": [
   5,
   37
  ]
 },
 {
  "url": "blog-debate-engine.html",
  "title": "The objection that disappeared",
  "part": "Support and review",
  "intro": "You click Export twice and receive two reports. One automated reviewer flags the race between requests. When the review summary arrives, the only warning has disappeared.",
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
  "intro": "A nurse’s shift runs from Tuesday at 10 p.m. to Wednesday at 6 a.m. Two automated reviewers respond. The specialist assigned to check the hours after midnight times out. Can the team rely on the review?",
  "next": [
   39,
   18
  ]
 },
 {
  "url": "blog-reviewreceipt-blind.html",
  "title": "The same answers in reverse order",
  "part": "Support and review",
  "intro": "One reviewer picks B and another picks A. Both chose the January internship summary. To interpret their votes, we need the order each reviewer saw.",
  "next": [
   42
  ]
 },
 {
  "url": "blog-reviewreceipt-02-no-winner.html",
  "title": "Agreement without a winner",
  "part": "Support and review",
  "intro": "Two reviewers have to choose between installing an update and keeping the current version. Looking at what each person clicked reveals agreement. Did either draft win?",
  "next": [
   41
  ]
 },
 {
  "url": "blog-osef-video-evidence.html",
  "title": "Finding the clip behind a plan",
  "part": "Video, data and writing",
  "intro": "You’re following a salmon recipe. The video assistant lists the next steps and offers to show you how. You press play. It opens the wrong recording. How can we tell whether the assistant found the right moment in the right video?",
  "next": [
   45,
   44
  ]
 },
 {
  "url": "blog-osef-02-benchmark-audit.html",
  "title": "Recounting the videos",
  "part": "Video, data and writing",
  "intro": "A five-step tutorial can show three different sequences of three steps. Play steps 1–3, then 2–4, then 3–5. That gives us three chances to check a planner, provided someone has marked where each step happens.",
  "next": [
   43,
   45
  ]
 },
 {
  "url": "blog-osef-03-reference-sensitivity.html",
  "title": "Different scores for the same clips",
  "part": "Video, data and writing",
  "intro": "Imagine two editors marking the same step in a tutorial. One saves a short clip. The other starts later and keeps more footage. Which cut comes closer to the action? The answer depends on how we mark the action itself.",
  "next": [
   44,
   43
  ]
 },
 {
  "url": "blog-llava-gi.html",
  "title": "A training image in the validation set",
  "part": "Video, data and writing",
  "intro": "All 322 saved answers lined up with their questions. Sixteen questions referred to one photograph the model had seen during training. Which results tell us how it handled new images?",
  "next": [
   47
  ]
 },
 {
  "url": "blog-llava-gi-02-question-through-inference.html",
  "title": "The question that reached the model",
  "part": "Video, data and writing",
  "intro": "“What color?” and “What shape?” appear beside the same blue circle in a spreadsheet. To see whether the model received either question, follow one row into the process that runs the model.",
  "next": [
   46
  ]
 },
 {
  "url": "blog-newspulse-cs310.html",
  "title": "The last headline before the cutoff",
  "part": "Video, data and writing",
  "intro": "An earnings announcement arrives at 5:30 p.m. in New York. Matching news and prices by date alone lets a stock backtest use that news to make a decision at 4 p.m.",
  "next": [
   49
  ]
 },
 {
  "url": "blog-newspulse-02-keep-the-run-together.html",
  "title": "Keeping a backtest together",
  "part": "Video, data and writing",
  "intro": "An analyst scores 90 days of Apple news, then switches to 30 days before loading prices. The edit changes which stories belong in the backtest. What should the dashboard keep?",
  "next": [
   48
  ]
 },
 {
  "url": "blog-academic-writing-skill.html",
  "title": "A shorter title, a harder choice",
  "part": "Video, data and writing",
  "intro": "Deleting “novel” clears every warning on a paper title. Like a sentence counter, the script can measure a change in wording. What does the shorter title actually promise?",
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
  "intro": "The same paragraph averages 5.8 words per sentence in one writing checker and 5.3 in the next. One version skips the closing sentence, “Transfer was weak.”",
  "next": [
   50
  ]
 }
];
