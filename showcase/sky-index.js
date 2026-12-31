window.knowledgeNotes = [
 {
  "url": "01-two-lifecycles.html",
  "title": "Indexing a report once",
  "part": "Reading financial reports",
  "intro": "“How much revenue did NVIDIA earn in fiscal 2025?” The assistant quotes a number and links to the right row. A second question about 2024 points to that very row. How can the assistant reuse the report and still tell the years apart?",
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
  "intro": "Two readers see an empty answer box. One search finished without a supporting passage. The other found a table before the explanation timed out. The same empty box leaves both readers guessing what to do next.",
  "next": [
   31,
   7
  ]
 },
 {
  "url": "03-ranking-is-not-confidence.html",
  "title": "Two percentages and four missing amounts",
  "part": "Reading financial reports",
  "intro": "An analyst needs two years of first-quarter revenue for a company and its Compute division. The first search result says 6%. A second search finds the right quarter and says 14%. Where are the four dollar amounts, and which row belongs to the division?",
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
  "intro": "A search result pairs $5,310 and $3,020 with the correct years. The heading above the numbers starts halfway through a phrase, at millions). Where did the missing words go?",
  "next": [
   3,
   9
  ]
 },
 {
  "url": "05-generation-is-not-verification.html",
  "title": "When the citation changes the answer",
  "part": "Reading financial reports",
  "intro": "NVIDIA reports two net income figures for periods ending July 28, 2024. The footnote opens the right page. Did the excerpt sent to the model include the words “three months”?",
  "next": [
   38,
   32
  ]
 },
 {
  "url": "06-evaluation-labels-before-scores.html",
  "title": "Where a score hides a mistake",
  "part": "Reading financial reports",
  "intro": "All 48 questions pass the notebook’s evidence and refusal checks. The same run flags seven replies as partial. As in a search for a support article, one example shows what the overall score leaves out.",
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
  "intro": "You open a second report while the browser is still searching the first. Two seconds later an answer arrives for page 4. Both reports have a page 4. Which request may change the screen?",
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
  "intro": "A publisher corrects a table on page 4 and keeps the filename. The search service restarts, reports that it is ready and returns a passage from the old table. What did it check when it rebuilt the index?",
  "next": [
   1
  ]
 },
 {
  "url": "09-structured-data-rag.html",
  "title": "Arithmetic on the wrong rows",
  "part": "Reading financial reports",
  "intro": "Data Center Compute sold $11,240 million in fiscal 2025. In the fictional Horizon Photonics report that looks like 83.69% of revenue. Restore one missing division and the share falls to 75.84%. What changed in the calculation?",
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
  "intro": "A server lists its models in 35 milliseconds. A short chat times out. Yet the same server finishes reading 236,798 tokens in one request. If two questions begin with the same report, how much of that work can the second question reuse?",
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
  "intro": "“What does the starter plan cost?” The answer is on a public page. A search through four documents puts three private memos ahead of it. The customer gets an empty list.",
  "next": [
   12,
   13
  ]
 },
 {
  "url": "blog-weflow-02-rbac-ledger.html",
  "title": "Permissions before ranking",
  "part": "Memory and permissions",
  "intro": "A customer opens a delivery notice from a link and copies “Wednesday” into search. The notice contains that word. Why are the results empty?",
  "next": [
   11
  ]
 },
 {
  "url": "blog-weflow-03-mcp-pruner-ast.html",
  "title": "The tools an assistant can see",
  "part": "Memory and permissions",
  "intro": "The meeting assistant may read a brief and check the time. A shortcut for short menus also shows a Send button. Can the menu safely skip the permission check?",
  "next": [
   22
  ]
 },
 {
  "url": "blog-weflow-04-production-ops.html",
  "title": "Two workers, one job",
  "part": "Memory and permissions",
  "intro": "Worker A goes quiet. At second 31, worker B takes over job 42. At second 32, A returns a result for that same job. What keeps it from overwriting B’s work?",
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
  "intro": "You send a corrected total to the team chat. The connection drops. A teammate asks you to post it again. Could the first copy already be there? An email reply can go missing in the same way.",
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
  "intro": "The app closes while you save a weekly update. After restarting, you fix a typo and save again. The reviewer opens the draft and finds the same typo. Which words will the reviewer approve?",
  "next": [
   26,
   15
  ]
 },
 {
  "url": "blog-weflow-07-context-in-a-real-workflow.html",
  "title": "A reply moves into a group chat",
  "part": "Memory and permissions",
  "intro": "Packaging asks whether Thursday is confirmed. A search finds “Thursday approved.” Only the source of that message reveals that a different team made the decision.",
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
  "intro": "A sales team asks a model to score ten companies in one list. The reply cuts off midway through the seventh entry. Six entries are complete, yet all ten scores are blank in the report. Which companies need another review?",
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
  "intro": "A Packaging teammate searches for “release window.” Thursday comes first, just as expected. The second result gives away Training’s Tuesday plans to someone who can read only the Packaging chat.",
  "next": [
   17
  ]
 },
 {
  "url": "blog-weflow-10-window-identity.html",
  "title": "The wrong chat after a restart",
  "part": "Memory and permissions",
  "intro": "The assistant reopens a chat called “Support.” Its window number is still 101. This time a different team owns the chat. A familiar label can mislead in the same way as a shared model name.",
  "next": [
   33
  ]
 },
 {
  "url": "agent-continue-blog.html",
  "title": "Behind a connected badge",
  "part": "Browser and email agents",
  "intro": "The browser shows a green connection light after a restart. Opening a local file still fails. Which version of the Windows bridge answered, and did it accept this browser’s key?",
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
  "intro": "At 9 a.m. you allow desktop control. At noon you switch it off. At 1 p.m. the assistant requests a click from the menu it saved that morning. Where can that click still stop?",
  "next": [
   13,
   23
  ]
 },
 {
  "url": "blog-ac-03-l1-l6-recovery.html",
  "title": "A running bridge and a rejected key",
  "part": "Browser and email agents",
  "intro": "After a restart, the Windows bridge answers its health check with 200. The browser’s next request returns 403. The error beside that number tells us which check failed.",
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
  "intro": "A failed update leaves the app running on yesterday’s build. Now try Rollback. Will it open the older release or start yesterday’s build again? The answer depends on what the installer saved.",
  "next": [
   16
  ]
 },
 {
  "url": "blog-universal-email-mcp.html",
  "title": "A draft and a missing reply",
  "part": "Browser and email agents",
  "intro": "The network drops while a reply to a supplier is on its way. The draft remains visible, while Sent looks empty. Outbound mail also carries RFC 8058 one-click unsubscribe headers, and IMAP sync recovery clears resolved errors.",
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
  "intro": "You approve “Rehearsal at noon.” A teammate changes “noon” to “one” in the same draft. The Send button still sees the same draft number. What did you approve?",
  "next": [
   16
  ]
 },
 {
  "url": "blog-email-03-oauth-cloud-deploy.html",
  "title": "A preview that writes to the wrong database",
  "part": "Browser and email agents",
  "intro": "Imagine two test sites. Both let you sign in and both disable Send. On one of them, saving a draft would change a customer’s mailbox. Can you find that risk without writing a single draft?",
  "next": [
   16
  ]
 },
 {
  "url": "blog-strata-01-moe-offload.html",
  "title": "Where the model weights live",
  "part": "Running models locally",
  "intro": "The model file takes up 163.3 GB. The graphics card has 24 GiB. Even before a conversation starts growing, the machine has to decide which parts to keep on the card and which to keep in main memory.",
  "next": [
   29
  ]
 },
 {
  "url": "blog-strata-02-kv-mtp-262k.html",
  "title": "The cost of a longer conversation",
  "part": "Running models locally",
  "intro": "You paste a long server log into chat. A follow-up asks for just the line number. Why might that short question take nearly as long as the first? Start with the memory left after loading the model.",
  "next": [
   28,
   30
  ]
 },
 {
  "url": "qwen-serving-cutover.html",
  "title": "A fast reply from the standby model",
  "part": "Running models locally",
  "intro": "Imagine a server with a single slot. A reply from local-default streams at 55 tokens a second. The next question faces a half-minute queue delay. How long before the first word appears? Check which worker answered and when it started.",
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
  "intro": "The model list loads in 35 milliseconds. A short chat times out. The log shows when the question arrived and when the caller gave up. The missing timestamp is when the worker started reading.",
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
  "intro": "A customer asks about the 2025 warranty. The assistant says “12 months.” Look at the policy it cites. One reply quotes last year’s clause accurately. Another cites the right year but changes the number.",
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
  "intro": "Two reports both count 270 tokens. One credits the standby server with 200. The other credits it with all 270. Following each reply reveals where the extra 70 came from.",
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
  "intro": "The scanner calls a field “Target URI.” The manual calls it a source file. A writer investigating the discrepancy needs to match the manual to the software and follow one upload from start to finish.",
  "next": [
   35,
   37
  ]
 },
 {
  "url": "blog-zebra-02-versioned-triage.html",
  "title": "One scanner, two manuals",
  "part": "Support and review",
  "intro": "A scanner takes a clear photo of AB12. The order form stays empty. The developer wants the four characters to appear there automatically. Their forum post names a manual. Which software build is on the scanner?",
  "next": [
   37,
   34
  ]
 },
 {
  "url": "blog-zebra-03-rank-the-right-faq.html",
  "title": "An unchanged total hid a regression",
  "part": "Support and review",
  "intro": "A search update moves the guide to reading NFC tags into first place. The reboot guide slips to second. Two of the three searches still put the right page first. One developer now has to look farther.",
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
  "intro": "A missing software version left a question open in our Forge × Zebra review. I built a separate CS 496 prototype to examine that decision. One test sets a minimum of 15.0.90. What can the assistant tell a caller who says “15.0”?",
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
  "intro": "The technician reads “Recover over Bluetooth.” The file checks all pass. Then the reviewer opens the cited instruction and finds a USB cable.",
  "next": [
   5,
   37
  ]
 },
 {
  "url": "blog-debate-engine.html",
  "title": "The objection that disappeared",
  "part": "Support and review",
  "intro": "Two clicks on Export produce two reports. A reviewer spots the race between the requests. A teammate opens the review summary and finds no warning. Where did the objection go?",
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
  "intro": "A nurse works from 10 p.m. Tuesday to 6 a.m. Wednesday. Two automated reviewers return comments on a roster edit. The specialist assigned to check the hours after midnight times out. The team receives a summary. What did the review cover?",
  "next": [
   39,
   18
  ]
 },
 {
  "url": "blog-reviewreceipt-blind.html",
  "title": "The same answers in reverse order",
  "part": "Support and review",
  "intro": "One reviewer clicks B. Another clicks A. Both selected the summary that says the internship starts in January. To read their votes, we need the screen order each person saw.",
  "next": [
   42
  ]
 },
 {
  "url": "blog-reviewreceipt-02-no-winner.html",
  "title": "Agreement without a winner",
  "part": "Support and review",
  "intro": "Two reviewers read the same update ticket. The summary says they agree. Open their ballots and both have chosen “Cannot judge.” Which draft should go to the customer?",
  "next": [
   41
  ]
 },
 {
  "url": "blog-osef-video-evidence.html",
  "title": "Finding the clip behind a plan",
  "part": "Video, data and writing",
  "intro": "A video assistant picked clip 7 for a soap tutorial and again for a salmon recipe. The soap clip showed the right moment. The salmon clip came from the wrong video.",
  "next": [
   45,
   44
  ]
 },
 {
  "url": "blog-osef-02-benchmark-audit.html",
  "title": "Recounting the videos",
  "part": "Video, data and writing",
  "intro": "A five-step tutorial gives a planner three different clips to explain. Play steps 1–3, then 2–4, then 3–5. Checking those clips depends on knowing when each step happens.",
  "next": [
   43,
   45
  ]
 },
 {
  "url": "blog-osef-03-reference-sensitivity.html",
  "title": "Different scores for the same clips",
  "part": "Video, data and writing",
  "intro": "Two editors mark the same step in a tutorial. One keeps a short clip. The other starts later and keeps more footage. The preferred cut changes when the reference times move.",
  "next": [
   44,
   43
  ]
 },
 {
  "url": "blog-llava-gi.html",
  "title": "A training image in the validation set",
  "part": "Video, data and writing",
  "intro": "Sixteen of the 322 validation questions in LLaVA-GI ask about a single photograph. Its image ID also appears in the training records. The other 306 questions refer to 18 image IDs absent from the training list.",
  "next": [
   47
  ]
 },
 {
  "url": "blog-llava-gi-02-question-through-inference.html",
  "title": "What did the second program receive?",
  "part": "Video, data and writing",
  "intro": "A spreadsheet pairs “What color?” and “What shape?” with the same blue circle. Both rows look complete. The program that wrote those rows starts a second program to answer each question. How much of the question makes it across?",
  "next": [
   46
  ]
 },
 {
  "url": "blog-newspulse-cs310.html",
  "title": "The last headline before the cutoff",
  "part": "Video, data and writing",
  "intro": "An earnings headline arrives in New York at 5:30 p.m. The stock market closed at 4 p.m. Both events have the same date. A backtest that groups by date could give a simulated trader a headline from the future.",
  "next": [
   49
  ]
 },
 {
  "url": "blog-newspulse-02-keep-the-run-together.html",
  "title": "Keeping a backtest together",
  "part": "Video, data and writing",
  "intro": "An analyst scores 90 days of Apple news and then selects 30 days for prices. The ticker still says AAPL. Changing the dates changes which headlines belong in the comparison.",
  "next": [
   48
  ]
 },
 {
  "url": "blog-academic-writing-skill.html",
  "title": "A shorter title, a harder choice",
  "part": "Video, data and writing",
  "intro": "Deleting “novel” clears the last warning on a paper title. Like a sentence counter, the script can tell that the wording changed. Which part of the shorter title can a reader verify?",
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
  "intro": "A writing checker reports 5.8 words per sentence. A later version reads the same paragraph and reports 5.3. The difference comes down to three words at the end. “Transfer was weak.”",
  "next": [
   50
  ]
 }
];
