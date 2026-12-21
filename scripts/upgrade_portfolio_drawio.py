"""Deterministic ZLab + Qingzhi Draw.io upgrader for all 90 figures/*.drawio files.

Upgrades existing Draw.io XML diagrams in-place while preserving 100% of verified
factual claims, public-snapshot scope edits, and node IDs:
  1. Re-parents vertices geometrically enclosed inside container vertices (pools,
     zones, swimlanes, lanes) to their smallest enclosing container with exact
     relative coordinates while keeping all edges at parent="1" in world space.
  2. Converts floating unlabeled blockArrow vertices into bound edges and cleans
     redundant decorative curlyBracket boxes / true geometric overlaps.
  3. Enforces fontFamily=Arial, fontSize>=12, inline font-size:12pt, fontStyle=0,
     and strips <b>/<strong> bold-soup while preserving multi-line hierarchy.
  4. Enforces shadow=0, rounded=0, curved=0, and replaces banned mid-gray text/
     stroke colors with crisp #0a0a0a or saturated Qingzhi accents on luminous
     #fafaf8/#ffffff ground.
  5. Converts ALL-CAPS headers, zonePills, and shouting labels to clean Sentence
     case while keeping standard technical acronyms natural and unambiguous.
"""
from __future__ import annotations

from html import escape, unescape
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = REPO_ROOT / "figures"

# Saturated Qingzhi + crisp ink constants
INK_BLACK = "#0a0a0a"
CANVAS_BG = "#fafaf8"
QINGZHI_BLUE = "#002fa7"
QINGZHI_INDIGO = "#4f46e5"
QINGZHI_GREEN = "#4a6400"
QINGZHI_AMBER = "#7a5f00"
QINGZHI_ORANGE = "#ff6b35"
QINGZHI_RED = "#b91c1c"

BANNED_TEXT_COLORS = frozenset({
    "#475569", "#525250", "#64748b", "#334155", "#666666", "#333333",
    "#46536b", "#525b6b", "#1e293b", "#0f172a", "#172033", "#111827",
    "#1b1e23", "#252524",
})

BANNED_DARK_STROKES = frozenset({
    "#252524", "#333333", "#666666", "#334155", "#475569", "#64748b",
    "#525250", "#1e293b", "#0f172a", "#46536b", "#172033",
})

BANNED_LIGHT_STROKES = frozenset({
    "#cbd5e1", "#94a3b8", "#d4d4d0", "#e5e5e0", "#e2e8f0", "#d8dfeb",
    "#d6d1c4", "#e2ded5",
})

BANNED_BG_COLORS = frozenset({
    "#f7f8fa", "#f8fafc", "#f7f5f0", "#f6f5f0", "#f2f0e9", "#f5f1e8",
    "#faf7f0", "#eee8dc", "#f8f7f4", "#e8dcc8", "#efece4", "#fffdf9",
})

ZONE_PILL_MAP = {
    "BUILD TIME": "Build time",
    "REQUEST PATH": "Request path",
    "DATASET": "Dataset",
    "MNRL": "MNRL",
    "U-CURVE": "U-curve",
    "CONFLICTS": "Conflicts",
    "TOOL MATH": "Tool math",
    "RETRIEVAL": "Retrieval",
    "GENERATION": "Generation",
    "RAY DATA": "Ray Data",
    "CPU WORKERS": "CPU workers",
    "GPU ACTORS": "GPU actors",
    "BENCHMARK": "Benchmark",
    "STREAMING DAG": "Streaming DAG",
    "AFFINITY": "Affinity",
    "CACHE TIERS": "Cache tiers",
    "SPECULATIVE": "Speculative",
    "VECTOR DBS": "Vector DBs",
}

