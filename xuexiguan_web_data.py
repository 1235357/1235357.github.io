"""Chapter-specific reading guides, exercises, and concepts for the web reader.

Covers all 51 engineering notes across 6 parts:
- practice: two-step exercises (ask, check, retry, compare) in plain text
- guide: three plain-English questions mapped to existing keys:
  - customer -> "Who is affected?"
  - pm       -> "How would we know it worked?"
  - engineer -> "What could break?"
- concepts: chapter-grounded engineering terms defined in plain English
"""

from __future__ import annotations

XGR_UNIT_DATA: dict[str, dict] = {
    # =========================================================================
    # Part I · Document RAG & Evidence Grounding (10 notes)
    # =========================================================================
    "01-two-lifecycles": {
        "practice": {
            "ask": (
                "Suppose a financial desk adds three new quarterly filings every 90 days and needs "
                "exact page citations for every revenue figure. An engineer suggests fine-tuning a "
                "7B model with low-rank adapters (LoRA) on past filings instead of building an "
                "offline index snapshot and querying it online. Which approach fits better, and why?"
            ),
            "check": (
                "Go with the offline index snapshot queried online. Fine-tuning bakes a fixed date "
                "cutoff into model weights, so every new filing goes stale until retraining and the "
                "model still cannot point to a verified page span. Keeping document preparation "
                "offline and lookup online separates slow indexing from each live question."
            ),
            "retry": (
                "Now keep the same filings, but change one thing: analysts already paste the "
                "verified excerpts into the prompt and only want the model to rewrite them in a "
                "fixed house accounting style and glossary that will stay unchanged for two years. "
                "Would you still rule out fine-tuning?"
            ),
            "compare": (
                "Here the answer flips because the moving piece changed from fresh facts to a "
                "stable writing format. In the first case, quarterly figures changed every 90 days "
                "and needed auditable page links, which suits retrieval. In the second case, the "
                "prompt supplies the live numbers while only the formatting rules stay fixed, so "
                "fine-tuning works without asking weights to memorize current figures."
            ),
        },
        "guide": {
            "customer": (
                "An analyst checking quarterly revenue who receives an outdated figure with no "
                "filing page or snapshot to trace it back to."
            ),
            "pm": (
                "Every answer links to a specific page in a hash-pinned filing snapshot, and "
                "questions outside the indexed period return an explicit refusal instead of a guess."
            ),
            "engineer": (
                "A newly published filing that has not been re-indexed yet, or a different embedding "
                "model used at query time than at index time, can still cause empty or mismatched hits."
            ),
        },
        "concepts": (
            (
                "Offline-Online Lifecycle Split",
                "Preparing and indexing documents once offline while answering each user question separately online, so parsing bugs stay distinct from search or prompt bugs.",
            ),
            (
                "Frozen Index Snapshot",
                "A read-only bundle of source-linked passages, the exact encoder name, and a SHA-256 content hash that connects the indexing build to live search.",
            ),
            (
                "REFUSE Evidence Gate",
                "A check during live answering that holds back generated prose and returns candidate excerpts whenever retrieved text does not support the question.",
            ),
        ),
    },
    "02-contracts-before-services": {
        "practice": {
            "ask": (
                "A dashboard calls POST /v1/query with an unexpected field top_k=8 and gets back "
                "HTTP 422 (extra_forbidden) with an empty answer. On-call wants to restart the "
                "search service and enable automatic retries. Should they do that, and which "
                "response fields settle what happened?"
            ),
            "check": (
                "Do not restart or auto-retry. Strict request validation rejected the unknown field "
                "with HTTP 422 before the search service ran even once. Checking HTTP status and "
                "error_code first shows this is a deterministic client payload bug, not a backend outage."
            ),
            "retry": (
                "Now remove the extra top_k field so validation passes. Retrieval succeeds with "
                "evidence_passed=true, then the optional language model times out with HTTP 504 "
                "(generation_timeout) while returning the verified passages. Can the dashboard "
                "safely display those returned passages to the user right now?"
            ),
            "compare": (
                "Yes—that one payload fix moved the response from pre-search rejection to usable "
                "retained evidence. In Case 1, HTTP 422 stopped before search and returned zero "
                "passages, requiring a client fix. In Case 2, the passages already cleared "
                "retrieval checks, so displaying them alongside a draft-timeout notice and "
                "X-Request-ID still lets the user inspect the source during a model outage."
            ),
        },
        "guide": {
            "customer": (
                "A dashboard user or integrating developer who sees a blank answer and cannot tell "
                "whether their request was malformed, no passage matched, or the model timed out."
            ),
            "pm": (
                "Malformed payloads return HTTP 422 with zero backend calls, zero-evidence queries "
                "return an explicit refusal, and a 504 model timeout still surfaces the verified "
                "passages and X-Request-ID."
            ),
            "engineer": (
                "An upstream proxy that strips X-Request-ID or replaces a 504 JSON body with a "
                "generic HTML error page will hide retained passages and blur client errors with outages."
            ),
        },
        "concepts": (
            (
                "Typed Failure Envelope",
                "A structured HTTP response pairing status code, machine-readable error_code, and evidence_passed so callers can tell a valid refusal apart from a broken service.",
            ),
            (
                "Strict Schema Rejection (422)",
                "Validating incoming JSON at the edge with extra fields forbidden so typos fail immediately before triggering retrieval or model work.",
            ),
            (
                "Partial-Evidence Retention",
                "Returning the passages that already passed retrieval checks even when the downstream text generator fails with HTTP 503 or 504.",
            ),
        ),
    },
    "03-ranking-is-not-confidence": {
        "practice": {
            "ask": (
                "Searching unfiltered embeddings for Horizon Photonics Q1 FY2026 revenue puts a "
                "full-year FY2025 customer-cap paragraph at rank 1 with cosine score 0.63. A "
                "teammate suggests raising the cosine threshold to 0.60 without adding filters. "
                "Will that keep the FY2025 paragraph out of rank 1?"
            ),
            "check": (
                "No. Because the FY2025 paragraph already scores 0.63, a 0.60 cutoff lets it straight "
                "through while risking legitimate Q1 passages near 0.60. Cosine similarity measures "
                "wording overlap, not factual fit; filtering to Q1 FY2026 metadata before ranking "
                "must remove FY2025 passages upfront."
            ),
            "retry": (
                "Now turn on Q1 FY2026 metadata pre-filtering before ranking, fuse keyword search "
                "(BM25) and dense embeddings with Reciprocal Rank Fusion (k=60), and rerank the "
                "top 20 candidates—placing the real Q1 revenue table at rank 6 in the initial "
                "pool. Does reranking now have what it needs to promote that table to rank 1?"
            ),
            "compare": (
                "Yes—adding metadata pre-filtering excluded the FY2025 decoy before Top-K scoring, "
                "and landing at rank 6 puts the Q1 table inside the reranker's Top-20 window. In "
                "Case 1, raising a score cutoff could not remove an eligible-looking wrong-year "
                "paragraph; in Case 2, pre-filtering plus sufficient first-stage recall lets the "
                "cross-encoder promote the right table."
            ),
        },
        "guide": {
            "customer": (
                "An analyst asking about Q1 FY2026 revenue who gets handed a fluent answer built "
                "from a full-year FY2025 paragraph that merely shared similar wording."
            ),
            "pm": (
                "Filtering by fiscal period removes wrong-year paragraphs before Top-K scoring, and "
                "the right revenue passage climbs into the top candidates across hybrid search and reranking."
            ),
            "engineer": (
                "If period metadata is missing or mislabeled at ingestion, strict pre-filtering can "
                "silently drop the real answer—and if first-stage search misses a passage past Top-K, "
                "no reranker can rescue it."
            ),
        },
        "concepts": (
            (
                "Metadata Pre-Filtering",
                "Removing documents from the wrong company, time period, or permission group before computing similarity scores so decoys cannot take Top-K slots.",
            ),
            (
                "Reciprocal Rank Fusion (RRF)",
                "Combining keyword and vector rankings by summing 1 / (k + rank) from each list, avoiding fragile attempts to compare raw BM25 and cosine scores directly.",
            ),
            (
                "Two-Stage Recall Ceiling",
                "The hard limit of reranking: a second-stage cross-encoder can only promote passages that first-stage retrieval already included in its candidate shortlist.",
            ),
        ),
    },
    "04-preserve-evidence-before-embedding": {
        "practice": {
            "ask": (
                "A fixed 512-unit splitter cuts a PDF table so chunk 2 keeps the Net income row "
                "($5,310 and $3,020) and year headers, but begins with the clipped fragment "
                "'millions)' because the table title stayed in chunk 1. Can switching to a better "
                "embedding model recover the missing currency unit during search?"
            ),
            "check": (
                "No. Once chunking cuts the table title away from the numbers before indexing, no "
                "embedding model or prompt can prove whether 'millions)' meant USD millions, EUR "
                "millions, or share counts. Table titles, units, and exact character offsets have "
                "to stay attached during ingestion."
            ),
            "retry": (
                "Keep small child chunks for sharp search matching, but attach a pointer from each "
                "child back to its intact parent table holding the full title, unit scale, and "
                "column headers, and expand every hit to that parent before answering. Does the "
                "answer stage now recover the full currency scale and column headers?"
            ),
            "compare": (
                "It does—that single structural link reverses the loss. In Case 1, standalone "
                "fixed slices dropped the header permanently before embedding. In Case 2, the "
                "small chunk only locates the match, while expanding to the parent table restores "
                "the full title, currency unit, and headers before any number is read."
            ),
        },
        "guide": {
            "customer": (
                "A financial reader who risks a thousand-fold unit mistake—or loses the ability to "
                "highlight the exact source passage—after chunking slices a table apart."
            ),
            "pm": (
                "Clicking a retrieved chunk highlights the exact UTF-16 character span on the "
                "original PDF page, and every numeric row arrives with its table title, column "
                "dates, and currency unit intact."
            ),
            "engineer": (
                "Multi-page tables that omit repeated headers on page two, or scanned image tables "
                "where PDF text extraction yields broken reading order, can still detach numbers "
                "from their units unless layout checks catch them."
            ),
        },
        "concepts": (
            (
                "UTF-16 Span Offset",
                "Exact [start, end) character positions tracked without splitting emoji or surrogate pairs so any chunk maps straight back to the source PDF text.",
            ),
            (
                "Header Decapitation",
                "Cutting a table at an arbitrary character count so numeric rows end up in one chunk while the title, currency scale, or column dates stay behind in another.",
            ),
            (
                "Parent-Child Expansion",
                "Indexing short child passages for focused search while fetching the larger parent table or section whenever a child matches, keeping full context intact.",
            ),
        ),
    },
    "05-generation-is-not-verification": {
        "practice": {
            "ask": (
                "A local model finishes cleanly, outputs valid JSON with insufficient_evidence set "
                "to false, and cites chunk E4 where 16,599 appears verbatim. However, E4 flattens "
                "both three-month (16,599) and six-month (31,480) columns under repeated July 28 "
                "dates. Does passing JSON schema and citation checks prove the three-month figure "
                "is right?"
            ),
            "check": (
                "No. Schema validation only checks JSON syntax, and citation checks only confirm "
                "that chunk E4 was in the prompt. When flattened text repeats the same date across "
                "two durations, copying a real number does not prove which column it came from; "
                "treat the draft as unverified until row and period alignment are checked."
            ),
            "retry": (
                "Suppose a better table parser now labels E4's three-month and six-month columns "
                "clearly, and you compare two five-chunk prompt layouts: Layout A places the top "
                "two chunks in middle slots 3 and 4 with footnotes at slots 1 and 5, while Layout B "
                "orders them edges-first ([E1, E3, E5, E4, E2]). Which layout better protects "
                "recall of the key facts, and why?"
            ),
            "compare": (
                "Layout B protects recall better even though both prompts contain identical tokens. "
                "In Case 1, valid JSON hid an unverified flattened column. Once columns are fixed, "
                "prompt order still matters because models often drop details in the middle trough; "
                "edges-first packing puts top evidence at the boundaries at zero extra token cost."
            ),
        },
        "guide": {
            "customer": (
                "A reader trusting a cleanly formatted, cited AI summary that quietly pulled a "
                "six-month figure into a three-month question or mixed unmatched periods."
            ),
            "pm": (
                "Drafts are labeled unverified until an independent check confirms the claimed "
                "number matches the exact row, duration, and unit in the cited source—not just "
                "valid JSON syntax."
            ),
            "engineer": (
                "Flattened PDF columns with repeated dates, or subtle arithmetic done inside model "
                "prose instead of an external calculator, can still pass schema and citation-ID "
                "checks while stating the wrong fact."
            ),
        },
        "concepts": (
            (
                "Format vs. Factual Verification",
                "Checking that output follows JSON syntax and cites a prompt chunk only proves the model copied text; factual verification independently confirms the row, period, and unit match the question.",
            ),
            (
                "Edges-First Packing",
                "Placing the highest-ranked passages at the start and end of the prompt ([E1, E3, E5, E4, E2]) so key evidence avoids the middle zone where models often drop details.",
            ),
            (
                "External Math Offloading",
                "Running sums, shares, and growth rates in deterministic code on verified operands rather than letting a language model do arithmetic in prose.",
            ),
        ),
    },
    "06-evaluation-labels-before-scores": {
        "practice": {
            "ask": (
                "A 48-query benchmark displays 48/48 passing rows, yet row eval-07 answers a "
                "FY2023 question from a FY2025 table and logs Period OK: FAIL. Should the team "
                "trust the 100% pass rate and ship this retrieval update?"
            ),
            "check": (
                "Hold the release. That benchmark row only checked whether the expected document "
                "appeared in context, left structuredQueryId empty, and ignored the Period OK: FAIL "
                "flag. A headline pass rate only reflects what its labels actually test."
            ),
            "retry": (
                "Now tighten every ground-truth label to pin exact metric, period, date, and unit, "
                "and when comparing Candidate A against Candidate B with an LLM judge, swap A/B "
                "display order across runs and calibrate against human-labeled gold pairs. Does "
                "this setup now catch both wrong-year hits and judge position bias?"
            ),
            "compare": (
                "Yes—pinning cell-level labels closes the wrong-year blind spot, while A/B order "
                "swapping and human calibration catch position and length biases. In Case 1, a "
                "document-only pass rule hid Period OK: FAIL inside 48/48; in Case 2, strict "
                "period/unit checks and calibrated grading expose regressions before launch."
            ),
        },
        "guide": {
            "customer": (
                "Product and engineering teams shipping a retrieval update because a dashboard hit "
                "100% while wrong-year answers or dropped secondary sources slip into production."
            ),
            "pm": (
                "Every test case pins the exact document, period, metric, and unit, and failures "
                "report separately across document misses, period drift, table errors, and bad refusals."
            ),
            "engineer": (
                "A large check count across a small set of filings can still miss unsupported report "
                "layouts, and an uncalibrated LLM judge can reward longer or first-listed answers "
                "even when the labels are clean."
            ),
        },
        "concepts": (
            (
                "Four-Bucket Failure Taxonomy",
                "Sorting failed queries into document misses (A), wrong-period hits (B), table or split errors (C), and refusal mistakes (D) before tuning prompts or models.",
            ),
            (
                "RAG Triad",
                "Checking three links separately—whether retrieved passages fit the question, whether the draft sticks to those passages, and whether the draft answers the user.",
            ),
            (
                "Judge Bias Calibration",
                "Swapping Candidate A and B display order and testing filler sentences against human-labeled examples to see whether an automated LLM grader favors length or position.",
            ),
        ),
    },
    "07-operational-receipts": {
        "practice": {
            "ask": (
                "In the Browser Inspector, a reader starts indexing PDF A, immediately switches to "
                "PDF B, and two seconds later PDF A's background worker posts a message with kind "
                "set to result. If the UI commits any message whose kind is result, which PDF's "
                "citations end up displayed on screen?"
            ),
            "check": (
                "PDF A's citations end up displayed over PDF B because the late reply overwrote "
                "active state. Switching files has to bump documentEpoch and cancel the prior job "
                "so late worker messages are rejected for identity mismatch."
            ),
            "retry": (
                "Now keep PDF A loaded without swapping files, and click Clear Question to run a "
                "new query against the same PDF. Should the controller keep documentEpoch "
                "unchanged and reuse the already-parsed pages and chunks?"
            ),
            "compare": (
                "Keep documentEpoch unchanged—clearing a question resets only search output, "
                "leaving the source bytes untouched. In Case 1, swapping PDF A for PDF B "
                "invalidated every cached page and chunk, so documentEpoch had to advance. In "
                "Case 2, holding documentEpoch steady preserves parsed chunks and vectors while "
                "starting a fresh query cleanly."
            ),
        },
        "guide": {
            "customer": (
                "A reader comparing local PDFs in the browser who swaps files quickly and could "
                "otherwise see ghost citations from the previous document."
            ),
            "pm": (
                "Swapping files drops any late background worker replies with an identity-mismatch "
                "receipt, while clearing a question keeps parsed pages and chunks ready for instant reuse."
            ),
            "engineer": (
                "Calling worker.terminate() produces no completion callback, so forgetting explicit "
                "session-side cancellation or reusing an operation ID across retries can leave the "
                "UI stuck in a loading state."
            ),
        },
        "concepts": (
            (
                "Commit Epoch Fencing",
                "Attaching a rising documentEpoch and unique operationId to every background job so stale replies from an older file or canceled run are ignored before updating the UI.",
            ),
            (
                "Operation Ownership Tuple",
                "The fixed (runtimeId, documentEpoch, operationId) tag carried by each worker task to keep retries, cancellations, and file swaps from colliding.",
            ),
            (
                "Artifact Lifecycle Scope",
                "Keeping parsed pages and chunks alive when only the question resets, while wiping all derived indexes together whenever the source file changes.",
            ),
        ),
    },
    "08-source-bound-startup": {
        "practice": {
            "ask": (
                "An engineer starts the corpus API with valid registry, manifest, and chunks files "
                "while deliberately leaving both statement_source_dir and "
                "statement_fiscal_declarations unset. Should the server start listening in "
                "lexical-only mode (serving /v1/query 200 and /v1/statement-candidates 503), or "
                "abort startup?"
            ),
            "check": (
                "Start listening in lexical-only mode. Leaving both optional statement paths unset "
                "cleanly turns that route off with a typed 503 STATEMENT_INDEX_NOT_CONFIGURED "
                "while serving the verified lexical corpus. Startup should abort on half-configured "
                "or corrupted inputs, not on an intentionally disabled optional feature."
            ),
            "retry": (
                "Now set statement_source_dir while leaving statement_fiscal_declarations blank—or "
                "append a single newline to chunks.jsonl after the manifest hash was computed. "
                "Should the server still start listening, or abort before opening the HTTP port?"
            ),
            "compare": (
                "Startup flips from listening cleanly to aborting before opening the port. In "
                "Case 1, omitting both optional paths formed a consistent feature toggle. In "
                "Case 2, supplying only half a pair or drifting by one byte breaks corpus "
                "verification, so failing fast stops /readyz from reporting green over unverified data."
            ),
        },
        "guide": {
            "customer": (
                "Operators deploying an updated document index—and users querying it—who would "
                "otherwise hit mismatched manifests, missing pages, or silently broken optional routes."
            ),
            "pm": (
                "A one-byte edit to chunks.jsonl or a half-configured optional path aborts startup "
                "before the port opens, while cleanly omitting both optional paths serves lexical "
                "search and returns a typed 503 on the disabled route."
            ),
            "engineer": (
                "If files on disk are replaced mid-boot between initial hash verification and index "
                "loading, startup can bind stale data unless a post-assembly digest recheck catches "
                "the change—and runtime edits after startup require reloading a fresh snapshot."
            ),
        },
        "concepts": (
            (
                "Fail-Fast Startup Closure",
                "Checking file SHA-256 hashes and page-number bounds at boot and refusing to open the HTTP port if anything fails to match.",
            ),
            (
                "All-or-Nothing Optional Pair",
                "Allowing two linked optional settings to be omitted together to turn a feature off, while aborting startup if only one of the pair is provided.",
            ),
            (
                "Post-Assembly TOCTOU Recheck",
                "Re-hashing source files once more after loading the index into memory so a file modified mid-startup is caught before traffic arrives.",
            ),
        ),
    },
    "09-structured-data-rag": {
        "practice": {
            "ask": (
                "Asked for Data Center Compute's share of FY2025 revenue, vector search returns "
                "top-2 chunks listing two segments ($11,240M and $2,190M) while missing the third "
                "segment ($1,390M). The model accurately computes 11,240 / (11,240 + 2,190) = "
                "83.69% from those chunks. Is that revenue share trustworthy?"
            ),
            "check": (
                "No. Even exact division is wrong when top-k search drops Sovereign Cloud Systems "
                "($1,390M) from the denominator, inflating the true 75.84% (over $14,820M) to "
                "83.69%. Totals, shares, and growth rates need a table or SQL tool that reads every "
                "row in the table."
            ),
            "retry": (
                "Now route the FY2025 share question to the deterministic table tool, which sums "
                "all three segment rows and returns tableId tbl-segment-fy2025, fiscalPeriod "
                "FY2025, unit USD millions, and share 75.84%. If the caller checks exact period "
                "and unit equality before accepting the output, is 75.84% safe to publish?"
            ),
            "compare": (
                "Yes—pairing full-table execution with strict period and unit checks fixes Case 1's "
                "truncated denominator. Earlier, top-2 chunk retrieval dropped $1,390M from the "
                "sum; here, reading every row deterministically and asserting exact fiscalPeriod "
                "and USD millions yields an auditable 75.84% while still rejecting soft topic "
                "matches from another year such as FY2023."
            ),
        },
        "guide": {
            "customer": (
                "An analyst asking for totals, segment shares, or year-over-year ratios who could "
                "get mathematically clean numbers computed over missing rows or the wrong fiscal year."
            ),
            "pm": (
                "Numeric aggregation questions route to a read-only table or SQL path covering every "
                "row, and the response verifies matching tableId, fiscalPeriod, and currency units "
                "before showing a ratio."
            ),
            "engineer": (
                "A structured tool that matches tables by loose topic similarity—or combines two "
                "tables using different units such as millions versus billions—will still return "
                "wrong figures with matched=true unless exact period and unit checks block it."
            ),
        },
        "concepts": (
            (
                "Denominator Truncation",
                "Getting a wrong sum or percentage share because top-k passage search dropped one or more rows from the table before arithmetic ran.",
            ),
            (
                "Structured Tool Routing",
                "Sending sums, percentages, and comparisons to a read-only table or SQL query while using passage search for narrative explanations.",
            ),
            (
                "Soft-Match Period Trap",
                "A table lookup returning a wrong-year table with matched=true because it matched the topic words loosely instead of enforcing an exact fiscal-period check.",
            ),
        ),
    },
    "10-production-scalability": {
        "practice": {
            "ask": (
                "An ingestion pipeline parses PDFs on CPU at 120 chunks/s, embeds on GPU at 200 "
                "chunks/s, and writes to the vector store at 160 chunks/s. The team plans to double "
                "GPU replicas to cut nightly re-indexing time in half. What happens to end-to-end "
                "throughput?"
            ),
            "check": (
                "Throughput stays stuck at 120 chunks/s—the minimum of (120, 200, 160)—because CPU "
                "PDF parsing is the slowest stage and the GPUs are already waiting on it. Measure "
                "each stage first, scale CPU parsing instead, and save vectors to Parquet before "
                "writing to the vector store."
            ),
            "retry": (
                "Instead of adding GPUs, scale CPU PDF parsing from 120 to 190 chunks/s while GPU "
                "embedding stays at 200 and vector-store writes stay at 160 chunks/s. Does "
                "end-to-end throughput rise—and what steady-state rate does it reach?"
            ),
            "compare": (
                "Yes, throughput climbs from 120 to 160 chunks/s, though it stops short of 190. "
                "In Case 1, adding GPUs changed nothing because CPU parsing capped the pipeline "
                "at 120. In Case 2, raising CPU parsing past 160 shifted the active bottleneck "
                "downstream to vector-store writes at min(190, 200, 160) = 160 chunks/s."
            ),
        },
        "guide": {
            "customer": (
                "Engineers funding nightly document refreshes—and users waiting on slow first "
                "tokens—when hardware upgrades miss the real bottleneck or caches reuse stale years."
            ),
            "pm": (
                "Each pipeline stage reports its own throughput, scaling the slowest stage visibly "
                "lifts end-to-end rate, and cached answers miss cleanly whenever fiscal year, "
                "corpus version, or caller scope changes."
            ),
            "engineer": (
                "A semantic cache keyed only on prompt similarity can serve last year's filing for "
                "a new year's question, and speeding up one ingestion stage without watching "
                "downstream write pressure just shifts the queue."
            ),
        },
        "concepts": (
            (
                "Minimum-Stage Bottleneck",
                "The rule that a streaming pipeline runs no faster than its slowest stage across CPU parsing, GPU embedding, and vector-store writes.",
            ),
            (
                "Qualifier-Keyed L2 Cache",
                "Caching full answers under an explicit key—entity, fiscal period, corpus version, and caller scope—so a new year or revision never reuses an old reply.",
            ),
            (
                "Parquet Replay Checkpoint",
                "Saving computed chunks, vectors, and model version to Parquet files between embedding and database writes so a sink retry never wastes GPU compute.",
            ),
        ),
    },

    # =========================================================================
    # Part II · Scoped Context, RBAC & Multi-Agent Harnesses (10 notes)
    # =========================================================================
    "blog-weflow-harness": {
        "practice": {
            "ask": (
                "An onboarding assistant with the welcoming role searches a shared index containing "
                "three internal memos (scores 14.2, 13.8, 12.9) and one public pricing FAQ (score "
                "6.4). If search grabs the global top 3 first and filters out restricted rows "
                "afterward, what comes back?"
            ),
            "check": (
                "Nothing—zero hits. The three higher-scoring internal memos fill all three top-3 "
                "slots and then get stripped out, starving the legitimate public FAQ while hinting "
                "that hidden records exist. Filter allowed domains in SQL WHERE before LIMIT so "
                "top 3 only ranks rows the caller may read."
            ),
            "retry": (
                "Now move the welcoming role filter into SQL WHERE before LIMIT 3 and run the "
                "same query again—and also enforce write precedence (user_fact > verified_system "
                "> ai_candidate) when an automated summary tries to update an existing user_fact "
                "key. What returns at rank 1, and does the confirmed fact stay intact?"
            ),
            "compare": (
                "The public pricing FAQ now returns cleanly at rank 1, and the confirmed customer "
                "fact stays intact. Moving role filtering before LIMIT fixed Case 1's read-time "
                "starvation, while separating write-time provenance locks prevents unreviewed AI "
                "summaries from overwriting verified human facts."
            ),
        },
        "guide": {
            "customer": (
                "A customer-facing assistant user who gets empty search answers—or sees internal "
                "notes leak or confirmed account facts overwritten by an automated summary."
            ),
            "pm": (
                "Running the same query as welcoming versus internal roles returns the eligible "
                "public FAQ instead of zero hits, and writing an ai_candidate entry cannot replace "
                "an existing user_fact on the same key."
            ),
            "engineer": (
                "If a new caller role is left unmapped in the domain table, or if a downstream "
                "tool bypasses the SQL filter and reads raw tables directly, scoped search boundaries "
                "fail open unless every entry point checks permissions."
            ),
        },
        "concepts": (
            (
                "Pre-LIMIT RBAC Filter",
                "Checking which document domains a caller role may read inside the SQL WHERE clause before taking the top k rows, instead of stripping forbidden rows afterward.",
            ),
            (
                "Post-Filter Starvation",
                "Getting zero search hits even though permitted documents exist, because higher-scoring restricted rows took every top-k slot before being filtered out.",
            ),
            (
                "Provenance Rank Lock",
                "A write-priority ladder (user_fact above verified_system above ai_candidate) that stops unreviewed AI summaries from overwriting confirmed human facts.",
            ),
        ),
    },
    "blog-weflow-02-rbac-ledger": {
        "practice": {
            "ask": (
                "A hybrid search endpoint receives a request with an unrecognized role string "
                "'contractor_temp'. A teammate suggests defaulting unknown roles to 'welcoming' "
                "so onboarding demos keep working during permission syncs. What should hybrid "
                "search actually do?"
            ),
            "check": (
                "Reject it fail-closed. An unknown role must never widen access; hybrid search "
                "refuses the query outright, and lexical search falls back at most to public_client. "
                "Defaulting to welcoming would quietly expose welcoming_showcase records to callers "
                "whose permissions were never verified."
            ),
            "retry": (
                "Now send a verified sales role across a 20-turn session where four turns carry a "
                "restricted privacy flag, and build a compacted prompt summary plus the last 4 "
                "turns strictly at read time from an append-only SQLite raw turns table. Does "
                "this keep audit history intact while excluding private turns from the prompt?"
            ),
            "compare": (
                "Yes—read-time compaction over an append-only ledger protects both privacy and "
                "auditability. In Case 1, failing closed stopped an unrecognized role from widening "
                "visibility. In Case 2, a verified role gets a compact prompt built solely from "
                "eligible turns while every original message remains preserved in SQLite."
            ),
        },
        "guide": {
            "customer": (
                "Team members in shared chat workspaces whose private turns could otherwise leak "
                "into compacted summaries or surface to users with lower-tier access."
            ),
            "pm": (
                "Unknown roles are rejected fail-closed in hybrid search, privacy-flagged turns "
                "never appear in compacted prompt views, and all original messages remain intact "
                "in the raw turns table."
            ),
            "engineer": (
                "If a privacy flag is applied only after a summary was already generated and cached, "
                "or if lexical search scans exceed the bounded 40-hit window without pre-filtering, "
                "restricted content can still leak or drop valid hits."
            ),
        },
        "concepts": (
            (
                "Four-Tier Domain Matrix",
                "A cumulative access map linking client, welcoming, sales, and dev roles to public_client, welcoming_showcase, private_company, and internal_dev data.",
            ),
            (
                "Append-Only Context Ledger",
                "Storing every raw conversation turn permanently with its intake privacy flag so prompt compaction never erases the original record.",
            ),
            (
                "Read-Time Compaction",
                "Building a shorter prompt summary plus recent turns on demand from eligible rows, leaving the stored raw turn history untouched.",
            ),
        ),
    },
    "blog-weflow-03-mcp-pruner-ast": {
        "practice": {
            "ask": (
                "A read-only reviewer session is given 4 MCP tools—two read tools and two write "
                "tools—while the pruner's size-saving threshold is 20 tools. If the pruner returns "
                "early whenever there are 20 or fewer tools, what lands in the reviewer's prompt?"
            ),
            "check": (
                "Both write tools end up in the prompt because the size shortcut skipped the "
                "read-only filter. Safety filtering cannot live behind a list-length optimization: "
                "the read-only allowlist check must run first on every call, and fail closed to an "
                "empty list if no registry is provided."
            ),
            "retry": (
                "Reorder the pruner so read-only allowlist filtering always runs before the "
                "20-tool threshold, and enforce the same read-only allowlist inside the MCP "
                "dispatch handler. What happens now if a buggy client tries calling "
                "schedule_create directly by name?"
            ),
            "compare": (
                "Both layers hold: discovery never advertises schedule_create (while keeping "
                "prefix-cache order intact), and the runtime handler rejects the direct by-name "
                "call cleanly. In Case 1, putting a size shortcut ahead of safety leaked write "
                "schemas into the prompt; in Case 2, pairing discovery pruning with handler "
                "enforcement closes both prompt exposure and direct-call bypasses."
            ),
        },
        "guide": {
            "customer": (
                "Teams running read-only AI reviewers—or merging parallel agent branches—who risk "
                "unintended writes or broken function calls slipping past clean Git merges."
            ),
            "pm": (
                "A read-only session receives only allowlisted inspection tools (cutting 34 tools "
                "down to 11) even below the 20-tool threshold, and parallel worktree merges fail "
                "fast when a direct caller's argument count breaks."
            ),
            "engineer": (
                "Discovery pruning never replaces runtime dispatch checks inside tool handlers, and "
                "a static Python AST arity check only sees direct call sites—dynamic getattr calls "
                "or runtime keyword unpacking can still slip through."
            ),
        },
        "concepts": (
            (
                "Pre-Exit Safety Filter",
                "Running the read-only tool allowlist before any list-size shortcut and returning an empty list if no registry exists, so small tool sets never bypass permissions.",
            ),
            (
                "Prefix-Safe Tool Ordering",
                "Keeping the remaining tools in their original relative order after pruning so prompt prefix caches stay valid across turns.",
            ),
            (
                "Zero-Token AST Merge Gate",
                "Parsing Python syntax trees across parallel Git worktrees to catch mismatched function argument counts that line-based Git merges miss, without calling an LLM.",
            ),
        ),
    },
    "blog-weflow-04-production-ops": {
        "practice": {
            "ask": (
                "Worker A claims task 42 on a 30-second lease and stalls. At 31 seconds Worker B "
                "reclaims task 42, and at 32 seconds Worker A wakes up and submits a completion "
                "carrying only task_id=42. If the hub checks task_id alone, what happens?"
            ),
            "check": (
                "Worker A's late reply overwrites or closes task 42 right under Worker B. A bare "
                "task ID cannot tell attempt 1 from attempt 2; issuing a fresh lease_token inside "
                "SQLite BEGIN IMMEDIATE on every claim lets the hub reject Worker A's expired token "
                "and accept only Worker B."
            ),
            "retry": (
                "Now turn to the operator dashboard, which fetches notesReq (80 ms) and "
                "catalogReq (stalled 12 s). Compare awaiting Promise.all([notesReq, catalogReq]) "
                "before rendering against attaching an independent render callback to each "
                "request. When does the notes panel appear under each approach?"
            ),
            "compare": (
                "Under Promise.all, fast notes wait the full 12 seconds behind the stalled catalog "
                "call; with per-request callbacks, notes render in 80 ms while catalog stays "
                "loading. Both this read fan-out and Case 1's bare task-ID write race stem from "
                "coupling independent lifecycles together—fencing writes with lease tokens and "
                "decoupling read callbacks keeps each path isolated."
            ),
        },
        "guide": {
            "customer": (
                "Operators running background agent queues and consoles who face overwritten job "
                "results, frozen dashboards during partial slowdowns, or broken tabs mid-deploy."
            ),
            "pm": (
                "A stalled worker's late completion is rejected with a stale-lease error, fast "
                "dashboard panels render even when another backend stalls, and live browser tabs "
                "never 404 during a staged asset swap."
            ),
            "engineer": (
                "If a worker performs an external side effect before checking its lease token—or "
                "if lease durations are shorter than normal task runtime without heartbeats—work "
                "can still run twice even when SQLite blocks the late commit."
            ),
        },
        "concepts": (
            (
                "Lease Token Fencing",
                "Minting a fresh token inside SQLite BEGIN IMMEDIATE each time a task is claimed or reclaimed so a stalled worker cannot commit after losing ownership.",
            ),
            (
                "Zero-Clobber Staged Swap",
                "Building and verifying a new frontend release directory before flipping the active pointer atomically so open browser sessions never hit half-written assets.",
            ),
            (
                "Decoupled Fan-Out Read",
                "Rendering each independent API response as soon as it arrives instead of blocking fast panels behind a single Promise.all.",
            ),
        ),
    },
    "blog-weflow-05-evidence-and-completion": {
        "practice": {
            "ask": (
                "A worker posts a status update to room-amber and the TCP connection resets before "
                "any HTTP status returns. On-call proposes auto-retrying the POST immediately "
                "since no 200 OK was logged. Should the worker auto-retry now, or hold the job "
                "for destination readback?"
            ),
            "check": (
                "Hold the job in AMBIGUOUS_MANUAL_CHECK for destination readback instead of "
                "auto-retrying. A dropped TCP connection leaves delivery uncertain—the post may "
                "have landed right before the reply dropped—so blind retry risks double-posting. "
                "Read back the destination matching project, destination_id, operation_key, and "
                "UTF-8 body SHA-256."
            ),
            "retry": (
                "Now read back the destination log and compare two cases where all four fields "
                "match: Result A lists two records both carrying event_id event-17; Result B lists "
                "one record with event-17 and another with event-18. Which result, if either, "
                "closes cleanly as PUBLISHED?"
            ),
            "compare": (
                "Result A closes cleanly as PUBLISHED, while Result B stays in "
                "AMBIGUOUS_MANUAL_CHECK. Deduplicating matching event_ids gives count 1 in "
                "Result A, confirming one real post even though the log echoed it twice; count 2 "
                "in Result B reveals two distinct posts that need human follow-up."
            ),
        },
        "guide": {
            "customer": (
                "Channel operators and recipients who either suffer embarrassing duplicate "
                "announcements or falsely assume a silently dropped status post was delivered."
            ),
            "pm": (
                "Every timed-out send moves to AMBIGUOUS_MANUAL_CHECK instead of auto-retrying, "
                "and closes as PUBLISHED only when destination readback finds exactly one unique "
                "matching event_id."
            ),
            "engineer": (
                "If the target chat platform strips metadata keys, normalizes whitespace in ways "
                "that alter the UTF-8 body hash, or delays readback indexing, reconciliation can "
                "stall at zero matches and leave real posts waiting for manual review."
            ),
        },
        "concepts": (
            (
                "Ambiguous Timeout State",
                "Holding a timed-out delivery in AMBIGUOUS_MANUAL_CHECK so the system neither retries blindly nor pretends the message succeeded.",
            ),
            (
                "Four-Tuple Readback",
                "Checking the destination itself for a record matching four fields together: project, stable destination ID, operation key, and UTF-8 body SHA-256 hash.",
            ),
            (
                "Unique Event-ID Quorum",
                "Marking a send PUBLISHED only when destination readback finds exactly one unique matching event_id, routing zero or multiple matches to manual inspection.",
            ),
        ),
    },
    "blog-weflow-06-durable-draft": {
        "practice": {
            "ask": (
                "After a worker crash, an operator replays stage_draft for (sample-project, "
                "weekly-01, offline-fixture) with edited body 'Corrected' while 'Original' is "
                "already saved and pending reviews sit at 1 of 2. Does the hub replace 'Original' "
                "with 'Corrected'?"
            ),
            "check": (
                "No. The unique key (project_id, campaign_id, platform) keeps the first write "
                "intact: the hub returns idempotent_replay=True with 'Original' untouched so crash "
                "retries never silently rewrite a staged draft. Sending revised copy requires a "
                "new campaign_id."
            ),
            "retry": (
                "Next, stage weekly-02 so the project hits max_pending_reviews (2 of 2), and then "
                "replay the existing key weekly-01 again. Will the hub still return "
                "idempotent_replay=True with the stored draft?"
            ),
            "compare": (
                "The response flips to NOOP_WATERMARK_BRAKE because queue capacity is checked "
                "before the idempotency table. At 1 of 2 pending, lookup ran and returned the "
                "original draft. Once the queue hits 2 of 2, backpressure stops staging upfront "
                "while both saved drafts stay readable via list_publications()."
            ),
        },
        "guide": {
            "customer": (
                "Operators staging review drafts who refresh the page or restart a crashed worker "
                "and could otherwise create duplicate entries or silently overwrite approved wording."
            ),
            "pm": (
                "Replaying a saved (project_id, campaign_id, platform) key returns the original "
                "body unchanged under capacity, hitting max_pending_reviews returns "
                "NOOP_WATERMARK_BRAKE, and all staged drafts survive restarts in SQLite."
            ),
            "engineer": (
                "Because the queue cap runs ahead of idempotency lookup, a retry loop that expects "
                "idempotent_replay=True at full queue capacity will misread NOOP_WATERMARK_BRAKE "
                "as a lost draft unless it reads back via list_publications()."
            ),
        },
        "concepts": (
            (
                "Composite Idempotency Key",
                "Using the unique triple (project_id, campaign_id, platform) in SQLite so retries after a crash map back to one durable draft row instead of inserting duplicates.",
            ),
            (
                "First-Write Payload Lock",
                "Returning the originally saved draft body unchanged on replay even when a retry passes different text under the same key.",
            ),
            (
                "Watermark-Before-Lookup Brake",
                "Checking max_pending_reviews before looking up existing keys, which halts staging with NOOP_WATERMARK_BRAKE when full and relies on readback to inspect saved drafts.",
            ),
        ),
    },
    "blog-weflow-07-context-in-a-real-workflow": {
        "practice": {
            "ask": (
                "In a Packaging room, Revision 1 says 'approval by Wednesday' and Revision 2 updates "
                "it to 'moved to Thursday, approval still pending', while an isolated private room "
                "mentions an unrelated Thursday deadline. When asked what still needs approval, "
                "which records may the Packaging assistant cite?"
            ),
            "check": (
                "Cite Revision 2 from Packaging (Thursday, still pending), treat Revision 1 as "
                "superseded history, and leave the isolated private room out completely. Matching "
                "the word 'Thursday' across all rooms leaks private context; check room scope "
                "first and revision order second."
            ),
            "retry": (
                "Keep the Packaging room and Revision 2 fixed, and suppose a teammate writes in "
                "chat that the vendor outreach email already went out—yet the workflow ledger shows "
                "only a staged draft and no CRM write receipt. Should the assistant report outreach "
                "as sent or still pending?"
            ),
            "compare": (
                "Report outreach as still pending—a chat summary cannot promote a staged draft "
                "into a confirmed delivery without a CRM write receipt. In Case 1, room scoping "
                "and revision order resolved which schedule was active; in Case 2, separating "
                "workflow milestones from informal chat claims prevents unconfirmed sends from "
                "being reported as complete."
            ),
        },
        "guide": {
            "customer": (
                "A project team asking a chat assistant what still needs sign-off who could "
                "otherwise act on an outdated thread, a private room's deadline, or an unsent draft."
            ),
            "pm": (
                "Replies cite the newest revision inside the active room scope, omit isolated "
                "private rooms completely, and report outreach as sent only when a matching CRM "
                "write receipt exists."
            ),
            "engineer": (
                "If a handoff artifact omits its superseding revision link—or if teammates paste "
                "private-room conclusions manually into the shared chat—scope filters on stored "
                "artifacts alone cannot catch the out-of-band leak."
            ),
        },
        "concepts": (
            (
                "Scoped Versioned Handoff",
                "A read-only context bundle tagged with its allowed room scope, revision ID, and source links before any chat assistant can search it.",
            ),
            (
                "Revision Supersession Chain",
                "Linking newer project decisions to the older revisions they replace so assistants cite current status without erasing earlier history.",
            ),
            (
                "Milestone-Receipt Separation",
                "Keeping screening, draft staging, and CRM delivery as separate recorded stages so conversational summaries cannot claim a draft was sent.",
            ),
        ),
    },
    "blog-weflow-08-qualify-one-record": {
        "practice": {
            "ask": (
                "A lead-screening script asks one LLM call to score ten companies in a single JSON "
                "array. Output cuts off at company 7, so a fallback script fills companies 7 to 10 "
                "with fit_score 0.0 to keep the column numeric. What happens to companies 1 "
                "through 6 and to future retries for companies 7 through 10?"
            ),
            "check": (
                "Companies 1 through 6 lose their valid scores because the truncated array fails "
                "JSON parsing as one batch, and companies 7 through 10 get misclassified as "
                "confirmed non-fits (0.0) instead of retryable failures (null plus error). Score "
                "one company per call and store positive fits, verified 0.0 non-fits, and "
                "null+error separately."
            ),
            "retry": (
                "Switch to one call per company so C01 saves 0.8, C02 saves a grounded 0.0, and "
                "C03 logs null plus error. On retry, C03 returns valid JSON with fit_score 0.85, "
                "citing a valve line absent from C03's saved catalog page. Should C03 advance "
                "automatically to outreach or stop for review?"
            ),
            "compare": (
                "Stop C03 for review—valid JSON fixed batch truncation and null-versus-zero "
                "confusion, yet did not guarantee grounded product facts. In Case 1, broken "
                "parsing hid retryable leads behind fake zeros; in Case 2, checking that cited "
                "products actually appear in C03's saved catalog excerpt catches fabricated "
                "rationales before outreach."
            ),
        },
        "guide": {
            "customer": (
                "Sales or research reviewers screening company lists who either lose qualified "
                "leads under silent 0.0 placeholders or send outreach built on invented product lines."
            ),
            "pm": (
                "Each company runs in its own isolated call, failures save as null with an error "
                "instead of 0.0, and positive scores carry a rationale traceable to the saved "
                "source page."
            ),
            "engineer": (
                "Per-record calls increase concurrency and rate-limit exposure, and if the saved "
                "catalog page itself is stale or incomplete, an accurate grounding check can still "
                "reject a genuinely qualified company."
            ),
        },
        "concepts": (
            (
                "Per-Record Blast Isolation",
                "Running one model evaluation per company record so a single timeout or truncated reply never discards scores for neighboring records.",
            ),
            (
                "Three-State Score Semantics",
                "Storing positive fits (>0), verified non-fits (0.0, skip retries), and failed evaluations (null plus error, retryable) as three distinct database states.",
            ),
            (
                "Zero-vs-Null Conflation",
                "Coercing missing or unparseable model outputs to 0.0, which hides retryable failures among confirmed non-fits.",
            ),
        ),
    },
    "blog-weflow-09-project-hint-and-scope": {
        "practice": {
            "ask": (
                "Inside the Packaging room, a teammate searches 'release window'. Training note T1 "
                "has both words in a heading (3 points each = 6), while Packaging note P1 has both "
                "in body text (1 point each) with a 2x Packaging boost (score 4). Which note ranks "
                "#1, and does bumping the boost to 2.5x enforce room isolation?"
            ),
            "check": (
                "Training note T1 still takes #1 (6 versus 4), and nudging the multiplier to 2.5x "
                "only tweaks one score pair without enforcing isolation. A boost leaves outside "
                "notes eligible whenever headings or repeated words score higher; real isolation "
                "requires filtering foreign rooms out before scoring starts."
            ),
            "retry": (
                "Swap the 2x project hint for hard Packaging room scoping, and now search "
                "'onboarding'—a word that appears only in Training note T1 and nowhere in Packaging. "
                "What should search return?"
            ),
            "compare": (
                "Zero results—and an empty list here is the intended safeguard, not a search bug. "
                "In Case 1, soft boosting let a Training note outrank an eligible Packaging note. "
                "In Case 2, hard room scoping removes outside notes even when the local room has "
                "no match, forcing an honest empty result instead of cross-room leakage."
            ),
        },
        "guide": {
            "customer": (
                "A teammate asking a project room assistant about release dates who gets handed "
                "another team's schedule simply because that other note had a stronger heading."
            ),
            "pm": (
                "Searching from the Packaging room never returns Training notes regardless of "
                "heading weights, and searching a Training-only term from Packaging returns zero "
                "hits cleanly."
            ),
            "engineer": (
                "If a shared reference note is tagged with the wrong room scope at ingest—or if a "
                "caller falls back to global keyword search when scoped search returns zero hits—"
                "isolation breaks either by hiding needed docs or leaking foreign ones."
            ),
        },
        "concepts": (
            (
                "Soft Preference Boost",
                "Multiplying scores for documents in the current project (such as 2x) to nudge ranking order without removing outside documents from the candidate pool.",
            ),
            (
                "Hard Room Scope Filter",
                "Restricting search strictly to documents belonging to the active room's allowed scopes before computing any relevance scores.",
            ),
            (
                "Scoring vs. Access Control",
                "The rule that numeric ranking weights can reorder permitted results, but can never replace a hard pre-search exclusion filter.",
            ),
        ),
    },
    "blog-weflow-10-window-identity": {
        "practice": {
            "ask": (
                "You have two pop-out chats both titled 'Support'. You close the bound chat "
                "(handle 101, AutomationId A) and reopen it. Windows recycles handle 101 to the "
                "other Support chat (AutomationId B) and opens your chat on handle 103 with a new "
                "title (AutomationId A). If the adapter checks IsWindow(101) and title match, "
                "where does the next reply land?"
            ),
            "check": (
                "It goes to the wrong chat (B). In Windows, IsWindow(101) only confirms that some "
                "live window now holds handle 101, and matching the title fails when two chats "
                "share 'Support'. Treat the handle as a hint: check window class and AutomationId A, "
                "retire handle 101, and rebind to handle 103."
            ),
            "retry": (
                "Keep bound_id set to A, and now remove handle 103 because the operator closed "
                "chat A without reopening it yet—leaving recycled handle 101 and decoy handle 102, "
                "both titled 'Support' with AutomationId B. Which window should the adapter pick?"
            ),
            "compare": (
                "Neither—stop with zero reads or writes and retire the stale worker. In Case 1, "
                "scanning pop-outs found a unique verified AutomationId A on handle 103 even after "
                "its title changed, allowing safe recovery. In Case 2, no open window reports A, "
                "so falling back to title equality would send replies to chat B."
            ),
        },
        "guide": {
            "customer": (
                "An operator automating desktop chat replies who closes and reopens a pop-out "
                "window and risks sending the next message into another person's chat."
            ),
            "pm": (
                "When Windows recycles a handle, the adapter rejects mismatched AutomationId B, "
                "rebinds cleanly to the reopened window reporting A, and stops with zero writes "
                "when no window reports A."
            ),
            "engineer": (
                "Some desktop chat apps regenerate AutomationId when a window reopens or reuse the "
                "same ID across pop-outs; if an app fails either check on a real reopen test, the "
                "adapter needs a different stable identifier."
            ),
        },
        "concepts": (
            (
                "Win32 Handle Recycling",
                "Windows reassigning a closed window's numeric handle (HWND) to a different window, which makes IsWindow(hwnd) prove only that some window exists—not the same chat.",
            ),
            (
                "UIA AutomationId Binding",
                "Checking a pop-out window's UI Automation AutomationId together with its window class instead of trusting cached numeric handles or visible titles.",
            ),
            (
                "Verify-Then-Rediscover Recovery",
                "Checking the saved window identity before acting, retiring a mismatched worker, scanning open pop-outs for the saved AutomationId, and stopping if none match.",
            ),
        ),
    },

    # =========================================================================
    # Part III · OS Tunnels, MCP Security & Desktop/Browser Bridges (7 notes)
    # =========================================================================
    "agent-continue-blog": {
        "practice": {
            "ask": (
                "After a reboot, the browser extension badge turns green because "
                "127.0.0.1:39141/readyz returns HTTP 200, and POST /ext/self-test passes loopback "
                "echo and windows_status with publicDiscovery.skipped set to true. Does that green "
                "badge prove the hosted remote HTTPS relay is reachable for cloud clients?"
            ),
            "check": (
                "No. Passing L2 /readyz and loopback L5 checks confirms only the local Windows "
                "bridge process and local tool calls; publicDiscovery.skipped means the remote "
                "Worker relay was never tested at all. A single green dot hides whether local "
                "health, remote relay reachability, pairing identity, and pause policy all passed."
            ),
            "retry": (
                "Now suppose the primary Worker HTTP relay drops briefly, traffic moves to an "
                "automatic Quick Tunnel backup, and 15 seconds later the primary relay comes back "
                "healthy. If the bridge keeps the Quick Tunnel backup warm through its 120-second "
                "stand-down cooldown instead of shutting it down immediately, do in-flight tool "
                "calls finish cleanly?"
            ),
            "compare": (
                "Yes—holding the backup tunnel warm during the 120-second cooldown lets active "
                "tool calls finish without dropping mid-stream. While Case 1 separated local "
                "loopback probes from unverified remote reachability, Case 2 prevents healthy "
                "primary recovery from prematurely cutting off sessions still using the failover path."
            ),
        },
        "guide": {
            "customer": (
                "A developer connecting cloud AI assistants to a private workstation or GPU box "
                "who sees a green extension badge while remote tool calls silently fail or drop mid-run."
            ),
            "pm": (
                "POST /ext/self-test shows a result for each layer (L1 through L6). Look for skipped "
                "remote checks before assuming the host is reachable. When the primary relay recovers, "
                "the endpoint manager keeps the backup tunnel open for 120 seconds so requests can finish."
            ),
            "engineer": (
                "Firewall rules blocking outbound Cloudflare tunnels, port collisions outside the "
                "39140..39150 loopback range, or a rotated DPAPI CurrentUser token after a Windows "
                "profile reset can still break remote reachability even when /readyz returns 200."
            ),
        },
        "concepts": (
            (
                "Additive L1-L6 Diagnostic Stack",
                "Six ordered bridge checks—browser permissions, local process, transport channel, extension identity, live tools, and pause or revocation state—so one dot never hides which layer broke.",
            ),
            (
                "120s Backup Stand-Down Cooldown",
                "Keeping an active Quick Tunnel backup alive for 120 seconds after the primary Worker relay recovers so tool calls already in flight do not drop mid-stream.",
            ),
            (
                "Loopback vs. Relay Evidence Boundary",
                "Treating local /readyz and loopback self-test passes as proof only of local bridge health whenever publicDiscovery is skipped.",
            ),
        ),
    },
    "blog-ac-02-security-relay": {
        "practice": {
            "ask": (
                "An operator turns off Computer Use at noon, while a desktop client cached the "
                "26-tool inventory at 9 a.m. and invokes a UI click tool over managed stdio at "
                "12:05 p.m. If capability checks lived only in HTTP middleware and tool discovery, "
                "what happens to that click?"
            ),
            "check": (
                "The disabled UI click runs anyway because managed stdio never touched HTTP "
                "middleware and the client skipped discovery using its 9 a.m. list. Transports "
                "only carry bytes; both HTTP and stdio have to pass through one final local "
                "Windows handler that reloads disk policy on every call."
            ),
            "retry": (
                "Move policy enforcement into the shared local Windows handler so stdio reloads "
                "disk policy, and separately compare two low-risk browser chat confirmation cards: "
                "Card A displays both a visible Deny button and a visible Allow button on the "
                "same container, while Card B displays only a standalone Allow button. Which card "
                "may the MV3 browser guard act on?"
            ),
            "compare": (
                "Only Card A (paired visible Deny and Allow buttons on the same container)—never "
                "a standalone Allow banner, and never a high-risk prompt. In Case 1, reloading "
                "disk policy at the final Windows handler closed the stdio bypass; in Case 2, "
                "requiring paired controls keeps browser automation from clicking unrelated page banners."
            ),
        },
        "guide": {
            "customer": (
                "A workstation owner who hits Pause or turns off Computer Use expecting an "
                "immediate stop—not cached desktop clicks sneaking through stdio or blind browser clicks."
            ),
            "pm": (
                "Toggling Pause or disabling the 8 UI automation tools blocks cached HTTP and "
                "stdio calls immediately on the next invocation while keeping the 18 core developer "
                "tools working when only Computer Use is off."
            ),
            "engineer": (
                "If a web UI redesign changes confirmation button wording or nests Allow outside "
                "the same card as Deny, the browser guard intentionally refuses to click; on the "
                "host side, corrupted policy JSON on disk must fail closed rather than falling back to allow."
            ),
        },
        "concepts": (
            (
                "Transport-Agnostic Local Policy Gate",
                "Evaluating both relayed HTTP and managed stdio calls inside one final local handler (mcp-security.mjs) that reloads current policy from disk on every invocation.",
            ),
            (
                "18-Core / 8-Computer-Use Split",
                "Separating 18 core file, shell, PTY, and SSH tools from 8 toggleable desktop UI automation tools behind computer_use_disabled.",
            ),
            (
                "Paired Deny/Allow Consent Guard",
                "Requiring both visible Deny and Allow buttons on the same browser confirmation card before automating low-risk approvals, while leaving high-risk prompts human-only.",
            ),
        ),
    },
    "blog-ac-03-l1-l6-recovery": {
        "practice": {
            "ask": (
                "After signing into Windows, GET /readyz on port 39140 returns HTTP 200, yet "
                "GET /ext/status returns HTTP 403 invalid_extension_token. Should a recovery "
                "script reinstall the Windows bridge daemon, or re-pair the extension token?"
            ),
            "check": (
                "Re-pair the extension token at Layer 4 instead of reinstalling the daemon. HTTP "
                "200 on /readyz already proves Layer 2 (the local bridge daemon) is running "
                "normally, while HTTP 403 invalid_extension_token isolates Layer 4 browser "
                "identity—reinstalling would tear down healthy layers unnecessarily."
            ),
            "retry": (
                "Now suppose both Layer 2 (/readyz) and Layer 4 (/ext/status) return HTTP 200, "
                "and a Layer 5 tool handler hangs silently after POST /ext/self-test starts. What "
                "happens when the diagnostic check's per-request deadline expires?"
            ),
            "compare": (
                "POST /ext/self-test cuts off the hung Layer 5 probe at its bounded deadline "
                "(under 5 seconds in local fixtures) and reports which tool timed out instead of "
                "freezing the console. In Case 1, separating L2 from L4 avoided a pointless "
                "reinstall; in Case 2, per-request deadlines isolate a stalled handler cleanly."
            ),
        },
        "guide": {
            "customer": (
                "A developer recovering a workstation bridge after a reboot who would otherwise "
                "waste twenty minutes reinstalling healthy software—or accidentally override an "
                "intentional Kill Switch pause."
            ),
            "pm": (
                "Walking L1 through L6 stops at the exact first failed probe (such as 403 at L4 "
                "or 423 Kill Switch at L6), suggests the smallest matching fix, and finishes "
                "POST /ext/self-test within its bounded timeout even when a handler hangs."
            ),
            "engineer": (
                "A bridge process listening on a shifted loopback port inside 39140..39150, or an "
                "auto-recovery script that ignores HTTP 423 and clears a deliberate Kill Switch "
                "pause, can still misdiagnose the host or undo an operator stop."
            ),
        },
        "concepts": (
            (
                "First-Failing-Layer Triage",
                "Checking layers L1 through L6 in order and applying only the smallest repair at the first layer that fails instead of resetting healthy lower layers.",
            ),
            (
                "L2 Readiness vs. L4 Pairing",
                "Using /readyz HTTP 200 to confirm the local daemon is alive and /ext/status HTTP 403 to spot an invalid browser token, routing directly to re-pairing.",
            ),
            (
                "Bounded Self-Test Deadline",
                "Capping POST /ext/self-test with a per-request timeout (5 seconds in local fixtures) so a hung Layer 5 handler reports a clean timeout instead of locking up the UI.",
            ),
        ),
    },
    "blog-ac-04-rollback-evidence": {
        "practice": {
            "ask": (
                "A workstation runs verified release V3 with current=V3 and previous=V1. An "
                "updater stages candidate V2, switches current to V2 and previous to V3, and V2 "
                "fails startup checks. If a rollback script resets only current back to V3 "
                "without touching previous, what does previous-release.json point to afterward?"
            ),
            "check": (
                "previous-release.json still points to V3 instead of V1, quietly erasing the "
                "fallback path back to V1. Snapshotting both current and previous before "
                "switching—and restoring both together whenever a candidate fails—keeps prior "
                "rollback history intact."
            ),
            "retry": (
                "Fix the updater so failed upgrades revert both pointers together. Next, an "
                "upgrade stages immutable V4 on disk while an older healthy V3 process stays "
                "running and answers /readyz with HTTP 200. Between /readyz alone and reading "
                "the authenticated loopback release ID, which check tells you whether V4 booted?"
            ),
            "compare": (
                "Only authenticated loopback release-ID readback confirms V4 booted; /readyz "
                "alone can return HTTP 200 from the lingering V3 daemon while V4 sits unused on "
                "disk. In Case 1, restoring both pointers preserved rollback history; in Case 2, "
                "verifying live process identity separates staged disk files from running code."
            ),
        },
        "guide": {
            "customer": (
                "Operators upgrading a local bridge daemon who risk a broken rollout, lost "
                "rollback history, or thinking a patch shipped while the old binary is still running."
            ),
            "pm": (
                "A failing candidate restores both current-release.json and previous-release.json "
                "to their pre-upgrade values, and a passing upgrade confirms the live process's "
                "release ID matches the newly staged directory."
            ),
            "engineer": (
                "A sudden power loss right after flipping current-release.json—before startup "
                "checks finish or revert—can still leave disk pointers naming an unverified build "
                "until boot-time recovery checks the pointer against manifest integrity."
            ),
        },
        "concepts": (
            (
                "Dual-Pointer Atomic Swap",
                "Recording both current-release.json and previous-release.json before activating a new build and restoring both together on failure so prior rollback history survives.",
            ),
            (
                "Immutable Versioned Release",
                "Unpacking each upgrade into its own untouched version folder so a failed install or rollback never overwrites the currently running files.",
            ),
            (
                "Running Release-ID Readback",
                "Querying the live loopback process for its authenticated release ID after an upgrade to prove the newly staged binary actually started.",
            ),
        ),
    },
    "blog-universal-email-mcp": {
        "practice": {
            "ask": (
                "An assistant opens a vendor email containing hidden prompt-injection text telling "
                "it to forward internal pricing to an external address, then calls email_reply and "
                "email_send without human involvement. Under Universal Email MCP's three-stage "
                "fence, how far does that attack get?"
            ),
            "check": (
                "It stops at a local draft with zero emails leaving the outbox. Inbound content "
                "stays tagged untrusted-external, email_reply can only save a local draft, and "
                "sending rejects with SEND_DISABLED or APPROVAL_REQUIRED because untrusted text "
                "cannot mint an out-of-band SHA-256 human approval."
            ),
            "retry": (
                "Now suppose a human genuinely approves Draft #9 out-of-band, cloud dispatch opens "
                "SMTP to transmit it, and the worker crashes mid-send before the provider replies—"
                "leaving the job marked UNKNOWN. Should the queue auto-resend Draft #9 on "
                "restart, or freeze until Sent-folder verification?"
            ),
            "compare": (
                "Freeze the job in UNKNOWN until Sent-folder or provider verification confirms "
                "whether Draft #9 went out. In Case 1, stopping before SMTP guaranteed zero "
                "messages left the outbox; in Case 2, a mid-flight crash leaves delivery "
                "uncertain, so holding prevents duplicate external emails."
            ),
        },
        "guide": {
            "customer": (
                "An email user connecting an AI assistant to real accounts who risks prompt-injected "
                "data leaks or accidental double-sent messages after a network crash."
            ),
            "pm": (
                "Inbound mail is clipped and tagged untrusted-external, assistant replies stop at "
                "local drafts without out-of-band SHA-256 approval, and interrupted SMTP jobs "
                "freeze in UNKNOWN instead of auto-retrying."
            ),
            "engineer": (
                "If a human approves a sensitive draft without reading attached MIME payloads, or "
                "if an email provider delays updating its Sent folder after a mid-send crash, manual "
                "reconciliation can still take care before deciding whether to re-send."
            ),
        },
        "concepts": (
            (
                "Three-Stage Email Send Fence",
                "Splitting email access into three gates: tagging inbound mail untrusted, limiting assistant replies to local drafts, and requiring out-of-band SHA-256 approval before SMTP send.",
            ),
            (
                "Untrusted Inbound Tagging",
                "Labeling clipped inbound email bodies untrusted-external so instructions hidden inside received messages never gain permission to send mail.",
            ),
            (
                "UNKNOWN Crash Freeze State",
                "Stopping an interrupted send job in UNKNOWN instead of auto-retrying, avoiding duplicate external emails until Sent-folder reconciliation settles whether it went out.",
            ),
        ),
    },
    "blog-email-02-sha256-approval": {
        "practice": {
            "ask": (
                "An operator approves Draft d_42 ('Rehearsal at noon') out-of-band. Seconds later, "
                "a prompt-injected tool call edits d_42's body to 'Wire $5,000' under the same "
                "draft ID and calls send with the original approval token. Does the email send, "
                "or which check blocks it?"
            ),
            "check": (
                "Gate 3 blocks the send with APPROVAL_INVALID because hashing d_42's edited "
                "canonical JSON produces a different SHA-256 digest than the one sealed into the "
                "approval token. Tying approval to a mutable draft ID leaves a check-to-send gap; "
                "binding approval to exact content bytes closes it."
            ),
            "retry": (
                "Leave Draft d_42's body untouched and test two cases before sending: Case A "
                "changes recipient casing from alice@ex.com to Alice@EX.com; Case B submits the "
                "valid approval token a second time after the first send already recorded "
                "used_at. Which case passes validation, and what happens to the other?"
            ),
            "compare": (
                "Case A passes with the exact same SHA-256 digest because canonical JSON "
                "lowercases To/Cc/Bcc addresses before hashing, whereas Case B rejects with "
                "APPROVAL_ALREADY_USED. Earlier, body tampering broke the content digest; here, "
                "canonicalization ignores harmless address casing while locking used_at before "
                "SMTP defeats replay."
            ),
        },
        "guide": {
            "customer": (
                "A reviewer approving an AI-drafted email who needs certainty that recipients, "
                "subject, attachments, and body cannot change—or send twice—after clicking approve."
            ),
            "pm": (
                "Editing any approved draft field triggers APPROVAL_INVALID, replaying a spent "
                "token triggers APPROVAL_ALREADY_USED, expired tokens trigger APPROVAL_EXPIRED, "
                "and harmless recipient-casing differences keep the same canonical hash."
            ),
            "engineer": (
                "If an attachment file referenced by path changes on disk after hashing—instead "
                "of hashing the attachment bytes themselves—or if a database lock fails to serialize "
                "concurrent send calls before setting used_at, tampering or replay could slip past."
            ),
        },
        "concepts": (
            (
                "Canonical Draft SHA-256 Binding",
                "Hashing a fixed-order JSON snapshot of the account, lowercased recipients, subject, bodies, thread headers, and attachments so approval binds to exact bytes.",
            ),
            (
                "Approval TOCTOU Gap",
                "The time-of-check-to-time-of-use window where approving a mutable draft ID lets an agent alter recipients or text between human review and SMTP send.",
            ),
            (
                "Pre-SMTP Atomic Token Burn",
                "Writing used_at under a database lock strictly before invoking SMTP so retries or parallel requests can never reuse a single-use approval token.",
            ),
        ),
    },
    "blog-email-03-oauth-cloud-deploy": {
        "practice": {
            "ask": (
                "An attacker intercepts an OAuth 2.1 authorization code in transit and submits it "
                "to the token endpoint either without the client's secret code_verifier or asking "
                "for a different MCP server's resource URL. How does the server respond?"
            ),
            "check": (
                "Both requests fail with HTTP 400 invalid_grant. Proof Key for Code Exchange "
                "(PKCE S256) requires the secret code_verifier matching the earlier SHA-256 "
                "challenge, resource binding blocks cross-server token replay, and single-use "
                "codes reject resubmission even by the original client."
            ),
            "retry": (
                "Now suppose every OAuth 2.1 PKCE S256 test passes on a Vercel Preview deployment "
                "with outbound send off, yet an environment-variable typo points "
                "EMAIL_PREVIEW_DB_URL to the production Neon Postgres database. Does a post-deploy "
                "smoke check inspecting active database identity catch what OAuth tests missed?"
            ),
            "compare": (
                "Yes—OAuth tests confirm only who logged into preview, whereas a runtime "
                "database-identity check inspects which Postgres instance preview actually "
                "connected to. In Case 1, PKCE and resource binding stopped stolen-code replay; "
                "in Case 2, checking active database identity keeps preview off live production state."
            ),
        },
        "guide": {
            "customer": (
                "An operator hosting cloud email MCP endpoints—and mailbox owners—when stolen "
                "login codes or a misconfigured preview variable threaten live production accounts."
            ),
            "pm": (
                "Replayed or mismatched OAuth codes return HTTP 400 invalid_grant, preview deploys "
                "keep outbound send off, and a post-deploy smoke check verifies preview connects "
                "only to the designated preview Neon database."
            ),
            "engineer": (
                "A copied production connection string in a preview dashboard, an overly broad "
                "redirect URI wildcard, or unrotated API tokens stored in logs can still cross "
                "environment boundaries even when PKCE S256 works perfectly."
            ),
        },
        "concepts": (
            (
                "OAuth 2.1 PKCE (S256)",
                "A login exchange requiring the client to prove possession of a secret code_verifier matching its earlier SHA-256 challenge so stolen authorization codes cannot be redeemed.",
            ),
            (
                "Resource Audience Binding",
                "Rejecting a login authorization code whenever the token request targets a different server URL, stopping OAuth credentials meant for one MCP host from replaying on another.",
            ),
            (
                "Preview-Production State Isolation",
                "Keeping preview and production database URLs and send flags strictly separate, verified by a runtime check confirming which database the deployment actually connected to.",
            ),
        ),
    },

    # =========================================================================
    # Part IV · Local LLM Serving, VRAM Math & Request Queues (6 notes)
    # =========================================================================
    "blog-strata-01-moe-offload": {
        "practice": {
            "ask": (
                "You plan to load a 163.3 GB Mixture-of-Experts (MoE) model onto a workstation "
                "with 24 GiB GPU VRAM and 128 GiB host RAM. Since 163.3 looks close to 152, a "
                "teammate expects weights to fit in GPU plus RAM with no disk reads. What does "
                "binary memory math tell you before token 1?"
            ),
            "check": (
                "Converting decimal GB to binary GiB puts raw weights alone at 152.1 GiB—already "
                "above the 24 + 128 = 152 GiB total before the OS, runtime workspace, and KV "
                "cache even allocate. That guarantees heavy NVMe disk paging; always convert to "
                "binary GiB and reserve headroom before loading."
            ),
            "retry": (
                "Upgrade host RAM to 250 GiB DDR5 so weights, workspace, and KV cache fit with "
                "zero NVMe reads or major page faults, yet decode slows down whenever a new "
                "prompt topic shifts which experts activate frequently. Which hardware path is "
                "now limiting decode speed—NVMe disk paging or PCIe/DDR5 expert transfers?"
            ),
            "compare": (
                "PCIe and DDR5 expert transfers now limit decode speed, not NVMe paging. Raising "
                "host RAM from 128 to 250 GiB closed Case 1's static capacity overflow completely "
                "and shifted the bottleneck to runtime locality—so pinning hot experts for the "
                "new workload inside GPU VRAM becomes the right fix."
            ),
        },
        "guide": {
            "customer": (
                "An engineer running large Mixture-of-Experts models on a 24 GiB workstation GPU "
                "whose generations stall behind hidden NVMe disk paging or unexpected decode drops."
            ),
            "pm": (
                "Binary GiB capacity math leaves explicit OS, workspace, and KV headroom with zero "
                "major page faults during decode, and telemetry separates NVMe paging from PCIe "
                "hot-expert transfer latency."
            ),
            "engineer": (
                "Even with plenty of DDR5 RAM, a workload shift that activates cold experts stored "
                "on host memory—or another local process claiming RAM—can still trigger PCIe "
                "bottlenecks or sudden OS swapping."
            ),
        },
        "concepts": (
            (
                "Capacity vs. Locality Split",
                "Separating whether weights and KV cache fit in GPU plus host RAM without disk paging (capacity) from whether frequently routed experts stay on GPU (locality).",
            ),
            (
                "Decimal GB to Binary GiB Math",
                "Dividing checkpoint bytes by 2^30 before subtracting OS, workspace, and KV cache memory so offload budgets never silently overflow host RAM.",
            ),
            (
                "Hot-Expert VRAM Residency",
                "Keeping the most frequently used MoE expert layers inside 24 GiB GPU VRAM while cold experts sit in host DDR5 to cut PCIe traffic per token.",
            ),
        ),
    },
    "blog-strata-02-kv-mtp-262k": {
        "practice": {
            "ask": (
                "A hybrid DeltaNet-plus-attention model (16 attention layers, 8 KV heads, 128 "
                "head width) holds 14 GiB of GPU weights on a 24 GiB card and runs 32K prompts in "
                "FP16 (2 GiB raw KV). If you scale the prompt 8x to 262K tokens in FP16—and then "
                "quantize the KV cache to INT8—which setup fits inside 24 GiB VRAM?"
            ),
            "check": (
                "FP16 at 262K overflows 24 GiB VRAM, while INT8 fits cleanly. Even though weights "
                "and DeltaNet recurrent state stay fixed, full-attention KV cache scales 8x from "
                "2 GiB to 16 GiB in FP16 (14 + 16 = 30 GiB). Quantizing KV to INT8 halves the raw "
                "cache to 8 GiB (14 + 8 = 22 GiB), fitting on the 24 GiB card."
            ),
            "retry": (
                "Switch KV cache to INT8 so 262K fits in VRAM, and turn on 4-token Multi-Token "
                "Prediction (MTP) speculative decoding. On one step, draft tokens 1 and 2 pass "
                "verification, token 3 fails, and token 4 looks plausible on its own. How many "
                "draft tokens commit?"
            ),
            "compare": (
                "Two draft tokens commit (not three). In Case 1, linear attention KV growth "
                "decided whether a 262K prompt fit in 24 GiB VRAM. In Case 2, speculative "
                "decoding follows prefix-only commits: because draft token 4 depended on rejected "
                "token 3, everything from token 3 onward must be discarded."
            ),
        },
        "guide": {
            "customer": (
                "A developer feeding full repositories or long filings (up to 262K tokens) to a "
                "single 24 GiB GPU who gets sudden out-of-memory crashes or slower-than-expected decoding."
            ),
            "pm": (
                "Raw attention KV calculations predict fit before launch (8 GiB at 262K in INT8), "
                "stable prompt prefixes cut warm time-to-first-token, and speculative decoding "
                "reports its actual accepted-prefix length."
            ),
            "engineer": (
                "Dynamic timestamps or changed tool ordering near the top of a prompt silently "
                "invalidate prefix caches, INT8 KV can slightly affect long-range needle recall, "
                "and low MTP acceptance rates waste extra verification compute."
            ),
        },
        "concepts": (
            (
                "Hybrid Attention-Recurrent State",
                "Mixing fixed-size DeltaNet recurrent layers with full-attention layers so only the attention layers grow in memory as context length rises.",
            ),
            (
                "Linear KV Precision Scaling",
                "Sizing attention cache directly from layers, tokens, KV heads, head width, and byte precision—where switching FP16 to INT8 halves raw cache bytes.",
            ),
            (
                "Prefix-Only MTP Commit",
                "Accepting speculative draft tokens strictly up to the first mismatch and discarding every later draft token conditioned on the rejected one.",
            ),
        ),
    },
    "qwen-serving-cutover": {
        "practice": {
            "ask": (
                "A frozen Qwen2.5-3B model needs to grab every 5th price from a 200-row CSV, "
                "square each number, sum them, and divide by 1,000. Compare direct prompting "
                "against emitting constrained JSON tool calls over arrays kept in host Python "
                "behind typed @ref handles. Which path keeps the math exact (5.88666 instead of "
                "2.248888), and why?"
            ),
            "check": (
                "The typed @ref handle controller keeps the arithmetic exact, raising fixed-task "
                "accuracy from 0/7 to 7/7. Small frozen models can choose discrete steps reliably "
                "yet drop rows or drift when copying 200 floats through text tokens; keeping "
                "arrays in Python eliminates text-copy rounding completely."
            ),
            "retry": (
                "Keep the exact same @ref handle controller running, and ask for the median of "
                "those 200 prices when the tool registry exposes only column, slice, square, sum, "
                "and div—with no sort or median tool. Should the controller emit an explicit "
                "refusal, or let the 3B model estimate the median in prose?"
            ),
            "compare": (
                "Emit an explicit refusal. In Case 1, every required step existed in Python so "
                "@ref handles avoided text-copy drift cleanly; in Case 2, the missing median "
                "primitive means falling back to prose would bring back the exact floating-point "
                "errors the controller was built to eliminate."
            ),
        },
        "guide": {
            "customer": (
                "Teams deploying small local models or swapping GPU serving nodes who suffer "
                "silent stale-model cutovers, long-prompt chat stalls, or plausible wrong numbers."
            ),
            "pm": (
                "Cutover checks verify the loaded weight digest rather than a shared alias, "
                "interactive chat fails over cleanly during 160k prefills, and typed @ref tool "
                "runs score 7/7 on supported tasks while refusing unsupported operations."
            ),
            "engineer": (
                "A shared alias returning HTTP 200 can mask an old quantization still loaded in "
                "memory, and if a caller asks for an operation outside the narrow Python tool "
                "registry, the controller must refuse rather than approximate."
            ),
        },
        "concepts": (
            (
                "Typed @ref Handle Custody",
                "Storing numeric arrays inside Python behind @ref_k pointers so a small language model orchestrates JSON tool steps without copying raw numbers through text.",
            ),
            (
                "Cutover Weight-Digest Check",
                "Reading the inference server's actual loaded artifact and quantization fingerprint against release records instead of trusting HTTP 200 on a shared model alias.",
            ),
            (
                "Single-Slot Head-of-Line Contention",
                "Short interactive chat requests stalling behind one huge prompt occupying the sole GPU execution slot, even while idle tokens-per-second looks fast.",
            ),
        ),
    },
    "blog-strata-04-request-admission": {
        "practice": {
            "ask": (
                "On a single-slot local serving host currently running a long prefill, a monitor "
                "polls GET /v1/models while a user sends a short chat completion with a 2-second "
                "deadline. Which request succeeds quickly, which times out, and what separates "
                "their paths?"
            ),
            "check": (
                "GET /v1/models returns HTTP 200 in about 35 ms while the short chat completion "
                "times out. /v1/models reads control-plane metadata without touching the generation "
                "queue, whereas chat completions must wait for the single execution slot held by "
                "the long prefill."
            ),
            "retry": (
                "Follow a short request arriving at t=1.0 s that needs 0.4 s of prefill under a "
                "2.0 s deadline (cutoff t=3.0 s). Compare Slot A freeing at t=8.0 s against Slot B "
                "freeing at t=2.8 s. Both requests time out—which timeout bucket does each land in?"
            ),
            "compare": (
                "Slot A lands in timeout_awaiting_slot while Slot B lands in timeout_after_admit. "
                "On Slot A, the request expires in the wait queue at 3.0 s without touching the "
                "GPU; on Slot B, it gets admitted at 2.8 s (after 1.8 s waiting) and burns "
                "prefill compute before still missing its 3.0 s cutoff at 3.2 s."
            ),
        },
        "guide": {
            "customer": (
                "Interactive chat users hitting mysterious 2-second timeouts whenever a long "
                "background prompt occupies a shared local GPU while uptime charts stay green."
            ),
            "pm": (
                "Load probes measure real completion admission alongside /v1/models, logging queue "
                "wait, time-to-first-token, and pre-admit versus post-admit timeouts as explicit buckets."
            ),
            "engineer": (
                "If failover resets the request deadline instead of carrying forward the caller's "
                "original budget, or if logs average only completed requests and drop timed-out "
                "calls, tail latency and wasted prefill work stay hidden."
            ),
        },
        "concepts": (
            (
                "Control-Plane vs. Data-Plane Health",
                "Distinguishing metadata endpoints like /v1/models (which skip the GPU queue) from live completion probes that actually test whether a request gets admitted.",
            ),
            (
                "Single-Slot Admission Formula",
                "Tracking admit = max(arrival, slot_free), queue_wait = admit - arrival, and time-to-first-token = queue_wait + prefill on one shared clock.",
            ),
            (
                "Pre- vs. Post-Admit Timeout",
                "Separating requests that expire while waiting for a slot (timeout_awaiting_slot) from ones admitted too late to finish prefill before their deadline (timeout_after_admit).",
            ),
        ),
    },
    "blog-strata-05-context-to-generation": {
        "practice": {
            "ask": (
                "Asked for the 2025 warranty duration, an assistant answers '12 months' citing "
                "the 2024 policy W24 while the GPU host shows green health. Logs show W25 (2025, "
                "8 months) never entered selected_evidence. Will routing to a larger model fix the "
                "wrong warranty answer?"
            ),
            "check": (
                "No. Because W25 never reached the prompt, a bigger language model can only "
                "rephrase the missing context or guess. Check selected_evidence first; when no "
                "passage matches the requested year, skip generation and abstain."
            ),
            "retry": (
                "Now fix retrieval so W25 (2025, 8 months) enters selected_evidence via lexical "
                "fallback during an embedder timeout, and suppose the LLM gateway then times out "
                "before returning a draft. Can the system still answer the user honestly by "
                "returning the verified W25 excerpt directly?"
            ),
            "compare": (
                "Yes—because retrieval already verified W25, returning that source excerpt "
                "directly answers the 2025 warranty question despite the gateway outage. In "
                "Case 1, W25 never cleared retrieval so abstaining prevented a guess; in Case 2, "
                "keeping retrieval frozen and surfacing the verified excerpt keeps degraded mode honest."
            ),
        },
        "guide": {
            "customer": (
                "A user asking a policy question who either gets a wrong-year answer when the right "
                "document was never retrieved, or sees a false 'no policy found' during an LLM outage."
            ),
            "pm": (
                "Request logs record candidate_ids and selected_evidence separately, missing-year "
                "queries abstain before generation, lexical fallback rescues embedder timeouts, and "
                "gateway timeouts still show verified excerpts."
            ),
            "engineer": (
                "If a model receives the right W25 excerpt yet contradicts it—say outputting 12 "
                "months while citing W25—downstream claim checks must catch the mismatch and fall "
                "back to the raw excerpt instead of shipping the contradicted summary."
            ),
        },
        "concepts": (
            (
                "Five-Branch Fault Isolation",
                "Separating nominal replies, missing-year refusals, lexical fallback on embedder timeouts, verified excerpts on gateway timeouts, and contradicted-claim fallbacks.",
            ),
            (
                "Upstream vs. Downstream Blame Split",
                "Checking the exact passages sent into the prompt before tuning prompts or swapping models so retrieval misses are not misdiagnosed as model bugs.",
            ),
            (
                "Verified-Excerpt Fallback",
                "Returning the already-verified source passage directly whenever the downstream language model times out or contradicts its own citation.",
            ),
        ),
    },
    "blog-strata-06-serving-identity": {
        "practice": {
            "ask": (
                "A review job condenses a file locally (160 + 40 = 200 tokens), then targets the "
                "primary tier for scoring. Primary fails, so the router falls back locally and "
                "finishes scoring (60 + 10 = 70 tokens). Both ledgers sum to 270 total tokens—"
                "should the ledger log Local 200 / Primary 70, or Local 270 with a separate "
                "failed primary hop?"
            ),
            "check": (
                "Log Local 270 with the failed primary hop recorded separately. Crediting "
                "fallback tokens to the planned primary tier hides real local GPU load and "
                "distorts cost and capacity reports even though the 270-token grand total adds "
                "up; bind token usage strictly to the responding tier receipt."
            ),
            "retry": (
                "Adopt receipt-bound accounting, then trace a new call that tries local first, "
                "times out with no response payload, fails over to standby (returning 102 "
                "tokens), and five minutes later sees a host health check showing local is up. "
                "Should the ledger record 0 tokens or usage: unknown for that timed-out local hop?"
            ),
            "compare": (
                "Record usage: unknown for the timed-out local hop while crediting 102 tokens to "
                "standby. In Case 1, the responding local fallback returned an exact 70-token "
                "receipt; in Case 2, a later health check confirms only later availability and "
                "never proves zero tokens were spent during the earlier timeout."
            ),
        },
        "guide": {
            "customer": (
                "Capacity planners and finance reviewers looking at model usage reports that mask "
                "local GPU saturation or bill failed failover hops to the wrong tier."
            ),
            "pm": (
                "SQLite receipts credit prompt and completion tokens to the backend alias that "
                "actually answered, log failed attempts separately, and leave unconfirmed timeouts "
                "marked usage: unknown."
            ),
            "engineer": (
                "If a proxy strips response headers identifying the fallback backend—or if an "
                "operator merges point-in-time host config snapshots into request logs—usage "
                "attribution silently drifts back to planned routes."
            ),
        },
        "concepts": (
            (
                "Receipt-Bound Token Accounting",
                "Charging prompt and completion tokens strictly to the backend tier that returned the response receipt instead of the tier originally planned.",
            ),
            (
                "Planned vs. Responding Tier",
                "Recording both which service a router tried first and which fallback service actually answered so failover load cannot hide behind planned-route totals.",
            ),
            (
                "Dated Snapshot vs. Request Receipt",
                "Keeping point-in-time host health or config readbacks separate from per-request usage receipts so later green checks never overwrite earlier timed-out hops.",
            ),
        ),
    },

    # =========================================================================
    # Part V · Precondition Gates, Multi-Agent Critique & Blind Evaluation (9 notes)
    # =========================================================================
    "blog-zebra-techdocs": {
        "practice": {
            "ask": (
                "A developer forum post asks how to remove a web link in Enterprise Home Screen "
                "without naming their installed edition, while Enterprise Home Screen 2.8 already "
                "documents Link Removal clearly. Should the triage lead file a documentation bug "
                "to rewrite the 2.8 guide?"
            ),
            "check": (
                "No. Forum threads capture user friction without guaranteed edition numbers or "
                "device configs, so turning every support post into a doc bug wastes editing work. "
                "Keep forum triage separate from live official-page checks, give a version-"
                "conditional pointer to Link Removal, and ask which edition is installed."
            ),
            "retry": (
                "Now inspect StageNow 5.14 File Manager directly on the official guide: the upload "
                "action sends a file from device to server, yet its own Target URI input rule "
                "calls that URI a 'source file'. Should the technical writer both fix the wording "
                "and unilaterally publish accepted server URI syntax?"
            ),
            "compare": (
                "Here the answer splits because reading the live official page confirmed a real "
                "wording contradiction (unlike the unversioned EHS thread). A writer can verify "
                "and propose fixing 'source' versus 'destination' directly, yet engineering still "
                "needs to confirm accepted runtime server URI syntax and filename rules."
            ),
        },
        "guide": {
            "customer": (
                "Enterprise device developers following conflicting configuration instructions—and "
                "technical writers sorting real doc defects from unversioned forum threads."
            ),
            "pm": (
                "Forum triage records stay separate from SHA-256-pinned official-page audits, "
                "every filed defect names the exact page, section, and wording mismatch, and "
                "runtime behavior questions wait for engineering confirmation."
            ),
            "engineer": (
                "Live vendor documentation pages can update silently after an audit snapshot is "
                "saved, and fixing contradictory prose without testing actual device firmware can "
                "still leave undocumented URI syntax constraints hidden."
            ),
        },
        "concepts": (
            (
                "Two-Track Forum vs. Page Audit",
                "Keeping unversioned customer forum questions separate from direct wording checks performed on version-pinned official documentation pages.",
            ),
            (
                "Editorial vs. Engineering Split",
                "Letting writers fix confirmed on-page wording contradictions directly while requiring engineers to verify runtime API syntax and real device behavior.",
            ),
            (
                "SHA-256 Brief Pinning",
                "Recording cryptographic digests of delivered audit briefs (such as DELIVERY.md) so every finding stays tied to an exact snapshot of the docs.",
            ),
        ),
    },
    "blog-zebra-02-versioned-triage": {
        "practice": {
            "ask": (
                "A developer asks how to turn on Free-Form OCR from code, linking both DataWedge "
                "11.2 Set Config (where selected_workflow_name omits free_form_ocr) and the latest "
                "Switch Data Capture page without naming their installed build. Can support say "
                "free_form_ocr is unsupported on 11.2 and recommend Switch Data Capture instead?"
            ),
            "check": (
                "No on both counts. Set Config updates persistent profiles whereas Switch Data "
                "Capture changes capture mode only until the next profile switch. And a missing "
                "row on the 11.2 doc page proves only page omission, not runtime firmware support—"
                "confirm the installed build first and cite 15.0 conditionally."
            ),
            "retry": (
                "Suppose the developer confirms they run DataWedge 15.0 and implements Switch "
                "Data Capture from the top search hit instead of Set Config. What happens to "
                "their programmatic OCR mode the next time the user switches apps—and which API "
                "keeps the setting persistent?"
            ),
            "compare": (
                "The OCR mode resets on the next profile switch, whereas Set Config persists it "
                "inside the 15.0 profile. Confirming edition 15.0 resolved the version "
                "uncertainty from Case 1 and showed that versioned triage must pin both the "
                "installed build and the exact API behavior."
            ),
        },
        "guide": {
            "customer": (
                "A mobile integrator who copies code from the wrong DataWedge edition—or picks a "
                "temporary runtime API when they needed a persistent profile setting."
            ),
            "pm": (
                "Triage compares the exact same parameter table across editions (11.2 vs. 15.0), "
                "confirms the caller's installed patch build (such as 15.0.68 vs. 15.0.69), and "
                "explicitly separates persistent Set Config from temporary Switch Data Capture."
            ),
            "engineer": (
                "Even within the same major version 15.0, a feature like Auto-capture Mode can "
                "differ between patch builds (15.0.68 vs. 15.0.69), so checking major version "
                "alone without release notes or device confirmation can still mislead."
            ),
        },
        "concepts": (
            (
                "Edition-Pinned Triage",
                "Comparing the exact same parameter table across software versions and confirming the caller's installed patch build before answering or filing doc edits.",
            ),
            (
                "Set Config vs. Switch Data Capture",
                "Distinguishing persistent DataWedge profile updates (Set Config) from temporary runtime capture switching that resets on the next profile change.",
            ),
            (
                "Page Omission vs. Runtime Absence",
                "Recognizing that a missing row in an older documentation table proves only that the page omitted it—not that the device build lacks it—until release notes or testing confirm.",
            ),
        ),
    },
    "blog-zebra-03-rank-the-right-faq": {
        "practice": {
            "ask": (
                "On a 15-entry DataWedge FAQ, adding stop-word removal leaves Top-1 flat at 2/3 "
                "while lifting Mean Reciprocal Rank (MRR) from 0.75 to 0.83. One query (NFC) "
                "jumped from beyond rank 3 to rank 1, while the reboot Intent API query fell "
                "from rank 1 to rank 2 (scoring 3.275 vs. 3.578 after 'just' and 'after' were "
                "stripped). Should the team ship v1 based on the higher aggregate MRR?"
            ),
            "check": (
                "Hold v1—the flat 2/3 Top-1 total masked a real per-query regression on the "
                "reboot Intent API query caused by stripping timing words like 'just' and "
                "'after'. Inspect per-query rank shifts alongside MRR before shipping."
            ),
            "retry": (
                "Next, v2 deduplicates terms per field, divides by the square root of field "
                "length, and weights headings 2x—reaching 3/3 Top-1 and MRR 1.00 on those 3 "
                "tuning queries. Does running v2 on an unseen held-out query set over a "
                "hash-pinned FAQ snapshot give the evidence needed to judge generalization?"
            ),
            "compare": (
                "Yes—testing v2 on unseen held-out queries separates real ranking improvements "
                "from tuning-set overfitting. In Case 1, per-query diffs caught a drop hidden "
                "behind aggregate MRR; in Case 2, moving beyond the 3 development queries checks "
                "whether heading weighting holds up on new support questions."
            ),
        },
        "guide": {
            "customer": (
                "Support agents and developers searching an FAQ who get long, repetitive body "
                "paragraphs ranked above the exact short troubleshooting heading they needed."
            ),
            "pm": (
                "Per-query rank diffs print alongside Top-1 and MRR on a hash-pinned FAQ snapshot, "
                "catching any individual query drop even when aggregate averages stay flat or rise."
            ),
            "engineer": (
                "Scoring formulas tuned on three diagnostic queries can overfit heading weights, "
                "and stop-word lists can silently erase short timing or negation words ('just', "
                "'after', 'not') that distinguish two otherwise identical FAQ entries."
            ),
        },
        "concepts": (
            (
                "Offsetting Rank Regression",
                "One improved query canceling out a broken query inside a flat Top-1 total, hiding the regression unless per-query rank changes are inspected.",
            ),
            (
                "Field-Weighted Sqrt-Length IDF",
                "Weighting unique word matches in headings 2x over body matches normalized by the square root of field length so repetitive body text cannot drown short titles.",
            ),
            (
                "Tuning vs. Held-Out Query Set",
                "Keeping the diagnostic queries used to design ranking changes separate from unseen test queries needed to show the new scorer actually generalizes.",
            ),
        ),
    },
    "blog-cs496-evidence-agent": {
        "practice": {
            "ask": (
                "A reviewed rule requires software release at least 15.0.90, platform at least 15, "
                "and imager X. Ticket A reports platform 15, imager X, and release 15.0 (missing "
                "the third patch number); Ticket B reports platform 15, imager X, and release "
                "15.0.9. What must the precondition gate emit for each before any LLM runs?"
            ),
            "check": (
                "Ticket A returns UNKNOWN (CLARIFY_PRECONDITION_STATE) because 15.0 is missing the "
                "third version component needed to compare against 15.0.90. Ticket B returns UNMET "
                "(DOCUMENTED_PRECONDITION_NOT_MET) because numeric dotted-version comparison sees "
                "9 as less than 90, unlike plain alphabetical sorting. Neither ticket goes to drafting."
            ),
            "retry": (
                "Keep Ticket A's software release incomplete (UNKNOWN), but change its reported "
                "platform to 13 against the rule platform at least 15 (UNMET). Should the gate "
                "ask the technician to clarify the software release first, or stop immediately "
                "as UNMET?"
            ),
            "compare": (
                "The verdict flips from CLARIFY to an immediate UNMET stop. In Case 1, every "
                "known field met the rule so the missing patch number forced clarification; in "
                "Case 2, a confirmed UNMET prerequisite overrides UNKNOWN so the workflow never "
                "wastes a follow-up round once the device already fails a hard requirement."
            ),
        },
        "guide": {
            "customer": (
                "A field technician or customer handed fluent troubleshooting steps that cannot "
                "work on their older OS, patch build, or mismatched scanner hardware."
            ),
            "pm": (
                "Before any model generates prose, tickets with missing version parts return "
                "UNKNOWN, tickets failing a numeric version or hardware rule return UNMET (even "
                "if other fields are missing), and writes finish with a verified COMPLETE.json seal."
            ),
            "engineer": (
                "Lexical string comparison misorders versions like 15.0.9 above 15.0.90, an empty "
                "rule set can silently let unsupported devices pass unless it routes back to rule "
                "retrieval, and crashed runs leave partial folders unless COMPLETE.json seals last."
            ),
        },
        "concepts": (
            (
                "Three-Valued Precondition Gate",
                "Checking typed version and hardware rules before calling an LLM so every ticket cleanly lands in UNKNOWN (ask), UNMET (stop), or MET (candidate for review).",
            ),
            (
                "UNMET Overrides UNKNOWN",
                "Stopping immediately as UNMET whenever any known device requirement fails, even if other version or hardware fields on the ticket are still blank.",
            ),
            (
                "COMPLETE.json Write Seal",
                "Creating output folders exclusively and writing byte sizes plus SHA-256 checksums into COMPLETE.json last so aborted partial runs are always detectable.",
            ),
        ),
    },
    "blog-cs496-02-audit-the-receipt": {
        "practice": {
            "ask": (
                "A review handoff arrives with handoff.html, handoff.json, and COMPLETE.json where "
                "every byte size and SHA-256 hash matches and hardware rule module X is MET. The "
                "saved quote says 'connect by USB before recovery', yet the draft says recovery "
                "works over Bluetooth. Does the valid receipt approve sending the draft?"
            ),
            "check": (
                "No. COMPLETE.json proves only that the bundle files arrived unmodified, and MET "
                "proves only the hardware prerequisite—neither proves the quote backs up Bluetooth. "
                "Hold the draft or trim it strictly to USB because cryptographic hashes never "
                "replace checking whether the evidence actually supports the claim."
            ),
            "retry": (
                "Now tighten the draft strictly to USB so it matches the saved quote, verify "
                "COMPLETE.json hashes (with zero extra files), and confirm a fresh capture of "
                "the same URL and anchor still produces the exact same text_sha256. Does this "
                "handoff now clear all three offline audit checks for human sign-off?"
            ),
            "compare": (
                "Yes—clearing bundle integrity, unchanged source text_sha256, and claim "
                "entailment together makes the handoff ready for human review (while keeping "
                "answer_approved false offline until a person approves). Unlike Case 1 where "
                "intact hashes masked an unsupported Bluetooth leap, all three audit layers now "
                "align—and any future edit to text_sha256 at that anchor forces re-review."
            ),
        },
        "guide": {
            "customer": (
                "A support reviewer signing off on a customer handoff who could otherwise approve "
                "an unsupported claim (like Bluetooth over USB) or rely on an edited live doc."
            ),
            "pm": (
                "The verifier checks COMPLETE.json byte lengths and hashes (rejecting extra files), "
                "replays unique (lane, URL, anchor, text_sha256) selection against fresh captures, "
                "and keeps answer_approved false offline until human review."
            ),
            "engineer": (
                "A reviewer treating green hash checks as factual approval will miss extrapolated "
                "claims, and an unverified extra file dropped into the handoff folder or a live "
                "page edit under the same anchor invalidates the earlier receipt."
            ),
        },
        "concepts": (
            (
                "Three-Layer Handoff Audit",
                "Checking three separate things before sign-off: unmodified bundle hashes, unchanged raw-capture excerpts, and whether the quoted text actually supports every claim.",
            ),
            (
                "Selection Replay Verification",
                "Re-matching selected_passages against original capture manifests by lane, URL, anchor, text_sha256, and capture_blob so stale quotes cannot slip through.",
            ),
            (
                "Integrity vs. Entailment Split",
                "Keeping file integrity and device rules separate from claim support: matching hashes and MET prerequisites prove delivery and hardware fit, never that a quote backs an extra claim.",
            ),
        ),
    },
    "blog-debate-engine": {
        "practice": {
            "ask": (
                "During a DebateEngine review of an export service, two stance revisions happen: "
                "one adopts a MAJOR critique (deduplicating repeat export clicks) and one adopts a "
                "MINOR critique (shorter progress titles). What is the Conformity Impact Score "
                "(CIS), and what happens if someone relabels the minor critique as MAJOR with zero "
                "new evidence?"
            ),
            "check": (
                "At first CIS is 1 - (1/2) = 0.50. Simply relabeling the minor wording tweak as "
                "MAJOR drops CIS to 1 - (2/2) = 0.00 even though zero code evidence changed. CIS "
                "is a severity-sensitive check on why stances shifted, not an objective quality score."
            ),
            "retry": (
                "Keep severity labels accurate so CI exports a SARIF 2.1.0 report mapping MAJOR to "
                "warning and MINOR to note, while the synthesis judge records an unresolved "
                "cancellation race only inside minority_opinions (not in critiques_summary). "
                "Where will a reviewer find that cancellation risk—in GitHub Actions SARIF alerts "
                "or in the full consensus record?"
            ),
            "compare": (
                "Only in the full consensus record—not in GitHub Actions SARIF alerts. While "
                "Case 1 showed CIS swinging whenever severity labels change, Case 2 highlights "
                "the export boundary: SARIF walks strictly over critiques_summary (falling back "
                "to line 1 if regions are missing), so teams must also check consensus minority_opinions."
            ),
        },
        "guide": {
            "customer": (
                "Engineering teams running multi-agent PR or design reviews who risk burying a "
                "real minority warning—like a cancellation race—under a majority sign-off or "
                "incomplete CI alert list."
            ),
            "pm": (
                "Critiques validate against a 6-field Pydantic schema, peers read anonymized "
                "Critic Alpha/Beta/Gamma feedback, CIS flags severity-weighted stance shifts, and "
                "reviewers inspect both SARIF warnings and full consensus minority_opinions."
            ),
            "engineer": (
                "SARIF exports skip judge-only minority_opinions and default missing file regions "
                "to line 1, severity relabeling swings CIS without new evidence, and confirming a "
                "bug like duplicate exports still requires an actual repeat-click test."
            ),
        },
        "concepts": (
            (
                "Typed Six-Field Critique Schema",
                "Requiring every agent critique to fill six structured Pydantic fields—target area, defect type, severity, evidence, suggested fix, and confidence—instead of free-form chat.",
            ),
            (
                "Conformity Impact Score (CIS)",
                "Measuring 1 - (adopted high-severity changes / total stance changes) to spot when an agent caved to peer pressure without strong evidence.",
            ),
            (
                "SARIF vs. Consensus Record Split",
                "Knowing that static-analysis CI alert files (SARIF) export only critiques_summary entries, whereas unresolved dissent stored in minority_opinions lives in the full consensus record.",
            ),
        ),
    },
    "blog-debate-engine-02-quorum-and-partial-review": {
        "practice": {
            "ask": (
                "A 3-critic panel reviews a shift-scheduling patch: Critic 1 returns a valid "
                "critique while Critics 2 and 3 time out. A caller wants either to run the judge "
                "on Critic 1 alone so CI turns green or to throw away Critic 1's finding. What "
                "should the quorum gate return?"
            ),
            "check": (
                "Skip the judge and return QUORUM_FAILED with partial_return=True carrying "
                "Critic 1's valid finding. Running the judge below quorum fakes panel consensus, "
                "while discarding everything wastes a real defect already caught. Quorum controls "
                "whether synthesis runs without throwing away surviving evidence."
            ),
            "retry": (
                "Now suppose Critic 1 returns SUCCESS, Critic 2 returns PARSE_FAILED (broken JSON), "
                "and Critic 3 times out—meeting the raw 2-response quorum so the judge runs and "
                "returns COMPLETED. How many valid critiques actually reviewed the patch, and is "
                "COMPLETED alone enough to trust panel consensus?"
            ),
            "compare": (
                "Only one valid critique reviewed the patch, so COMPLETED alone is not enough to "
                "trust panel consensus. Unlike Case 1 where a 1-response panel cleanly tripped "
                "QUORUM_FAILED, counting PARSE_FAILED toward raw quorum let thin coverage pass; "
                "always verify valid critique counts and specialist coverage before merging."
            ),
        },
        "guide": {
            "customer": (
                "Developers relying on automated multi-model PR reviews who risk merging on fake "
                "one-critic consensus—or losing real bug findings—when model APIs time out."
            ),
            "pm": (
                "Under-quorum runs skip synthesis and return QUORUM_FAILED with partial_return=True "
                "preserving surviving critiques, while completed runs log valid versus parse-failed "
                "critic counts explicitly."
            ),
            "engineer": (
                "If quorum counts raw replies including PARSE_FAILED alongside SUCCESS—or if a "
                "caller inspects only the COMPLETED label without checking which specialist "
                "critics actually returned valid JSON—thin reviews can still pass CI."
            ),
        },
        "concepts": (
            (
                "Quorum-Gated Synthesis",
                "Calling the synthesis judge only when enough critics respond, and otherwise returning QUORUM_FAILED or JUDGE_FAILED explicitly.",
            ),
            (
                "Partial-Return Preservation",
                "Attaching every valid critique that arrived before timeout to a QUORUM_FAILED or JUDGE_FAILED result so useful bug reports are never thrown away.",
            ),
            (
                "Raw vs. Valid Quorum Count",
                "Watching whether malformed PARSE_FAILED replies count toward panel quorum, which can let a single valid critique trigger COMPLETED unless callers audit valid counts.",
            ),
        ),
    },
    "blog-reviewreceipt-blind": {
        "practice": {
            "ask": (
                "Reviewer 1 sees Order 1 ([Candidate 1 in Slot A, Candidate 2 in Slot B]) and "
                "locks vote B. Reviewer 2 sees Order 2 ([Candidate 2 in Slot A, Candidate 1 in "
                "Slot B]) and locks vote A. A naive tally sees one A and one B and reports a "
                "50/50 split. What really happened?"
            ),
            "check": (
                "Both reviewers picked Candidate 2 unanimously. Because the server gave them "
                "opposite display orders, Slot B for Reviewer 1 and Slot A for Reviewer 2 point "
                "to the exact same candidate. Tallying raw slot letters without server-side "
                "unmasking flips agreement into fake disagreement and hides first-slot bias."
            ),
            "retry": (
                "Now suppose Reviewer 1 locks vote B first, and before Reviewer 2 submits, "
                "Reviewer 1's browser retries a progress sync call. Which fields may the server "
                "safely send back in that pre-reveal response?"
            ),
            "compare": (
                "Return only the room ID, reviewer ID, submission count, and the caller's own "
                "lock status—never candidate identities, peer votes, or rationales. In Case 1, "
                "server unmasking ran only after both ballots locked; in Case 2, keeping sync "
                "responses blinded until both locks finish stops network retries from leaking "
                "answers or anchoring Reviewer 2."
            ),
        },
        "guide": {
            "customer": (
                "Reviewers comparing two competing edits or model answers who could otherwise be "
                "swayed by whoever appeared first on screen or by seeing a teammate's vote early."
            ),
            "pm": (
                "Two reviewers receive opposite slot orders, pre-reveal sync calls return only "
                "lock counts with zero candidate IDs or peer votes, and unmasking runs server-side "
                "only after both immutable ballots lock."
            ),
            "engineer": (
                "Counterbalanced slot order neutralizes first-slot bias, yet never guarantees "
                "factual accuracy—and if two reviewers discuss their picks out of band before "
                "locking, server-side blinding cannot prevent peer anchoring."
            ),
        },
        "concepts": (
            (
                "Complementary Order Masking",
                "Showing two reviewers the two candidates in opposite slot orders (Order 1 vs. Order 2) so pure first-option clicking splits instead of faking agreement.",
            ),
            (
                "Server-Sealed Dual Lock",
                "Keeping candidate identities, peer choices, and notes hidden on the server until both distinct reviewers submit locked, uneditable ballots.",
            ),
            (
                "Blinded Progress Receipt",
                "Returning only room ID, reviewer ID, and locked-ballot count during sync retries so a flaky connection never reveals the other reviewer's vote.",
            ),
        ),
    },
    "blog-reviewreceipt-02-no-winner": {
        "practice": {
            "ask": (
                "Two distinct reviewers inspect a support ticket missing its device version, and "
                "both choose 'Tie / cannot judge'. The server unmasks ties to null and writes raw "
                "JSON with agreement: true. Should a release script ship an edit because "
                "agreement is true?"
            ),
            "check": (
                "No. Comparing two null values evaluates null === null as true, which only means "
                "both reviewers agreed that neither could pick a winner—an Inconclusive outcome, "
                "not an Aligned win. Shipping requires a non-null winning candidate ID."
            ),
            "retry": (
                "Now tighten the formatter so Aligned requires state revealed, two distinct "
                "reviewer IDs, and the same non-null candidate ID—then compare Export A (Reviewer "
                "1 and Reviewer 2 both map to Candidate 2) against Export B (both rows carry "
                "Reviewer 1's ID mapping to Candidate 2). Which export emits Aligned?"
            ),
            "compare": (
                "Only Export A emits Aligned; Export B fails as a duplicate-row defect because "
                "both rows belong to one reviewer. Unlike Case 1 where null === null turned "
                "mutual ties into misleading agreement: true, checking revealed state, reviewer "
                "distinctness, and a non-null candidate ID together separates Aligned wins from "
                "ties and corrupt imports."
            ),
        },
        "guide": {
            "customer": (
                "Release teams automating blind-review exports who could otherwise ship an "
                "arbitrary edit when both human reviewers actually abstained due to missing facts."
            ),
            "pm": (
                "Decision receipts emit Aligned only when state is revealed, two distinct reviewer "
                "IDs exist, and both map to the same non-null candidate—routing mutual ties to "
                "Inconclusive and split votes to Disagreement."
            ),
            "engineer": (
                "Downstream scripts that read raw JSON agreement: true instead of the formatted "
                "outcome—or importers that skip checking reviewer-ID uniqueness across rows—can "
                "still turn mutual abstentions or duplicated ballots into false green approvals."
            ),
        },
        "concepts": (
            (
                "Null-Equality Agreement Trap",
                "Raw boolean comparison treating null === null as true when both reviewers pick Tie, turning mutual abstention into a misleading agreement: true flag.",
            ),
            (
                "Aligned vs. Inconclusive Split",
                "Separating two reviewers choosing the same non-null candidate (Aligned) from both abstaining due to missing criteria (Inconclusive) or picking opposite candidates (Disagreement).",
            ),
            (
                "Distinct-Reviewer Export Guard",
                "Rejecting an imported revealed ballot whenever both rows carry the same reviewer ID, even if the mapped candidate ID and agreement flag look valid.",
            ),
        ),
    },

    # =========================================================================
    # Part VI · Multimodal Grounding, Walk-Forward Backtests & Scientific Craft (9 notes)
    # =========================================================================
    "blog-osef-video-evidence": {
        "practice": {
            "ask": (
                "On 3-action NIV, a text-only planner that sees zero video frames reaches 71.87% "
                "ordered plan accuracy, while a multimodal OSEF run reports 29.33% joint success. "
                "Should a reviewer pick the text-only planner for video-grounded guidance based "
                "on that 71.87% score?"
            ),
            "check": (
                "No—ordered plan accuracy rewards language priors for guessing familiar step "
                "sequences without ever locating the supporting video or timestamp. Under joint "
                "success (matching video, IoU >= 0.5, and exact step sequence together), the "
                "query-only control drops to 8.01% versus 26.93% (MAP) and 29.33% (Compatible-Mass)."
            ),
            "retry": (
                "During decoding, Video V1 has two overlapping intervals (IoU 6/7) predicting "
                "plan (A, B, C) with joint masses 0.30 and 0.29, while Video V2 has one isolated "
                "interval predicting (A, B, C) with mass 0.31. What happens to the Compatible-Mass "
                "winner if V1's second interval predicts plan (A, D, C) instead?"
            ),
            "compare": (
                "Changing V1's second interval to (A, D, C) flips the Compatible-Mass winner back "
                "to V2. When both overlapping V1 clips agree on (A, B, C), pooling adds them "
                "(0.30 + 0.29 = 0.59) to beat V2's 0.31. Once the plans disagree, pooling is "
                "forbidden, leaving V1 at 0.30 behind V2."
            ),
        },
        "guide": {
            "customer": (
                "A learner or researcher using an instructional video assistant who needs the "
                "exact supporting clip and timestamp—not a generic memorized recipe from text priors."
            ),
            "pm": (
                "Models are judged on joint success (matching video, interval IoU >= 0.5, and "
                "exact step sequence together), and Compatible-Mass decoding lifts joint success "
                "by +2.40 to +6.79 pp on matched native pairs at inference time without retraining."
            ),
            "engineer": (
                "Stronger visual encoders still struggle when multiple videos show near-identical "
                "actions, and Compatible-Mass gains can reverse sign under alternate timestamp "
                "discretizations (such as unsnapped 3-action NIV) if reference grids are not checked."
            ),
        },
        "concepts": (
            (
                "CVSPP Joint Success",
                "Requiring a single ground-truth reference to match the predicted video ID, time-window overlap (IoU >= 0.5), and exact ordered action sequence all at once.",
            ),
            (
                "Compatible-Mass (CM) Decoding",
                "Adding probability mass across overlapping intervals (IoU >= 0.5) in the same video only when they predict the exact same ordered step sequence.",
            ),
            (
                "Delayed-Commitment Interval Fusion",
                "Keeping candidate intervals across multiple videos open and feeding interval-conditioned global context to the planner instead of locking onto one video too early.",
            ),
        ),
    },
    "blog-osef-02-benchmark-audit": {
        "practice": {
            "ask": (
                "A cross-video inventory contains 25,750 videos across 11 sources, including GUIDE "
                "(2,281 videos) where historical runs hit 722 plans across 1,291 validation "
                "cases—and where 933 of those 1,291 validation (query, plan) pairs repeat "
                "training verbatim with zero grounded video hits. Should GUIDE stay in primary "
                "planner rankings or be withheld?"
            ),
            "check": (
                "Withhold GUIDE from primary rankings. Having 72.3% verbatim train-validation "
                "overlap produced 722 memorized plan hits alongside zero grounded video hits; "
                "primary rankings belong on the audited native cohort of 9,986 videos across NIV, "
                "COIN, and CrossTask."
            ),
            "retry": (
                "Now inspect a converted dataset like EgoLearn that has zero exact validation-"
                "training overlap—yet freezing predicted video windows and swapping the learned "
                "planner for the single most common training plan raises joint hits from 17 to "
                "18. Should EgoLearn rank learned planners alongside NIV, COIN, and CrossTask, "
                "or stay diagnostic-only?"
            ),
            "compare": (
                "Keep EgoLearn diagnostic-only alongside withheld sources. Even though Case 2 "
                "had none of GUIDE's exact split overlap from Case 1, collapsed converted labels "
                "let a constant majority guess beat the learned planner—showing why both split-"
                "overlap audits and majority-plan baselines are needed before ranking on a cohort."
            ),
        },
        "guide": {
            "customer": (
                "ML researchers and product teams choosing a video model off a benchmark table "
                "that secretly rewarded split memorization or collapsed majority-class labels."
            ),
            "pm": (
                "Every leaderboard reports both total inventory (25,750 videos) and evaluated "
                "native cohort (9,986 videos) side by side, and checks split overlap plus the "
                "fixed-evidence majority-plan baseline before including any dataset."
            ),
            "engineer": (
                "Exact (query, plan) overlap checks do not catch paraphrased queries, recurring "
                "task families across splits, or near-duplicate footage re-uploaded under new "
                "recording IDs."
            ),
        },
        "concepts": (
            (
                "Inventory vs. Evaluated Denominator",
                "Stating both how many videos sit in the full archive (25,750) and how many audited native videos (9,986) were actually scored for a given metric.",
            ),
            (
                "Exact Query-Plan Split Overlap",
                "Counting how many validation (query, plan) pairs appear word-for-word in training (like GUIDE's 933 of 1,291 = 72.3%), exposing scores earned by memorization.",
            ),
            (
                "Fixed-Evidence Majority Baseline",
                "Freezing the predicted video clips and swapping the learned planner for the single most frequent training plan to test whether the labels carry real planning signal.",
            ),
        ),
    },
    "blog-osef-03-reference-sensitivity": {
        "practice": {
            "ask": (
                "Against an illustrative ground-truth window [4.5, 6.5) on a 16-bin grid, frozen "
                "MAP predicts [5, 6) and frozen Compatible-Mass (CM) predicts [6, 8) with matching "
                "video and plan. Under grid-snapped reference [4, 8), CM passes IoU >= 0.5 (1/2) "
                "while MAP fails (1/4). Does CM still win under exact unsnapped [4.5, 6.5)?"
            ),
            "check": (
                "The winner flips completely: under exact unsnapped [4.5, 6.5), MAP passes at 1/2 "
                "while CM drops to 1/7 (fail), and outward cover [4, 7) fails both (1/3 vs. 1/4). "
                "Timestamp discretization silently shifts rankings—the same mechanism that flips "
                "3-action NIV (CM minus MAP) from +2.40 pp binned to -3.10 pp unsnapped."
            ),
            "retry": (
                "Instead of changing how frozen predictions are scored, suppose a team raises "
                "OSEF's decoder compatibility threshold from 0.5 to 0.9, seeing IoU@0.9 hits jump "
                "from 8 to 46 while IoU@0.5 hits fall from 604 to 481. Does this count as frozen "
                "rescoring or hyperparameter tuning—and what must happen before locking in 0.9?"
            ),
            "compare": (
                "This is decoder hyperparameter tuning, not frozen rescoring, so the 0.9 cutoff "
                "stays exploratory until tested on unused cases. In Case 1, rescoring saved "
                "outputs revealed timestamp-rounding sensitivity (calling for a pre-registered "
                "primary grid plus sensitivity checks); in Case 2, changing the cutoff altered "
                "predicted intervals themselves and traded off IoU@0.5 recall."
            ),
        },
        "guide": {
            "customer": (
                "A researcher or engineer picking a video-localization decoder whose apparent win "
                "came solely from how timestamps were rounded onto discrete bins."
            ),
            "pm": (
                "The primary timestamp projection and IoU cutoff are fixed before inspecting "
                "results to match the product's clip granularity, while frozen outputs are also "
                "checked under exact unsnapped and outward-cover projections."
            ),
            "engineer": (
                "Tuning decoder cutoffs on the same validation split used to report headline gains "
                "overfits the threshold—and trading off IoU@0.5 for IoU@0.9 can sharply drop "
                "recall if you only watch the stricter metric."
            ),
        },
        "concepts": (
            (
                "Reference Discretization Reversal",
                "Snapping continuous ground-truth timestamps onto coarse grid bins versus scoring against exact timestamps causing two decoders to trade first place.",
            ),
            (
                "Frozen Rescoring vs. Decoder Tuning",
                "Distinguishing re-evaluating saved predictions under another scoring ruler from re-running decoding with a new threshold that changes what gets predicted.",
            ),
            (
                "Pre-Registered Time Base",
                "Locking the primary timestamp projection, IoU cutoff, and dataset cohort before looking at results while reporting alternate grids as sensitivity checks.",
            ),
        ),
    },
    "blog-llava-gi": {
        "practice": {
            "ask": (
                "In a Kvasir-VQA audit of 322 validation rows across 19 endoscopy images, checking "
                "for exact (image, question, answer) duplicates between train and validation "
                "reports 0 duplicates. Does that prove validation tests strictly unseen images?"
            ),
            "check": (
                "No. One endoscopy image spawns many different questions, so exact row matching "
                "misses the same frame asked a fresh question—image-ID intersection on that "
                "snapshot still catches 1 shared image covering 16 validation rows. Keep every "
                "question from a given image (and recording or patient) inside one split."
            ),
            "retry": (
                "Fix the split so zero image IDs cross train and validation, then grade short "
                "yes/no artifact prompts using ROUGE-1 word recall—where Model A answers 'yes' "
                "and Model B hedges every question with 'yes or no'. How do Model A and Model B "
                "score on ROUGE-1 recall, and does ROUGE-1 alone separate them?"
            ),
            "compare": (
                "Both tie at 1.0 on ROUGE-1 recall, so ROUGE-1 alone cannot separate an exact "
                "answer from a useless hedge. Just as row-level deduplication missed image-level "
                "leakage in Case 1, unigram recall misses hedging in Case 2—pair Exact Match with "
                "TF-IDF CIDEr, and keep this work strictly non-clinical."
            ),
        },
        "guide": {
            "customer": (
                "Researchers evaluating visual question-answering models on medical datasets who "
                "risk reporting inflated generalization scores from leaked frames or hedged replies."
            ),
            "pm": (
                "Train and validation image-ID intersections equal zero, predictions join on "
                "composite (image_id, prompt) keys, Exact Match and TF-IDF CIDEr report alongside "
                "ROUGE-1, and outputs carry an explicit non-clinical research scope."
            ),
            "engineer": (
                "Image-ID disjointness alone can still miss near-duplicate consecutive video "
                "frames from the same endoscopy procedure if patient or recording IDs are absent "
                "from the public metadata."
            ),
        },
        "concepts": (
            (
                "Composite (image_id, prompt) Join",
                "Matching predictions back to ground truth using both image_id and prompt text because one image carries multiple distinct questions.",
            ),
            (
                "Image-Level Split Disjointness",
                "Assigning every question belonging to an image ID (and ideally the same recording or patient) to either train or validation, never both.",
            ),
            (
                "ROUGE-1 Hedging Blind Spot",
                "Word-recall scoring giving a useless 'yes or no' hedge the same 1.0 score as an exact 'yes' unless paired with Exact Match and CIDEr.",
            ),
        ),
    },
    "blog-llava-gi-02-question-through-inference": {
        "practice": {
            "ask": (
                "A VQA evaluation script loops over cli.py without crashing and writes a clean "
                "CSV listing each image filename and two distinct questions per image (color and "
                "shape). Does a populated CSV confirm that cli.py actually passed each question "
                "into model.generate?"
            ),
            "check": (
                "Not by itself. An outer wrapper like batch_test.py can write every question "
                "straight into the CSV while launching cli.py with only the image flag and empty "
                "stdin—hitting EOF before model.generate ever sees the prompt. Inspect what "
                "enters model.generate rather than trusting outer wrapper logs."
            ),
            "retry": (
                "Switch to model_vqa.py and plug in a recording test double that asserts distinct "
                "prompts, image markers, zero reference labels, and hashes the preprocessed pixel "
                "tensors against the two fixture images. Does this dry run now catch both "
                "empty-stdin prompt drops and a stale image-loader cache?"
            ),
            "compare": (
                "Yes—checking rendered prompts closes Case 1's empty-stdin gap, while hashing "
                "preprocessed pixel tensors against fixture images catches a stale cache reusing "
                "one image across rows. Only real-weight decoding settings still require a small "
                "live check once input wiring passes."
            ),
        },
        "guide": {
            "customer": (
                "ML engineers trusting a clean-looking evaluation CSV that actually scored "
                "default boilerplate or cached pixels because the wrapper never piped inputs cleanly."
            ),
            "pm": (
                "A fast dry-run recording mock at model.generate verifies distinct rendered "
                "prompts with image tokens, distinct pixel-tensor hashes matching fixture images, "
                "and zero leaked reference answers before burning GPU eval hours."
            ),
            "engineer": (
                "A mock dry run confirms input wiring into model.generate, yet cannot catch "
                "runtime decoding flags (such as mismatched chat templates, EOS tokens, or "
                "quantization precision) that only appear when real weights execute."
            ),
        },
        "concepts": (
            (
                "Outer Logging vs. Model Input",
                "Keeping in mind that a populated eval CSV shows what the wrapper script wrote down, not which tokenized prompt or image tensor actually entered model.generate.",
            ),
            (
                "Recording Test-Double Dry Run",
                "Swapping in a lightweight mock at model.generate to capture and check exact prompts, image markers, and excluded labels before running expensive GPU inference.",
            ),
            (
                "Pixel-Tensor Hash Verification",
                "Hashing the preprocessed image tensors sent into generation and checking them against fixture files to catch stale caches reusing one image across rows.",
            ),
        ),
    },
    "blog-newspulse-cs310": {
        "practice": {
            "ask": (
                "A stock-sentiment backtest joins headline calendar dates directly to same-day "
                "closing prices and scores accuracy on day t without ever reading day t+1 "
                "prices. Is this calendar-date join free of look-ahead leakage?"
            ),
            "check": (
                "No—headlines published after market close carry the same calendar date as that "
                "day's closing price, letting after-hours news predict a return that already "
                "happened. Honest walk-forward evaluation fits lag and z-scores strictly on prior "
                "days [t - 30d, t), excludes day t's close from fitting, and scores on later day t + lag."
            ),
            "retry": (
                "Now keep fitting strictly on prior days [t - 30d, t), score on later trading "
                "days (lags 1 to 3), and exclude neutral calls, flat returns, and missing future "
                "targets identically from both the trading rule and the always-up baseline. Does "
                "this setup now give an apples-to-apples accuracy comparison?"
            ),
            "compare": (
                "Yes—fixing timestamp alignment removes Case 1's after-hours leakage, and "
                "applying identical exclusions keeps both scored denominators matched. Leaving "
                "neutral or flat days inside the always-up baseline while dropping them from the "
                "trading rule would skew accuracy even after closing the calendar-date bug."
            ),
        },
        "guide": {
            "customer": (
                "Anyone reading a financial sentiment backtest who could be misled by inflated "
                "accuracy created by after-hours news leakage or an unfair baseline denominator."
            ),
            "pm": (
                "Every walk-forward fit uses strictly prior days [t - 30d, t), predictions score "
                "on later trading days (t + lag), both the signal and always-up baseline share the "
                "exact same scored denominator, and classroom fixtures stay labeled separately from live AWS runs."
            ),
            "engineer": (
                "Missing headline timestamps (date-only feeds), holiday trading-calendar gaps, or "
                "an incomplete DynamoDB snapshot fetched mid-ingestion can still misalign day t "
                "with t + lag unless timestamp and completeness guards block scoring."
            ),
        },
        "concepts": (
            (
                "Walk-Forward Causal Window",
                "Fitting model parameters and z-score statistics strictly on prior days [t - 30d, t) before scoring day-t sentiment against a later trading day return(t + lag).",
            ),
            (
                "After-Hours Date-Join Leakage",
                "Joining headlines to closing prices by calendar date, which lets news published after the closing bell predict a return that was already locked in.",
            ),
            (
                "Matched Accuracy Denominator",
                "Applying the exact same exclusions (neutral calls, flat returns, missing future prices) to both the trading rule and the always-up baseline before comparing scores.",
            ),
        ),
    },
    "blog-newspulse-02-keep-the-run-together": {
        "practice": {
            "ask": (
                "An analyst runs Step 1 (Analyze) for AAPL over 90 days, switches the window box "
                "to 30 days, and clicks Step 2 (Run correlation) while both panels still show "
                "AAPL. Should the console allow Step 2 since the ticker still matches, or block "
                "it until reset?"
            ),
            "check": (
                "Block Step 2 until the run resets. A matching ticker badge hides silent window "
                "drift—combining 90-day analyzed news with a 30-day correlation presents two "
                "mismatched slices as one run. Lock the full normalized request tuple (ticker, "
                "window, mode, endpoint) at Step 1."
            ),
            "retry": (
                "Reset cleanly, run Step 1 on 90-day AAPL, and compare two follow-up actions: "
                "Action A edits the ticker field to lowercase spaced ' aapl ' while keeping 90 "
                "days; Action B pastes an external JSON bundle pairing 30-day Analyze with 90-day "
                "Correlation that passes schema validation. How should the console treat each?"
            ),
            "compare": (
                "Action A normalizes cleanly to the exact same pinned tuple (AAPL, 90) and runs "
                "without false blocking. Action B passes JSON field checks yet has no backend "
                "proof that both stages came from one run, so the UI must flag it as an imported, "
                "unverified response until a backend run_id or snapshot digest links them."
            ),
        },
        "guide": {
            "customer": (
                "An analyst stepping through a multi-stage web console who changes one filter "
                "midway and could otherwise export charts stitched from incompatible time windows."
            ),
            "pm": (
                "Changing window, ticker, mode, or endpoint after Step 1 blocks downstream calls "
                "until reset, harmless spacing or case differences normalize without false blocks, "
                "and pasted JSON bundles display an unverified-import notice without a backend run_id."
            ),
            "engineer": (
                "Client-side tuple pinning stops UI drift inside one browser session, yet cannot "
                "guarantee the underlying news feed or price table did not update on the server "
                "between Step 1 and Step 2 unless the backend tags both stages with a shared snapshot digest."
            ),
        },
        "concepts": (
            (
                "Pinned Request Tuple",
                "Locking the normalized (ticker, window, mode, endpoint) inputs at Step 1 so downstream steps in a multi-stage workflow cannot silently mix mismatched slices.",
            ),
            (
                "Normalization vs. Input Drift",
                "Recognizing harmless formatting edits (folding ' aapl ' to 'AAPL') separately from real parameter changes (90 days to 30 days) that require resetting the run.",
            ),
            (
                "Imported-Bundle Provenance Tag",
                "Labeling schema-valid pasted JSON as imported and unverified whenever no backend run_id or snapshot digest proves the stages ran together.",
            ),
        ),
    },
    "blog-academic-writing-skill": {
        "practice": {
            "ask": (
                "Running check_title.py on 'Compatible-Mass Decoding for Cross-Video Procedure "
                "Planning' prints 6 words and zero red flags, whereas an earlier draft containing "
                "'A Novel Framework' triggered redundancy_signal. Does zero red flags confirm the "
                "paper's claims match its experimental tables?"
            ),
            "check": (
                "No. String rules check only surface wording—word count and filler phrases like "
                "'novel'—never scientific accuracy or table numbers. Automated text lint cleans up "
                "phrasing, while checking claims against splits, baselines, and tables remains a "
                "human author check."
            ),
            "retry": (
                "Suppose a draft passes both title and prose-rhythm scripts, and to meet a page "
                "limit you tighten the sentence while keeping both the bounded gain (+2.40 to "
                "+6.79 pp on four matched native pairs) and the opposite-sign sensitivity note "
                "(unsnapped 3-action NIV)—rather than replacing them with 'consistently improved'. "
                "Does this tighter revision keep the claim faithful to the tables?"
            ),
            "compare": (
                "Yes—trimming filler words while keeping cohort qualifiers and opposite-sign "
                "sensitivity results leaves the claim strictly bounded by the data. In Case 1, "
                "zero lint flags verified only surface phrasing; in Case 2, pairing clean prose "
                "with scope-preserving compression meets page limits without overclaiming."
            ),
        },
        "guide": {
            "customer": (
                "Researchers polishing or shortening a manuscript before deadline who risk "
                "mistaking clean style-linter output for verified numbers—or deleting scope limits "
                "to save a line."
            ),
            "pm": (
                "Title and prose-rhythm scripts flag filler words deterministically, while every "
                "quantitative sentence stays tied to its exact dataset cohort, baseline, metric, "
                "and any opposite-sign sensitivity case."
            ),
            "engineer": (
                "Deterministic string rules only see surface tokens; they cannot notice a stale "
                "number left behind after re-running experiments or a subtle wording edit that "
                "quietly widens a bounded claim into an unconditional one."
            ),
        },
        "concepts": (
            (
                "Deterministic Lint vs. Evidence Audit",
                "Keeping fast rule checks (catching filler words like 'novel' or word counts) separate from verifying that every claim matches experimental splits and tables.",
            ),
            (
                "Claim-to-Table Pinning",
                "Tying every numeric claim in the paper prose to its exact tested cohort, baseline, metric, and known failure boundary.",
            ),
            (
                "Scope-Preserving Compression",
                "Cutting words to fit a conference page limit without stripping away dataset qualifiers or negative sensitivity findings that keep the claim honest.",
            ),
        ),
    },
    "blog-academic-writing-02-sentence-count": {
        "practice": {
            "ask": (
                "After updating measure_prose_rhythm.py on an untouched LaTeX draft containing "
                "the 3-word sentence 'Transfer was weak.', reported sentence count rises from 5 to "
                "6, mean length drops from 5.8 to 5.3 words, and coefficient of variation (CV) "
                "jumps from 0.129 to 0.234. Should you rewrite the paragraph to get the old CV back?"
            ),
            "check": (
                "No—your prose did not change; the script's minimum-word filter did. The older "
                "version dropped sentences shorter than 4 words, artificially flattening length "
                "variance, while the updated script keeps crisp 3-word findings. Check parser "
                "version and filter rules before editing prose over a metric jump."
            ),
            "retry": (
                "Now pin one exact commit of measure_prose_rhythm.py and run it twice on the same "
                "draft—once on the .tex source and once on plain text copied from the compiled "
                "PDF. Will both runs report identical sentence counts, or will one count extra "
                "short sentences?"
            ),
            "compare": (
                "The plain-text PDF run counts extra short sentences even with identical script "
                "code. In Case 1, changing the minimum-word cutoff altered whether 3-word body "
                "sentences counted; in Case 2, the .tex path strips figure blocks and captions "
                "first, whereas plain PDF text merges figure captions right into body prose."
            ),
        },
        "guide": {
            "customer": (
                "An author comparing readability or rhythm stats across draft revisions who could "
                "waste time rewriting strong prose because a tool threshold or PDF caption changed "
                "the numbers."
            ),
            "pm": (
                "Before-and-after prose comparisons pin one exact script commit and one input "
                "format (.tex vs. PDF), and replaying a small LaTeX fixture explains any count shift."
            ),
            "engineer": (
                "Custom LaTeX macros, inline equations containing periods, or abbreviations like "
                "'Fig.' and 'et al.' can still trip simple regex sentence splitters unless stripped "
                "consistently before counting."
            ),
        },
        "concepts": (
            (
                "Parser-Filter Metric Drift",
                "Seeing text statistics jump on an unchanged draft because the measurement script's threshold changed (such as keeping 3-word sentences instead of requiring 4+ words).",
            ),
            (
                "Short-Sentence Variance Retention",
                "Counting punchy 3-word conclusions inside sentence-length statistics so variance reflects real pacing instead of throwing short sentences away.",
            ),
            (
                "LaTeX vs. Plain-Text Extraction Scope",
                "LaTeX parsers stripping figure environments and captions before counting sentences, whereas plain text copied from a PDF merges captions into the body count.",
            ),
        ),
    },
}


def get_unit_reader_data(slug: str) -> dict | None:
    """Return interactive reader data for a chapter slug, or None for unknown/synthetic slugs."""
    return XGR_UNIT_DATA.get(slug)
