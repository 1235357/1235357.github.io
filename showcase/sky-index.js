window.knowledgeNotes = [
 {
  "url": "01-two-lifecycles.html",
  "title": "Indexing a report once",
  "part": "Reading financial reports",
  "intro": "Imagine asking an AI report reader for NVIDIA’s fiscal 2025 revenue and receiving a real figure from the wrong year. To trace where that slip began, I index a filing once so later questions can reuse the same passages, and rebuild when a revised report arrives so every citation matches the copy searched.",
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
  "intro": "Imagine checking a financial dashboard and hitting a blank answer box twice in one morning. One search found no supporting passage; the other timed out, or sat behind a request still waiting in the queue. Without clear status fields, both look identical.",
  "next": [
   31,
   7
  ]
 },
 {
  "url": "03-ranking-is-not-confidence.html",
  "title": "The top hit had the wrong year",
  "part": "Reading financial reports",
  "intro": "An analyst asks a search tool how first-quarter revenue changed from last year, and the top-scoring passage turns out to be an annual note about customer sales limits. Even after better ranking surfaces the right quarterly table, you still need one column heading to tell a single division’s sales from the company total.",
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
  "intro": "An analyst opens a search result showing net income of $5,310 and $3,020. Both year headings are still visible, yet the unit line telling whether those figures are in thousands or millions has been cut in two.",
  "next": [
   3,
   9
  ]
 },
 {
  "url": "05-generation-is-not-verification.html",
  "title": "When the citation changes the answer",
  "part": "Reading financial reports",
  "intro": "An analyst follows a footnote to page 4 of NVIDIA’s quarterly report after an AI reader reports $16,599 million in net income. Two columns on that page end on July 28, 2024, so verifying the answer means reading the passage the model saw to confirm the words “three months” sit above that amount.",
  "next": [
   38,
   32
  ]
 },
 {
  "url": "06-evaluation-labels-before-scores.html",
  "title": "Where a score hides a mistake",
  "part": "Reading financial reports",
  "intro": "Imagine celebrating a 100% pass rate after reranking lifted all 48 test questions to green. Inspecting the individual results revealed the catch: a search could find the right filing while the test left the quoted column unchecked.",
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
  "intro": "Suppose you are comparing two financial PDFs in a browser tool. You start a slow search on the first filing, realize you need the second filing instead, and switch documents before the first search finishes. Two seconds later, the old result lands, and the browser has to decide which worker still had permission to update the screen.",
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
  "intro": "Suppose an operations engineer drops a freshly revised quarterly report into the shared folder under yesterday’s familiar filename. The index on disk still points to yesterday’s page numbers and passages. I want the service to catch that mismatch at startup before any reader follows a broken citation.",
  "next": [
   1
  ]
 },
 {
  "url": "09-structured-data-rag.html",
  "title": "Arithmetic on the wrong rows",
  "part": "Reading financial reports",
  "intro": "An analyst asks an AI assistant what share of Horizon Photonics’ fiscal 2025 revenue came from Data Center Compute. Adding the two rows returned by text search puts the share at 83.69%, yet when I checked the original table, a third division sat on the next line. Including it lowered the share to 75.84%.",
  "next": [
   5,
   8
  ]
 },
 {
  "url": "10-production-scalability.html",
  "title": "The cost of asking twice",
  "part": "Reading financial reports",
  "intro": "Imagine checking a server whose monitor looks green because the model list loads in 35 milliseconds, while short chat questions time out on the same host. One slot is busy reading a prompt of 236,798 tokens before writing a single word.",
  "next": [
   29,
   31
  ]
 },
 {
  "url": "blog-weflow-harness.html",
  "title": "A missing public answer",
  "part": "Memory and permissions",
  "intro": "A prospective customer opens a company chat assistant and asks a straightforward question: “What does the starter plan cost?” The company already published a public FAQ page with that exact price, yet the welcome bot replies that it has no answer because three private memos outranked the public FAQ.",
  "next": [
   12,
   13
  ]
 },
 {
  "url": "blog-weflow-02-rbac-ledger.html",
  "title": "Permissions before ranking",
  "part": "Memory and permissions",
  "intro": "A support engineer tests the same customer question (“retention policy”) on two search paths in WeFlow. Plain keyword search surfaces the public help page right away, yet turning on hybrid search lets forty internal notes crowd that public page out of the keyword list.",
  "next": [
   11
  ]
 },
 {
  "url": "blog-weflow-03-mcp-pruner-ast.html",
  "title": "The tools an assistant can see",
  "part": "Memory and permissions",
  "intro": "Suppose you configure a read-only meeting reviewer assistant in WeFlow so it can check the clock and read a project brief without ever messaging customers. An innocent speed shortcut for short tool menus can still hand that assistant a “Send” button if it runs before the permission check.",
  "next": [
   22
  ]
 },
 {
  "url": "blog-weflow-04-production-ops.html",
  "title": "Two workers, one job",
  "part": "Memory and permissions",
  "intro": "Imagine a background worker claiming job 42 and going quiet for 32 seconds during a brief network stall. Assuming it crashed, the queue hands job 42 to a second worker. One second later, the first worker wakes up and posts its reply, threatening to overwrite its replacement’s work.",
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
  "intro": "Suppose you send a corrected daily total to a team chat room, watch the spinner freeze, and see “Request timed out.” Before clicking Send again, I would check the team’s chat room for a copy. An email draft raises the exact same uncertainty whenever a network reply disappears.",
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
  "intro": "Imagine typing a weekly project update, clicking Save just as the app restarts, reopening the workspace to fix a typo, and saving again, only to find the original typo still sitting in the review queue. Knowing why your edit vanished matters whenever a reviewer has to verify which version was approved.",
  "next": [
   26,
   15
  ]
 },
 {
  "url": "blog-weflow-07-context-in-a-real-workflow.html",
  "title": "A reply moves into a group chat",
  "part": "Memory and permissions",
  "intro": "During a busy launch week, seeing “Thursday approved” inside a chat reply looks like the exact green light the Packaging team hoped for. Then I checked the room that supplied the answer and realized that approval belonged to another project entirely.",
  "next": [
   19,
   15
  ]
 },
 {
  "url": "blog-weflow-08-qualify-one-record.html",
  "title": "An empty score column",
  "part": "Memory and permissions",
  "intro": "Imagine a sales manager opening Monday’s automated lead-screening report and finding ten blank score cells, even though the raw model log shows six valid scores before the reply cut off. A salesperson needs to tell which companies legitimately scored zero and which ones simply need another review.",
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
  "intro": "Suppose a Packaging teammate searches the workspace assistant for “release window.” A ranking hint puts Packaging’s tentative Thursday date first, yet the very next result exposes Training’s private plans for Tuesday. For someone authorized to read only the Packaging chat, even a second-place snippet reveals too much.",
  "next": [
   17
  ]
 },
 {
  "url": "blog-weflow-10-window-identity.html",
  "title": "The wrong chat after a restart",
  "part": "Memory and permissions",
  "intro": "Suppose a desktop assistant has prepared a reply for the Packaging team and is ready to paste it into their chat window. After an app restart, window 101 still displays the title “Support,” yet it now belongs to a different team entirely. As with two servers sharing a model name, a familiar label can send work to the wrong destination.",
  "next": [
   33
  ]
 },
 {
  "url": "agent-continue-blog.html",
  "title": "Behind a connected badge",
  "part": "Browser and email agents",
  "intro": "When you run long multi-step tasks in a browser assistant, a Windows bridge connects that tab to local files and private Linux servers. You restart your laptop, the badge turns green, yet the assistant still cannot read a file. Something answered locally, so you need to know whether it is the right bridge version and whether it accepted the browser’s key.",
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
  "intro": "Letting an assistant click your screen helps with repetitive forms only if turning access off works right away. At nine you allow desktop control; at noon you switch it off. At one it tries to click again using the morning’s menu of tools it thinks it can use.",
  "next": [
   13,
   23
  ]
 },
 {
  "url": "blog-ac-03-l1-l6-recovery.html",
  "title": "A running bridge and a rejected key",
  "part": "Browser and email agents",
  "intro": "After Windows restarts, your browser assistant stops running local commands, and the tempting fix is to reboot the service. Yet the Windows bridge already answers its health check with HTTP 200 before refusing the browser’s key with HTTP 403. I left the bridge running because restarting it could never fix a key mismatch.",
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
  "intro": "You update a local bridge, watch the new build crash at startup, and feel relieved when the installer restores yesterday’s version. A week later you click Rollback to step back one release earlier, yet the same bridge boots again. Two tiny pointer files decide what survives the next restart.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-universal-email-mcp.html",
  "title": "A draft and a missing reply",
  "part": "Browser and email agents",
  "intro": "Letting an AI send real email is nerve-wracking because a stray message cannot be unsent. Suppose you approve a supplier reply right before your connection drops. The draft remains and Sent looks empty, yet as with a chat message that times out, retrying could send it twice.",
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
  "intro": "Letting an AI send email feels safe only when the sent message matches the exact words you reviewed. You approve “Rehearsal at noon,” then a teammate changes “noon” to “one” in the same saved draft. Sending it now delivers a time you never approved.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-email-03-oauth-cloud-deploy.html",
  "title": "A preview that writes to the wrong database",
  "part": "Browser and email agents",
  "intro": "Moving an email assistant from a desktop script to a hosted cloud service means testing builds in preview environments first. Two previews let you sign in cleanly and keep sending turned off, yet in one of them, saving a draft writes a test message straight into the live database.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-strata-01-moe-offload.html",
  "title": "Where the model weights live",
  "part": "Running models locally",
  "intro": "Running a 125-billion-parameter model locally keeps private documents off cloud servers, yet the model file weighs 163.3 GB while a single workstation graphics card holds only 24 GiB. Even placing the busiest weights on the card still requires room for the conversation as it grows.",
  "next": [
   29
  ]
 },
 {
  "url": "blog-strata-02-kv-mtp-262k.html",
  "title": "The cost of a longer conversation",
  "part": "Running models locally",
  "intro": "You paste a huge server log into a local chat to find a failing request. Next, you ask a five-word follow-up for the line number and expect an instant reply, yet the wait is nearly as long again. Part of the reason lies in how much memory the weights leave free.",
  "next": [
   28,
   30
  ]
 },
 {
  "url": "qwen-serving-cutover.html",
  "title": "A fast reply from the standby model",
  "part": "Running models locally",
  "intro": "Suppose your team swaps a newer local model behind the shared alias local-default and tests it with a quick prompt: the reply streams smoothly at 55 tokens a second. Ten minutes later, a teammate submits a long document, and your next short question stalls for half a minute before printing its first word. Before blaming the new model, I would check which model answered.",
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
  "intro": "Imagine watching a local AI server’s health check answer in 35 milliseconds while every user asking a short chat question watches their screen spin until it times out before a reply arrives. That exact contradiction happened on November 8, and anyone watching the model list alone would have called the service healthy.",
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
  "intro": "A customer asks your support assistant about the 2025 warranty. The assistant confidently answers “12 months,” yet the citation points to last year’s policy. Most teams immediately blame the language model, but before swapping models or rewriting prompts, I would check whether the model ever saw the 2025 terms at all.",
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
  "intro": "When a primary server and local backup share one model alias, failover keeps users moving, yet usage reports can drift apart. Two reports agree a review used 270 tokens: one credits the local graphics card with 200, the other with all 270. To learn whether the standby model did the work, I needed the record of each reply.",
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
  "intro": "A warehouse developer sets up a handheld barcode scanner to send inventory files to a server. The device screen asks for a destination, yet the official manual calls that box a “source file.” Showing writers that conflict was straightforward, while advising what address to type takes checking the right version.",
  "next": [
   35,
   37
  ]
 },
 {
  "url": "blog-zebra-02-versioned-triage.html",
  "title": "One scanner, two manuals",
  "part": "Support and review",
  "intro": "A developer tries to configure a handheld barcode scanner to read printed text from shipping labels, yet the manual they opened only describes snapping photos. Before suggesting any setting, I would check which build the scanner runs.",
  "next": [
   37,
   34
  ]
 },
 {
  "url": "blog-zebra-03-rank-the-right-faq.html",
  "title": "An unchanged total hid a regression",
  "part": "Support and review",
  "intro": "Filtering common words out of a help-center search box lifted an NFC question to first place and pushed a reboot guide down to second, yet both search versions still scored two of three on the first try.",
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
  "intro": "“Our scanner is running 15.0,” a warehouse technician tells support. The official manual requires release 15.0.90, eighty-one patches newer than 15.0.9, so my CS 496 prototype stops and asks for that last number before letting an AI draft a reply.",
  "next": [
   34,
   38
  ]
 },
 {
  "url": "blog-cs496-02-audit-the-receipt.html",
  "title": "Following a sentence back to its source",
  "part": "Support and review",
  "intro": "An AI-drafted support reply tells a technician to recover a scanner over Bluetooth, and every automated file check passes. Open the cited manual page, though, and it specifies a USB cable, so I would keep the step the manual supports and cut the wireless advice.",
  "next": [
   5,
   37
  ]
 },
 {
  "url": "blog-debate-engine.html",
  "title": "The objection that disappeared",
  "part": "Support and review",
  "intro": "Click “Export report” twice when the button stalls and the server may launch two duplicate jobs. One automated reviewer catches that race between requests, yet GitHub shows zero warnings, so I traced the lone objection through the summary.",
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
  "intro": "A hospital scheduling app updates a nurse’s overnight shift from 10 p.m. Tuesday to 6 a.m. Wednesday. Two automated reviewers reply while the specialist checking midnight boundaries times out, so I would verify those missing hours before shipping the roster edit.",
  "next": [
   39,
   18
  ]
 },
 {
  "url": "blog-reviewreceipt-blind.html",
  "title": "The same answers in reverse order",
  "part": "Support and review",
  "intro": "Two reviewers compare two internship summaries to see which one warns applicants about the start date. One clicks B and the other clicks A, yet both chose the January draft; making sense of their votes meant checking which column held each draft.",
  "next": [
   42
  ]
 },
 {
  "url": "blog-reviewreceipt-02-no-winner.html",
  "title": "Agreement without a winner",
  "part": "Support and review",
  "intro": "Two support leads review competing reply drafts: one advises installing an update, the other keeping the current version. Both decline to choose, yet the report says they agree, so I checked what each person clicked before approving anything.",
  "next": [
   41
  ]
 },
 {
  "url": "blog-osef-video-evidence.html",
  "title": "Finding the clip behind a plan",
  "part": "Video, data and writing",
  "intro": "Can an AI assistant both write how-to steps and point straight to the video clip proving them? Our planner picked time bin 7 for two tasks: on soap making it matched every step in the right clip, whereas on salmon it jumped into the wrong video and missed step two.",
  "next": [
   45,
   44
  ]
 },
 {
  "url": "blog-osef-02-benchmark-audit.html",
  "title": "Recounting the videos",
  "part": "Video, data and writing",
  "intro": "A benchmark banner boasting 25,750 instructional videos sounds persuasive until you inspect the labels. Only 9,986 carried native annotations for the steps shown on screen, so we ranked planners strictly on those clean recordings.",
  "next": [
   43,
   45
  ]
 },
 {
  "url": "blog-osef-03-reference-sensitivity.html",
  "title": "Different scores for the same clips",
  "part": "Video, data and writing",
  "intro": "Freeze two video planners on the exact same how-to dataset without changing a single weight: one pools votes across overlapping clips, while the other picks a single best guess. Simply rounding start and end times flips which method wins.",
  "next": [
   44,
   43
  ]
 },
 {
  "url": "blog-llava-gi.html",
  "title": "A training image in the validation set",
  "part": "Video, data and writing",
  "intro": "In a medical visual question-answering study, all 322 saved answers matched their validation prompts cleanly. Checking image IDs told another story: 16 rows pointed to the exact same endoscopy photo, which had already appeared in training.",
  "next": [
   47
  ]
 },
 {
  "url": "blog-llava-gi-02-question-through-inference.html",
  "title": "The question that reached the model",
  "part": "Video, data and writing",
  "intro": "An evaluation spreadsheet lists “What color?” and “What shape?” beside the same image of a blue circle. Every cell looks neatly filled, even if a scripting bug stopped the runner from ever handing either question to the vision model.",
  "next": [
   46
  ]
 },
 {
  "url": "blog-newspulse-cs310.html",
  "title": "The last headline before the cutoff",
  "part": "Video, data and writing",
  "intro": "At 5:30 p.m. in New York, ninety minutes after the 4:00 p.m. market close, a company releases surprise earnings. Joining news and prices by calendar date puts that headline beside the 4:00 p.m. close, giving a stock backtest an impossible peek into the future.",
  "next": [
   49
  ]
 },
 {
  "url": "blog-newspulse-02-keep-the-run-together.html",
  "title": "Keeping a backtest together",
  "part": "Video, data and writing",
  "intro": "An analyst runs 90 days of Apple news sentiment in the NewsPulse console, then switches the dropdown to 30 days before clicking the next stage. That edit changes which stories belong in the backtest, so the console halts before comparing mismatched dates.",
  "next": [
   48
  ]
 },
 {
  "url": "blog-academic-writing-skill.html",
  "title": "A shorter title, a harder choice",
  "part": "Video, data and writing",
  "intro": "Delete the flagged hype word “novel” from a draft paper title and every automated linter warning disappears. Like a sentence counter, the script confirmed a surface edit while staying blind to whether the paper’s claim actually holds up.",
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
  "intro": "Run a prose-rhythm checker twice on the exact same unchanged paragraph and watch its average sentence length drop from 5.8 words to 5.3. An earlier version of my writing checker skipped the three-word ending “Transfer was weak,” while the next revision counted it.",
  "next": [
   50
  ]
 }
];