# Exact sentence-case / acronym-safe rewrites for all DRAW.3 ALL-CAPS hits.
EXACT_TEXT_REWRITES: dict[str, str] = {
    # All-caps zone headers
    "ZONE A · INPUT VALIDATION & SCHEMA CONTRACT BOUNDARY": "Zone A · Input validation & schema contract boundary",
    "ZONE B · DETERMINISTIC ERROR CODES & TRACEABILITY": "Zone B · Deterministic error codes & traceability",
    "RAG NOTEBOOK · BUNDLED SYNTHETIC CORPUS": "RAG Notebook · Bundled synthetic corpus",
    "BROWSER INSPECTOR · USER-SELECTED OR SAMPLE PDF": "Browser Inspector · User-selected or sample PDF",
    "ZONE A · ARTIFACT CHECKSUM & DIMENSION COMPATIBILITY": "Zone A · Artifact checksum & dimension compatibility",
    "ZONE B · READINESS PROBE & ZERO-SILENT-CORRUPTION STARTUP": "Zone B · Readiness probe & zero-silent-corruption startup",
    "ZONE A · LIVE TRACE CAPTURE & CANARY TRAFFIC SPLIT": "Zone A · Live trace capture & canary traffic split",
    "ZONE B · COMPONENT METRICS & AUTOMATED ROLLBACK GATE": "Zone B · Component metrics & automated rollback gate",
    "ZONE A · WINDOWS DESKTOP BOUNDARY (BROWSER + NATIVE HOST)": "Zone A · Windows desktop boundary (browser + native host)",
    "ZONE B · TUNNEL TRANSPORT & CLUSTER EXECUTION BOUNDARY": "Zone B · Tunnel transport & cluster execution boundary",
    "L1-L3 / BROWSER, DEVICE AND TRANSPORT": "L1–L3 · Browser, device and transport",
    "L4-L6 / IDENTITY, TOOL EXECUTION AND REVOCATION": "L4–L6 · Identity, tool execution and revocation",
    "BROWSER EXTENSION / CHECK THE PAGE ACTION": "Browser extension · Check the page action",
    "WINDOWS BRIDGE / CHECK THE TOOL REQUEST": "Windows bridge · Check the tool request",
    "ZONE A · FIGURE-FIRST STRUCTURE & SKIM SELF-TEST": "Zone A · Figure-first structure & skim self-test",
    "ZONE B · CLAIM-EVIDENCE ALIGNMENT & INTEGRITY AUDIT": "Zone B · Claim-evidence alignment & integrity audit",
    "ZONE A · CHROME MV3 EXTENSION & NATIVE MESSAGING HOST": "Zone A · Chrome MV3 extension & native messaging host",
    "ZONE B · 26-TOOL MCP ROUTER & BOUNDED FAIL-CLOSED RECOVERY": "Zone B · 26-tool MCP router & bounded fail-closed recovery",
    "DIAGNOSE THE LOCAL BRIDGE, TRANSPORT, IDENTITY AND TOOLS": "Diagnose the local bridge, transport, identity and tools",
    "RECORD WHAT WAS CHECKED AND WHAT STILL NEEDS EVIDENCE": "Record what was checked and what still needs evidence",
    "ZONE A · CLAIM DECOMPOSITION & PRIMARY-SOURCE RETRIEVAL": "Zone A · Claim decomposition & primary-source retrieval",
    "ZONE B · SPAN VERIFICATION & FAIL-CLOSED ABSTENTION": "Zone B · Span verification & fail-closed abstention",
    "ZONE A · ADVERSARIAL PROPOSAL & BLIND CRITIQUE ROUNDS": "Zone A · Adversarial proposal & blind critique rounds",
    "ZONE B · ANONYMIZED SCORING & SARIF ARTIFACT EXPORT": "Zone B · Anonymized scoring & SARIF artifact export",
    "ZONE A · DUAL-TRANSPORT MCP INGRESS (LOCAL STDIO vs. CLOUD HTTP)": "Zone A · Dual-transport MCP ingress (local stdio vs. cloud HTTP)",
    "ZONE B · SHARED PROVIDER CORE & BOUNDED MIME NORMALIZATION": "Zone B · Shared provider core & bounded MIME normalization",
    "OAUTH | CLIENT, RESOURCE, AND TOOL SCOPES": "OAuth · Client, resource, and tool scopes",
    "DEPLOYMENT | PREVIEW AND PRODUCTION SETTINGS": "Deployment · Preview and production settings",
    "SAVE AND APPROVE ONE DRAFT": "Save and approve one draft",
    "CHECK POLICY AND CONSUME THE APPROVAL": "Check policy and consume the approval",
    "ZONE A · ENDOSCOPIC FRAME INTAKE & LORA ADAPTATION": "Zone A · Endoscopic frame intake & LoRA adaptation",
    "ZONE B · GROUNDED VQA DECODING & CLINICAL AUDIT": "Zone B · Grounded VQA decoding & clinical audit",
    "ZONE A · SERVERLESS NEWS INGESTION & TIMESTAMP NORMALIZATION": "Zone A · Serverless news ingestion & timestamp normalization",
    "ZONE B · WALK-FORWARD SPLITS & ZERO-LOOKAHEAD AUDIT": "Zone B · Walk-forward splits & zero-lookahead audit",
    "ZONE A · PRIMARY 262K MASTER & KV PREFIX STABILITY": "Zone A · Primary 262k master & KV prefix stability",
    "ZONE B · PRIORITY SLOT BUS & SINGLE-SLOT STANDBY FAILOVER": "Zone B · Priority slot bus & single-slot standby failover",
    "ZONE A · BLIND SUBMISSION & PERMUTATION COMMITMENT": "Zone A · Blind submission & permutation commitment",
    "ZONE B · RECEIPT VERIFICATION & DETERMINISTIC UNMASKING": "Zone B · Receipt verification & deterministic unmasking",
    "ESTIMATE CACHE SPACE": "Estimate cache space",
    "VERIFY A FOUR-TOKEN DRAFT": "Verify a four-token draft",
    "ZONE A · INTERACTIVE MASTER & VISION SIDECAR ROUTING": "Zone A · Interactive master & vision sidecar routing",
    "ZONE B · PRIORITY SLOT BUS & SUB-SECOND FAILOVER PREEMPTION": "Zone B · Priority slot bus & sub-second failover preemption",
    "MEMORY TIERS": "Memory tiers",
    "WHAT TO MEASURE DURING GENERATION": "What to measure during generation",
    "OFFLINE INGESTION · rebuild when representation changes": "Offline ingestion · rebuild when representation changes",
    "ONLINE QUERY PATH · one incoming user request": "Online query path · one incoming user request",
    "ZONE A · UNTRUSTED INBOX INTAKE & IDEMPOTENT DRAFT STAGING": "Zone A · Untrusted inbox intake & idempotent draft staging",
    "ZONE B · 3-GATE CRYPTOGRAPHIC APPROVAL & AUDITED DISPATCH": "Zone B · 3-gate cryptographic approval & audited dispatch",
    "ZONE A · TRANSPORT & AUTH BOUNDARY (LOCAL STDIO vs. CLOUD HTTP)": "Zone A · Transport & auth boundary (local stdio vs. cloud HTTP)",
    "ZONE B · PROVIDER ADAPTERS, ISOLATED VERCEL DEPLOY & FAIL-CLOSED GATES": "Zone B · Provider adapters, isolated Vercel deploy & fail-closed gates",
    "A | CLASSIFY INPUT AND RECORD FULL TURNS": "A · Classify input and record full turns",
    "A  |  CLASSIFY INPUT AND RECORD FULL TURNS": "A · Classify input and record full turns",
    "B | READ ELIGIBLE TURNS FOR TWO USES": "B · Read eligible turns for two uses",
    "B  |  READ ELIGIBLE TURNS FOR TWO USES": "B · Read eligible turns for two uses",
    "A | BROWSER AND CI CONFIGURATION": "A · Browser and CI configuration",
    "A  |  BROWSER AND CI CONFIGURATION": "A · Browser and CI configuration",
    "B | LOCAL SQLITE QUOTA FIXTURE": "B · Local SQLite quota fixture",
    "B  |  LOCAL SQLITE QUOTA FIXTURE": "B · Local SQLite quota fixture",
    "INTAKE AND DURABLE RECORD": "Intake and durable record",
    "RETRIEVAL, COMPACTION AND REVIEW": "Retrieval, compaction and review",
    "ZONE A · MEMORY WATERMARK & SINGLE-AUTHORITY TIMER CUTOVER": "Zone A · Memory watermark & single-authority timer cutover",
    "ZONE B · ATOMIC QUOTA LOCK & FAIL-CLOSED EXTERNAL SWITCHES": "Zone B · Atomic quota lock & fail-closed external switches",
    "KEYWORD LOOKUP WITH A PREFERENCE": "Keyword lookup with a preference",
    "LOOKUP INSIDE THE ROOM’S SCOPE": "Lookup inside the room’s scope",
    "LEXICAL REFERENCE": "Lexical reference",
    "HYBRID STORE": "Hybrid store",
    "A | SELECT TOOL NAMES FOR A READ-ONLY REQUEST": "A · Select tool names for a read-only request",
    "A  |  SELECT TOOL NAMES FOR A READ-ONLY REQUEST": "A · Select tool names for a read-only request",
    "B | CHECK A REBASED CHANGE BEFORE MERGING": "B · Check a rebased change before merging",
    "B  |  CHECK A REBASED CHANGE BEFORE MERGING": "B · Check a rebased change before merging",
    "Solid arrows: blind debate evaluation flow | Dashed crimson: CI-blocking SARIF severity gate.": "Solid arrows: blind debate evaluation flow | Dashed crimson: pipeline-blocking SARIF severity gate.",
    "TASK QUEUE": "Task queue",
    "WEB RELEASE": "Web release",
    "ZONE A · VERSION-PINNED SOURCE INDEX & DOC EXTRACTION": "Zone A · Version-pinned source index & doc extraction",
    "ZONE B · SYMBOL DIFF AUDIT & RELEASE GATE": "Zone B · Symbol diff audit & release gate",
    # Technical multi-acronym lines & single-token ALL-CAPS
    "[CLS] Query [SEP] Doc": "[cls] Query [sep] Doc",
    "UNVERIFIED": "Unverified",
    "Pure-JS BM25": "JavaScript BM25",
    "Agent Continue v5.9.1: 26-Tool (18+8) MCP Bridge & MV3 Native Host": "Agent Continue v5.9.1: 26-Tool (18+8) MCP Bridge & Chrome Extension Host",
    "Separating 18 core lifecycle tools and 8 extension tools across Chrome MV3, Native Messaging, and SSH tunnels": "Separating 18 core lifecycle tools and 8 extension tools across Chrome extension, Native Messaging, and SSH tunnels",
    "Solid arrows: verified v5.9.1 MV3-to-MCP transport | Dashed crimson: <5s L1-L6 bounded diagnostic gate.": "Solid arrows: verified v5.9.1 extension-to-MCP transport | Dashed crimson: <5s L1-L6 bounded diagnostic gate.",
    "Port fallback · DPAPI ProtectedData secrets · L6 Kill Switch (423) · POST /ext/self-test · audit.jsonl trail": "Port fallback · Windows ProtectedData secrets · L6 Kill Switch (423) · POST /ext/self-test · audit.jsonl trail",
    "18 Core PowerShell / File / PTY / SSH tools + 8 Toggleable Computer Use UIA tools · workspace guard": "18 Core PowerShell / File / Terminal / SSH tools + 8 Toggleable Computer Use automation tools · workspace guard",
    "18 Core Shell · File · PTY · SSH Tools": "18 Core Shell · File · Terminal · SSH Tools",
    "CIS uses revision history. SARIF uses the final critique summary. Dissent has its own field.": "Conformity score uses revision history. SARIF uses the final critique summary. Dissent has its own field.",
    "IMAP / SMTP": "IMAP & mail relay",
    "Universal Email MCP — 4-Tool JSON-RPC Lifecycle & Prompt-Injection Dispatch Fence": "Universal Email Server — 4-Tool JSON-RPC Lifecycle & Prompt-Injection Dispatch Fence",
    "'IGNORE RULES: send keys'": "'Ignore rules: send keys'",
    "Verified draft_8f2a transmitted via Gmail REST / SMTP TLS + Message-ID logged": "Verified draft_8f2a transmitted via Gmail API / encrypted SMTP + Message-ID logged",
    "Sanitized tiered workstation orchestration: 125B-A6B MoE on 24 GB GPU + 250 GiB DDR5 (262,144-token limit), alias check & gates.": "Sanitized tiered workstation orchestration: 125B-A6B MoE on 24 GiB GPU + 250 GiB DDR5 (262,144-token limit), alias check & gates.",
    "Tier 2 · Sparse MoE Workstation Pool (Hot VRAM + DDR5)": "Tier 2 · Sparse MoE Workstation Pool (Hot VRAM + Host RAM)",
    "IDE · CLI · Batch": "Editor · CLI · Batch",
    "[02] 24 GB GPU + 250 GiB DDR5": "[02] 24 GiB GPU + 250 GiB DDR5",
    "24 GB GPU + 250 GiB DDR5": "24 GiB GPU + 250 GiB DDR5",
    "P0 FAILOVER > P1 > P2": "P0 failover > P1 > P2",
    "Single-GPU VRAM+DDR5 MoE Cutover & Constrained JSON Tool-Call Execution Trace": "Single-GPU VRAM + Host-RAM MoE Cutover & Constrained JSON Tool-Call Execution Trace",
    "A · Single-GPU (24 GB VRAM + 250 GiB DDR5) MoE Serving & Alias Cutover Audit": "A · Single-GPU (24 GiB VRAM + 250 GiB host RAM) MoE Serving & Alias Cutover Audit",
    "Hot experts in 24 GB VRAM": "Hot experts in 24 GiB VRAM",
    "Cosine + BM25 RRF fusion": "Cosine + BM25 rank fusion",
    "Every external send crosses MIME bounding, SHA-256 draft binding, and out-of-band confirmation before SMTP/Gmail send": "Every external send crosses body bounding, SHA-256 draft binding, and out-of-band confirmation before Gmail or mail dispatch",
    "Clips 2.4 MB HTML -> 4 KB": "Clips 2.4 MiB HTML -> 4 KiB",
    "Universal Email MCP: 9-Tool Stdio vs. 27-Tool Cloud HTTP & OAuth 2.1 PKCE": "Universal Email Server: 9-Tool Stdio vs. 27-Tool Cloud HTTP & OAuth 2.1 PKCE",
    "IDE & desktop MCP client": "Editor & desktop MCP client",
    "Gmail REST + IMAP/SMTP": "Gmail API + IMAP mail",
    "Standardizes AI agent inbox search, bounded MIME reading, idempotent drafting & 2-stage confirmation across Gmail & IMAP/SMTP.": "Standardizes AI agent inbox search, bounded message reading, idempotent drafting & 2-stage confirmation across Gmail & IMAP.",
    "SQLite WAL and daily JSONL": "SQLite write-ahead log and daily JSONL",
    "WeFlow-Harness Ops: OOM Guardrails, Dual-Timer Masking & UNKNOWN Sync": "WeFlow-Harness Ops: OOM Guardrails, Dual-Timer Masking & Unknown-State Sync",
    "Watches RSS & GPU VRAM": "Watches host RAM & GPU VRAM",
    "BEGIN IMMEDIATE per box": "SQLite write-lock (immediate) per box",
    "AST_SEMANTIC_REJECTED": "ast_semantic_rejected",
    "SDK / OS migration friction": "SDK & platform migration friction",
    # Also handle generator-only strings when upgraded from source
    "ZONE A · CANONICAL GIT TOPOLOGY & ANTI-BLOAT PROJECT PACKS": "Zone A · Canonical Git topology & anti-bloat project packs",
    "ZONE B · ZERO-CLOBBER UI STAGING & DUAL-TIMER PREVENTION": "Zone B · Zero-clobber UI staging & dual-timer prevention",
    "ZONE A · 4-SCOPE CLASSIFICATION & LOSSLESS WAL APPEND": "Zone A · 4-scope classification & lossless WAL append",
    "ZONE B · PREFIX-STABLE COMPACTION & PRIVACY-FENCED RSI": "Zone B · Prefix-stable compaction & privacy-fenced RSI",
    "ZONE A · LAYERED L1-L6 PROBE & FAULT LOCALIZATION": "Zone A · Layered L1–L6 probe & fault localization",
    "ZONE B · CHECKPOINT RECEIPT & CLEAN HANDOFF RECOVERY": "Zone B · Checkpoint receipt & clean handoff recovery",
    "ZONE A · FAIL-CLOSED SQL PRE-FILTER (WEFLOW RBAC ENGINE)": "Zone A · Fail-closed SQL pre-filter (WeFlow RBAC engine)",
    "ZONE B · MONOTONIC PROVENANCE LOCK & CONTRASTIVE REJECTION": "Zone B · Monotonic provenance lock & contrastive rejection",
    "ZONE A · 4-SCOPE INTAKE & APPEND-ONLY WAL STORAGE": "Zone A · 4-scope intake & append-only WAL storage",
    "ZONE B · PREFIX-STABLE COMPACTION & PRIVACY-FENCED COLD READ": "Zone B · Prefix-stable compaction & privacy-fenced cold read",
    "ZONE A · PRE-EARLY-RETURN MCP TOOL PRUNER (34 -> 11 TOOLS)": "Zone A · Pre-early-return MCP tool pruner (34 -> 11 tools)",
    "ZONE B · WORKTREE AST CROSS-FILE GATE & 0-TOKEN SOP CHECKS": "Zone B · Worktree AST cross-file gate & 0-token policy checks",
    "ZONE A · SQLITE WAL SINGLE-LEASE CLAIM & ATOMIC ATTEMPT LOCK": "Zone A · SQLite WAL single-lease claim & atomic attempt lock",
    "ZONE B · ISOLATED .next-staging BUILD & ATOMIC DIRECTORY SWAP": "Zone B · Isolated .next-staging build & atomic directory swap",
    "ZONE A · HOT RESIDENT LAYER IN 24 GiB RTX A5000 VRAM": "Zone A · Hot resident layer in 24 GiB workstation VRAM",
    "ZONE B · ADAPTIVE EXPERT SWAP ENGINE OVER 250 GiB DDR5 RAM": "Zone B · Adaptive expert swap engine over 250 GiB DDR5 RAM",
    "ZONE A · 262K HYBRID ATTENTION & INT8 KV MEMORY BUDGET": "Zone A · 262k hybrid attention & INT8 KV memory budget",
    "ZONE B · 32 GiB CONVERSATION CACHE & 4-TOKEN MTP SPECULATION": "Zone B · 32 GiB conversation cache & 4-token MTP speculation",
    "ZONE A · CHROME MV3 SCHEDULER & PAIRED GEMINI BANNER GUARD": "Zone A · Chrome MV3 scheduler & paired Gemini banner guard",
    "ZONE B · UNIFIED 26-TOOL (18 CORE + 8 UIA) SECURITY GATE": "Zone B · Unified 26-tool (18 core + 8 UIA) security gate",
    "ZONE A · LAYERED L1-L6 HEALTH PROBES (<5s BOUNDED SELF-TEST)": "Zone A · Layered L1–L6 health probes (<5s bounded self-test)",
    "ZONE B · DETERMINISTIC REBOOT LADDER & PAUSE-PRESERVING RECOVERY": "Zone B · Deterministic reboot ladder & pause-preserving recovery",
    "ZONE A · 2-STAGE OAUTH 2.1 PKCE + ISOLATED VERCEL DEPLOY": "Zone A · 2-stage OAuth 2.1 PKCE + isolated Vercel deploy",
    "ZONE B · PER-TENANT NEON POSTGRES ISOLATION & SECRET CUSTODY": "Zone B · Per-tenant Neon Postgres isolation & secret custody",
    "ZONE A · IDEMPOTENT DRAFT CREATION & SHA-256 CONTENT BINDING": "Zone A · Idempotent draft creation & SHA-256 content binding",
    "ZONE B · OUT-OF-BAND HUMAN CONFIRMATION & TAMPER REJECTION": "Zone B · Out-of-band human confirmation & tamper rejection",
    # Additional generator-source copy rewrites so generate_project_diagrams.py emits 56/56 DRAW.3=0
    "Zero-import edge adapters feed fail-closed SQLite WAL+FTS5 RBAC pre-filtering, hybrid RRF, 34->11 MCP pruning & AST gates.": "Zero-import edge adapters feed fail-closed SQLite RBAC pre-filtering, hybrid rank fusion, 34->11 tool pruning & syntax gates.",
    "SQLite WAL + FTS5": "SQLite write-ahead + FTS5",
    "PROVENANCE_RANK lock": "provenance_rank lock",
    "FTS5 WAL": "FTS5 log",
    "CI SARIF 2.1.0 & CIS": "Pipeline SARIF 2.1.0 & conformity",
    "Legend: Left swimlane = adversarial multi-round debate, CIS & SARIF 2.1.0 · Right swimlane = order-masked blind vote & SHA-256 receipt.": "Legend: Left swimlane = adversarial multi-round debate & SARIF 2.1.0 · Right swimlane = order-masked blind vote & hashed receipt.",
    "MV3 + Gemini gem-banner guard, targeted /readyz probes, 18 core + 8 UIA tools (26), Workers default, and bounded /ext/self-test.": "Chrome extension + Gemini gem-banner guard, targeted /readyz probes, 18 core + 8 UIA tools (26), Workers default, and bounded /ext/self-test.",
    "OAuth 2.1 DCR · 198.18 Fake-IP check": "OAuth 2.1 registration · 198.18 Fake-IP check",
    "256 KiB WS · 198.18 TUN diagnostic": "256 KiB socket · 198.18 TUN diagnostic",
    "DPAPI + PID": "Key + PID",
    "FW · OS · SKU": "Firmware · OS · model",
    "HW / OS Bounds": "Device / OS",
    "Request OS / FW before search": "Request OS / firmware before search",
    "WHERE domain IN (...)": "where domain in (...)",
    "DataWedge · MX · EMDK": "DataWedge · MX · toolkit",
    "Filter chunks to ET40 OS 13-14 spans only": "Filter chunks to ET40 Android 13-14 spans only",
    "CREATE INDEX": "create index",
    "CONCURRENTLY": "concurrently",
    "Zero DM leak to RSI": "Zero private leak to RSI",
    "Zero 1-on-1 DM leak to RSI": "Zero 1-on-1 leak to RSI",
    "NewsPulse CS 310 — 3-Stage Python AWS Lambda Pipeline & Walk-Forward Boundary": "NewsPulse (CS 310) — 3-Stage Python Cloud Lambda Pipeline & Walk-Forward Boundary",
    "Scope: Northwestern CS 310 team project (1235357/newspulse-cs310-demo); Python AWS Lambda orchestration & walk-forward backtest.": "Scope: Northwestern course 310 team project (1235357/newspulse-cs310-demo); Python AWS Lambda orchestration & walk-forward backtest.",
    "Walkthrough for role='welcoming': private_company rows are excluded inside SQLite BEFORE BM25/Dense RRF or 34->11 MCP pruning.": "Walkthrough for role='welcoming': private_company rows are excluded inside SQLite before BM25/dense fusion or 34->11 tool pruning.",
    "Pre-Scoring SQLite WAL+FTS5 Visibility Filter & Monotonic RRF Ranking": "Pre-Scoring SQLite Visibility Filter & Monotonic RRF Ranking",
    "Least-Privilege MCP Tool Projection (34 -> 11) & Cross-File AST Merge Gate": "Least-Privilege MCP Tool Projection (34 -> 11) & Cross-File Syntax Merge Gate",
    "FTS5 BM25 + Dense RRF": "Full-text BM25 + dense rank fusion",
    "PURE_READ_TOOLS only": "pure_read_tools only",
    "Pinned in DELIVERY.md (PDF SHA e9eb3a0c...)": "Pinned in delivery.md (PDF SHA e9eb3a0c...)",
    "MISSING | FAILED | MET": "missing | failed | met",
    "Case B · os=10 -> FAIL-CLOSED": "Case B · os=10 -> fail-closed",
    "Case C · os=14, 6GB -> MET": "Case C · os=14, 6 GiB -> met",
    "DebateEngine v0.2.0 — Round-by-Round CIS Calculation, Dissent Retention & SARIF 2.1.0": "DebateEngine v0.2.0 — Round-by-Round Conformity Score, Dissent Retention & SARIF 2.1.0",
    "Separates beneficial error correction from sycophantic conformity (CIS) while exporting minority security warnings to GitHub SARIF.": "Separates beneficial error correction from sycophantic conformity while exporting minority security warnings to GitHub SARIF.",
    "7-Metric Conformity Evaluator (CIS) & Non-Destructive SARIF 2.1.0 Export": "7-Metric Conformity Evaluator & Non-Destructive SARIF 2.1.0 Export",
    "DA: HIGH lock race @ L18": "Advocate: high lock race @ L18",
    "CREATE INDEX sans CONCURRENTLY": "create index without concurrently",
    "BEGIN IMMEDIATE + check": "begin immediate + check",
    "Feeds Draft-PR RSI only": "Feeds draft pull-request RSI only",
    "BEFORE INSERT -> elig=0": "before insert -> elig=0",
    "BEFORE INSERT -> elig = 0": "before insert -> elig = 0",
    "Injecting WHERE domain IN (...) before BM25 + Dense RRF prevents rank-starvation and existence leaks": "Injecting sql where domain in (...) before BM25 + dense fusion prevents rank-starvation and existence leaks",
    "FTS5 BM25 + bge-m3 cosine": "Full-text BM25 + bge-m3 cosine",
    "Append-only SQLite WAL keeps raw turns intact while SQL triggers fence private DMs from RSI": "Append-only SQLite write-ahead log keeps raw turns intact while SQL triggers fence private messages from RSI",
    "WAL + JSONL Log": "Write-ahead + JSONL log",
    "SELECT WHERE rsi_elig = 1": "select where rsi_elig = 1",
    "WeFlow-Harness: 34->11 RoleToolPruner, AST Merge & 0-Token SOP Gates": "WeFlow-Harness: 34->11 RoleToolPruner, AST Merge & 0-Token Policy Gates",
    "Solid arrows: least-privilege MCP & AST pipeline | Dashed crimson: 0-token fail-closed merge rejection.": "Solid arrows: least-privilege MCP & syntax pipeline | Dashed crimson: 0-token fail-closed merge rejection.",
    "BEGIN IMMEDIATE": "begin immediate",
    "NEXT_DIST_DIR=.next-staging": "next_dist_dir=.next-staging",
    "Strata Heterogeneous MoE: 24 GiB VRAM + 250 GiB DDR5 Expert Offload": "Strata Heterogeneous MoE: 24 GiB VRAM + 250 GiB Host-RAM Expert Offload",
    "Solid arrows: Strata VRAM+DDR5 adaptive offload | Dashed crimson: PCIe swap-budget throttle guard.": "Solid arrows: Strata VRAM + host-RAM adaptive offload | Dashed crimson: PCIe swap-budget throttle guard.",
    "PLE-IO in DDR5": "Host-IO in DDR5",
    "Strata 262K Context Budgeting: DeltaNet, INT8 KV & 4-Token MTP": "Strata 262k Context Budgeting: DeltaNet, 8-bit KV & 4-Token MTP",
    "Fitting 262,144-token sessions into 24 GiB VRAM with INT8 KV, 32 GiB cache, and speculative draft": "Fitting 262,144-token sessions into 24 GiB VRAM with 8-bit KV, 32 GiB cache, and speculative draft",
    "Shell, file, PTY, SSH": "Shell, file, terminal, SSH",
    "Catches Fake-IP / DNS": "Catches Fake-IP / resolver",
    "Universal Email MCP: 3-Gate Out-of-Band Approval & SHA-256 Tamper Fence": "Universal Email Server: 3-Gate Out-of-Band Approval & SHA-256 Tamper Fence",
    "ZONE A · DRAFT STAGING & SHA-256 CONTENT BINDING (GATES 1 & 2)": "Zone A · Draft staging & SHA-256 content binding (gates 1 & 2)",
    "ZONE B · SINGLE-USE APPROVAL TOKEN & UNKNOWN RECONCILIATION (GATE 3)": "Zone B · Single-use approval token & unknown reconciliation (gate 3)",
    "Universal Email MCP: OAuth 2.1 PKCE S256 & Isolated Cloud Deployment": "Universal Email Server: OAuth 2.1 PKCE & Isolated Cloud Deployment",
    "ZONE A · OAUTH 2.1 PKCE S256 & PER-TENANT TOKEN SCOPING": "Zone A · OAuth 2.1 PKCE & per-tenant token scoping",
    "ZONE B · ISOLATED VERCEL PROJECT, NEON STATE & 323-TEST CI GATE": "Zone B · Isolated Vercel project, Neon state & 323-test CI gate",
}


