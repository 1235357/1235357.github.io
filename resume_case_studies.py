"""Public case studies for work named in the one-page resumes."""

GREEN = '#1f5b42'
BLUE = '#002fa7'
ORANGE = '#ff6b35'

RESUME_CASE_STUDIES = (
    {
        'slug': 'wku-ecommerce-agent',
        'short_name': 'E-Commerce Agent Platform',
        'eyebrow': 'UNIVERSITY–INDUSTRY RESEARCH',
        'title': 'E-Commerce LLM Agent Platform',
        'subtitle': 'Customer support, inventory planning and product writing share a search service. Each task needs different tools.',
        'role': 'AI Technical Lead · WKU',
        'period': 'Aug 2026 – Present',
        'metrics': (
            ('3 Workflows', 'Support, inventory, copy', GREEN),
            ('9 SKUs', 'Duplicate IDs audited', BLUE),
            ('P50 / P80 / P90', 'Planned forecast evaluation', ORANGE),
        ),
        'actions': (
            ('Lead-qualification case', 'wku-overseas-lead-qualification.html', True),
        ),
        'decisions': (
            (
                'Shared workflow contracts',
                'Standardized retrieval, inference, and tool schemas so three teams keep distinct rules on shared plumbing.',
                'Unified support, inventory, and content flows.',
            ),
            (
                'Audit SKU rules first',
                'Separated duplicate IDs from ambiguous replenishment rules prior to modeling.',
                'Caught 9 repeated SKU IDs pre-training.',
            ),
            (
                'Rolling-origin evaluation',
                'Specified chronological P50/P80/P90 checks with stockout and promo flags to prevent leakage.',
                'Locked planned forecast evaluation rules.',
            ),
        ),
        'boundary': 'I audited the workflow and designed the changes described here. The client remains anonymous.',
    },
    {
        'slug': 'wku-overseas-lead-qualification',
        'short_name': 'Overseas Lead Qualification',
        'eyebrow': 'UNIVERSITY–INDUSTRY RESEARCH',
        'title': 'Overseas Lead Qualification System',
        'subtitle': 'Before contacting a buyer, a reviewer checks whether the company is a match and whether the contact is current.',
        'role': 'Agent Engineer · WKU',
        'period': 'Aug 2026 – Present',
        'metrics': (
            ('5 Providers', 'Weighted proof-of-concept scorecard', GREEN),
            ('3 Checks', 'Fit, identity, contacts', BLUE),
            ('Human Gate', 'Review pre-outreach', ORANGE),
        ),
        'actions': (
            ('E-commerce agent case', 'wku-ecommerce-agent.html', True),
        ),
        'decisions': (
            (
                'Decouple fit & contacts',
                'Scored five search providers separately on product fit, buyer identity, and valid contacts.',
                '5-provider weighted proof-of-concept scorecard.',
            ),
            (
                'Source-linked CRM handoff',
                'Built dashboard views, CSV templates, and CRM mappings tracing every queued lead.',
                'Demoed to stakeholders by project founder.',
            ),
            (
                'Human outreach gate',
                'Placed human sign-off between RFQ drafting and cold outreach.',
                'Covers scoring, multilingual copy, and RFQs.',
            ),
        ),
        'boundary': 'I built the benchmark and prototype. The underlying client records are private.',
    },
    {
        'slug': 'artisk-agent-product',
        'short_name': 'Artisk Agent Product',
        'eyebrow': 'SOFTWARE ENGINEERING INTERNSHIP',
        'title': 'Artisk AI-Agent Product Project',
        'subtitle': 'Four specialists can look at the same case without asking the customer to start over.',
        'role': 'Engineer Intern · Artisk Inc.',
        'period': 'June–Aug 2026',
        'metrics': (
            ('4 Views', 'Shared React/TS handoffs', GREEN),
            ('180 Nodes', '571 edges · 21 relations · 68 concepts', BLUE),
            ('41 Tests', 'Architecture & citation checks', ORANGE),
        ),
        'actions': (
            ('Public retrieval prototype', 'financial-rag.html', True),
        ),
        'decisions': (
            (
                'Continuous case handoffs',
                'Built four React/TypeScript specialist views forwarding structured context payloads between screens.',
                'Eliminated state loss across workflow stages.',
            ),
            (
                'Typed knowledge graph',
                'Modeled canonical concepts and explicit relation edges so recommendations remain inspectable.',
                'Snapshot held 180 nodes and 571 edges.',
            ),
            (
                'Citation guard',
                'Enforced a citation schema blocking unsupported recommendations before downstream use.',
                'Verified by 41 architecture and citation tests.',
            ),
        ),
        'boundary': 'I worked with the team during an unpaid internship and used AI coding tools. The company keeps its source code private.',
    },
    {
        'slug': 'newspulse-cs310',
        'short_name': 'NewsPulse',
        'eyebrow': 'NORTHWESTERN CS 310 · PART VI',
        'title': 'NewsPulse Serverless News-to-Signal Pipeline',
        'subtitle': 'Can news sentiment predict the next market move? Each prediction uses only information available at the time.',
        'role': 'Backtest & CLI contributor · Northwestern',
        'period': 'Fall 2026',
        'metrics': (
            ('3 Stages', 'Sentiment, correlation, signal', GREEN),
            ('Walk-Forward', 'Prior-dates-only fit', BLUE),
            ('Always-Up', 'Directional benchmark baseline', ORANGE),
        ),
        'actions': (
            ('Read part VI', '../blog-newspulse-cs310.html', True),
            ('Demo source', 'https://github.com/1235357/newspulse-cs310-demo', False),
        ),
        'decisions': (
            (
                'Strict temporal cutoff',
                'Implemented the Python walk-forward backtest: fits only on prior dates (< t), scores decision-date UTC news, and evaluates strictly on a later trading day (t + lag).',
                'Measured cleanly against an always-up baseline.',
            ),
            (
                'Stage-validated CLI',
                'Chained sentiment, correlation, and signal calls with schema checks between steps.',
                'Catches incomplete caches and ambiguous retries.',
            ),
            (
                'Standalone fixture demo',
                'Published a static frontend with synthetic fixtures plus live-API support.',
                'Reproducible independently of team AWS stacks.',
            ),
        ),
        'boundary': 'For our CS 310 team project, I wrote the Python backtest, built the command-line interface and created the public demo.',
    },
    {
        'slug': 'browser-rag-evidence-inspector',
        'short_name': 'Browser RAG Evidence Inspector',
        'eyebrow': 'NORTHWESTERN CS 381 · PART I',
        'title': 'Browser RAG Evidence Inspector',
        'subtitle': 'You switch PDFs while a search is running. How can the app keep the old result off the new page?',
        'role': 'Individual project · Northwestern',
        'period': 'Fall 2026',
        'metrics': (
            ('3 Modules', 'Status, pane lifetime, query bindings', GREEN),
            ('8 Cases', 'Ownership regression suite', BLUE),
            ('2-Page PDF', 'Windows browser smoke check', ORANGE),
        ),
        'actions': (
            ('Browser RAG Inspector', '../browser-rag/inspector.html', True),
            ('Financial RAG Brief', 'financial-rag.html', False),
        ),
        'decisions': (
            (
                'Explicit state ownership',
                'Split status projection, record-pane lifetime, and query bindings into three dedicated modules.',
                'Every DOM update binds to one active owner.',
            ),
            (
                'Drop late async replies',
                'Verified active document and query epoch at the view boundary before committing results.',
                'Eight new lifecycle and ownership cases passed.',
            ),
            (
                'Native UI smoke check',
                'Tested a two-page PDF fixture across search, span links, exports, and reload cleanup.',
                'Verified in native Windows Chromium.',
            ),
        ),
        'boundary': 'For CS 381, I refactored how the interface tracks which operation owns a result and wrote regression tests for it.',
    },
    {
        'slug': 'qwen-tool-call-controller',
        'short_name': 'Qwen Tool-Call Controller',
        'eyebrow': 'NORTHWESTERN CS 461 · PART IV',
        'title': 'Qwen2.5-3B Tool-Call Controller',
        'subtitle': 'What happens when a model calls a tool with the wrong arguments? A Python controller checks each request before it runs.',
        'role': 'Individual project · Northwestern',
        'period': 'Fall 2026',
        'metrics': (
            ('0 / 7', 'Direct prompting pass rate', GREEN),
            ('7 / 7', 'Controller pass (+ refusal)', BLUE),
            ('7 / 10', 'Exploratory extension set', ORANGE),
        ),
        'actions': (
            ('Heterogeneous Systems Brief', 'heterogeneous-systems.html', True),
        ),
        'decisions': (
            (
                'Controller owns state',
                'Restricted Qwen to JSON proposals while Python validates args and stores outputs by ref.',
                'Fixed suite rose from 0 / 7 to 7 / 7.',
            ),
            (
                'Actionable error stops',
                'Returned typed validation errors and explicit unsupported-tool stops.',
                'Passed expected refusal cleanly.',
            ),
            (
                'Semantic error probe',
                'Tested 10 extra tasks to catch valid JSON calls picking the wrong tool.',
                '7 / 10 passed; 3 isolated planner limits.',
            ),
        ),
        'boundary': 'I tested tool calls for CS 461 with the weights of Qwen2.5-3B-Instruct held fixed.',
    },
    {
        'slug': 'cs496-support-evidence-gate',
        'short_name': 'CS 496 Evidence Gate',
        'eyebrow': 'NORTHWESTERN CS 496 · PART V',
        'title': 'Version-Aware Support Evidence Gate',
        'subtitle': 'The assistant checks the device, operating system and hardware before suggesting a fix.',
        'role': 'Individual prototype · Northwestern',
        'period': 'Fall 2026',
        'metrics': (
            ('Version Gate', 'Blocks cross-release leakage', GREEN),
            ('3-Valued', 'MISSING / FAILED / MET check', BLUE),
            ('Receipts', 'Immutable local audit trail', ORANGE),
        ),
        'actions': (
            ('Read part V', '../blog-cs496-evidence-agent.html', True),
            ('Audit receipt note', '../blog-cs496-02-audit-the-receipt.html', False),
            ('GitHub', 'https://github.com/1235357/cs496-evidence-agent', False),
            ('Forge × Zebra', 'zebra-techdocs.html', False),
        ),
        'decisions': (
            (
                'Filter version pre-prompt',
                'Checked product and release tags before retrieval chunks enter the prompt.',
                'Blocked cross-version instructions deterministically.',
            ),
            (
                'Split missing vs. failed',
                'Ask for clarification on missing facts. If a known prerequisite fails, halt before generation.',
                'Unified gate for hardware and numeric limits.',
            ),
            (
                'Source-linked receipts',
                'Emitted local inspection bundles binding every draft claim to its verified passage.',
                'Zero silent network or model calls on inspect.',
            ),
        ),
        'boundary': 'I built this prototype independently for CS 496. The Forge × Zebra practicum was a separate team project.',
    },
    {
        'slug': 'llava-gi',
        'short_name': 'LLaVA-GI',
        'eyebrow': 'WKU RESEARCH · PART VI',
        'title': 'Fine-Tuning LLaVA-GI for Medical VQA',
        'subtitle': 'Our team adapted LLaVA to answer questions about endoscopy images, then checked how we split and scored the examples.',
        'role': 'Research collaborator · WKU',
        'period': 'Sept 2024 – Sept 2025',
        'metrics': (
            ('LLaVA-13B', 'CLIP ViT-L/14 + Vicuna-13B', GREEN),
            ('Kvasir-VQA', 'GI visual QA benchmark', BLUE),
            ('PEFT LoRA', 'r=128, α=256 on small GPUs', ORANGE),
        ),
        'actions': (
            ('Read part VI', '../blog-llava-gi.html', True),
            ('Training code', 'https://github.com/Lareina2441/LLaVA-GI', False),
            ('Checkpoint', 'https://huggingface.co/Lareina2441/LLaVA-GI', False),
        ),
        'decisions': (
            (
                'Audit image split overlap',
                'Prepared image–QA pairs and checked train/val splits for duplicate clinical frames.',
                'Traceable Kvasir-VQA evaluation inputs.',
            ),
            (
                'Memory-bounded LoRA eval',
                'Adapted LLaVA-13B with PyTorch PEFT LoRA and compared baseline vs. adapted outputs via ROUGE-1 and CIDEr.',
                'Reproducible inference and metric scripts.',
            ),
            (
                'Public team release',
                'Published training code and LoRA weights under teammate account Lareina2441.',
                'Open GitHub repo and Hugging Face checkpoint.',
            ),
        ),
        'boundary': 'We conducted this non-clinical study together at WKU. My teammate Lareina2441 hosts the public materials.',
    },
)
