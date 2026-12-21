"""Authentic chapter-specific interactive reader data for obsidian-xuexiguan-reader v1.0.0.

Covers all 51 Learning Notes in the 6-Part Embedded GitBook with:
- practice: 2-step condition-shift exercises (ask, check, retry, compare) in plain text
- guide: Sierra 3-Audience framing (customer, pm, engineer)
- concepts: chapter-grounded engineering term definitions
"""

from __future__ import annotations

XGR_UNIT_DATA: dict[str, dict] = {
    # =========================================================================
    # Part I · Document RAG & Evidence Grounding (10 notes)
    # =========================================================================
    "01-two-lifecycles": {
        "practice": {
            "ask": (
                "A financial desk ingests three new quarterly filings every 90 days and needs "
                "auditable page citations for every revenue figure. An engineer proposes LoRA "
                "fine-tuning a 7B model on past filings instead of building an offline SHA-256 "
                "index snapshot queried online. Which architecture should the team choose, and why?"
            ),
            "check": (
                "Choose the offline-indexed RAG snapshot queried online. Fine-tuning bakes a "
                "static cutoff into weights so every new filing goes stale and cannot link back "
                "to exact page spans. The common trap is treating parametric memory as a live "
                "store instead of separating immutable offline preparation from bounded online lookup."
            ),
            "retry": (
                "Keep the same filings, but shift the task: analysts already supply the verified "
                "excerpts at query time and only want the model to rewrite those excerpts into a "
                "stable house accounting format and glossary that will not change for two years. "
                "Does your earlier rejection of fine-tuning still hold?"
            ),
            "compare": (
                "The decision flips because the changing variable moved from mutable facts to "
                "stable formatting style. In case one, quarterly figures changed faster than "
                "weights could retrain and required auditable spans, favoring RAG. In case two, "
                "facts arrive in the prompt while style rules stay fixed, so fine-tuning fits "
                "without asking weights to memorize live numbers."
            ),
        },
        "guide": {
            "customer": (
                "Prevents financial answers from silently citing outdated or hallucinated filings "
                "by tying every lookup to an inspectable document snapshot."
            ),
            "pm": (
                "Cuts per-query prefill cost roughly 5x over full-filing prompts while tracking "
                "offline build freshness separately from online refusal and citation rates."
            ),
            "engineer": (
                "Decouples immutable offline chunking and SHA-256 snapshot sealing from stateless "
                "online query encoding, Top-K ranking, and fail-closed REFUSE gating."
            ),
        },
        "concepts": (
            (
                "Offline-Online Lifecycle Split",
                "Architectural separation between infrequent document parsing/indexing and bounded-latency per-query retrieval so index bugs never masquerade as prompt bugs.",
            ),
            (
                "Frozen Index Snapshot",
                "Immutable bundle of source-linked chunks, pinned encoder name, and SHA-256 content digest serving as the sole handoff between build and query stages.",
            ),
            (
                "REFUSE Evidence Gate",
                "Online threshold branch that withholds synthesis and returns candidate spans whenever retrieved support falls short of the grounding bar.",
            ),
        ),
    },
    "02-contracts-before-services": {
        "practice": {
            "ask": (
                "A dashboard sends POST /v1/query with an unsupported extra field top_k=8 and "
                "receives HTTP 422 with detail type extra_forbidden and an empty answer. On-call "
                "proposes restarting the retrieval service and auto-retrying the request. Should "
                "they restart or retry, and which fields settle the diagnosis?"
            ),
            "check": (
                "Do neither. Strict edge validation rejected extra_forbidden with HTTP 422 before "
                "the query service ran even once (0 service calls). Treating any empty answer as "
                "a backend fault confuses a deterministic client schema mistake with an outage; "
                "reading HTTP status and error_code first prevents blind restarts and retry loops."
            ),
            "retry": (
                "Remove the extra top_k field so validation passes. Retrieval succeeds and sets "
                "evidence_passed to true, then the optional LLM stage times out with HTTP 504 "
                "and error_code generation_timeout while returning retained passages. Should the "
                "dashboard clear the screen and show only a generic outage banner?"
            ),
            "compare": (
                "No—the failure boundary moved from pre-service schema rejection to post-retrieval "
                "generation timeout. In case one, HTTP 422 stopped before search and produced zero "
                "evidence, demanding a client payload fix. In case two, evidence already passed "
                "the gate, so the UI should display the retained passages while flagging the draft "
                "outage with X-Request-ID."
            ),
        },
        "guide": {
            "customer": (
                "Keeps verified source passages visible during LLM outages and gives clear rephrase "
                "guidance instead of cryptic blank answers."
            ),
            "pm": (
                "Distinguishes client integration bugs, zero-evidence abstentions, and backend "
                "outages in telemetry so support and on-call escalate only real faults."
            ),
            "engineer": (
                "Enforces strict extra-forbidden Pydantic schemas, bearer auth, X-Request-ID echo, "
                "and orthogonal status, error_code, and evidence_passed fields before service logic."
            ),
        },
        "concepts": (
            (
                "Typed Failure Envelope",
                "Structured HTTP response combining status code, machine-readable error_code, and evidence_passed so callers separate abstention from service faults.",
            ),
            (
                "Strict Schema Rejection (422)",
                "Edge validation with extra fields forbidden that blocks malformed payloads before invoking retrieval or incurring backend work.",
            ),
            (
                "Partial-Evidence Retention",
                "Contract invariant preserving gated retrieval passages on 503/504 generation outages so callers still receive inspectable source excerpts.",
            ),
        ),
    },
    "03-ranking-is-not-confidence": {
        "practice": {
            "ask": (
                "Asking for Q1 FY2026 revenue under unfiltered dense search returns a full-year "
                "FY2025 customer-cap note at rank 1 with cosine score 0.63. A teammate proposes "
                "raising the cosine cutoff to 0.60 while keeping search unfiltered across all "
                "periods. Will that cutoff stop the FY2025 decoy from winning?"
            ),
            "check": (
                "No. Because the FY2025 decoy already scores 0.63, a 0.60 cutoff still admits the "
                "wrong fiscal period while risking valid Q1 passages near 0.60. The misleading "
                "mental model treats cosine similarity as a calibrated truth score; metadata "
                "pre-filtering on Q1 FY2026 must exclude FY2025 chunks before ranking begins."
            ),
            "retry": (
                "Now disable period pre-filtering, fuse BM25 and dense lists with RRF (k=60), and "
                "add a cross-encoder reranker over the Top-20 shortlist—except the true Q1 revenue "
                "table sits at rank 42 in both first-stage lists. Can upgrading to a larger "
                "cross-encoder rescue the missing table?"
            ),
            "compare": (
                "No—the earlier bug was an ineligible decoy outranking valid passages, whereas "
                "here the failure moved upstream to first-stage recall. A cross-encoder only "
                "reorders candidates inside its Top-20 input window; when the true table sits at "
                "rank 42, you must widen first-stage recall, rewrite the query, or pre-filter "
                "metadata first."
            ),
        },
        "guide": {
            "customer": (
                "Stops fluent answers from quoting the wrong quarter or unrelated metric just "
                "because a decoy paragraph shares familiar financial wording."
            ),
            "pm": (
                "Improves target-period hit rates by combining query rewrites, metadata filters, "
                "hybrid lexical-dense fusion, and reranking instead of tweaking arbitrary cutoffs."
            ),
            "engineer": (
                "Applies metadata pre-filters before Top-K, merges incompatible BM25 and cosine "
                "scales via Reciprocal Rank Fusion (k=60), and bounds two-stage reranker latency."
            ),
        },
        "concepts": (
            (
                "Metadata Pre-Filtering",
                "Excluding ineligible issuers, fiscal periods, or roles before similarity scoring so decoys cannot consume Top-K slots.",
            ),
            (
                "Reciprocal Rank Fusion (RRF)",
                "Scale-free fusion rule summing 1 / (k + rank_i) across lexical and dense rank lists without brittle raw-score normalization.",
            ),
            (
                "Two-Stage Recall Ceiling",
                "Upper bound where second-stage cross-encoders can only promote passages already captured in the first-stage candidate pool.",
            ),
        ),
    },
    "04-preserve-evidence-before-embedding": {
        "practice": {
            "ask": (
                "Fixed 512-unit chunking slices a financial PDF so chunk 2 preserves the Net income "
                "row ($5,310 and $3,020) and year headers, yet starts with the orphan fragment "
                "millions) after the table title stayed in chunk 1. Can upgrading to a stronger "
                "embedding model recover the missing currency scale during search?"
            ),
            "check": (
                "No. No embedding model or prompt can prove whether an orphan millions) suffix "
                "belonged to USD millions, EUR millions, or share counts once chunking severed "
                "the header before indexing. The wrong mental model expects retrieval to repair "
                "destructive ingestion; table titles, units, and UTF-16 offsets must stay bound "
                "during ingestion."
            ),
            "retry": (
                "Keep small fixed child chunks for sharp vector matching, but now store a parent "
                "link from each child chunk back to its intact parent table carrying full title, "
                "scale, and column headers, and expand every hit to its parent before synthesis. "
                "Does small child chunking still break unit auditability?"
            ),
            "compare": (
                "That boundary shift reverses the failure. In case one, standalone fixed slices "
                "discarded header metadata permanently before embedding. In case two, child chunks "
                "act purely as retrieval locators while parent-table dereferencing restores the "
                "full title, unit, and column headers deterministically before any calculation."
            ),
        },
        "guide": {
            "customer": (
                "Prevents thousand-fold unit errors and lets readers click straight back to the "
                "exact highlighted span on the original PDF page."
            ),
            "pm": (
                "Ensures table-heavy filings stay audit-ready by measuring intact header retention "
                "and exact source-span resolution before scaling document onboarding."
            ),
            "engineer": (
                "Preserves raw UTF-16 code-unit offsets without splitting surrogate pairs and "
                "pairs small retrieval chunks with parent-child links or a dual structured store."
            ),
        },
        "concepts": (
            (
                "UTF-16 Span Offset",
                "Exact [start, end) code-unit coordinates guarded against splitting surrogate pairs so every chunk maps deterministically back to source PDF items.",
            ),
            (
                "Header Decapitation",
                "Ingestion defect where arbitrary fixed-window cuts detach table titles, currency units, or column headers from numeric rows.",
            ),
            (
                "Parent-Child Expansion",
                "Dual-granularity pattern indexing concise child spans for recall while dereferencing hits to intact parent table blocks carrying full metadata.",
            ),
        ),
    },
    "05-generation-is-not-verification": {
        "practice": {
            "ask": (
                "A greedy WebGPU run stops cleanly at EOS, returns valid JSON with "
                "insufficient_evidence set to false, and cites chunk E4 where 16,599 literally "
                "appears. E4 flattens both three-month (16,599) and six-month (31,480) columns "
                "under repeated July 28 dates. Does passing schema and citation checks verify the "
                "three-month claim?"
            ),
            "check": (
                "No. Schema and citation checks confirm only valid JSON syntax and that E4 existed "
                "in the prompt; when flattened text repeats dates across two durations, copying a "
                "real number never proves column alignment. The common trap equates format checks "
                "with factual verification; keep drafts marked unverified until source alignment passes."
            ),
            "retry": (
                "Now suppose a layout parser binds E4's columns unambiguously, yet the prompt "
                "packs the two highest-ranked spans into slots 3 and 4 of a five-chunk context "
                "while placing boilerplate footnotes at slots 1 and 5. What failure risk persists "
                "even after column ambiguity is solved?"
            ),
            "compare": (
                "The risk shifted from post-generation verification to prompt-position recall. In "
                "case one, valid JSON masked an unverified flattened table column. In case two, "
                "verified spans sit in the middle trough of the U-shaped attention curve; edges-first "
                "packing ([E1, E3, E5, E4, E2]) moves key evidence to the ends at zero extra tokens."
            ),
        },
        "guide": {
            "customer": (
                "Stops well-formatted AI drafts from shipping plausible figures copied from the "
                "wrong reporting column or mixed-population arithmetic."
            ),
            "pm": (
                "Separates syntax pass rates from grounded factual support so product launches "
                "gate on verified claims rather than clean JSON formatting alone."
            ),
            "engineer": (
                "Combines bounded prompt budgets, edges-first ordering, greedy JSON inspection, "
                "and an independent verifier that checks row/duration alignment and external math."
            ),
        },
        "concepts": (
            (
                "Format vs. Factual Verification",
                "Distinction between syntax/citation-ID checks (proving prompt copying) and independent source checks (proving row, period, and unit entailment).",
            ),
            (
                "Edges-First Packing",
                "Context ordering placing top-ranked spans at prompt boundaries ([E1, E3, E5, E4, E2]) to counter lost-in-the-middle attention drops without adding tokens.",
            ),
            (
                "External Math Offloading",
                "Executing ratios and sums outside LLM weights on verified same-population operands rather than trusting prose arithmetic.",
            ),
        ),
    },
    "06-evaluation-labels-before-scores": {
        "practice": {
            "ask": (
                "A 48-case financial benchmark reports 48/48 passing rows, yet eval-07 answers a "
                "FY2023 question using a FY2025 table and records Period OK: FAIL. Why did the "
                "headline score still read 100%, and should this retrieval update ship?"
            ),
            "check": (
                "Do not ship. The ground-truth row checked only whether the expected document "
                "arrived in context, left structuredQueryId blank, and ignored the Period OK: FAIL "
                "signal. The wrong mental model trusts aggregate pass counts blindly; a score only "
                "measures what its frozen labels actually test."
            ),
            "retry": (
                "Fix every ground-truth label to pin exact metric, duration, date, and unit, then "
                "switch grading to an LLM judge that always sees Candidate A first and Candidate B "
                "second—while Candidate A pads every answer with harmless filler sentences. Can "
                "you trust a 12-point win for Candidate A?"
            ),
            "compare": (
                "Still no—tightening labels closed the bucket-C period blind spot, yet the changed "
                "setup introduced uncalibrated judge bias. In case one, incomplete labels hid "
                "wrong-period citations behind 48/48 passes. In case two, fixed display order and "
                "extra prose trigger position and length biases unless you swap A/B order and "
                "calibrate against human gold pairs."
            ),
        },
        "guide": {
            "customer": (
                "Prevents silent regressions where higher benchmark dashboards hide wrong-year "
                "answers or dropped secondary sources on multi-document questions."
            ),
            "pm": (
                "Directs engineering effort to the exact failing layer—retrieval miss, period "
                "drift, table error, or refusal mismatch—instead of chasing noisy aggregate scores."
            ),
            "engineer": (
                "Freezes cell-level ground-truth tuples, tracks buckets A through D plus RAG Triad "
                "edges separately, and persists row-level Ray Data batch audit logs."
            ),
        },
        "concepts": (
            (
                "Four-Bucket Failure Taxonomy",
                "Error breakdown isolating document misses (A), top-period drift (B), table/split errors (C), and refusal mismatches (D) before tuning.",
            ),
            (
                "RAG Triad",
                "Three independent evaluation edges—context relevance, faithfulness, and answer relevance—preventing fluent guesses from scoring high on irrelevant context.",
            ),
            (
                "Judge Bias Calibration",
                "Testing automated LLM evaluators for position and length bias via A/B order swaps and filler probes against human gold pairs.",
            ),
        ),
    },
    "07-operational-receipts": {
        "practice": {
            "ask": (
                "In the Browser Inspector, a reader starts indexing PDF A, immediately swaps to "
                "PDF B, and two seconds later PDF A's background worker posts a completed index "
                "message. If the UI accepts any callback whose kind equals result, what corrupts?"
            ),
            "check": (
                "PDF A's late callback silently overwrites PDF B's active state, binding PDF B's "
                "UI to citations from PDF A. The wrong mental model equates finishing computation "
                "with permission to commit; swapping the file must increment documentEpoch and "
                "revoke the active operation so stale messages reject with identity-mismatch."
            ),
            "retry": (
                "Keep the reader on PDF A without changing the file, and suppose they click Clear "
                "Question to ask a fresh query over the already-chunked PDF. Should the controller "
                "increment documentEpoch and discard the parsed pages and chunks?"
            ),
            "compare": (
                "No—the action shifted from source replacement to query reset. In case one, "
                "replacing PDF A with PDF B invalidated every derived index and required "
                "incrementing documentEpoch. In case two, source bytes never changed, so keeping "
                "documentEpoch steady preserves pages, chunks, and vectors while clearing only query state."
            ),
        },
        "guide": {
            "customer": (
                "Guarantees browser searches never mix citations from a previously opened PDF and "
                "keeps re-querying fast without reparsing the document."
            ),
            "pm": (
                "Defines predictable local-first session behavior across cancel, reset, and file "
                "swap flows without leaking memory or showing ghost results."
            ),
            "engineer": (
                "Fences every async worker callback behind an immutable (runtimeId, documentEpoch, "
                "operationId) tuple and tracks explicit session-owned cancellation because terminate() stays silent."
            ),
        },
        "concepts": (
            (
                "Commit Epoch Fencing",
                "Monotonic documentEpoch and operationId guards rejecting stale or duplicate worker callbacks before they can mutate active session state.",
            ),
            (
                "Operation Ownership Tuple",
                "Immutable (runtimeId, documentEpoch, operationId) identity attached to every worker job to isolate retries, cancellations, and document swaps.",
            ),
            (
                "Artifact Lifecycle Scope",
                "Rule separating query-scoped resets (keeping parsed chunks intact) from source-scoped clears (wiping all dependent artifacts together).",
            ),
        ),
    },
    "08-source-bound-startup": {
        "practice": {
            "ask": (
                "An engineer boots the corpus API with valid registry, manifest, and chunks files "
                "while intentionally leaving both statement_source_dir and "
                "statement_fiscal_declarations unset. Startup succeeds and /v1/query returns 200, "
                "while /v1/statement-candidates returns 503 STATEMENT_INDEX_NOT_CONFIGURED. Was "
                "startup wrong to listen?"
            ),
            "check": (
                "No—that is valid lexical-only mode. Omitting both optional statement paths cleanly "
                "turns the feature off while keeping the verified lexical corpus online. The wrong "
                "mental model confuses an intentionally disabled route returning a typed 503 with "
                "a broken configuration; startup must abort only on inconsistent or partial inputs."
            ),
            "retry": (
                "Now configure statement_source_dir while leaving statement_fiscal_declarations "
                "unset—or append a single newline byte to chunks.jsonl after the manifest was "
                "hashed. Should the service still boot into lexical-only mode?"
            ),
            "compare": (
                "The decision flips to fail-fast abort before opening the HTTP socket. In case one, "
                "omitting both optional paths formed a consistent feature choice. In case two, a "
                "half-configured pair or one-byte hash drift breaks corpus closure; silent fallback "
                "would expose unverified state under a green /readyz check."
            ),
        },
        "guide": {
            "customer": (
                "Ensures live queries never read mismatched manifests, half-built corpora, or "
                "out-of-bounds page references after an index deployment."
            ),
            "pm": (
                "Separates optional feature rollout from deployment defects so lexical search stays "
                "available cleanly without silent degradation on broken configs."
            ),
            "engineer": (
                "Validates coupled settings, SHA-256 digests, semantic page bounds, and a "
                "post-assembly TOCTOU recheck before handing an immutable snapshot to the HTTP runner."
            ),
        },
        "concepts": (
            (
                "Fail-Fast Startup Closure",
                "Boot-time gate verifying cryptographic file hashes and cross-file semantic bounds before binding an HTTP port or reporting /readyz healthy.",
            ),
            (
                "All-or-Nothing Optional Pair",
                "Configuration rule allowing two coupled optional paths to be omitted together while aborting startup if only one is supplied.",
            ),
            (
                "Post-Assembly TOCTOU Recheck",
                "Second digest pass after index loading that aborts boot if source files were mutated mid-startup.",
            ),
        ),
    },
    "09-structured-data-rag": {
        "practice": {
            "ask": (
                "Asking for Data Center Compute's share of FY2025 revenue retrieves Top-2 chunks "
                "listing two segments ($11,240M and $2,190M) while omitting the third ($1,390M). "
                "The model computes 11,240 / (11,240 + 2,190) = 83.69% accurately from those two "
                "chunks. Is the reported share valid?"
            ),
            "check": (
                "No. Exact arithmetic over a truncated Top-2 sample drops Sovereign Cloud Systems "
                "($1,390M) from the denominator, inflating 75.84% (over $14,820M) to 83.69%. The "
                "wrong mental model uses chunk similarity to collect numeric operands; totals, "
                "shares, and YoY ratios require deterministic structured table or SQL execution "
                "across the complete row population."
            ),
            "retry": (
                "Now route the question to the deterministic structured table tool, which sums all "
                "three rows—except the user asked for FY2023 share, and the tool's soft topic "
                "matcher returns tbl-segment-fy2025 with matched=true and unit USD millions. Can "
                "you publish 75.84% because it came from a deterministic table?"
            ),
            "compare": (
                "Still no—deterministic table execution solved denominator truncation, but the "
                "changed query exposed a soft period match. In case one, omitted rows distorted the "
                "sum. In case two, all three rows summed cleanly yet for the wrong fiscal year; "
                "callers must assert exact fiscalPeriod and unit equality before trusting tool math."
            ),
        },
        "guide": {
            "customer": (
                "Prevents subtle financial miscalculations caused by missing table rows, wrong "
                "fiscal years, or silent million-versus-billion unit confusion."
            ),
            "pm": (
                "Splits narrative explanation queries from exact numeric aggregation so analytics "
                "features deliver reproducible ratios with full audit trails."
            ),
            "engineer": (
                "Routes aggregations to read-only schema-bound table or SQL tools and validates "
                "returned tableId, fiscalPeriod, and unit predicates before prose synthesis."
            ),
        },
        "concepts": (
            (
                "Denominator Truncation",
                "Silent aggregation error caused by summing only Top-K retrieved table fragments instead of the complete row population.",
            ),
            (
                "Structured Tool Routing",
                "Dispatching sums, shares, and growth queries to typed table or read-only SQL tools while keeping prose retrieval for narrative context.",
            ),
            (
                "Soft-Match Period Trap",
                "Failure mode where a structured lookup matches by topic overlap and returns a wrong-year table with matched=true unless fiscalPeriod is asserted strictly.",
            ),
        ),
    },
    "10-production-scalability": {
        "practice": {
            "ask": (
                "A streaming ingestion pipeline parses PDFs on CPU at 120 chunks/s, embeds on GPU "
                "at 200 chunks/s, and upserts to the vector store at 160 chunks/s. The team plans "
                "to double GPU replicas to cut nightly re-index time in half. What happens to "
                "steady-state throughput?"
            ),
            "check": (
                "Steady-state throughput stays flat at min(120, 200, 160) = 120 chunks/s because "
                "CPU parsing is the bottleneck and GPUs already sit partially idle waiting on it. "
                "The wrong mental model throws GPUs at every slow ML pipeline; measure per-stage "
                "rates first, scale CPU workers, and checkpoint vectors to Parquet before sink writes."
            ),
            "retry": (
                "Suppose the team scales CPU parsing from 120 to 190 chunks/s while GPU embedding "
                "remains at 200 and vector-store upserts remain at 160 chunks/s. If they double "
                "CPU parsers again to chase 190 chunks/s end-to-end, will throughput reach 190?"
            ),
            "compare": (
                "No—pushing CPU parsing above 160 shifted the active bottleneck downstream to the "
                "vector sink (min(190, 200, 160) = 160 chunks/s). In case one, extra GPUs sat idle "
                "behind slow CPU parsing. In case two, extra CPUs merely build queue pressure ahead "
                "of the sink; scaling heterogeneous stages always targets the current minimum rate."
            ),
        },
        "guide": {
            "customer": (
                "Cuts index refresh windows and chat time-to-first-token without wasting budget on "
                "idle hardware or leaking cached answers across fiscal versions."
            ),
            "pm": (
                "Pairs throughput budgets with three-tier caching and dual-metric canaries so "
                "speedups never degrade retrieval recall or groundedness."
            ),
            "engineer": (
                "Decouples CPU parsing from ActorPoolStrategy GPU embedders via Parquet checkpoints, "
                "keys L2 caches on (entity, period, corpus_version, scope), and isolates KV prefix affinity."
            ),
        },
        "concepts": (
            (
                "Minimum-Stage Bottleneck",
                "Steady-state throughput law in heterogeneous pipelines where end-to-end rate equals the slowest of CPU parsing, GPU embedding, and sink writes.",
            ),
            (
                "Qualifier-Keyed L2 Cache",
                "Response cache invalidated on (entity, fiscal_period, corpus_version, caller_scope) rather than cosine similarity alone so year or version shifts force misses.",
            ),
            (
                "Parquet Replay Checkpoint",
                "Versioned intermediate table storing chunk metadata, vectors, and encoder revision so vector-DB retries never re-run GPU embedding.",
            ),
        ),
    },

    # =========================================================================
    # Part II · Scoped Context, RBAC & Multi-Agent Harnesses (10 notes)
    # =========================================================================
    "blog-weflow-harness": {
        "practice": {
            "ask": (
                "An onboarding assistant with role welcoming queries a shared index holding three "
                "internal memos (scores 14.2, 13.8, 12.9) and one public pricing FAQ (score 6.4). "
                "If search takes global Top-3 first and strips unauthorized rows afterward, what "
                "does the assistant receive?"
            ),
            "check": (
                "Zero hits. All three Top-3 slots go to higher-scoring internal memos that get "
                "dropped post-rank, starving the legitimate public FAQ and leaking private corpus "
                "density. The wrong mental model treats RBAC as output filtering; push allowed "
                "domain predicates into SQL WHERE before LIMIT so Top-3 contains only permitted rows."
            ),
            "retry": (
                "Move the role predicate into SQL WHERE before LIMIT so the public FAQ returns at "
                "rank 1. Later, an unreviewed LLM compaction summary tries to overwrite a confirmed "
                "customer pricing fact already stored under provenance user_fact on the same key. "
                "Does pre-LIMIT retrieval stop that overwrite?"
            ),
            "compare": (
                "No—the boundary moved from read-time retrieval filtering to write-time memory "
                "custody. In case one, pre-LIMIT SQL filtering kept private memos from starving "
                "authorized reads. In case two, write protection requires an independent provenance "
                "lock (user_fact above verified_system above ai_candidate) so AI summaries never clobber user facts."
            ),
        },
        "guide": {
            "customer": (
                "Keeps public assistants helpful without leaking internal memos or letting automated "
                "summaries overwrite verified customer facts."
            ),
            "pm": (
                "Breaks multi-agent reliability into five auditable gates—scope, ledger, RBAC "
                "retrieval, tool pruning, and AST merge checks—instead of one opaque loop."
            ),
            "engineer": (
                "Enforces pre-LIMIT SQLite domain filtering, provenance-tiered writes, append-only "
                "raw turn ledgers, and SQLite BEGIN IMMEDIATE leases across decoupled harness stages."
            ),
        },
        "concepts": (
            (
                "Pre-LIMIT RBAC Filter",
                "Pushing role-to-domain predicates into SQL WHERE before LIMIT k so unauthorized documents never consume ranking slots or leak corpus shape.",
            ),
            (
                "Post-Filter Starvation",
                "Failure mode where high-scoring restricted documents fill global Top-K and get dropped afterward, returning zero hits despite eligible records existing.",
            ),
            (
                "Provenance Rank Lock",
                "Strict write precedence (user_fact > verified_system > ai_candidate) preventing unreviewed AI summaries from overwriting confirmed facts on the same key.",
            ),
        ),
    },
    "blog-weflow-02-rbac-ledger": {
        "practice": {
            "ask": (
                "A hybrid search endpoint receives a query tagged with an unknown role string "
                "contractor_temp. An engineer suggests defaulting unrecognized roles to welcoming "
                "so onboarding demos do not break during permission sync. What should hybrid search "
                "do instead?"
            ),
            "check": (
                "Reject the request fail-closed. Unrecognized roles must never widen visibility; "
                "hybrid search fails closed outright (and lexical search falls back at most to "
                "public_client). The wrong mental model optimizes for frictionless demos over "
                "authorization invariants, risking quiet exposure of welcoming_showcase or private rows."
            ),
            "retry": (
                "Now send a valid sales role over a 20-turn session in which four turns carry a "
                "restricted privacy flag, and prompt compaction builds a summary plus 4-turn tail. "
                "Should compaction overwrite the raw SQLite turns table in place to keep storage small?"
            ),
            "compare": (
                "No—the invariant shifted from read authorization to lossless memory custody. In "
                "case one, fail-closed role checks prevented unknown callers from widening scope. "
                "In case two, raw turns must remain append-only while compaction executes purely "
                "at read time over privacy-eligible rows so audit history survives and restricted "
                "turns stay out of prompts."
            ),
        },
        "guide": {
            "customer": (
                "Guarantees sensitive chat turns never leak into compacted prompts or cross-role "
                "search results while keeping full conversation history auditable."
            ),
            "pm": (
                "Balances long-session prompt budgets with strict 4-tier role visibility across "
                "client, welcoming, sales, and internal engineering workflows."
            ),
            "engineer": (
                "Scores vectors only on role-eligible rows, intersects bounded 40-hit text scans "
                "before RRF (k=60), and derives compacted views at read time from an append-only ledger."
            ),
        },
        "concepts": (
            (
                "Four-Tier Domain Matrix",
                "Cumulative visibility hierarchy mapping client, welcoming, sales, and dev roles to public_client, welcoming_showcase, private_company, and internal_dev domains.",
            ),
            (
                "Append-Only Context Ledger",
                "Immutable turn log storing raw messages with intake privacy flags so compaction never destroys original evidence.",
            ),
            (
                "Read-Time Compaction",
                "On-demand prompt assembly summarizing eligible older turns plus a recent tail without mutating underlying stored turns.",
            ),
        ),
    },
    "blog-weflow-03-mcp-pruner-ast": {
        "practice": {
            "ask": (
                "A read-only reviewer receives 4 MCP tools—two inspection tools and two write "
                "tools—while the pruner's size-optimization threshold is 20 tools. If the pruner "
                "returns early whenever tool count is at most 20, what enters the reviewer prompt?"
            ),
            "check": (
                "Both write tools leak directly into the prompt because the size early-exit ran "
                "before the read-only safety filter. The wrong mental model treats capability "
                "filtering as part of list-length optimization; read-only allowlist intersection "
                "must run unconditionally first (and fail closed to [] if no registry is passed)."
            ),
            "retry": (
                "Fix the pruner order so read-only filtering runs before the 20-tool threshold and "
                "hides both write tools from discovery, yet a buggy client invokes schedule_create "
                "directly by name over MCP. Does discovery pruning alone prevent the write?"
            ),
            "compare": (
                "No—the boundary moved from prompt discovery to runtime execution. In case one, "
                "ordering safety ahead of size shortcuts removed write schemas from the model's "
                "view while keeping prefix-cache order intact. In case two, direct invocation still "
                "requires runtime dispatch authorization inside the tool handler itself."
            ),
        },
        "guide": {
            "customer": (
                "Stops read-only assistants from accidentally triggering messages or calendar writes "
                "and catches broken multi-agent code merges before deployment."
            ),
            "pm": (
                "Shrinks prompt tool bloat (34 to 11 read-only tools) while blocking zero-conflict "
                "cross-file regressions at zero extra LLM token cost."
            ),
            "engineer": (
                "Runs fail-closed read-only intersection ahead of count thresholds without breaking "
                "prefix-cache order, and checks direct call-site arity via Python AST across Git worktrees."
            ),
        },
        "concepts": (
            (
                "Pre-Exit Safety Filter",
                "Ordering rule requiring read-only tool allowlist intersection to execute before any list-size early return, failing closed to [] without a registry.",
            ),
            (
                "Prefix-Safe Tool Ordering",
                "Preserving original relative tool order during pruning so LLM prompt prefix caches remain valid across turns.",
            ),
            (
                "Zero-Token AST Merge Gate",
                "Deterministic Python AST pass across parallel Git worktrees that rejects direct call-site arity mismatches missed by clean line-level rebases.",
            ),
        ),
    },
    "blog-weflow-04-production-ops": {
        "practice": {
            "ask": (
                "Worker A claims task 42 with a 30-second lease and stalls; at 31 seconds Worker B "
                "reclaims task 42. At 32 seconds Worker A wakes up and posts completion referencing "
                "only task_id=42. If the hub validates completion by task_id alone, what happens?"
            ),
            "check": (
                "Worker A's stale write overwrites or closes task 42 out from under Worker B. A "
                "bare task ID cannot tell attempt 1 from attempt 2; minting a unique lease_token "
                "inside SQLite BEGIN IMMEDIATE on every reclaim lets the hub reject Worker A's "
                "stale token while accepting only Worker B's active lease."
            ),
            "retry": (
                "Keep lease-token fencing active on writes, and now look at the operator dashboard "
                "that fetches notesReq (80 ms) and catalogReq (stalled 12 s) via one combined "
                "Promise.all([notesReq, catalogReq]).then(renderAll). Why do fast notes stay hidden "
                "for 12 seconds?"
            ),
            "compare": (
                "Both failures couple independent lifecycles, but the layer shifted from stale "
                "write fencing to read fan-out. In case one, bare task IDs let an expired writer "
                "clobber the active owner. In case two, waiting for all promises together hides "
                "healthy data behind one stalled upstream; attach render callbacks per request instead."
            ),
        },
        "guide": {
            "customer": (
                "Prevents slow background workers from overwriting fresh state, keeps dashboards "
                "responsive during partial outages, and avoids broken assets mid-deploy."
            ),
            "pm": (
                "Hardens unattended agent workers against lease races, memory exhaustion, and "
                "deployment clobbering so operations recover predictably."
            ),
            "engineer": (
                "Combines SQLite BEGIN IMMEDIATE lease tokens, staged atomic release swaps, host "
                "RAM/timer admission guards, and decoupled per-request UI rendering."
            ),
        },
        "concepts": (
            (
                "Lease Token Fencing",
                "Rotating a unique token inside SQLite BEGIN IMMEDIATE on every claim or reclaim so late completions from stalled workers are rejected.",
            ),
            (
                "Zero-Clobber Staged Swap",
                "Building and verifying a candidate asset directory before atomically switching the live release pointer so open browser tabs never 404.",
            ),
            (
                "Decoupled Fan-Out Read",
                "Rendering each independent upstream response as soon as its own promise settles instead of blocking healthy panels behind Promise.all.",
            ),
        ),
    },
    "blog-weflow-05-evidence-and-completion": {
        "practice": {
            "ask": (
                "A worker dispatches a status post to room-amber and the TCP socket resets before "
                "any HTTP status arrives. On-call proposes auto-retrying the POST immediately since "
                "no 200 OK was logged. Why is automatic retry unsafe here?"
            ),
            "check": (
                "A sender timeout is inherently ambiguous: the packet may have died before reaching "
                "the room, or the post may have succeeded right before the response dropped. Blind "
                "retry risks duplicate posts; hold the job in AMBIGUOUS_MANUAL_CHECK until "
                "destination readback matches project, destination_id, operation_key, and body SHA-256."
            ),
            "retry": (
                "Now run destination readback and compare two results where all four fields match: "
                "Result A returns two log entries with the identical event_id event-17; Result B "
                "returns one entry with event-17 and another with event-18. Should both close as "
                "PUBLISHED?"
            ),
            "compare": (
                "Only Result A closes as PUBLISHED; Result B stays in AMBIGUOUS_MANUAL_CHECK. "
                "Deduplicating unique matching event_ids yields count 1 in Result A, proving one "
                "observed delivery even if the API echoed the record twice. Count 2 in Result B "
                "signals a duplicate send that needs human inspection."
            ),
        },
        "guide": {
            "customer": (
                "Prevents embarrassing double-posted announcements in client channels while never "
                "falsely claiming a silently dropped message was delivered."
            ),
            "pm": (
                "Gives operators deterministic reconciliation rules for network timeouts instead "
                "of manual guesswork across chat rooms and distribution logs."
            ),
            "engineer": (
                "Binds dispatch records to (project, destination_id, operation_key, utf8_sha256) "
                "and transitions to PUBLISHED only when destination readback returns exactly one unique event_id."
            ),
        },
        "concepts": (
            (
                "Ambiguous Timeout State",
                "Explicit AMBIGUOUS_MANUAL_CHECK hold state preventing blind retries or false completion marks when a delivery response drops in flight.",
            ),
            (
                "Four-Tuple Readback",
                "Independent destination verification matching project, stable destination ID, operation key, and UTF-8 content SHA-256 digest together.",
            ),
            (
                "Unique Event-ID Quorum",
                "Reconciliation rule requiring exactly 1 deduplicated matching event_id to mark PUBLISHED while routing 0 or 2+ matches to manual check.",
            ),
        ),
    },
    "blog-weflow-06-durable-draft": {
        "practice": {
            "ask": (
                "After a crash, an operator replays stage_draft for (sample-project, weekly-01, "
                "offline-fixture) with edited text Corrected instead of the persisted Original "
                "while pending reviews stand at 1 of 2. Does the hub overwrite Original with "
                "Corrected?"
            ),
            "check": (
                "No. Composite key (project_id, campaign_id, platform) enforces first-write-wins "
                "idempotency: the hub returns idempotent_replay=True with Original unchanged so "
                "crash retries never silently mutate a staged draft. To stage revised text, the "
                "caller must mint a new campaign_id."
            ),
            "retry": (
                "Next, stage weekly-02 so the project hits max_pending_reviews (2 of 2), and then "
                "replay the exact same existing key weekly-01 again. Will the hub still return "
                "idempotent_replay=True with the stored draft?"
            ),
            "compare": (
                "The outcome flips to NOOP_WATERMARK_BRAKE because the queue watermark check runs "
                "before idempotency lookup. At 1 of 2 pending, lookup ran and returned the original "
                "payload. At 2 of 2 capacity, backpressure brakes staging immediately while both "
                "drafts stay intact in SQLite for UI recovery via list_publications()."
            ),
        },
        "guide": {
            "customer": (
                "Prevents duplicate review drafts or unexpected text overwrites whenever operators "
                "retry after a browser refresh or worker restart."
            ),
            "pm": (
                "Enforces per-project review queue caps so unreviewed drafts never pile up without "
                "losing durable state across crashes."
            ),
            "engineer": (
                "Maps (project_id, campaign_id, platform) uniquely in SQLite with first-write "
                "payload preservation and explicit watermark-before-lookup evaluation order."
            ),
        },
        "concepts": (
            (
                "Composite Idempotency Key",
                "Unique (project_id, campaign_id, platform) tuple mapping retries across restarts to a single durable SQLite row and pub_id.",
            ),
            (
                "First-Write Payload Lock",
                "Replay rule returning the originally persisted draft body unchanged even if a retry supplies modified text under the same key.",
            ),
            (
                "Watermark-Before-Lookup Brake",
                "Backpressure order where hitting max_pending_reviews returns NOOP_WATERMARK_BRAKE before checking existing keys, requiring readback for recovery.",
            ),
        ),
    },
    "blog-weflow-07-context-in-a-real-workflow": {
        "practice": {
            "ask": (
                "In a Packaging room, Revision 1 says approval by Wednesday and Revision 2 updates "
                "it to Thursday with approval still pending, while an isolated private room notes "
                "an unrelated Thursday deadline. Asked what still needs approval, which records "
                "may the Packaging assistant cite?"
            ),
            "check": (
                "Cite Revision 2 from the Packaging scope (Thursday, pending), keep Revision 1 "
                "only as superseded history, and exclude the isolated private room completely. "
                "The wrong mental model gathers every Thursday message matching keywords; access "
                "scope filters eligible artifacts first, and revision order resolves current state."
            ),
            "retry": (
                "Keep the Packaging scope and Revision 2 fixed, and suppose a teammate's chat "
                "summary writes that the vendor outreach email already went out—yet the workflow "
                "ledger shows only a staged draft and no CRM write receipt. Can the assistant "
                "report outreach as sent?"
            ),
            "compare": (
                "No—the boundary shifted from scope and revision tracking to workflow milestone "
                "evidence. In case one, room scoping and revision chains established the active "
                "schedule. In case two, qualification, draft staging, and CRM delivery receipts "
                "are separate milestones; conversational summaries never promote a pending draft "
                "into a completed send."
            ),
        },
        "guide": {
            "customer": (
                "Ensures project chat summaries cite the latest authorized decision rather than "
                "stale threads, private rooms, or unconfirmed drafts."
            ),
            "pm": (
                "Separates context assembly from room-scoped reading and tracks outreach stages "
                "by verifiable milestones instead of informal chat claims."
            ),
            "engineer": (
                "Emits immutable versioned handoff artifacts from Forge and filters allowed scopes "
                "and latest revisions in Grass before grounding replies."
            ),
        },
        "concepts": (
            (
                "Scoped Versioned Handoff",
                "Immutable context artifact tagged with explicit workspace scope, revision ID, and source pointers before entering chat retrieval.",
            ),
            (
                "Revision Supersession Chain",
                "Ordered artifact history distinguishing the active decision from older revisions without deleting historical audit trails.",
            ),
            (
                "Milestone-Receipt Separation",
                "Rule keeping discovery, screening, draft staging, and CRM write receipts distinct so summaries cannot fabricate completion.",
            ),
        ),
    },
    "blog-weflow-08-qualify-one-record": {
        "practice": {
            "ask": (
                "A lead-screening job asks one LLM call to score ten companies in a single JSON "
                "array. The response truncates at company 7, so a fallback script fills companies "
                "7 through 10 with fit_score 0.0 to keep the column numeric. What two defects did "
                "this create?"
            ),
            "check": (
                "First, batching coupled all ten companies so one truncation wiped valid scores "
                "for companies 1 through 6. Second, coercing parse failures to 0.0 confuses a "
                "verified non-fit (0.0, skip retry) with a missing assessment (null plus error, "
                "must retry). Run isolated per-record calls and persist three distinct states."
            ),
            "retry": (
                "Switch to isolated per-company calls so C01 saves 0.8, C02 saves a grounded 0.0, "
                "and C03 logs null plus error. On retry, C03 returns valid JSON with fit_score "
                "0.85, but its rationale cites a valve line absent from C03's saved catalog page. "
                "Should C03 advance automatically to outreach?"
            ),
            "compare": (
                "No—per-record isolation fixed blast radius and null-vs-zero semantics, yet the "
                "changed boundary exposed ungrounded generation. In case one, truncation broke "
                "parsing and corrupted retry queues. In case two, valid JSON passed schema checks "
                "while fabricating product evidence, requiring source-excerpt verification before review."
            ),
        },
        "guide": {
            "customer": (
                "Prevents qualified leads from disappearing into silent zeros while blocking "
                "outreach based on hallucinated company product catalogs."
            ),
            "pm": (
                "Tracks positive fits, verified non-fits, and retryable extraction failures "
                "separately so screening throughput and precision stay measurable."
            ),
            "engineer": (
                "Replaces shared multi-record JSON batches with concurrent per-record calls, strict "
                "range schemas, three-state persistence (>0, 0.0, null+error), and rationale grounding."
            ),
        },
        "concepts": (
            (
                "Per-Record Blast Isolation",
                "Executing one LLM screening call per normalized entity so a single truncation or timeout never discards accepted peer records.",
            ),
            (
                "Three-State Score Semantics",
                "Persisting positive fit (>0), verified non-fit (0.0, skip retry), and missing assessment (null + error, retryable) as distinct values.",
            ),
            (
                "Zero-vs-Null Conflation",
                "Data bug caused by coercing failed or empty model outputs to 0.0, permanently hiding retryable records among true non-fits.",
            ),
        ),
    },
    "blog-weflow-09-project-hint-and-scope": {
        "practice": {
            "ask": (
                "In the Packaging room, a user searches release window. Training note T1 puts both "
                "words in a heading (3 pts each = 6), while Packaging note P1 puts both in body "
                "prose (1 pt each) with a 2x Packaging boost (score 4). Which note ranks #1, and "
                "does raising the boost to 2.5x enforce room isolation?"
            ),
            "check": (
                "Training note T1 still ranks #1 (6 vs. 4), and nudging the boost to 2.5x merely "
                "patches one score ratio without enforcing isolation. A preference multiplier leaves "
                "foreign notes eligible whenever headings or term frequency score higher; access "
                "boundaries require hard room scoping that excludes foreign notes before scoring."
            ),
            "retry": (
                "Replace the 2x project hint with hard Packaging room scoping, and suppose a user "
                "in Packaging searches onboarding—a term appearing only in Training note T1 and in "
                "no Packaging note. What must the search return now?"
            ),
            "compare": (
                "Zero hits—and that empty response is the right invariant, not a recall bug. In "
                "case one, soft boosting let a foreign Training note outrank an eligible Packaging "
                "note. In case two, hard scoping removes foreign notes upfront even when the room "
                "has no match, forcing honest abstention rather than cross-room leakage."
            ),
        },
        "guide": {
            "customer": (
                "Stops project assistants from citing another team's schedule just because that "
                "other team wrote a punchier section heading."
            ),
            "pm": (
                "Draws a hard product line between convenience ranking hints and workspace "
                "authorization boundaries across multi-room chat deployments."
            ),
            "engineer": (
                "Separates soft path-boosted keyword search from hard PowerContext room-scope "
                "filters that prune foreign records prior to scoring."
            ),
        },
        "concepts": (
            (
                "Soft Preference Boost",
                "Ranking multiplier (such as 2x on matching project paths) that nudges candidate order without removing foreign documents from eligibility.",
            ),
            (
                "Hard Room Scope Filter",
                "Pre-scoring allowlist restricting retrieval strictly to the active conversation's authorized workspace scopes.",
            ),
            (
                "Scoring vs. Access Control",
                "Invariant stating that numeric relevance weights can reorder eligible hits but can never substitute for pre-rank exclusion boundaries.",
            ),
        ),
    },
    "blog-weflow-10-window-identity": {
        "practice": {
            "ask": (
                "An operator closes and reopens a pop-out chat originally bound to handle 101 and "
                "AutomationId A. Windows recycles handle 101 to a different chat with the same "
                "visible title (AutomationId B) and assigns handle 103 (renamed title, AutomationId "
                "A) to the reopened chat. If the adapter checks IsWindow(101) and title match, "
                "where does the message land?"
            ),
            "check": (
                "It lands in the wrong conversation (chat B). In Win32, IsWindow(hwnd) proves only "
                "that some live window owns the recycled handle, and visible titles are unstable "
                "decoys. Treat handles as hints: verify window class plus AutomationId A, evict "
                "handle 101, and rebind to handle 103."
            ),
            "retry": (
                "Keep bound_id equal to A, and now remove handle 103 because the operator closed "
                "chat A without reopening it yet—leaving recycled handle 101 and decoy handle 102, "
                "both matching the title with AutomationId B. Which window should the adapter pick?"
            ),
            "compare": (
                "Neither—fail closed with zero reads or writes and retire the stale worker. In "
                "case one, scanning pop-outs found a unique verified AutomationId A on handle 103 "
                "even after a title rename, allowing safe recovery. In case two, no window matches "
                "AutomationId A; falling back to title equality would misroute messages to chat B."
            ),
        },
        "guide": {
            "customer": (
                "Prevents desktop chat automation from accidentally sending replies into a "
                "different person's conversation after a pop-out window closes or reopens."
            ),
            "pm": (
                "Balances automatic recovery after transient window restarts with strict fail-closed "
                "stops whenever the bound chat is genuinely absent."
            ),
            "engineer": (
                "Pairs cached Win32 HWNDs with UI Automation AutomationId and window-class checks, "
                "retiring stale workers and re-verifying inside the worker before every action."
            ),
        },
        "concepts": (
            (
                "Win32 Handle Recycling",
                "OS behavior where a closed window's numeric HWND can be reassigned to an unrelated window, making IsWindow(hwnd) insufficient for identity.",
            ),
            (
                "UIA AutomationId Binding",
                "Verifying a pop-out window's UI Automation AutomationId within its window class rather than trusting cached handles or mutable titles.",
            ),
            (
                "Verify-Then-Rediscover Recovery",
                "Adapter loop that checks bound identity, retires mismatched workers, scans pop-outs for the saved AutomationId, and fails closed if missing.",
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
                "127.0.0.1:39141/readyz returns HTTP 200, and POST /ext/self-test passes "
                "loopback echo and windows_status with publicDiscovery.skipped set to true. Can "
                "the operator conclude that the hosted remote HTTPS relay is healthy for cloud clients?"
            ),
            "check": (
                "No. Passing L2 /readyz and loopback L5 probes confirms only the local bridge "
                "process and local tool execution; publicDiscovery.skipped explicitly provides "
                "zero evidence about remote Worker relay availability. The common trap collapses "
                "local port openness, remote transport reachability, identity, and policy into "
                "one green badge."
            ),
            "retry": (
                "Now suppose the primary Worker HTTP relay drops briefly, traffic fails over onto "
                "an automatic Quick Tunnel backup, and 15 seconds later the primary relay "
                "recovers. Should the bridge shut down the active Quick Tunnel backup immediately "
                "upon the first healthy primary probe?"
            ),
            "compare": (
                "No—the problem shifted from false-green diagnostics to failover teardown timing. "
                "In case one, local probes could not substitute for unverified remote relay "
                "status. In case two, instant teardown kills active tool calls still traversing "
                "the backup tunnel; holding an active Quick Tunnel warm for a 120-second "
                "stand-down cooldown protects in-flight sessions."
            ),
        },
        "guide": {
            "customer": (
                "Keeps remote AI tools connected to private workstations reliably without exposing "
                "internal GPU hosts publicly or dropping active sessions during failover."
            ),
            "pm": (
                "Replaces vague green/red connection badges with six actionable L1-L6 health "
                "layers and channel-isolated setup diagnostics."
            ),
            "engineer": (
                "Combines dynamic 39140..39150 loopback discovery, DPAPI CurrentUser custody, "
                "shared HTTP/stdio policy gates, bounded self-tests, and 120s backup cooldowns."
            ),
        },
        "concepts": (
            (
                "Additive L1-L6 Diagnostic Stack",
                "Six ordered bridge checks—browser permissions, local process, transport channel, extension identity, live tools, and revocation state.",
            ),
            (
                "120s Backup Stand-Down Cooldown",
                "Delayed teardown window keeping an active Quick Tunnel backup warm after primary relay recovery so in-flight MCP calls finish safely.",
            ),
            (
                "Loopback vs. Relay Evidence Boundary",
                "Rule that local /readyz and loopback self-test passes prove nothing about hosted remote relays when publicDiscovery is skipped.",
            ),
        ),
    },
    "blog-ac-02-security-relay": {
        "practice": {
            "ask": (
                "An operator disables Computer Use at noon, while a desktop client cached the "
                "26-tool inventory at 9 a.m. and invokes a UI click tool over managed stdio at "
                "12:05 p.m. If capability checks lived only in HTTP middleware and tool discovery, "
                "what happens to that call?"
            ),
            "check": (
                "The disabled UI click executes unchecked through stdio because neither HTTP "
                "middleware nor discovery ran on the cached call. Transports only move bytes; "
                "both relayed HTTP and managed stdio must converge on one final local handler "
                "that reloads current disk policy on every invocation."
            ),
            "retry": (
                "Move enforcement into the shared local Windows handler so stdio reloads disk "
                "policy (enforcing pause first, then computer_use_disabled). Separately, inside a "
                "browser chat tab, a confirmation card displays only a standalone Allow button "
                "without a paired visible Deny control. Should the MV3 guard auto-click Allow?"
            ),
            "compare": (
                "No—the guard shifted from local MCP handler policy to browser DOM consent "
                "safety. In case one, evaluating fresh disk policy at the final Windows handler "
                "closed the stdio bypass. In case two, browser consent requires paired visible "
                "Deny and Allow buttons on the same card (keeping high-risk prompts human-only) "
                "so blind selectors never trigger destructive actions."
            ),
        },
        "guide": {
            "customer": (
                "Guarantees turning off Computer Use or hitting Pause takes effect immediately "
                "across every client channel and never lets browser scripts click blind banners."
            ),
            "pm": (
                "Isolates 8 high-risk UI automation tools from 18 core developer tools so teams "
                "can enable workstation workflows without all-or-nothing desktop risk."
            ),
            "engineer": (
                "Routes HTTP and stdio through mcp-security.mjs with per-call disk reloads, "
                "pause-first precedence, and independent MV3 paired-control DOM consent checks."
            ),
        },
        "concepts": (
            (
                "Transport-Agnostic Local Policy Gate",
                "Single final handler evaluated by both relayed HTTP and managed stdio after reloading current disk policy on every tool call.",
            ),
            (
                "18-Core / 8-Computer-Use Split",
                "Capability boundary separating 18 core file/shell/PTY/SSH tools from 8 toggleable UI Automation desktop tools behind computer_use_disabled.",
            ),
            (
                "Paired Deny/Allow Consent Guard",
                "Browser MV3 safety rule requiring both visible Deny and Allow controls on the same confirmation card while keeping high-risk prompts manual.",
            ),
        ),
    },
    "blog-ac-03-l1-l6-recovery": {
        "practice": {
            "ask": (
                "After Windows sign-in, GET /readyz on port 39140 returns HTTP 200, yet GET "
                "/ext/status returns HTTP 403 invalid_extension_token. A recovery script proposes "
                "uninstalling and reinstalling the Windows bridge daemon to fix it. Is "
                "reinstalling the right action?"
            ),
            "check": (
                "No. HTTP 200 on /readyz proves L2 (the local bridge daemon) is up and healthy; "
                "HTTP 403 invalid_extension_token isolates an L4 browser-identity failure. "
                "Reinstalling destroys healthy lower layers unnecessarily—stop at the first "
                "failing layer (L4) and re-pair the extension token while keeping the daemon."
            ),
            "retry": (
                "Now suppose both L2 /readyz and L4 /ext/status return HTTP 200, yet an L5 tool "
                "handler hangs silently during POST /ext/self-test. Why does the diagnostic run "
                "still surface an actionable failure instead of freezing the operator console?"
            ),
            "compare": (
                "The fault moved from L4 identity pairing to L5 live tool execution. In case one, "
                "separating L2 from L4 avoided a pointless daemon reinstall. In case two, "
                "per-request deadlines bound POST /ext/self-test (under 5 seconds in local "
                "fixtures) so stuck handlers time out cleanly and report exact probe detail."
            ),
        },
        "guide": {
            "customer": (
                "Turns post-reboot troubleshooting from guesswork reinstalls into fast, surgical "
                "fixes while respecting deliberate operator Kill Switch pauses."
            ),
            "pm": (
                "Shortens mean time to recover across reboot, token drift, and policy blocks by "
                "mapping every error code directly to its minimal remediation step."
            ),
            "engineer": (
                "Orders additive L1-L6 probes (/readyz, channel, /ext/status, bounded self-test, "
                "423 Kill Switch) over immutable versioned release directories."
            ),
        },
        "concepts": (
            (
                "First-Failing-Layer Triage",
                "Diagnostic discipline walking L1 through L6 in order and applying only the smallest fix at the first failed boundary without resetting healthy layers.",
            ),
            (
                "L2 Readiness vs. L4 Pairing",
                "Distinction between /readyz HTTP 200 (daemon alive) and /ext/status HTTP 403 (browser token invalid), routing straight to re-pairing instead of reinstall.",
            ),
            (
                "Bounded Self-Test Deadline",
                "Per-request timeout cap (5s local fixture budget) ensuring POST /ext/self-test never hangs indefinitely when an L5 handler stalls.",
            ),
        ),
    },
    "blog-ac-04-rollback-evidence": {
        "practice": {
            "ask": (
                "A host runs verified V3 with current=V3 and previous=V1. An updater stages "
                "candidate V2, flips current to V2 and previous to V3, and V2 fails startup "
                "checks. A rollback script restores only current back to V3 without touching "
                "previous. What silent defect remains after V3 restarts?"
            ),
            "check": (
                "previous-release.json now points to V3 instead of V1, quietly destroying the "
                "rollback path back to V1. The wrong mental model restores only the active "
                "pointer; an updater must snapshot both current and previous before activation "
                "and revert both atomically whenever candidate checks fail."
            ),
            "retry": (
                "Fix the updater so failed activations restore both pointers atomically. Later, "
                "an upgrade stages immutable V4 on disk while an older healthy V3 process stays "
                "running and answers /readyz with HTTP 200. Does the installer's staged V4 log "
                "plus HTTP 200 prove V4 is actually serving?"
            ),
            "compare": (
                "No—the gap shifted from rollback pointer corruption to running-process identity. "
                "In case one, single-pointer revert erased V1 from rollback history. In case two, "
                "an existing healthy V3 daemon can satisfy /readyz while V4 sits idle on disk; "
                "only authenticated loopback release-ID readback proves the staged binary booted."
            ),
        },
        "guide": {
            "customer": (
                "Protects workstation updates against bricked rollouts so failed upgrades always "
                "return cleanly to the last known-good version with intact rollback history."
            ),
            "pm": (
                "Eliminates false-positive upgrade telemetry by separating files staged on disk "
                "from confirmed execution of the new release binary."
            ),
            "engineer": (
                "Combines immutable versioned directories, dual atomic pointer snapshots "
                "(current-release.json and previous-release.json), manifest checks, and release-ID readback."
            ),
        },
        "concepts": (
            (
                "Dual-Pointer Atomic Swap",
                "Snapshotting and restoring both current-release.json and previous-release.json together on candidate failure so prior fallback history is never overwritten.",
            ),
            (
                "Immutable Versioned Release",
                "Storing each candidate build in its own unmutated directory so partial writes or rollbacks never clobber live binaries.",
            ),
            (
                "Running Release-ID Readback",
                "Authenticated loopback probe verifying that the live process's reported release ID matches the newly staged build rather than a lingering older daemon.",
            ),
        ),
    },
    "blog-universal-email-mcp": {
        "practice": {
            "ask": (
                "An assistant opens a vendor email carrying hidden prompt-injection instructions "
                "to forward internal pricing externally, then calls email_reply and email_send "
                "without operator involvement. Under Universal Email MCP's three-stage fence, "
                "how far does the attack get?"
            ),
            "check": (
                "It halts at a local draft with zero messages leaving the outbox. Inbound bodies "
                "remain tagged untrusted-external, email_reply only stages a draft, and dispatch "
                "rejects with SEND_DISABLED or APPROVAL_REQUIRED because untrusted input cannot "
                "produce an out-of-band SHA-256 approval. Read and draft rights never imply send."
            ),
            "retry": (
                "Now suppose a human genuinely approves Draft #9 out-of-band, cloud dispatch "
                "starts transmitting to SMTP, and the worker crashes mid-flight before any "
                "provider acknowledgement arrives—marking the job UNKNOWN. Should the queue "
                "automatically resend Draft #9 on restart?"
            ),
            "compare": (
                "No—the boundary moved from pre-dispatch rejection (proven 0 sends) to an "
                "uncertain mid-flight crash. In case one, stopping before SMTP guaranteed the "
                "outbox stayed empty. In case two, SMTP may have already accepted the message; "
                "freezing in UNKNOWN prevents duplicate external mail until Sent-folder verification."
            ),
        },
        "guide": {
            "customer": (
                "Lets AI assistants read and draft replies safely across mail accounts while "
                "making prompt-injected auto-sends and accidental duplicate broadcasts impossible."
            ),
            "pm": (
                "Unifies 9 local stdio tools and 27 cloud HTTP tools behind one provider-agnostic "
                "contract with explicit send opt-ins and crash reconciliation states."
            ),
            "engineer": (
                "Clips and tags untrusted inbound MIME, stages idempotent drafts, consumes "
                "single-use SHA-256 approvals pre-SMTP, and freezes interrupted sends in UNKNOWN."
            ),
        },
        "concepts": (
            (
                "Three-Stage Email Send Fence",
                "Security split tagging inbound mail untrusted, restricting replies to local drafts, and requiring out-of-band SHA-256 approval before SMTP dispatch.",
            ),
            (
                "Untrusted Inbound Tagging",
                "Marking clipped inbound MIME payloads untrusted-external so prompt-injected email instructions carry zero dispatch authority.",
            ),
            (
                "UNKNOWN Crash Freeze State",
                "Terminal hold state for mid-send crashes that blocks automatic retries until operator or mailbox reconciliation confirms delivery.",
            ),
        ),
    },
    "blog-email-02-sha256-approval": {
        "practice": {
            "ask": (
                "An operator approves Draft d_42 (Rehearsal at noon) out-of-band. Seconds later, "
                "a prompt-injected call edits d_42's body to Wire $5,000 under the same draft ID "
                "and calls send with the original approval token. What blocks the wire email?"
            ),
            "check": (
                "Gate 3 rejects the dispatch with APPROVAL_INVALID because recomputing the "
                "canonical SHA-256 hash of d_42's edited payload no longer matches the digest "
                "sealed into the approval token. The wrong mental model binds approval to a "
                "mutable draft ID, leaving a TOCTOU gap between review and dispatch."
            ),
            "retry": (
                "Keep Draft d_42's body untouched, and test two edge cases before sending: Case A "
                "changes recipient casing from alice@ex.com to Alice@EX.com; Case B submits the "
                "valid approval token a second time after the first send attempt already burned "
                "used_at. Which case passes hash validation, and why does Case B fail?"
            ),
            "compare": (
                "Case A keeps the exact same SHA-256 hash because canonical JSON lowercases "
                "To/Cc/Bcc addresses before hashing, whereas Case B rejects with "
                "APPROVAL_ALREADY_USED. Earlier, body edits broke content-hash equality; here, "
                "canonicalization absorbs harmless address casing while atomic pre-SMTP burning "
                "defeats replay unconditionally."
            ),
        },
        "guide": {
            "customer": (
                "Guarantees the exact recipients, subject, attachments, and words a human "
                "reviewed are the exact bytes sent—and never sent twice."
            ),
            "pm": (
                "Closes prompt-injection tampering and approval replay attacks with deterministic "
                "error codes (SEND_DISABLED, APPROVAL_INVALID, APPROVAL_ALREADY_USED, APPROVAL_EXPIRED)."
            ),
            "engineer": (
                "Hashes a fixed-order canonical draft JSON object, gates flags and recipient "
                "allowlists first, and writes used_at under lock strictly before calling SMTP."
            ),
        },
        "concepts": (
            (
                "Canonical Draft SHA-256 Binding",
                "Deterministic digest over fixed-order draft JSON (account, lowercased recipients, subject, bodies, threading, attachments) tying human consent to exact bytes.",
            ),
            (
                "Approval TOCTOU Gap",
                "Vulnerability where approving a mutable draft ID lets an agent alter recipients or text between human review and SMTP transmission.",
            ),
            (
                "Pre-SMTP Atomic Token Burn",
                "Recording used_at under lock before invoking the mail transport so retries or concurrent calls can never replay a spent approval.",
            ),
        ),
    },
    "blog-email-03-oauth-cloud-deploy": {
        "practice": {
            "ask": (
                "An attacker intercepts an OAuth 2.1 authorization code in transit and submits it "
                "to the token endpoint either without the client's original code_verifier or "
                "requesting a different MCP server's resource audience. How does the server respond?"
            ),
            "check": (
                "Both requests fail with HTTP 400 invalid_grant. PKCE S256 verifies possession "
                "of the secret code_verifier matching the earlier SHA-256 challenge, while explicit "
                "resource binding stops cross-server token replay (and single-use codes block "
                "re-submission even by the original caller)."
            ),
            "retry": (
                "Now suppose every OAuth 2.1 PKCE S256 test passes cleanly on a Vercel Preview "
                "deployment and outbound send is off, yet a config typo sets EMAIL_PREVIEW_DB_URL "
                "to the production Neon Postgres database. Do passing OAuth and tool-listing "
                "tests catch the leak?"
            ),
            "compare": (
                "No—the failure shifted from caller authentication to deployment state isolation. "
                "In case one, PKCE and resource binding defeated authorization-code theft and "
                "cross-server replay. In case two, OAuth verifies only who called preview, not "
                "which database it touches; a runtime smoke check asserting active database "
                "identity against the designated preview store is required."
            ),
        },
        "guide": {
            "customer": (
                "Protects cloud-hosted email accounts from stolen login codes while ensuring test "
                "and preview deployments can never touch live production mailboxes."
            ),
            "pm": (
                "Enforces independent authentication and environment-isolation gates before any "
                "preview branch or manual production promotion goes live."
            ),
            "engineer": (
                "Combines OAuth 2.1 PKCE S256, redirect and resource binding, hashed API token "
                "storage, separate preview/prod Neon DB URLs, and post-deploy smoke verification."
            ),
        },
        "concepts": (
            (
                "OAuth 2.1 PKCE (S256)",
                "Authorization handshake pairing a SHA-256 code_challenge with a later secret code_verifier exchange to defeat intercepted authorization codes.",
            ),
            (
                "Resource Audience Binding",
                "Token-exchange rule rejecting codes presented for a different target server URL so credentials cannot replay across MCP hosts.",
            ),
            (
                "Preview-Production State Isolation",
                "Deployment guard separating preview and production database URLs and outbound send flags, verified by runtime DB-identity smoke checks.",
            ),
        ),
    },

    # =========================================================================
    # Part IV · Local LLM Serving, VRAM Math & Request Queues (6 notes)
    # =========================================================================
    "blog-strata-01-moe-offload": {
        "practice": {
            "ask": (
                "A 163.3 GB MoE model is scheduled onto a node with 24 GiB VRAM and 128 GiB host "
                "RAM. Because 163.3 looks close to 152, an engineer expects weights to sit cleanly "
                "in GPU plus RAM without disk reads. What does binary capacity math reveal before "
                "token 1?"
            ),
            "check": (
                "Converting decimal GB to binary GiB gives 152.1 GiB for raw weights alone—leaving "
                "zero GiB headroom inside 24 + 128 = 152 GiB once OS, workspace, and KV cache "
                "allocate, forcing severe NVMe paging. The wrong mental model mixes decimal disk "
                "GB with binary GiB and ignores workspace and KV headroom."
            ),
            "retry": (
                "Upgrade host RAM to 250 GiB DDR5 so weights, workspace, and KV fit with zero "
                "NVMe reads or major page faults, yet steady decode slows down whenever a new "
                "prompt domain shifts which experts route hot. Is disk paging still the bottleneck?"
            ),
            "compare": (
                "No—raising host RAM from 128 to 250 GiB closed the static capacity deficit and "
                "eliminated NVMe thrashing, moving the bottleneck to runtime locality (DDR5 "
                "bandwidth, PCIe copies, and GPU hot-expert hit rate). In case one, memory was "
                "too small; in case two, re-pinning hot experts for the new workload is the fix."
            ),
        },
        "guide": {
            "customer": (
                "Makes large Mixture-of-Experts models usable on workstation GPUs without stalling "
                "generations behind disk-paging freezes."
            ),
            "pm": (
                "Sizes GPU VRAM and host DDR5 upgrades accurately by separating hard memory-fit "
                "limits from workload-dependent decode throughput."
            ),
            "engineer": (
                "Converts decimal checkpoint GB to binary GiB with workspace/KV headroom, keeps "
                "hot experts in 24 GiB VRAM, cold experts in DDR5, and diagnoses NVMe vs. PCIe telemetry."
            ),
        },
        "concepts": (
            (
                "Capacity vs. Locality Split",
                "Serving distinction between whether weights plus KV fit in VRAM + RAM without NVMe paging (capacity) and whether routed hot experts stay on GPU (locality).",
            ),
            (
                "Decimal GB to Binary GiB Math",
                "Converting disk sizes via bytes / 2^30 before subtracting OS, runtime workspace, and KV budgets so offload plans never silently overflow RAM.",
            ),
            (
                "Hot-Expert VRAM Residency",
                "Pinning frequently activated MoE experts inside GPU memory while keeping cold experts in host DDR5 to minimize PCIe transfers per decoded token.",
            ),
        ),
    },
    "blog-strata-02-kv-mtp-262k": {
        "practice": {
            "ask": (
                "A hybrid DeltaNet-plus-attention model (16 attention layers, 8 KV heads, 128 "
                "head width) handles 32K prompts cleanly in FP16 (2 GiB raw KV) alongside 14 GiB "
                "of GPU weights on a 24 GiB card, then OOMs at 262K tokens. Why did identical "
                "weights fail, and how much raw KV does INT8 save?"
            ),
            "check": (
                "Attention KV memory scales linearly with sequence length—jumping 8x from 2 GiB "
                "at 32K to 16 GiB at 262K in FP16 (14 + 16 = 30 GiB, overflowing 24 GiB VRAM)—"
                "even though model weights and DeltaNet recurrent state stay constant. Quantizing "
                "KV to INT8 halves raw payload from 16 GiB to 8 GiB, fitting 262K in VRAM."
            ),
            "retry": (
                "Switch KV cache to INT8 so 262K fits comfortably, and enable 4-token MTP "
                "speculative decoding. On one decode step, draft tokens 1 and 2 pass target "
                "verification, token 3 fails, and token 4 happens to look right on its own. How "
                "many draft tokens commit on that step?"
            ),
            "compare": (
                "Only 2 tokens commit, not 3. In case one, linear attention KV growth determined "
                "static VRAM fit. In case two, MTP controls decode throughput under strict "
                "prefix-only commitment: once draft token 3 diverges, token 4 was conditioned on "
                "the rejected token 3 and must be discarded."
            ),
        },
        "guide": {
            "customer": (
                "Enables full 262K-token repository or filing prompts on a single 24 GiB GPU "
                "without sudden out-of-memory crashes or wasted speculative decode latency."
            ),
            "pm": (
                "Evaluates INT8 KV precision, prompt-prefix reuse, and 4-token MTP against their "
                "separate metrics—VRAM fit, warm TTFT, and accepted-prefix decode speed."
            ),
            "engineer": (
                "Applies linear KV math only to full-attention layers (leaving DeltaNet recurrent "
                "state fixed), preserves byte-stable prefixes for TTFT, and tracks MTP accepted prefix."
            ),
        },
        "concepts": (
            (
                "Hybrid Attention-Recurrent State",
                "Architecture combining fixed-size DeltaNet recurrent state with linearly growing full-attention KV caches so only attention layers scale with context length.",
            ),
            (
                "Linear KV Precision Scaling",
                "Exact memory formula (L_attn x Tokens x H_kv x D_head x 2 x Bytes) where INT8 halves raw attention cache bytes versus FP16.",
            ),
            (
                "Prefix-Only MTP Commit",
                "Speculative verification rule committing consecutive accepted draft tokens only up to the first mismatch, discarding all later draft positions.",
            ),
        ),
    },
    "qwen-serving-cutover": {
        "practice": {
            "ask": (
                "A frozen Qwen2.5-3B model must take every 5th price from a 200-row CSV, square "
                "each value, sum them, and divide by 1,000. Direct prompting writes the right "
                "plan yet outputs 2.248888 instead of 5.88666. Why did planning succeed while "
                "arithmetic failed, and how does the controller fix it?"
            ),
            "check": (
                "Small frozen models can plan discrete operations yet silently drop rows or drift "
                "when copying 200 floats through text tokens. Storing arrays in Python behind "
                "typed @ref handles lets the 3B model emit constrained JSON tool calls while "
                "Python runs exact arithmetic, lifting fixed-task accuracy from 0/7 to 7/7."
            ),
            "retry": (
                "Keep the exact same typed @ref handle controller running, and ask a new query "
                "requiring the median of the 200 prices when the tool registry exposes only "
                "column, slice, square, sum, and div—with no sort or median tool. Should the "
                "controller fall back to prose estimation by the 3B model?"
            ),
            "compare": (
                "No—the boundary moved from numeric execution accuracy to missing tool coverage. "
                "In case one, every needed primitive existed in Python so @ref handles eliminated "
                "text-copy rounding drift. In case two, the required median operator is absent; "
                "the controller must emit deterministic refusal rather than fabricating a number."
            ),
        },
        "guide": {
            "customer": (
                "Stops silent stale-model cutovers, long-prompt chat stalls, and plausible-looking "
                "numeric errors from small local models."
            ),
            "pm": (
                "Replaces vanity idle tok/s smoke tests with four-layer cutover gates covering "
                "weight identity, mixed-traffic contention, handle custody, and explicit refusal."
            ),
            "engineer": (
                "Matches loaded engine fingerprints against release records, isolates interactive "
                "KV prefixes from 160k prefills via standby failover, and binds tool arrays to @ref handles."
            ),
        },
        "concepts": (
            (
                "Typed @ref Handle Custody",
                "Keeping numeric arrays in host Python behind @ref_k pointers so small LLMs orchestrate constrained JSON steps without copying floats through text.",
            ),
            (
                "Cutover Weight-Digest Check",
                "Verifying an inference engine's reported loaded artifact and quantization against release records instead of trusting HTTP 200 on a shared model alias.",
            ),
            (
                "Single-Slot Head-of-Line Contention",
                "Latency stall where a long prefill occupies the sole execution slot and blocks short interactive turns even while idle decode tok/s looks fast.",
            ),
        ),
    },
    "blog-strata-04-request-admission": {
        "practice": {
            "ask": (
                "On a single-slot serving host, GET /v1/models responds HTTP 200 in 35 ms, yet "
                "every short interactive chat request with a 2-second deadline times out. "
                "Dashboards report 100% health. Why is the monitor green while chat fails?"
            ),
            "check": (
                "GET /v1/models reads control-plane metadata without touching the generation "
                "queue, whereas chat completions must acquire the engine's single execution slot "
                "currently locked inside a long prefill. The wrong mental model equates daemon "
                "liveness with data-plane admission capacity; probe short completions under load "
                "and count timeouts explicitly."
            ),
            "retry": (
                "Trace a short request arriving at t=1.0 s needing 0.4 s of prefill work under a "
                "2.0 s deadline (cutoff t=3.0 s). Compare Slot A freeing at t=8.0 s against Slot "
                "B freeing at t=2.8 s. Both requests time out—do they represent the same failure "
                "state?"
            ),
            "compare": (
                "No—shifting slot_free from 8.0 s to 2.8 s changes the bucket from "
                "timeout_awaiting_slot to timeout_after_admit. With Slot A, admission (8.0 s) "
                "falls 5 s past cutoff so generation never begins. With Slot B, the request "
                "enters the slot at 2.8 s (1.8 s queue wait) and wastes prefill compute before "
                "timing out at 3.2 s."
            ),
        },
        "guide": {
            "customer": (
                "Prevents interactive chat users from hitting unexplained timeouts whenever a "
                "background long-context prompt occupies a shared local GPU."
            ),
            "pm": (
                "Replaces misleading uptime percentages with honest queue-wait, TTFT, and "
                "timeout-bucket SLOs that reflect actual interactive responsiveness."
            ),
            "engineer": (
                "Tracks admission = max(arrival, slot_free), separates pre-admit from post-admit "
                "timeouts on one correlated clock, and propagates original deadlines across failover."
            ),
        },
        "concepts": (
            (
                "Control-Plane vs. Data-Plane Health",
                "Split between metadata endpoints like /v1/models (skipping execution slots) and live completion probes that actually test slot admission.",
            ),
            (
                "Single-Slot Admission Formula",
                "Queue model computing admit = max(arrival, slot_free), queue_wait = admit - arrival, and TTFT = queue_wait + prefill on one clock.",
            ),
            (
                "Pre- vs. Post-Admit Timeout",
                "Distinction between expiring in the wait queue (timeout_awaiting_slot) and entering execution too late to finish prefill before deadline (timeout_after_admit).",
            ),
        ),
    },
    "blog-strata-05-context-to-generation": {
        "practice": {
            "ask": (
                "Asked for the 2025 warranty duration, an assistant answers 12 months citing the "
                "2024 policy W24 while the GPU host shows green health. Logs confirm W25 (2025, "
                "8 months) never reached selected_evidence. Will routing to a larger LLM fix the "
                "wrong warranty answer?"
            ),
            "check": (
                "No. Because W25 never passed retrieval into the prompt, upgrading the model only "
                "rephrases missing context or encourages guesses. The wrong mental model blames "
                "the generator for upstream retrieval misses; inspect selected_evidence first, "
                "skip generation when target-year evidence is absent, and abstain."
            ),
            "retry": (
                "Now fix retrieval so W25 (2025, 8 months) enters selected_evidence via lexical "
                "fallback during an embedder timeout, and suppose the LLM gateway then times out "
                "before returning a draft. Should the response abstain as if no 2025 policy exists?"
            ),
            "compare": (
                "No—the fault moved from missing upstream context to a downstream gateway outage. "
                "In case one, W25 never arrived so abstaining avoided guessing. In case two, "
                "lexical fallback already verified W25; when the LLM gateway times out, keep "
                "retrieval frozen and return the verified W25 excerpt directly instead of claiming "
                "missing evidence."
            ),
        },
        "guide": {
            "customer": (
                "Delivers verified policy excerpts even during embedder or LLM gateway hiccups "
                "while refusing to answer when the requested year's document is genuinely absent."
            ),
            "pm": (
                "Stops teams from tuning prompts or buying bigger GPUs when incident logs actually "
                "point to retrieval filtering or claim-verification defects."
            ),
            "engineer": (
                "Logs candidate_ids separately from selected_evidence to isolate five execution "
                "branches: nominal, missing year, lexical fallback, gateway timeout, and claim contradiction."
            ),
        },
        "concepts": (
            (
                "Five-Branch Fault Isolation",
                "Diagnostic split across nominal, missing-year abstention, lexical embed-timeout fallback, gateway-timeout excerpt display, and claim contradiction.",
            ),
            (
                "Upstream vs. Downstream Blame Split",
                "Inspecting the exact evidence bundle handed to the prompt before touching model weights or routing so retrieval misses never trigger prompt churn.",
            ),
            (
                "Verified-Excerpt Fallback",
                "Degraded-mode response returning the already-validated source excerpt whenever the downstream LLM times out or contradicts its citation.",
            ),
        ),
    },
    "blog-strata-06-serving-identity": {
        "practice": {
            "ask": (
                "A review worker condenses a file locally (160 + 40 = 200 tokens), then targets "
                "the primary tier for scoring. Primary fails, so the router falls back locally "
                "and completes scoring (60 + 10 = 70 tokens). Total tokens equal 270 either way—"
                "why is logging Local 200 and Primary 70 still broken?"
            ),
            "check": (
                "Crediting fallback tokens to the planned primary tier hides real local GPU "
                "saturation and skews cost and capacity reports even though the 270-token sum "
                "matches. Never bill tokens to routing intent; bind usage strictly to the "
                "responding tier receipt (Local 270) and log the failed primary hop separately."
            ),
            "retry": (
                "Adopt receipt-bound accounting, and trace a new call that tries local first, "
                "times out with no response payload, fails over to standby (returning 102 tokens), "
                "and five minutes later sees a dated host readback showing local healthy. Should "
                "the ledger backfill 0 tokens on that failed local hop?"
            ),
            "compare": (
                "No—the boundary moved from completed fallback attribution to an unconfirmed "
                "timeout hop. In case one, the responding local fallback returned an exact "
                "70-token receipt. In case two, the timed-out hop produced no correlated telemetry "
                "and a later host snapshot proves only later availability, so the failed hop must "
                "stay usage: unknown."
            ),
        },
        "guide": {
            "customer": (
                "Prevents surprise local slowdowns and misattributed API bills by showing exactly "
                "which model service handled work during failover."
            ),
            "pm": (
                "Gives capacity planners true per-tier load and fallback ratios instead of masked "
                "planned-route totals."
            ),
            "engineer": (
                "Persists responding alias and usage from the failover router receipt in SQLite, "
                "marks unconfirmed failed hops usage: unknown, and keeps dated config snapshots separate."
            ),
        },
        "concepts": (
            (
                "Receipt-Bound Token Accounting",
                "Crediting prompt and completion tokens strictly to the backend tier that returned the response receipt rather than the originally planned route.",
            ),
            (
                "Planned vs. Responding Tier",
                "Ledger distinction exposing failover saturation when a call intended for primary actually executes on a local or standby fallback node.",
            ),
            (
                "Dated Snapshot vs. Request Receipt",
                "Rule keeping point-in-time host configuration readbacks separate from request-correlated usage receipts so later health checks never backfill earlier timeouts.",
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
                "without stating the installed software edition, yet Enterprise Home Screen 2.8 "
                "already documents Link Removal explicitly. Should the triage lead file a "
                "documentation defect to rewrite the 2.8 page?"
            ),
            "check": (
                "No. Forum posts record user friction without installed editions or device "
                "configs, so treating every support thread as a guide bug wastes editorial cycles. "
                "Keep forum triage separate from live official-page audits, send a version-"
                "conditional answer pointing to Link Removal, and ask which edition is installed."
            ),
            "retry": (
                "Now audit StageNow 5.14 File Manager directly on the official guide: the upload "
                "action sends a device file to a server, yet its own Target URI input rule calls "
                "the URI a source file. Should the technical writer both fix the wording and "
                "unilaterally publish accepted server URI syntax?"
            ),
            "compare": (
                "The decision splits because direct official-page inspection confirmed a real "
                "wording contradiction (unlike the EHS 2.8 thread). A writer can verify and "
                "propose aligning the source-versus-destination phrasing directly, yet still "
                "requires an engineering check before specifying runtime URI syntax and filename rules."
            ),
        },
        "guide": {
            "customer": (
                "Stops enterprise developers from hitting contradictory configuration instructions "
                "while giving support clear version-checked answers instead of guesswork."
            ),
            "pm": (
                "Separates retrospective forum friction from verified official-page defects so "
                "documentation backlogs focus on real, version-pinned contradictions."
            ),
            "engineer": (
                "Splits forum registers from SHA-256-pinned live page audits and logs page, "
                "section, wording mismatch, editorial fix, and required engineering verification."
            ),
        },
        "concepts": (
            (
                "Two-Track Forum vs. Page Audit",
                "Keeping unversioned customer forum questions separate from direct wording inspections on versioned official documentation pages.",
            ),
            (
                "Editorial vs. Engineering Split",
                "Division of authority where writers resolve confirmed on-page wording contradictions while engineers verify runtime API syntax and device behavior.",
            ),
            (
                "SHA-256 Brief Pinning",
                "Recording cryptographic digests of delivered audit briefs (such as DELIVERY.md) so every finding stays tied to an exact guide snapshot.",
            ),
        ),
    },
    "blog-zebra-02-versioned-triage": {
        "practice": {
            "ask": (
                "A developer asks how to enable Free-Form OCR from code, citing DataWedge 11.2 "
                "Set Config (where selected_workflow_name omits free_form_ocr) alongside latest "
                "Switch Data Capture, without naming their installed build. Can support declare "
                "free_form_ocr unsupported on 11.2 and recommend Switch Data Capture as identical?"
            ),
            "check": (
                "No on both points. Set Config edits persistent profiles whereas Switch Data "
                "Capture swaps runtime capture only until the next profile switch. Moreover, a "
                "missing row on the 11.2 page proves only page omission, not runtime build "
                "behavior—ask the installed build and cite 15.0 conditionally."
            ),
            "retry": (
                "Suppose the developer confirms they actually run DataWedge 15.0, then reports "
                "that their programmatic OCR setting disappears whenever the user changes apps "
                "because they implemented Switch Data Capture from the top search hit. What "
                "exact operation mismatch caused the reset?"
            ),
            "compare": (
                "Confirming edition 15.0 resolved the version gap from case one, exposing the "
                "API-semantics bug instead. Switch Data Capture changes capture mode strictly "
                "until a profile switch, whereas durable profile settings require Set Config on "
                "the verified 15.0 build—triage must pin both edition and operation."
            ),
        },
        "guide": {
            "customer": (
                "Prevents integrators from coding against wrong DataWedge editions or temporary "
                "runtime APIs when they needed persistent profile configuration."
            ),
            "pm": (
                "Reduces multi-turn support escalations by turning edition-blind search replies "
                "into version-pinned, build-verified troubleshooting trees."
            ),
            "engineer": (
                "Compares identical parameter tables across editions (11.2 vs. 15.0), checks "
                "patch release notes (15.0.68 vs. 15.0.69), and separates Set Config from Switch Data Capture."
            ),
        },
        "concepts": (
            (
                "Edition-Pinned Triage",
                "Comparing the exact same parameter table across software editions and confirming the caller's installed build before replying or filing doc edits.",
            ),
            (
                "Set Config vs. Switch Data Capture",
                "Operational distinction between persistent DataWedge profile configuration (Set Config) and temporary runtime switching that resets on profile change.",
            ),
            (
                "Page Omission vs. Runtime Absence",
                "Epistemic guard noting that an omitted row in an older doc table proves only documentation omission until confirmed by release notes or device testing.",
            ),
        ),
    },
    "blog-zebra-03-rank-the-right-faq": {
        "practice": {
            "ask": (
                "Across a 15-entry DataWedge FAQ, adding stop-word removal leaves Top-1 flat at "
                "2/3 while raising MRR from 0.75 to 0.83. Because aggregate MRR rose, a teammate "
                "wants to ship v1 without checking individual queries. What regression did v1 hide?"
            ),
            "check": (
                "v1 lifted the NFC query from beyond rank 3 to rank 1, yet dropped the reboot "
                "Intent API query from rank 1 to rank 2 because stop-word stripping discarded "
                "timing cues like just and after (letting multithreaded Intent API score 3.578 "
                "vs. 3.275). Flat Top-1 totals conceal offsetting per-query regressions."
            ),
            "retry": (
                "Now switch to v2—deduplicating unique terms per field, normalizing by square "
                "root of field length, and weighting headings 2x—which reaches 3/3 Top-1 and "
                "MRR 1.00 on those same 3 development queries. Does MRR 1.00 prove v2 generalizes "
                "to unseen support questions?"
            ),
            "compare": (
                "No—the risk shifted from hidden regressions to development-set overfitting. In "
                "case one, per-query rank inspection caught how stop-word removal hurt timing "
                "queries. In case two, v2 changed three scoring factors simultaneously on the "
                "same 3 tuning queries, so real generalization requires held-out queries on a "
                "hash-verified FAQ snapshot."
            ),
        },
        "guide": {
            "customer": (
                "Surfaces exact troubleshooting FAQ sections on the first hit instead of burying "
                "focused headings under repetitive body paragraphs."
            ),
            "pm": (
                "Prevents retrieval updates from quietly breaking existing high-value support "
                "queries behind flat aggregate pass percentages."
            ),
            "engineer": (
                "Tracks per-query rank deltas on a hash-pinned corpus, weights heading IDF 2x "
                "over sqrt-length unique-term body sets, and validates beyond tuning queries."
            ),
        },
        "concepts": (
            (
                "Offsetting Rank Regression",
                "Evaluation blind spot where one improved query cancels a broken query inside a flat Top-1 total unless per-query rank shifts are logged.",
            ),
            (
                "Field-Weighted Sqrt-Length IDF",
                "Lexical scorer weighting deduplicated heading matches 2x over body matches normalized by sqrt(|field|) so repeated body tokens cannot drown concise titles.",
            ),
            (
                "Tuning vs. Held-Out Query Set",
                "Distinction between diagnostic development queries used to iterate rankers and unseen queries required to establish generalization.",
            ),
        ),
    },
    "blog-cs496-evidence-agent": {
        "practice": {
            "ask": (
                "A reviewed rule requires release at least 15.0.90, platform at least 15, and "
                "imager X. Ticket A reports platform 15, imager X, and release 15.0 (missing the "
                "third patch number); Ticket B reports platform 15, imager X, and release 15.0.9. "
                "What verdict must the precondition gate emit for each before any LLM runs?"
            ),
            "check": (
                "Ticket A emits UNKNOWN (CLARIFY_PRECONDITION_STATE) because 15.0 omits the third "
                "dotted component required for comparison against 15.0.90. Ticket B emits UNMET "
                "(DOCUMENTED_PRECONDITION_NOT_MET) because numeric dotted comparison evaluates "
                "9 as less than 90 rather than lexical string order. Neither ticket enters drafting."
            ),
            "retry": (
                "Keep Ticket A's software release omitted (UNKNOWN), yet change its reported "
                "platform to 13 against the requirement platform at least 15 (UNMET). Should the "
                "gate still ask the technician to clarify the software release first?"
            ),
            "compare": (
                "The decision flips from CLARIFY to immediate UNMET stop. In case one, every "
                "supplied field passed so the missing patch component forced clarification "
                "(UNKNOWN). In case two, a known UNMET condition overrides UNKNOWN—never waste "
                "a clarification round once the device already fails a confirmed requirement."
            ),
        },
        "guide": {
            "customer": (
                "Stops support agents from sending accurate-sounding procedures that silently "
                "fail on a customer's older OS, patch build, or mismatched hardware."
            ),
            "pm": (
                "Enforces deterministic clarify, reject, or review-candidate gates before "
                "spending LLM tokens or risking unapproved publication."
            ),
            "engineer": (
                "Separates Inspect from Review, binds typed dotted-version and hardware rules to "
                "excerpt hashes, evaluates 3-valued logic (UNMET > UNKNOWN > MET), and seals writes with COMPLETE.json."
            ),
        },
        "concepts": (
            (
                "Three-Valued Precondition Gate",
                "Deterministic pre-LLM evaluator returning UNKNOWN (clarify), UNMET (block), or MET (unapproved review candidate) over typed version and hardware rules.",
            ),
            (
                "UNMET Overrides UNKNOWN",
                "Precedence invariant short-circuiting straight to rejection whenever any known prerequisite fails, even if other device fields remain missing.",
            ),
            (
                "COMPLETE.json Write Seal",
                "Crash-safe workbench pattern using exclusive directory/file creation and writing byte-length plus SHA-256 receipts last so partial aborts stay detectable.",
            ),
        ),
    },
    "blog-cs496-02-audit-the-receipt": {
        "practice": {
            "ask": (
                "A reviewer bundle arrives with handoff.html, handoff.json, and COMPLETE.json "
                "where every file size and SHA-256 digest matches and hardware rule module X is "
                "MET. The quoted excerpt says connect by USB before recovery, yet the draft says "
                "recovery works over Bluetooth. Does the intact receipt approve the draft?"
            ),
            "check": (
                "No. COMPLETE.json proves only unmodified bundle delivery, and MET proves only "
                "the hardware prerequisite—neither establishes semantic entailment. The wrong "
                "mental model treats cryptographic hashes as claim approval; hold the draft or "
                "narrow it strictly to USB because the quote never supports Bluetooth."
            ),
            "retry": (
                "Now edit the draft accurately down to USB so entailment matches the saved quote, "
                "yet compare the handoff against a fresh capture of the same URL and anchor whose "
                "paragraph was shortened (changing text_sha256). Can you reuse the earlier "
                "approval because URL and anchor still match?"
            ),
            "compare": (
                "No—the failure shifted from semantic entailment to stale excerpt identity. In "
                "case one, file bytes were valid while the draft extrapolated beyond USB. In "
                "case two, even a narrowed claim cannot rely on a prior review once text_sha256 "
                "diverged from the fresh capture; re-review against the new bytes is mandatory."
            ),
        },
        "guide": {
            "customer": (
                "Ensures human-reviewed support handoffs stay faithful to current live docs and "
                "never extrapolate unsupported workflows like Bluetooth over USB."
            ),
            "pm": (
                "Creates auditable sign-off records that keep file delivery, source freshness, "
                "and claim entailment separate before any answer ships externally."
            ),
            "engineer": (
                "Verifies byte lengths and SHA-256 against COMPLETE.json (rejecting extra files), "
                "replays unique (lane, URL, anchor, text_sha256) selection, and keeps answer_approved false offline."
            ),
        },
        "concepts": (
            (
                "Three-Layer Handoff Audit",
                "Independent verification across bundle hash integrity, raw-capture excerpt replay, and semantic entailment of every consequential draft claim.",
            ),
            (
                "Selection Replay Verification",
                "Recomputing selected_passages from original capture manifests via lane, URL, anchor, text_sha256, and capture_blob to reject stale scope reuse.",
            ),
            (
                "Integrity vs. Entailment Split",
                "Invariant stating that matching SHA-256 receipts and satisfied hardware rules prove delivery and prerequisites, never that a quote entails an extrapolated claim.",
            ),
        ),
    },
    "blog-debate-engine": {
        "practice": {
            "ask": (
                "In a DebateEngine review of an export service, two meaningful stance revisions "
                "occur: one adopts a MAJOR critique (deduplicating repeat export clicks) and one "
                "adopts a MINOR critique (shorter progress titles). What is CIS, and how does "
                "CIS change if someone relabels the minor critique as MAJOR with zero new evidence?"
            ),
            "check": (
                "Initially CIS equals 1 - (1/2) = 0.50. Relabeling the minor change as MAJOR "
                "drops CIS to 1 - (2/2) = 0.00 even though not a single line of code evidence "
                "changed. The wrong mental model treats CIS as an objective ground-truth score; "
                "it is a severity-sensitive conformity proxy."
            ),
            "retry": (
                "Keep severity labels accurate so CI exports a SARIF 2.1.0 report mapping MAJOR "
                "to warning and MINOR to note, while the synthesis judge logs an unresolved "
                "cancellation risk exclusively inside minority_opinions (absent from "
                "critiques_summary). Will GitHub Actions SARIF alerts surface that risk?"
            ),
            "compare": (
                "No—the boundary moved from conformity-metric sensitivity to export schema "
                "coverage. In case one, CIS measured severity-weighted adoption across stance "
                "changes. In case two, SARIF iterates only critiques_summary (with line-1 "
                "placeholders when regions are missing), so reviewers must also read the "
                "consensus record or workflow comment for minority dissent."
            ),
        },
        "guide": {
            "customer": (
                "Preserves high-risk minority engineering warnings—like duplicate export jobs or "
                "cancellation races—instead of burying them under a simple majority approval vote."
            ),
            "pm": (
                "Turns multi-agent code and spec reviews into structured CI artifacts with "
                "actionable severities, explicit disagreements, and auditable uptake metrics."
            ),
            "engineer": (
                "Enforces 6-field Pydantic v2 critiques, anonymized Critic Alpha/Beta/Gamma peer "
                "reading, CIS uptake scoring, and SARIF 2.1.0 export alongside full consensus logs."
            ),
        },
        "concepts": (
            (
                "Typed Six-Field Critique Schema",
                "Pydantic v2 review record requiring target area, defect type, severity, evidence, suggested fix, and confidence rather than unstructured chat.",
            ),
            (
                "Conformity Impact Score (CIS)",
                "Revision proxy computed as 1 - (adopted_high_severity_changes / total_stance_changes) to detect peer-pressure edits without strong evidence.",
            ),
            (
                "SARIF vs. Consensus Record Split",
                "Export boundary noting that CI SARIF maps critiques_summary (CRITICAL/MAJOR/other) while judge-only minority_opinions live in the full consensus record.",
            ),
        ),
    },
    "blog-debate-engine-02-quorum-and-partial-review": {
        "practice": {
            "ask": (
                "A 3-critic panel reviews a shift-scheduling patch: Critic 1 returns a valid "
                "critique while Critics 2 and 3 time out. A caller wants either to invoke the "
                "judge on Critic 1 alone so CI turns green or else throw away Critic 1's finding. "
                "What should the quorum gate return?"
            ),
            "check": (
                "Skip the judge and return QUORUM_FAILED with partial_return=True carrying "
                "Critic 1's surviving finding. Invoking the judge below quorum fakes panel "
                "consensus, while dropping everything wastes real defects already surfaced. "
                "Quorum separates synthesis eligibility from preserving surviving evidence."
            ),
            "retry": (
                "Now suppose Critic 1 returns SUCCESS, Critic 2 returns PARSE_FAILED (malformed "
                "JSON), and Critic 3 times out—satisfying the raw 2-response quorum—and the "
                "judge returns COMPLETED. Does COMPLETED guarantee two valid critiques actually "
                "evaluated the patch?"
            ),
            "compare": (
                "No—the boundary shifted from under-quorum handling to a quorum-counting edge "
                "case. In case one, 1 response missed quorum cleanly and withheld synthesis. In "
                "case two, counting PARSE_FAILED alongside SUCCESS let raw quorum pass with only "
                "one valid critique; callers must inspect valid critique counts and missing "
                "specialist coverage before merging."
            ),
        },
        "guide": {
            "customer": (
                "Prevents silent partial-review rubber stamps when external review models time "
                "out while never losing the valid defects already spotted."
            ),
            "pm": (
                "Makes CI review reliability explicit by distinguishing full consensus, failed "
                "quorum, and judge failure instead of opaque job crashes."
            ),
            "engineer": (
                "Collects concurrent QuickCritiqueEngine calls, gates judge invocation on quorum, "
                "preserves surviving critiques in partial returns, and guards against PARSE_FAILED inflation and empty lists."
            ),
        },
        "concepts": (
            (
                "Quorum-Gated Synthesis",
                "Orchestration rule calling the synthesis judge only when enough panel responses arrive, returning QUORUM_FAILED or JUDGE_FAILED otherwise.",
            ),
            (
                "Partial-Return Preservation",
                "Returning surviving valid critiques alongside failed quorum or judge status instead of discarding completed reviewer work.",
            ),
            (
                "Raw vs. Valid Quorum Count",
                "Implementation nuance where counting PARSE_FAILED alongside SUCCESS lets raw quorum exceed usable critiques unless callers audit valid counts.",
            ),
        ),
    },
    "blog-reviewreceipt-blind": {
        "practice": {
            "ask": (
                "Reviewer 1 sees Order 1 ([Candidate 1 in Slot A, Candidate 2 in Slot B]) and "
                "locks vote B. Reviewer 2 sees Order 2 ([Candidate 2 in Slot A, Candidate 1 in "
                "Slot B]) and locks vote A. A simple counter sees one A and one B and reports "
                "a 50/50 disagreement. What really happened?"
            ),
            "check": (
                "Both reviewers unanimously selected Candidate 2. Because complementary orders "
                "swap slots, Slot B in Order 1 and Slot A in Order 2 map to the exact same "
                "candidate. Reading raw slot letters without server-side permutation unmasking "
                "inverts agreement into fake disagreement (and hides first-slot A, A bias)."
            ),
            "retry": (
                "Now suppose Reviewer 1 locks vote B first, and before Reviewer 2 submits, "
                "Reviewer 1's tab retries a progress sync request. Which fields may the server "
                "safely return in that pre-reveal response?"
            ),
            "compare": (
                "Only the submission count, room ID, and caller's own lock status—never candidate "
                "identities, peer votes, or rationales. In case one, server unmasking ran after "
                "both ballots locked to translate opposite letters cleanly. In case two, keeping "
                "progress receipts blinded until both locks complete blocks anchoring bias and leaks."
            ),
        },
        "guide": {
            "customer": (
                "Produces trustworthy human preference decisions free of first-option click bias "
                "or peer anchoring when choosing between competing documentation or model edits."
            ),
            "pm": (
                "Turns informal A/B review debates into reproducible, counterbalanced evaluation "
                "receipts with immutable dual-locked votes."
            ),
            "engineer": (
                "Binds two registered reviewers to complementary permutations server-side, "
                "withholds identities until both ballots lock, and isolates blinded progress sync receipts."
            ),
        },
        "concepts": (
            (
                "Complementary Order Masking",
                "Assigning two reviewers exact opposite candidate slot orders (Order 1 vs. Order 2) so pure first-slot bias splits instead of faking consensus.",
            ),
            (
                "Server-Sealed Dual Lock",
                "Access gate withholding candidate IDs, peer votes, and reasons on the server until both distinct reviewers submit immutable locked ballots.",
            ),
            (
                "Blinded Progress Receipt",
                "Minimal sync payload carrying only room ID, reviewer ID, and lock count so network retries never leak votes or allow re-voting.",
            ),
        ),
    },
    "blog-reviewreceipt-02-no-winner": {
        "practice": {
            "ask": (
                "Two distinct reviewers inspect a ticket that omitted the target device version, "
                "and both select Tie / cannot judge. The server unmasks ties to null and outputs "
                "raw JSON with agreement: true. Should a release script ship based on "
                "agreement: true?"
            ),
            "check": (
                "No. Raw value equality evaluates null === null as true, meaning both reviewers "
                "agreed only that neither could pick a winner—an Inconclusive result, not an "
                "Aligned preference. Never equate boolean agreement with ship approval; require "
                "a non-null mapped candidate ID to emit Aligned."
            ),
            "retry": (
                "Update the formatter so Aligned requires a non-null candidate ID, then audit an "
                "imported revealed export showing mapped choices 2 and 2 with agreement: true—"
                "except both ballot rows carry the identical reviewer ID. Should the importer "
                "accept Candidate 2 as Aligned?"
            ),
            "compare": (
                "No—the defect shifted from null-tie equality to reviewer distinctness. In case "
                "one, two distinct reviewers both abstained (null, null yields Inconclusive). In case "
                "two, Candidate 2 is non-null, yet duplicated records from one reviewer break "
                "the two-distinct-reviewer requirement and must fail as a duplicate-row defect."
            ),
        },
        "guide": {
            "customer": (
                "Stops automated export pipelines from shipping an arbitrary edit whenever both "
                "human reviewers actually abstained due to missing context."
            ),
            "pm": (
                "Separates actionable consensus (Aligned), missing-criteria ties (Inconclusive), "
                "and real conflicts (Disagreement) so teams know whether to ship or gather facts."
            ),
            "engineer": (
                "Guards decision-receipt formatting with three mandatory predicates—revealed "
                "state, two distinct reviewer IDs, and a non-null mapped candidate ID."
            ),
        },
        "concepts": (
            (
                "Null-Equality Agreement Trap",
                "Bug where raw boolean agreement evaluates null === null to true on shared ties, turning mutual abstention into false approval.",
            ),
            (
                "Aligned vs. Inconclusive Split",
                "Outcome taxonomy separating two reviewers choosing the same non-null candidate (Aligned) from both abstaining on missing criteria (Inconclusive).",
            ),
            (
                "Distinct-Reviewer Export Guard",
                "Importer invariant rejecting revealed ballots whose two rows share one reviewer ID even when candidate choice and agreement appear valid.",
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
                "A reviewer argues the text-only planner is stronger because its headline number "
                "is over twice as high. What does plan accuracy hide?"
            ),
            "check": (
                "Plan accuracy rewards text priors for guessing common step orders without ever "
                "finding the supporting recording or time window—the query-only control scores "
                "just 8.01% joint success versus 26.93% (MAP) and 29.33% (CM) with video. Joint "
                "success requires one reference to match video, IoU at least 0.5, and full plan."
            ),
            "retry": (
                "During decoding, Video V1 has two overlapping intervals (IoU 6/7) predicting "
                "plan (A, B, C) with joint masses 0.30 and 0.29, while Video V2 has one isolated "
                "interval predicting (A, B, C) with mass 0.31. What happens to the Compatible-Mass "
                "winner if V1's second interval instead predicts plan (A, D, C)?"
            ),
            "compare": (
                "Changing V1's second interval to plan (A, D, C) flips the Compatible-Mass winner "
                "back to V2. When both overlapping V1 intervals share exact plan (A, B, C), CM "
                "pools them (0.30 + 0.29 = 0.59) to beat isolated V2 (0.31). Once the plans "
                "differ, CM forbids pooling incompatible plans, leaving V1 at 0.30 behind V2's 0.31."
            ),
        },
        "guide": {
            "customer": (
                "Ensures instructional video assistants ground every recommended step in the "
                "right recording and timestamp rather than reciting generic text recipes."
            ),
            "pm": (
                "Benchmarks multimodal planners on joint video-window-plan grounding and lifts "
                "joint success (+2.40 to +6.79 pp) via inference-time decoding without retraining."
            ),
            "engineer": (
                "Delays video commitment via interval-conditioned global fusion and applies "
                "Compatible-Mass pooling over same-video, same-plan intervals with IoU at least 0.5."
            ),
        },
        "concepts": (
            (
                "CVSPP Joint Success",
                "Strict multimodal metric requiring one ground-truth reference to match predicted video ID, temporal interval IoU >= 0.5, and exact ordered step sequence.",
            ),
            (
                "Compatible-Mass (CM) Decoding",
                "Inference-time decoder summing joint probabilities across overlapping (IoU >= 0.5) same-video intervals that agree on the exact ordered plan.",
            ),
            (
                "Delayed-Commitment Interval Fusion",
                "Scoring candidate intervals across all videos and feeding interval-conditioned global context to the planner rather than locking onto one video early.",
            ),
        ),
    },
    "blog-osef-02-benchmark-audit": {
        "practice": {
            "ask": (
                "A cross-video inventory holds 25,750 videos across 11 sources, including GUIDE "
                "(2,281 videos) where historical predictions hit 722 plans across 1,291 validation "
                "cases. Why did the OSEF benchmark audit withhold GUIDE from primary planner "
                "ranking?"
            ),
            "check": (
                "Auditing splits exposed 933 of 1,291 validation (query, plan) pairs (72.3%) "
                "repeating training verbatim, yielding 722 memorized plan hits alongside 0 joint "
                "grounded video hits. Large inventory totals hide split leakage; primary ranking "
                "must use audited native cohorts (9,986 videos across NIV, COIN, CrossTask)."
            ),
            "retry": (
                "Now inspect a converted dataset like EgoLearn that has zero exact validation-"
                "training overlap, yet when you freeze predicted video locations and replace the "
                "learned planner with the single training-majority plan, joint hits rise from "
                "17 to 18. Should this source rank procedure planners?"
            ),
            "compare": (
                "Still no—removing split overlap exposed a separate failure mode: label "
                "degeneracy. In case one (GUIDE), repeated train-val pairs rewarded text "
                "memorization. In case two (EgoLearn), collapsed converted labels let a blind "
                "constant majority plan outperform the learned model, confining it to diagnostics."
            ),
        },
        "guide": {
            "customer": (
                "Prevents inflated research leaderboards from shipping multimodal models that "
                "memorized leaked splits or degenerate labels instead of reading real video."
            ),
            "pm": (
                "Requires explicit evaluated-cohort denominators and majority-baseline sanity "
                "checks before adopting any video benchmark for model selection."
            ),
            "engineer": (
                "Audits native label coverage, recording-ID reuse, exact (query, plan) overlap, "
                "and fixed-evidence majority-plan substitution as four separate denominator checks."
            ),
        },
        "concepts": (
            (
                "Inventory vs. Evaluated Denominator",
                "Reporting discipline separating total dataset inventory size (25,750 videos) from the actual audited validation cohort evaluated per metric.",
            ),
            (
                "Exact Query-Plan Split Overlap",
                "Leakage audit counting validation (query, plan) pairs that appear verbatim in training (such as GUIDE's 933/1,291 = 72.3%), enabling zero-grounding hits.",
            ),
            (
                "Fixed-Evidence Majority Baseline",
                "Label-degeneracy test holding predicted video intervals fixed and substituting the single most common training plan to check if learned planning adds signal.",
            ),
        ),
    },
    "blog-osef-03-reference-sensitivity": {
        "practice": {
            "ask": (
                "Against illustrative reference [4.5, 6.5) on a 16-bin grid, frozen MAP predicts "
                "[5, 6) and frozen CM predicts [6, 8) with matching video and plan. Under original "
                "grid snapping [4, 8), CM passes IoU at least 0.5 (1/2) while MAP fails (1/4). "
                "Does CM still win under exact unsnapped scoring [4.5, 6.5)?"
            ),
            "check": (
                "The winner reverses completely: exact unsnapped scoring gives MAP 1/2 (pass) and "
                "drops CM to 1/7 (fail), while outward cover [4, 7) fails both (1/3 vs. 1/4). "
                "Temporal grounding rankings depend silently on reference discretization, which "
                "flips 3-action NIV CM minus MAP from +2.40 pp binned to -3.10 pp unsnapped."
            ),
            "retry": (
                "Instead of changing the evaluation projection on frozen predictions, suppose a "
                "team raises OSEF's decoder compatibility cutoff from 0.5 to 0.9, seeing IoU@0.9 "
                "hits jump from 8 to 46 while IoU@0.5 hits drop from 604 to 481. Is that pure "
                "ruler rescoring, and can they adopt the winning cutoff on the same split?"
            ),
            "compare": (
                "No—changing the decoding threshold alters the predicted intervals themselves "
                "rather than rescoring frozen outputs under another ruler. In case one, frozen "
                "rescoring exposed ruler sensitivity (requiring a pre-registered primary grid "
                "plus sensitivity checks). In case two, split-tuned decoder cutoffs remain "
                "exploratory until validated on unused cases."
            ),
        },
        "guide": {
            "customer": (
                "Prevents engineering teams from deploying the wrong video-localization decoder "
                "just because an arbitrary timestamp-rounding rule favored it."
            ),
            "pm": (
                "Aligns offline temporal metrics with actual product UI granularity (discrete "
                "clips versus exact seconds) and pre-registers primary rules before experiments."
            ),
            "engineer": (
                "Tests frozen outputs across binned, exact unsnapped, and outward-cover projections "
                "separately from decoder-cutoff tuning, preserving per-case paired flips."
            ),
        },
        "concepts": (
            (
                "Reference Discretization Reversal",
                "Phenomenon where snapping identical continuous ground-truth timestamps onto discrete grid bins versus exact endpoints reverses which decoder leads.",
            ),
            (
                "Frozen Rescoring vs. Decoder Tuning",
                "Boundary between re-evaluating saved outputs under different scoring rules versus re-running decoding with new hyperparameters that alter predictions.",
            ),
            (
                "Pre-Registered Time Base",
                "Experimental rule fixing primary timestamp projection, IoU cutoff, and cohort before inspecting results while reporting alternate grids as sensitivity checks.",
            ),
        ),
    },
    "blog-llava-gi": {
        "practice": {
            "ask": (
                "In a Kvasir-VQA audit of 322 validation rows across 19 endoscopy images, exact "
                "(image, question, answer) deduplication reports 0 duplicates between train and "
                "validation. Does 0 exact duplicates establish that validation evaluates strictly "
                "unseen images?"
            ),
            "check": (
                "No. One endoscopy frame spawns many distinct VQA questions, so exact Q-and-A "
                "deduplication misses shared frames asked new questions—in the pinned snapshot, "
                "image-ID intersection still catches 1 leaked image covering 16 validation rows. "
                "Assign entire image IDs (and recordings or patients) to a single split."
            ),
            "retry": (
                "Fix split hygiene so zero image IDs cross train and validation, and now grade "
                "short yes/no artifact prompts strictly by ROUGE-1 unigram recall—where Model A "
                "answers yes and Model B hedges every question with yes or no. Which model scores "
                "higher on ROUGE-1 recall, and why is that misleading?"
            ),
            "compare": (
                "Both tie at 1.0 ROUGE-1 recall because unigram recall grants full credit whenever "
                "the target word appears inside a hedged non-answer. In case one, row-level "
                "deduplication hid image-level split leakage. In case two, unigram recall hid "
                "useless hedging—pair Exact Match and TF-IDF CIDEr (and keep scope strictly non-clinical)."
            ),
        },
        "guide": {
            "customer": (
                "Stops medical-VQA research prototypes from reporting inflated generalization "
                "scores caused by leaked endoscopy frames or hedged non-answers."
            ),
            "pm": (
                "Enforces strict non-clinical scope bounds, composite output alignment, and "
                "anti-hedging evaluation rubrics before comparing LoRA checkpoints."
            ),
            "engineer": (
                "Joins predictions on composite (image_id, prompt) keys, audits train-val image-ID "
                "intersections, and pairs Exact Match with TF-IDF CIDEr alongside LoRA (r=128) runs."
            ),
        },
        "concepts": (
            (
                "Composite (image_id, prompt) Join",
                "Multi-column alignment key required when one image generates multiple VQA prompts so outputs never attach to the wrong question.",
            ),
            (
                "Image-Level Split Disjointness",
                "Dataset hygiene rule ensuring all questions for a given image ID (and ideally recording/patient) belong exclusively to train or validation.",
            ),
            (
                "ROUGE-1 Hedging Blind Spot",
                "Metric flaw where unigram recall scores hedged non-answers like yes or no identically (1.0) to exact answers unless paired with Exact Match and CIDEr.",
            ),
        ),
    },
    "blog-llava-gi-02-question-through-inference": {
        "practice": {
            "ask": (
                "A VQA evaluation wrapper writes a clean CSV showing every image filename and two "
                "distinct questions per image (color and shape) after invoking cli.py in a loop "
                "with no crash. Before trusting the scores, what silent pipeline bug could hide "
                "behind that clean CSV?"
            ),
            "check": (
                "The outer wrapper (such as batch_test.py calling cli.py) can write each prompt "
                "straight into the CSV while launching cli.py with only the image flag and empty "
                "stdin, hitting EOF before model.generate ever sees the question. Logged CSV "
                "columns prove only outer bookkeeping, never real model inputs."
            ),
            "retry": (
                "Switch to model_vqa.py and insert a recording test double that confirms distinct "
                "prompts plus image tokens reach model.generate and reference answers stay out—"
                "yet never inspects the image tensor itself. What silent image bug can still slip "
                "past string-level checks?"
            ),
            "compare": (
                "A stale image-loader cache can feed identical pixel tensors to two different "
                "fixture images even while filenames, prompts, and image tokens look distinct. "
                "In case one, missing prompt piping hid behind outer CSV logs. In case two, "
                "hashing preprocessed pixel tensors against fixture images verifies visual inputs."
            ),
        },
        "guide": {
            "customer": (
                "Guarantees multimodal evaluation reports reflect real model answers to the "
                "actual image and prompt instead of broken wrapper boilerplate."
            ),
            "pm": (
                "Prevents weeks of wasted training iteration caused by silent inference-script "
                "mismatches that produce plausible-looking CSV tables."
            ),
            "engineer": (
                "Runs a dry-run recording test double at model.generate asserting distinct "
                "rendered prompts with image markers, matching pixel tensors, and excluded labels."
            ),
        },
        "concepts": (
            (
                "Outer Logging vs. Model Input",
                "Audit distinction recognizing that a populated evaluation CSV records what the wrapper script logged, not what tokenized prompt or pixels reached model.generate.",
            ),
            (
                "Recording Test-Double Dry Run",
                "Replacing the real VLM with a mock capturing exact inputs to model.generate to verify prompt wiring, image tokens, and label exclusion cheaply.",
            ),
            (
                "Pixel-Tensor Hash Verification",
                "Comparing preprocessed image tensors passed to generation against fixture bytes to catch stale caches binding multiple rows to one image.",
            ),
        ),
    },
    "blog-newspulse-cs310": {
        "practice": {
            "ask": (
                "An equity sentiment backtest joins headline publication dates directly to "
                "same-day closing prices and scores signal accuracy on day t. Even though the "
                "script never reads day t+1 prices, why does joining on calendar date still leak "
                "future information?"
            ),
            "check": (
                "Headlines published after market close share the same calendar date as that "
                "day's closing price, letting post-close news predict an already-closed return. "
                "Walk-forward causality requires fitting lag and z-scores strictly on prior days "
                "[t - 30d, t), excluding day t's closing return from fitting, and scoring on "
                "later trading day t + lag."
            ),
            "retry": (
                "Fix the timeline so fitting stays strictly before day t and scoring uses later "
                "trading days (lags 1 to 3), yet drop neutral calls and flat-return days from "
                "the trading rule's accuracy denominator while leaving them in the always-up "
                "baseline's denominator. Is the accuracy comparison valid?"
            ),
            "compare": (
                "No—fixing temporal alignment closed look-ahead leakage, but the changed "
                "evaluation setup broke denominator parity. In case one, same-day date joins "
                "leaked after-hours news into returns. In case two, both the rule and always-up "
                "baseline must exclude neutral, flat, and missing-target days identically so "
                "their scored denominators match."
            ),
        },
        "guide": {
            "customer": (
                "Prevents backtest dashboards from advertising illusory market-beating accuracy "
                "created by after-hours news leaks or skewed baseline math."
            ),
            "pm": (
                "Separates synthetic classroom demos from live AWS pipeline runs and holds "
                "trading signals to honest, apples-to-apples baseline comparisons."
            ),
            "engineer": (
                "Orchestrates sequential Analyze, Correlation, and Signal Lambdas over DynamoDB "
                "with strict [t - 30d, t) walk-forward fits, incomplete-snapshot guards, and matched denominators."
            ),
        },
        "concepts": (
            (
                "Walk-Forward Causal Window",
                "Backtest discipline computing fit parameters and z-score statistics strictly on [t - 30d, t) before scoring day-t features against return(t + lag).",
            ),
            (
                "After-Hours Date-Join Leakage",
                "Look-ahead bias triggered when calendar-date joins pair post-close headlines with that same day's already-recorded closing return.",
            ),
            (
                "Matched Accuracy Denominator",
                "Scoring rule excluding neutral calls, flat returns, and missing future targets identically from both the learned rule and the always-up baseline.",
            ),
        ),
    },
    "blog-newspulse-02-keep-the-run-together": {
        "practice": {
            "ask": (
                "An analyst runs Step 1 (Analyze) for AAPL over 90 days, switches the window "
                "field to 30 days, and clicks Step 2 (Run correlation) while both panels still "
                "show ticker AAPL. Why must the client block Step 2 even though the ticker "
                "still matches?"
            ),
            "check": (
                "A matching ticker label hides silent window drift—combining 90-day analyzed "
                "articles with a 30-day correlation presents two incompatible slices as one run. "
                "Multi-step clients must pin the full normalized request tuple (ticker, window, "
                "mode, endpoint) at Step 1 and block downstream steps until reset."
            ),
            "retry": (
                "Now reset cleanly, run Step 1 on 90-day AAPL, and compare two next actions: "
                "Action A edits the ticker box to lowercase spaced input aapl while keeping 90 "
                "days; Action B pastes an external JSON bundle pairing 30-day Analyze with 90-day "
                "Correlation that passes schema validation. How should the console handle each?"
            ),
            "compare": (
                "Action A normalizes cleanly to the identical pinned tuple (AAPL, 90) and runs "
                "without false blocking. Action B passes structural field checks yet lacks "
                "backend proof of shared execution, so it must display an Imported response — "
                "not independently verified warning until matched by a backend run_id or snapshot digest."
            ),
        },
        "guide": {
            "customer": (
                "Stops multi-step analytics dashboards from quietly stitching together charts "
                "and tables computed over different time windows or stale snapshots."
            ),
            "pm": (
                "Builds operator trust across staged serverless workflows by making run "
                "boundaries and unverified pasted imports visually unmistakable."
            ),
            "engineer": (
                "Normalizes and pins (ticker, days, mode, endpoint) at Step 1, guards every "
                "downstream call against drift, and requires backend run_id or snapshot digests for provenance."
            ),
        },
        "concepts": (
            (
                "Pinned Request Tuple",
                "Immutable normalized state (ticker, window, mode, endpoint) locked at Step 1 so multi-stage client calls cannot silently mix mismatched inputs.",
            ),
            (
                "Normalization vs. Input Drift",
                "Distinguishing harmless canonicalization (such as whitespace/case folding aapl to AAPL) from real parameter changes (90 days to 30 days) that require reset.",
            ),
            (
                "Imported-Bundle Provenance Tag",
                "Explicit unverified label attached to schema-valid pasted JSON bundles whenever no backend run_id or snapshot digest proves stage coherence.",
            ),
        ),
    },
    "blog-academic-writing-skill": {
        "practice": {
            "ask": (
                "Running check_title.py on Compatible-Mass Decoding for Cross-Video Procedure "
                "Planning prints 6 words and zero red flags, whereas an earlier draft with A "
                "Novel Framework triggered redundancy_signal. Does zero red flags from "
                "check_title.py confirm the paper's claims match its experimental tables?"
            ),
            "check": (
                "No. Deterministic string checks verify only surface token hygiene (word count "
                "and filler words like novel), never scientific validity or table accuracy. The "
                "wrong mental model equates passing automated text lint with an evidence audit; "
                "verifying claims against splits, baselines, and tables stays an author check."
            ),
            "retry": (
                "Suppose a draft passes both title and prose-rhythm scripts cleanly, and during "
                "compression a co-author proposes shortening improved by +2.40 to +6.79 pp on "
                "four matched native pairs, with sign reversal on unsnapped 3-action NIV into "
                "consistently improved joint success. Should you accept the tighter sentence?"
            ),
            "compare": (
                "No—the boundary shifted from surface token lint to scope-preserving editing. "
                "In case one, zero lint flags checked only filler wording without verifying data. "
                "In case two, replacing bounded gains and an opposite-sign sensitivity run with "
                "consistently overstates tested evidence; compress words without dropping scope qualifiers."
            ),
        },
        "guide": {
            "customer": (
                "Helps researchers tighten titles and prose quickly while keeping every paper "
                "claim honestly bounded by its actual splits, baselines, and negative results."
            ),
            "pm": (
                "Pairs fast zero-dependency writing diagnostics with strict evidence-bound "
                "revision checklists so AI-assisted editing never inflates scientific claims."
            ),
            "engineer": (
                "Isolates deterministic Python linters (check_title.py, measure_prose_rhythm.py) "
                "from claim-to-table provenance audits and opposite-sign sensitivity checks."
            ),
        },
        "concepts": (
            (
                "Deterministic Lint vs. Evidence Audit",
                "Boundary separating fast string/rhythm rules (catching filler like novel) from human verification of experimental splits, tables, and sensitivity reversals.",
            ),
            (
                "Claim-to-Table Pinning",
                "Editorial rule tying every quantitative prose claim directly to its exact evaluated cohort, baseline, metric, and documented failure boundary.",
            ),
            (
                "Scope-Preserving Compression",
                "Shortening manuscript prose for page limits without deleting dataset qualifiers or opposite-sign sensitivity results that bound the claim.",
            ),
        ),
    },
    "blog-academic-writing-02-sentence-count": {
        "practice": {
            "ask": (
                "After upgrading measure_prose_rhythm.py on an untouched LaTeX draft containing "
                "the 3-word finding Transfer was weak., reported sentence count rises from 5 to "
                "6, mean length drops from 5.8 to 5.3 words, and CV jumps from 0.129 to 0.234. "
                "Should the author rewrite paragraphs to restore the old CV?"
            ),
            "check": (
                "No—the prose never changed; the splitter's minimum-word filter changed. The "
                "earlier script discarded sentences under 4 words, artificially flattening "
                "rhythm variance, whereas the updated filter retains crisp 3-word conclusions. "
                "Always inspect parser version and filtering rules before editing text over a metric shift."
            ),
            "retry": (
                "Now pin one exact commit of measure_prose_rhythm.py and run it twice on the same "
                "manuscript—once on the .tex source and once on plain text copied from the "
                "compiled PDF—and observe two extra short sentences in the PDF run. Why did "
                "identical code produce different counts?"
            ),
            "compare": (
                "The changing variable moved from script version to input-format preprocessing. "
                "In case one, upgrading the minimum-word threshold changed whether 3-word body "
                "findings entered the variance calculation. In case two, the .tex path strips "
                "figure blocks and captions before splitting, whereas plain-text PDF extraction "
                "counts captions as body prose."
            ),
        },
        "guide": {
            "customer": (
                "Stops authors from chasing ghost readability regressions caused by upgraded "
                "parser thresholds or PDF caption leakage rather than real prose problems."
            ),
            "pm": (
                "Establishes reproducible writing-metric baselines by pinning tool commits and "
                "input pipelines whenever comparing draft revisions."
            ),
            "engineer": (
                "Replays pinned parser commits on minimal LaTeX fixtures to separate minimum-word "
                "filter changes from LaTeX figure-stripping versus plain-text extraction drift."
            ),
        },
        "concepts": (
            (
                "Parser-Filter Metric Drift",
                "Shift in reported text statistics on an unchanged draft caused by updating splitter thresholds (such as >=4 words to retaining 3-word sentences) rather than editing prose.",
            ),
            (
                "Short-Sentence Variance Retention",
                "Keeping punchy 3-word findings in sentence-length distributions so coefficient of variation reflects genuine academic pacing instead of truncated averages.",
            ),
            (
                "LaTeX vs. Plain-Text Extraction Scope",
                "Preprocessing difference where LaTeX parsers strip figure environments and captions before counting sentences while plain PDF exports merge captions into body text.",
            ),
        ),
    },
}


def get_unit_reader_data(slug: str) -> dict | None:
    """Return interactive reader data for a chapter slug, or None for unknown/synthetic slugs."""
    return XGR_UNIT_DATA.get(slug)