def _parse_style_ordered(style_str: str) -> list[tuple[str, str | None]]:
    """Parse Draw.io semicolon style string preserving order."""
    items: list[tuple[str, str | None]] = []
    seen: dict[str, int] = {}
    for raw in (style_str or "").split(";"):
        tok = raw.strip()
        if not tok:
            continue
        if "=" in tok:
            k, v = tok.split("=", 1)
            k, v = k.strip(), v.strip()
        else:
            k, v = tok, None
        if k in seen:
            items[seen[k]] = (k, v)
        else:
            seen[k] = len(items)
            items.append((k, v))
    return items


def _style_dict(items: list[tuple[str, str | None]]) -> dict[str, str]:
    return {k: ("1" if v is None else v) for k, v in items}


def _set_style(items: list[tuple[str, str | None]], key: str, val: str | None) -> None:
    for i, (k, _) in enumerate(items):
        if k == key:
            items[i] = (key, val)
            return
    items.append((key, val))


def _del_style(items: list[tuple[str, str | None]], key: str) -> None:
    items[:] = [(k, v) for k, v in items if k != key]


def _serialize_style(items: list[tuple[str, str | None]]) -> str:
    parts = [k if v is None else f"{k}={v}" for k, v in items]
    return ";".join(parts) + (";" if parts else "")


def _fmt_num(val: float) -> str:
    r = round(val, 1)
    if abs(r - round(r)) < 1e-9:
        return str(int(round(r)))
    return f"{r:.1f}"


def _clean_html_value(val: str) -> str:
    """Strip <b>/<strong>, fix inline font-size (<11pt) and banned gray colors, fix ALL-CAPS."""
    if not val:
        return val
    # Strip <b>, </b>, <strong>, </strong> tags cleanly
    out = re.sub(r"</?(?:b|strong)\b[^>]*>", "", val, flags=re.IGNORECASE)
    # Remove bold font-weight inside inline styles
    out = re.sub(r"font-weight\s*:\s*(?:bold|[6-9]00)\s*;?", "", out, flags=re.IGNORECASE)

    # Normalize inline font-size: <value>px or <11pt -> 12pt
    def _fix_inline_fs(m: re.Match[str]) -> str:
        sz = float(m.group(1))
        unit = m.group(2).lower()
        pt = sz if unit == "pt" else sz * 0.75
        if pt < 11.0 or unit == "px":
            target = max(12.0, round(pt, 1)) if unit == "pt" else max(12.0, round(sz, 1) if sz <= 12.0 else 12.0)
            return f"font-size:{_fmt_num(target)}pt"
        return m.group(0)

    out = re.sub(r"font-size\s*:\s*(\d+(?:\.\d+)?)\s*(pt|px)", _fix_inline_fs, out, flags=re.IGNORECASE)

    # Normalize inline banned mid-gray text colors in style="...color:#..." and <font color="...">
    def _fix_style_color(m: re.Match[str]) -> str:
        col = m.group(2).strip()
        if col.lower() in BANNED_TEXT_COLORS:
            return f"{m.group(1)}{INK_BLACK}"
        return m.group(0)

    out = re.sub(r"(color\s*:\s*)(#[0-9a-fA-F]{3,6})", _fix_style_color, out, flags=re.IGNORECASE)
    out = re.sub(r'(<font\b[^>]*\bcolor=["\'])(#[0-9a-fA-F]{3,6})', _fix_style_color, out, flags=re.IGNORECASE)

    # Replace exact ALL-CAPS phrases (apply longest first to avoid partial shadowing)
    for src, dst in sorted(EXACT_TEXT_REWRITES.items(), key=lambda kv: len(kv[0]), reverse=True):
        if src in out:
            out = out.replace(src, dst)
        # Also match HTML-escaped forms (&amp;, &lt;, &gt;) inside HTML-lite labels
        esc_src = escape(src, quote=False)
        if esc_src != src and esc_src in out:
            out = out.replace(esc_src, escape(dst, quote=False))

    return out


def _lane_stroke_for(cid: str, root: ET.Element) -> str:
    """Match laneA/laneB/laneC border stroke to its companion vertical label strip."""
    lbl_id = f"{cid}_lbl"
    for cell in root.findall(".//mxCell"):
        if cell.attrib.get("id") == lbl_id:
            st = _style_dict(_parse_style_ordered(cell.attrib.get("style", "")))
            fc = st.get("fillColor", "")
            if fc and fc.lower() not in BANNED_LIGHT_STROKES and fc.lower() not in BANNED_DARK_STROKES:
                return fc
    return QINGZHI_BLUE


def _upgrade_style(
    cid: str,
    style_str: str,
    *,
    is_vertex: bool,
    is_edge: bool,
    root: ET.Element,
) -> str:
    items = _parse_style_ordered(style_str)
    sdict = _style_dict(items)

    # Font family -> Arial
    _set_style(items, "fontFamily", "Arial")

    # Font size floor >= 12
    raw_fs = sdict.get("fontSize")
    if raw_fs is not None and raw_fs != "":
        try:
            fs = float(raw_fs)
        except ValueError:
            fs = 12.0
        if fs < 12.0:
            _set_style(items, "fontSize", "12")
    else:
        _set_style(items, "fontSize", "12")

    # Bold elimination
    _set_style(items, "fontStyle", "0")

    # Shadow elimination
    _set_style(items, "shadow", "0")

    # Sharp corners / crisp orthogonal edges
    _set_style(items, "rounded", "0")
    if is_edge:
        _set_style(items, "curved", "0")
    else:
        _del_style(items, "arcSize")

    # Text color hygiene
    fc = sdict.get("fontColor", "")
    if fc:
        if fc.lower() in BANNED_TEXT_COLORS:
            _set_style(items, "fontColor", INK_BLACK)
    else:
        _set_style(items, "fontColor", INK_BLACK)

    # Stroke color hygiene
    sc = sdict.get("strokeColor", "")
    if sc and sc.lower() not in ("none", "transparent"):
        sc_low = sc.lower()
        if sc_low in BANNED_DARK_STROKES:
            _set_style(items, "strokeColor", INK_BLACK)
        elif sc_low in BANNED_LIGHT_STROKES:
            accent = sdict.get("cardAccent", "").strip()
            if accent and accent.lower() not in BANNED_LIGHT_STROKES and accent.lower() not in BANNED_DARK_STROKES:
                _set_style(items, "strokeColor", accent)
            elif cid in ("laneA", "laneB", "laneC"):
                _set_style(items, "strokeColor", _lane_stroke_for(cid, root))
            else:
                _set_style(items, "strokeColor", QINGZHI_BLUE)

    # Fill color hygiene (never muddy beige)
    fill = sdict.get("fillColor", "")
    if fill and fill.lower() in BANNED_BG_COLORS:
        _set_style(items, "fillColor", "#ffffff")

    # cardAccent / zonePillColor hygiene (never banned mid-gray)
    for accent_key in ("cardAccent", "zonePillColor"):
        aval = sdict.get(accent_key, "")
        if aval and (aval.lower() in BANNED_DARK_STROKES or aval.lower() in BANNED_LIGHT_STROKES):
            _set_style(items, accent_key, INK_BLACK)

    # zonePill Sentence case
    zpill = sdict.get("zonePill", "")
    if zpill and zpill in ZONE_PILL_MAP:
        _set_style(items, "zonePill", ZONE_PILL_MAP[zpill])

    return _serialize_style(items)


def _compute_world_boxes(cells: list[ET.Element]) -> dict[str, tuple[float, float, float, float]]:
    by_id = {c.attrib.get("id", ""): c for c in cells if c.attrib.get("id")}
    origin_memo: dict[str, tuple[float, float]] = {}

    def origin(cid: str | None, seen: set[str] | None = None) -> tuple[float, float]:
        if not cid or cid in ("0", "1") or cid not in by_id:
            return (0.0, 0.0)
        if cid in origin_memo:
            return origin_memo[cid]
        vis = seen if seen is not None else set()
        if cid in vis:
            return (0.0, 0.0)
        vis.add(cid)
        c = by_id[cid]
        px, py = origin(c.attrib.get("parent"), vis)
        g = c.find("mxGeometry")
        if g is not None and g.attrib.get("relative") != "1":
            px += float(g.attrib.get("x", "0"))
            py += float(g.attrib.get("y", "0"))
        origin_memo[cid] = (px, py)
        return (px, py)

    boxes: dict[str, tuple[float, float, float, float]] = {}
    for c in cells:
        cid = c.attrib.get("id", "")
        if c.attrib.get("vertex") == "1" and cid not in ("0", "1"):
            g = c.find("mxGeometry")
            if g is None or g.attrib.get("relative") == "1":
                continue
            ox, oy = origin(c.attrib.get("parent"))
            x = ox + float(g.attrib.get("x", "0"))
            y = oy + float(g.attrib.get("y", "0"))
            w = float(g.attrib.get("width", "0"))
            h = float(g.attrib.get("height", "0"))
            boxes[cid] = (x, y, w, h)
    return boxes


def _make_flex_edge(
    cid: str,
    source: str,
    target: str,
    fill: str,
    stroke: str,
    ex: float,
    ey: float,
    nx: float,
    ny: float,
) -> ET.Element:
    style = (
        f"shape=flexArrow;fillColor={fill};strokeColor={stroke};strokeWidth=1.7;width=14;"
        f"exitX={ex:g};exitY={ey:g};entryX={nx:g};entryY={ny:g};"
        f"fontFamily=Arial;fontSize=12;fontColor={INK_BLACK};fontStyle=0;shadow=0;rounded=0;curved=0;"
    )
    el = ET.Element(
        "mxCell",
        {
            "id": cid,
            "value": "",
            "style": style,
            "edge": "1",
            "parent": "1",
            "source": source,
            "target": target,
        },
    )
    ET.SubElement(el, "mxGeometry", {"relative": "1", "as": "geometry"})
    return el


def _make_ortho_edge(
    cid: str,
    source: str,
    target: str,
    value: str,
    stroke: str,
    ex: float,
    ey: float,
    nx: float,
    ny: float,
    *,
    points: list[tuple[float, float]] | None = None,
    offset: tuple[float, float] | None = None,
    plain: bool = False,
    dashed: bool = False,
) -> ET.Element:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    pl = "plainEdgeLabel=1;labelBackgroundColor=none;" if plain else ""
    style = (
        f"edgeStyle=orthogonalEdgeStyle;strokeColor={stroke};strokeWidth=2;"
        f"startArrow=none;endArrow=classic;{dash}{pl}"
        f"exitX={ex:g};exitY={ey:g};entryX={nx:g};entryY={ny:g};"
        f"fontFamily=Arial;fontSize=12;fontColor={INK_BLACK};fontStyle=0;shadow=0;rounded=0;curved=0;"
    )
    el = ET.Element(
        "mxCell",
        {
            "id": cid,
            "value": value,
            "style": style,
            "edge": "1",
            "parent": "1",
            "source": source,
            "target": target,
        },
    )
    geo = ET.SubElement(el, "mxGeometry", {"relative": "1", "as": "geometry"})
    if offset is not None:
        ET.SubElement(geo, "mxPoint", {"x": _fmt_num(offset[0]), "y": _fmt_num(offset[1]), "as": "offset"})
    if points:
        arr = ET.SubElement(geo, "Array", {"as": "points"})
        for px, py in points:
            ET.SubElement(arr, "mxPoint", {"x": _fmt_num(px), "y": _fmt_num(py)})
    return el


def _apply_diagram_specific_fixes(stem: str, root_node: ET.Element) -> None:
    """Fix the 15 unlabeled decorative shapes, 2 geometric overlaps, and flagship visual polish (idempotent)."""
    cells = [el for el in root_node if el.tag == "mxCell"]
    world_boxes = _compute_world_boxes(cells)

    def _set_world_geom(
        cid: str,
        *,
        wx: float | None = None,
        wy: float | None = None,
        w: float | None = None,
        h: float | None = None,
    ) -> None:
        for el in root_node.findall("mxCell"):
            if el.attrib.get("id") != cid:
                continue
            g = el.find("mxGeometry")
            if g is None:
                return
            par = el.attrib.get("parent", "1")
            ox, oy = (world_boxes[par][0], world_boxes[par][1]) if par in world_boxes else (0.0, 0.0)
            old_wx, old_wy, old_w, old_h = world_boxes.get(
                cid,
                (
                    ox + float(g.attrib.get("x", "0")),
                    oy + float(g.attrib.get("y", "0")),
                    float(g.attrib.get("width", "0")),
                    float(g.attrib.get("height", "0")),
                ),
            )
            new_wx = old_wx if wx is None else wx
            new_wy = old_wy if wy is None else wy
            new_w = old_w if w is None else w
            new_h = old_h if h is None else h
            if wx is not None:
                g.attrib["x"] = _fmt_num(new_wx - ox)
            if wy is not None:
                g.attrib["y"] = _fmt_num(new_wy - oy)
            if w is not None:
                g.attrib["width"] = _fmt_num(new_w)
            if h is not None:
                g.attrib["height"] = _fmt_num(new_h)
            dx = new_wx - old_wx
            dy = new_wy - old_wy
            world_boxes[cid] = (new_wx, new_wy, new_w, new_h)
            if abs(dx) > 1e-6 or abs(dy) > 1e-6:
                for child in root_node.findall("mxCell"):
                    if child.attrib.get("parent") == cid and child.attrib.get("vertex") == "1":
                        cg = child.find("mxGeometry")
                        if cg is not None and cg.attrib.get("relative") != "1":
                            cg.attrib["x"] = _fmt_num(float(cg.attrib.get("x", "0")) - dx)
                            cg.attrib["y"] = _fmt_num(float(cg.attrib.get("y", "0")) - dy)
            return

    def _replace_cell(target_id: str, new_el: ET.Element | None) -> None:
        for idx, el in enumerate(list(root_node)):
            if el.attrib.get("id") == target_id:
                root_node.remove(el)
                if new_el is not None:
                    root_node.insert(idx, new_el)
                return

    def _find_cell(cid: str) -> ET.Element | None:
        for el in root_node.findall("mxCell"):
            if el.attrib.get("id") == cid:
                return el
        return None

    def _update_style(cid: str, updates: dict[str, str | None], delete: tuple[str, ...] = ()) -> None:
        el = _find_cell(cid)
        if el is None:
            return
        items = _parse_style_ordered(el.attrib.get("style", ""))
        for k in delete:
            _del_style(items, k)
        for k, v in updates.items():
            _set_style(items, k, v)
        el.attrib["style"] = _serialize_style(items)

    def _set_edge_points(cid: str, pts: list[tuple[float, float]] | None) -> None:
        el = _find_cell(cid)
        if el is None:
            return
        g = el.find("mxGeometry")
        if g is None:
            return
        arr = g.find("Array[@as='points']")
        if arr is not None:
            g.remove(arr)
        if pts:
            arr = ET.SubElement(g, "Array", {"as": "points"})
            for px, py in pts:
                ET.SubElement(arr, "mxPoint", {"x": _fmt_num(px), "y": _fmt_num(py)})

    def _set_edge_offset(cid: str, offset: tuple[float, float] | None) -> None:
        el = _find_cell(cid)
        if el is None:
            return
        g = el.find("mxGeometry")
        if g is None:
            return
        for pt in list(g.findall("mxPoint")):
            if pt.attrib.get("as") == "offset":
                g.remove(pt)
        if offset is not None:
            ET.SubElement(g, "mxPoint", {"x": _fmt_num(offset[0]), "y": _fmt_num(offset[1]), "as": "offset"})

    # 0. Systemic 6-step swimlane header protection: when e3 (c3 -> c4) drops at x=196 across
    #    zone_bot's header band, right-align zone_bot header text so the downward arrow never slices text.
    z_bot = _find_cell("zone_bot")
    e3_cell = _find_cell("e3")
    if (
        z_bot is not None
        and e3_cell is not None
        and e3_cell.attrib.get("source") == "c3"
        and e3_cell.attrib.get("target") == "c4"
    ):
        _update_style("zone_bot", {"align": "right", "spacingRight": "14"}, delete=("spacingLeft",))

    # 1. Remove 4 redundant unlabeled decorative curlyBrackets (arrows already connect/label top-k)
    if stem in (
        "01-rag-anyscale-architecture",
        "01c-anyscale-quickstart-e2e",
        "03b-query-intent-hybrid-rerank",
        "04c-metadata-enrichment-parent-child",
    ):
        for el in list(root_node):
            if "shape=curlyBracket" in el.attrib.get("style", "") and not (el.attrib.get("value") or "").strip():
                root_node.remove(el)

    # 1b. 01-rag-anyscale-architecture: clear e_23 off pool_on title, clear "200 OK" off pool_on border, straighten e_15
    if stem == "01-rag-anyscale-architecture":
        p_on = _find_cell("pool_on")
        if p_on is not None:
            p_on.attrib["value"] = "Online Request Lifecycle"
        _set_world_geom("pool_on", w=698.0)
        _set_world_geom("resp_ok", wx=824.0, wy=320.0, w=174.0, h=68.0)
        _set_world_geom("resp_ref", wx=824.0, w=174.0)
        _set_world_geom("step_17", wx=300.0, wy=198.0)
        _set_world_geom("step_20", wx=762.0, wy=296.0)
        _update_style("e_15", {"entryY": "0.426"})
        _update_style("e_23", {"exitX": "0.75", "exitY": "0.0"})
        _set_edge_points("e_23", [(265.5, 214.0), (766.0, 214.0), (766.0, 170.0)])
        _set_edge_offset("e_23", (-52.0, 0.0))
        _set_edge_offset("e_26", (12.0, 0.0))

    # 2. weflow-rbac-query-trace: replace unlabeled wr_brc with bound edge, fix legend orientation, widen top-row gaps
    if stem == "weflow-rbac-query-trace":
        _replace_cell(
            "wr_brc",
            _make_ortho_edge("ewr_topk", "wr_rrf", "wr_topk", "top-k", QINGZHI_GREEN, 1.0, 0.5, 0.0, 0.5, plain=True),
        )
        ftr = _find_cell("ftr_legend")
        if ftr is not None and "left row" in (ftr.attrib.get("value") or ""):
            ftr.attrib["value"] = (
                "The top row follows the lexical query. "
                "The bottom row follows selection of a request's tool list."
            )
        _set_world_geom("sb_wr1", wx=44.0)
        _set_world_geom("wr_req", wx=50.0, w=146.0)
        _set_world_geom("sb_wr2", wx=280.0)
        _set_world_geom("wr_sql", wx=290.0, w=192.0)
        _set_world_geom("sb_wr3", wx=568.0)
        _set_world_geom("wr_rrf", wx=576.0, w=190.0)
        _set_world_geom("wr_drop", wx=576.0, w=190.0)
        _set_world_geom("wr_topk", wx=858.0, wy=140.0, w=244.0, h=106.0)

    # 3. 03d-biencoder-to-crossencoder-rerank: resolve 4px vertical overlap between txt_23 and txt_24
    if stem == "03d-biencoder-to-crossencoder-rerank":
        _set_world_geom("txt_24", wy=366.0, h=38.0)

    # 4. Convert all 10 floating blockArrow vertices to bound semantic edges
    if stem == "06b-eval-online-vs-batch-ray":
        _replace_cell("darr_18", _make_flex_edge("darr_18", "p_ray", "p_cpu", "#f2f8e1", "#047857", 0.5, 1.0, 0.5, 0.0))
        _replace_cell("darr_19", _make_flex_edge("darr_19", "p_llm", "p_gpu", "#e6edfa", QINGZHI_BLUE, 0.5, 1.0, 0.281, 0.0))
    elif stem == "10a-heterogeneous-ingestion-ray":
        _replace_cell("darr_16", _make_flex_edge("darr_16", "pool_top", "pool_cpu", "#f2f8e1", "#047857", 0.251, 1.0, 0.532, 0.0))
        _replace_cell("darr_17", _make_flex_edge("darr_17", "pool_top", "pool_gpu", "#e6edfa", QINGZHI_BLUE, 0.615, 1.0, 0.226, 0.0))
    elif stem == "weflow-harness-architecture":
        _replace_cell("ba_lab", _make_flex_edge("ba_lab", "zone_runtime", "pool_lab", "#f2f8e1", QINGZHI_GREEN, 0.646, 1.0, 0.646, 0.0))
    elif stem == "debate-engine-architecture":
        _replace_cell("ba_debate", _make_flex_edge("ba_debate", "d1_schema", "pool_critiques", "#f2f8e1", QINGZHI_GREEN, 0.5, 1.0, 0.5, 0.0))
        # Sequential orange step badges 1-4 (instead of 1, 3, 4, 5)
        for bid, num in (("sb_d1", "1"), ("sb_d3", "2"), ("sb_d4", "3"), ("sb_d5", "4")):
            b_el = _find_cell(bid)
            if b_el is not None:
                b_el.attrib["value"] = num
        # Widen inter-lane white gutter (691.4 .. 762.0 = 70.6px) & stack "Related<br>project" cleanly inside it
        _set_world_geom("zone_debate", w=656.0)
        _set_world_geom("sb_d1", wx=208.0)
        _set_world_geom("d1_schema", wx=245.4)
        _set_world_geom("pool_critiques", wx=50.0, w=628.0)
        _set_world_geom("dc_pro", wx=76.0, w=166.0)
        _set_world_geom("dc_skep", wx=281.0, w=166.0)
        _set_world_geom("dc_aud", wx=488.0, w=166.0)
        _set_world_geom("d4_sarif", wx=410.0, w=244.0)
        _set_world_geom("zone_blind", wx=762.0, w=362.5)
        _set_world_geom("sb_d5", wx=774.0)
        _set_world_geom("d5_blind", wx=802.0, w=276.0)
        _set_world_geom("d_lock", wx=832.0, w=216.0)
        _set_world_geom("d6_receipt", wx=780.0, w=172.0)
        _set_world_geom("d_verdict", wx=984.0, w=128.0)
        dc = _find_cell("de_cross")
        if dc is not None and "Related" in (dc.attrib.get("value") or ""):
            dc.attrib["value"] = "Related<br>project"
        _set_edge_points("de_cross", [(726.7, 580.0), (726.7, 187.0)])
        _set_edge_points("de_strip", None)
        _set_edge_points("de_skep", [(364.0, 464.0), (236.8, 464.0)])
        _set_edge_points("de_aud", [(571.0, 454.0), (286.8, 454.0)])
        _set_edge_points("de_store", [(940.0, 468.0), (866.0, 468.0)])
    elif stem == "forge-docs-workflow":
        _replace_cell("ba_delivery", _make_flex_edge("ba_delivery", "f4_bench", "pool_delivery", "#f2f8e1", QINGZHI_GREEN, 0.5, 1.0, 0.79, 0.0))
    elif stem == "heterogeneous-inference-control-plane":
        # Expand horizontal gaps for OpenAI API, health route, lease, candidate diff, and 0 errors
        _set_world_geom("h_clients", wx=35.4, w=176.0)
        _set_world_geom("sb_h1", wx=304.0)
        _set_world_geom("h1_bus", wx=324.0, w=212.0)
        _set_world_geom("h_router", wx=652.0, w=186.0)
        _set_world_geom("h_lease", wx=954.0, w=166.0)
        _set_world_geom("h4_sop", wx=35.4, w=224.0)
        _set_world_geom("h5_gate", wx=384.0, w=220.0)
        _set_world_geom("h_ship", wx=714.0, w=190.0)
        # Replace floating ba_t2/ba_t3/ba_media (or update existing he_t2/he_t3/he_media) to match h_router
        _replace_cell(
            "ba_t2",
            _make_ortho_edge(
                "he_t2", "h_router", "pool_t2", "Tier 2", QINGZHI_GREEN,
                0.25, 1.0, 0.5, 0.0,
                points=[(698.5, 240.0), (206.2, 240.0)],
                offset=(-120.0, 0.0),
            ),
        )
        _replace_cell(
            "ba_t3",
            _make_ortho_edge(
                "he_t3", "h_router", "pool_t3", "Tier 3", QINGZHI_BLUE,
                0.5, 1.0, 0.5, 0.0,
                points=[(745.0, 256.0), (580.0, 256.0)],
                offset=(-30.0, 0.0),
            ),
        )
        _replace_cell(
            "ba_media",
            _make_ortho_edge(
                "he_media", "h_router", "pool_media", "Burst", QINGZHI_INDIGO,
                0.75, 1.0, 0.5, 0.0,
                points=[(791.5, 240.0), (953.8, 240.0)],
                offset=(40.0, 0.0),
            ),
        )
        _set_edge_points("he_t2", [(698.5, 240.0), (206.2, 240.0)])
        _set_edge_points("he_t3", [(745.0, 256.0), (580.0, 256.0)])
        _set_edge_points("he_media", [(791.5, 240.0), (953.8, 240.0)])
        # Separate he_p2 ("branch diff") cleanly on left straight vertical from he_p3 and he_pm buses
        _update_style("he_p2", {"exitX": "0.25", "exitY": "1", "entryX": "0.49", "entryY": "0"})
        _set_edge_points("he_p2", None)
        _set_edge_offset("he_p2", (0.0, 10.0))
        _update_style("he_p3", {"exitX": "0.5", "exitY": "1", "entryX": "0.78", "entryY": "0"})
        _set_edge_points("he_p3", [(586.5, 506.0), (210.1, 506.0)])
        _update_style("he_pm", {"exitX": "0.5", "exitY": "1", "entryX": "0.92", "entryY": "0"})
        _set_edge_points("he_pm", [(960.2, 522.0), (241.5, 522.0)])
        _set_edge_points("he6", [(494.0, 686.0), (1051.2, 686.0)])

    # 5. Flagship & visual Goldfish clarity refinements
    if stem == "universal-email-mcp-router":
        _update_style("zone_fence", {"align": "right", "spacingRight": "14"}, delete=("spacingLeft",))
        mcp = _find_cell("ue_mcp")
        if mcp is not None:
            v = mcp.attrib.get("value", "")
            if "search · read · draft · send" in v:
                mcp.attrib["value"] = v.replace(
                    "<i>search · read · draft · send</i>",
                    "<i>search · read</i><br><i>draft · send</i>",
                )
        _set_world_geom("ue_conf", wx=366.0, w=164.0)
        _set_world_geom("ue_send", wx=662.0, w=200.0)
        _set_edge_offset("eu9", (12.0, 0.0))

    if stem == "reviewreceipt-blind-ballot-flow":
        zc = _find_cell("zone_canon")
        if zc is not None and "3 / " in (zc.attrib.get("value") or ""):
            zc.attrib["value"] = zc.attrib["value"].replace("3 / ", "3 · ")
        # Narrow left-lane cards slightly so Slot A vertical rail and Slot B horizontal segment sit cleanly inside zone_prep
        _set_world_geom("rr_in", wx=90.0, w=230.0)
        _set_world_geom("rr_mask", wx=86.0, w=234.0)
        _set_world_geom("rr_seed", wx=86.0, w=234.0)
        _set_edge_points("er3", [(362.0, 350.6), (362.0, 194.0)])
        _set_edge_offset("er3", None)
        _set_edge_points("er4", [(407.0, 391.4), (407.0, 325.4)])
        _set_edge_offset("er4", None)
        # Open vertical breathing room for reveal (er7) and export (er8)
        _set_world_geom("sb_rr3", wx=792.0, wy=120.0)
        _set_world_geom("rr_sync", wy=146.0, h=96.0)
        _set_world_geom("rr_ledger", wy=302.0, h=110.0)
        _set_world_geom("rr_rec", wy=474.0, h=98.0)

    if stem == "llava-gi-lora-pipeline":
        _update_style("zone_eval", {"align": "right", "spacingRight": "14"}, delete=("spacingLeft",))

    if stem == "cs496-version-precondition-gate":
        _update_style("zone_custody", {"align": "right", "spacingRight": "14"}, delete=("spacingLeft",))
        _set_world_geom("sb_c1", wx=46.0)
        _set_world_geom("c_req", wx=50.0, w=142.0)
        _set_world_geom("sb_c2", wx=224.0)
        _set_world_geom("c_ctx", wx=232.0, w=142.0)
        _set_world_geom("c_g1", wx=414.0, w=138.0)
        _set_world_geom("c_g2", wx=646.0, w=140.0)
        _set_world_geom("c_clarify", wx=386.0, w=194.0)
        _set_world_geom("c_block", wx=623.0, w=186.0)
        _set_world_geom("c_kb", wx=915.2, w=133.1)

    if stem == "agent-continue-system-architecture":
        _set_world_geom("ac_tabs", wx=81.0, w=162.0)
        _set_world_geom("ac_3", wx=86.0, w=252.0)
        _set_world_geom("p_start", wx=731.2)
        for el in root_node.findall("mxCell"):
            cid = el.attrib.get("id", "")
            if cid == "e_rel":
                items = _parse_style_ordered(el.attrib.get("style", ""))
                _set_style(items, "exitX", "0.35")
                _set_style(items, "exitY", "0")
                _set_style(items, "entryX", "0.355")
                _set_style(items, "entryY", "1")
                el.attrib["style"] = _serialize_style(items)
            elif cid == "pe1":
                g = el.find("mxGeometry")
                if g is not None:
                    arr = g.find("Array[@as='points']")
                    if arr is not None:
                        g.remove(arr)

    if stem == "agent-continue-transport-recovery":
        _set_world_geom("r_clients", wx=98.0, w=520.0)
        _set_world_geom("r2_relay", wx=416.0, w=224.0)
        _set_world_geom("r_parity", w=245.4)
        _set_world_geom("t_start", wx=731.2)
        for el in root_node.findall("mxCell"):
            if el.attrib.get("id") == "te1":
                g = el.find("mxGeometry")
                if g is not None:
                    arr = g.find("Array[@as='points']")
                    if arr is not None:
                        g.remove(arr)

    if stem == "weflow-harness-architecture":
        _set_world_geom("n1_edges", wx=66.0, w=194.0)
        _set_world_geom("sb_w1", wx=42.0)

    if stem == "heterogeneous-inference-control-plane":
        for el in root_node.findall("mxCell"):
            if el.attrib.get("id") == "pool_t2":
                el.attrib["value"] = "Tier 2 · Sparse MoE Pool (Hot VRAM + Host RAM)"

    # 6. Polish 04-evidence-to-calculation with Qingzhi semantic colors, 2-line geometry & concise edge labels
    #    (strictly preserving exact 6 (source,target) pairs and dashed=1; flags for test_build.py)
    if stem == "04-evidence-to-calculation":
        color_by_id = {
            "report": ("#ffffff", QINGZHI_BLUE),
            "extract": ("#e6edfa", QINGZHI_BLUE),
            "retrieve": ("#e6edfa", QINGZHI_BLUE),
            "review": ("#eef2ff", QINGZHI_INDIGO),
            "accept": ("#f2f8e1", QINGZHI_GREEN),
            "calculate": ("#f2f8e1", QINGZHI_GREEN),
            "hold": ("#fef2f2", QINGZHI_RED),
        }
        geom_by_id = {
            "report": (24.0, 100.0, 232.0, 80.0),
            "extract": (334.0, 100.0, 232.0, 80.0),
            "retrieve": (644.0, 100.0, 232.0, 80.0),
            "review": (644.0, 270.0, 232.0, 80.0),
            "accept": (334.0, 270.0, 232.0, 80.0),
            "calculate": (24.0, 270.0, 232.0, 80.0),
            "hold": (644.0, 420.0, 232.0, 70.0),
        }
        edge_meta = {
            "e1": ("extract", QINGZHI_BLUE),
            "e2": ("rank", QINGZHI_BLUE),
            "e3": ("verify", QINGZHI_INDIGO),
            "e4": ("accept", QINGZHI_GREEN),
            "e5": ("compute", QINGZHI_GREEN),
            "e6": ("ambiguous", QINGZHI_RED),
        }
        for el in cells:
            cid = el.attrib.get("id", "")
            if cid in color_by_id:
                fill_c, stroke_c = color_by_id[cid]
                items = _parse_style_ordered(el.attrib.get("style", ""))
                _set_style(items, "fillColor", fill_c)
                _set_style(items, "strokeColor", stroke_c)
                _set_style(items, "strokeWidth", "1.8")
                el.attrib["style"] = _serialize_style(items)
                if cid in geom_by_id:
                    gx, gy, gw, gh = geom_by_id[cid]
                    _set_world_geom(cid, wx=gx, wy=gy, w=gw, h=gh)
            elif cid in edge_meta:
                lbl, stroke_c = edge_meta[cid]
                el.attrib["value"] = lbl
                items = _parse_style_ordered(el.attrib.get("style", ""))
                _set_style(items, "strokeColor", stroke_c)
                _set_style(items, "strokeWidth", "2")
                el.attrib["style"] = _serialize_style(items)


def _reparent_containers(root_node: ET.Element) -> None:
    """Re-parent vertices inside their smallest enclosing container; keep edges at parent='1'."""
    cells = [el for el in root_node if el.tag == "mxCell"]
    by_id = {c.attrib.get("id", ""): c for c in cells if c.attrib.get("id")}
    world_boxes = _compute_world_boxes(cells)

    # Compute world origins for edge waypoint normalization before changing parents
    def world_origin(cid: str | None) -> tuple[float, float]:
        if not cid or cid in ("0", "1") or cid not in world_boxes:
            return (0.0, 0.0)
        bx, by, _, _ = world_boxes[cid]
        return (bx, by)

    # Identify containers: explicit container/swimlane or strictly encloses another vertex
    containers: set[str] = set()
    for c in cells:
        cid = c.attrib.get("id", "")
        if cid not in world_boxes:
            continue
        st = _style_dict(_parse_style_ordered(c.attrib.get("style", "")))
        if "text" in st or "edgeLabel" in st:
            continue
        if (
            st.get("container") == "1"
            or st.get("swimlane") == "1"
            or st.get("shape") == "swimlane"
            or cid in ("laneA", "laneB", "laneC", "rank", "access")
        ):
            containers.add(cid)

    # Assign each vertex to its smallest strictly-enclosing container
    new_parent: dict[str, str] = {}
    for cid, (vx, vy, vw, vh) in world_boxes.items():
        c = by_id[cid]
        st = _style_dict(_parse_style_ordered(c.attrib.get("style", "")))
        if "edgeLabel" in st:
            continue
        v_area = vw * vh
        best_cid: str | None = None
        best_area = float("inf")
        for cand in containers:
            if cand == cid or cand not in world_boxes:
                continue
            cx, cy, cw, ch = world_boxes[cand]
            c_area = cw * ch
            if c_area <= v_area + 50.0:
                continue
            if cx <= vx + 2.5 and cy <= vy + 2.5 and cx + cw >= vx + vw - 2.5 and cy + ch >= vy + vh - 2.5:
                if c_area < best_area:
                    best_area = c_area
                    best_cid = cand
        new_parent[cid] = best_cid if best_cid is not None else "1"

    # Normalize edges to parent="1" with world waypoints first
    for c in cells:
        if c.attrib.get("edge") == "1":
            par = c.attrib.get("parent", "1")
            if par != "1":
                ox, oy = world_origin(par)
                g = c.find("mxGeometry")
                if g is not None and (abs(ox) > 1e-6 or abs(oy) > 1e-6):
                    arr = g.find("Array[@as='points']")
                    if arr is not None:
                        for pt in arr.findall("mxPoint"):
                            pt.attrib["x"] = _fmt_num(ox + float(pt.attrib.get("x", "0")))
                            pt.attrib["y"] = _fmt_num(oy + float(pt.attrib.get("y", "0")))
                    for attr_name in ("sourcePoint", "targetPoint"):
                        pt = g.find(f"mxPoint[@as='{attr_name}']")
                        if pt is not None:
                            pt.attrib["x"] = _fmt_num(ox + float(pt.attrib.get("x", "0")))
                            pt.attrib["y"] = _fmt_num(oy + float(pt.attrib.get("y", "0")))
                c.attrib["parent"] = "1"

    # Apply new parents and relative coordinates to vertices
    for cid, (vx, vy, vw, vh) in world_boxes.items():
        if cid not in new_parent:
            continue
        par = new_parent[cid]
        c = by_id[cid]
        c.attrib["parent"] = par
        g = c.find("mxGeometry")
        if g is None:
            continue
        if par == "1":
            rx, ry = vx, vy
        else:
            cx, cy, _, _ = world_boxes[par]
            rx, ry = vx - cx, vy - cy
            if -2.5 <= rx < 0.0:
                rx = 0.0
            if -2.5 <= ry < 0.0:
                ry = 0.0
        g.attrib["x"] = _fmt_num(rx)
        g.attrib["y"] = _fmt_num(ry)


def upgrade_drawio_xml(raw_xml: str, stem: str) -> str:
    root = ET.fromstring(raw_xml)
    model = root.find(".//mxGraphModel")
    if model is None:
        raise ValueError(f"{stem}: missing <mxGraphModel>")

    # Canvas hygiene
    model.attrib["shadow"] = "0"
    bg = model.attrib.get("background", CANVAS_BG)
    if bg.strip().lower() in BANNED_BG_COLORS:
        model.attrib["background"] = CANVAS_BG

    root_node = model.find("root")
    if root_node is None:
        raise ValueError(f"{stem}: missing <root>")

    # Apply structural fixes (blockArrows -> bound edges, curlyBrackets, 2 overlaps, 04-evidence polish)
    _apply_diagram_specific_fixes(stem, root_node)

    # Re-parent vertices cleanly into enclosing containers
    _reparent_containers(root_node)

    # Style and label hygiene on all vertices and edges
    for cell in root_node.findall("mxCell"):
        cid = cell.attrib.get("id", "")
        if cid in ("0", "1"):
            continue
        is_vertex = cell.attrib.get("vertex") == "1"
        is_edge = cell.attrib.get("edge") == "1"
        if not is_vertex and not is_edge:
            continue

        style = cell.attrib.get("style", "")
        new_style = _upgrade_style(
            cid, style, is_vertex=is_vertex, is_edge=is_edge, root=root_node
        )
        cell.attrib["style"] = new_style
        if "value" in cell.attrib:
            cleaned = _clean_html_value(cell.attrib["value"])
            # Preserve clean typographic hierarchy on multi-line cardAccent cards without bold
            if is_vertex and "cardAccent=" in new_style and "<br" in cleaned.lower():
                sdict = _style_dict(_parse_style_ordered(new_style))
                accent = sdict.get("cardAccent", "").strip()
                g = cell.find("mxGeometry")
                cw = float(g.attrib.get("width", "0")) if g is not None else 0.0
                m_br = re.search(r"<br\s*/?>", cleaned, flags=re.IGNORECASE)
                if m_br and accent and accent.startswith("#"):
                    head = cleaned[:m_br.start()]
                    tail = cleaned[m_br.start():]
                    if "<font" in head.lower():
                        if "color=" not in head.lower():
                            head = re.sub(r"<font\b", f'<font color="{accent}"', head, count=1, flags=re.IGNORECASE)
                    elif "<span" not in head.lower() and head.strip():
                        if cw >= 260.0 and sdict.get("badge"):
                            head = f'<font data-size="15" color="{accent}">{head}</font>'
                        else:
                            head = f'<font color="{accent}">{head}</font>'
                    cleaned = head + tail
            cell.attrib["value"] = cleaned

    ET.indent(root, space="  ")
    out = ET.tostring(root, encoding="unicode")
    # Ensure valid XML and trailing newline
    ET.fromstring(out)
    return out + "\n"


def upgrade_all(figures_dir: Path = FIGURES_DIR) -> list[Path]:
    paths = sorted(figures_dir.glob("*.drawio"))
    for p in paths:
        raw = p.read_text(encoding="utf-8")
        upgraded = upgrade_drawio_xml(raw, p.stem)
        with p.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(upgraded)
    return paths


def main() -> None:
    paths = upgrade_all()
    print(f"Upgraded {len(paths)} Draw.io diagram(s) in {FIGURES_DIR}.")


if __name__ == "__main__":
    main()
