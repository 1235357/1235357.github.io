"""Public case studies for work named in the one-page resumes."""

GREEN = '#155e4a'
BLUE = '#002fa7'
ORANGE = '#9e3b28'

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
                'Which tools does each team need?',
                'I defined a common way to search the catalog and call tools across all three workflows.',
                'Support can look up an item while inventory planners set their own rules for reordering it.',
            ),
            (
                'Which item should we reorder?',
                'I found nine repeated product IDs. A reorder rule that names only an ID can point to more than one row.',
                'I flagged the duplicates before modeling and tracked unclear reorder rules separately.',
            ),
            (
                'What does zero sales mean?',
                'Imagine a store sells its last unit on Monday. Tuesday shows zero sales. How many customers would have bought one?',
                'The sales log cannot tell us. Even if ten people wanted one, the store had none to sell. My planned forecast evaluation will flag both stockouts and promotions so I can study how each affects sales.',
            ),
        ),
        'boundary': 'As technical lead, I designed a backtest for the 50th, 80th and 90th percentiles. At each forecast date, use only information available then. For the 90th percentile, check how often observed demand falls at or below the forecast. Over many periods, that share should be close to 90%.',
    },
    {
        'slug': 'wku-overseas-lead-qualification',
        'short_name': 'Overseas Lead Qualification',
        'eyebrow': 'UNIVERSITY–INDUSTRY RESEARCH',
        'title': 'Overseas Lead Qualification System',
        'subtitle': 'Imagine two search tools find the same buyer. One lists ten outdated email addresses. The other lists one current address. Which result would you give the sales team?',
        'role': 'Agent Engineer · WKU',
        'period': 'Aug 2026 – Present',
        'metrics': (
            ('5 providers', 'Compared side by side', GREEN),
            ('3 checks', 'Product fit, buyer identity, contact details', BLUE),
            ('Human review', 'Before anyone sends a message', ORANGE),
        ),
        'actions': (
            ('3D product customization', 'spartina-studio.html', True),
        ),
        'decisions_heading': 'What happens to a promising lead with an old email address?',
        'decisions': (
            (
                'Keep the buyer on the list',
                'An expired address tells us little about what a company buys. I scored product fit separately from contact quality.',
                'Adding more addresses cannot improve the product fit score.',
            ),
            (
                'Check the source',
                'A reviewer can open the source behind a lead and check whether the contact still works for that buyer.',
                'The dashboard and CSV export keep the source with the record.',
            ),
            (
                'Hold the draft',
                'The system can draft a request for a quote in the buyer’s language. A reviewer decides whether to send it.',
                'If the address is stale, the team can look for a new contact without losing the buyer.',
            ),
        ),
        'boundary': 'I designed the weighted proof-of-concept scorecard and built the review dashboard, CSV templates and field mappings for the sales team’s customer relationship management system. The project founder demonstrated the workflow to stakeholders.',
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
        'boundary': 'During my software engineering internship at Artisk Inc., I built the four React/TypeScript specialist views that carry structured case state across handoffs, modeled the 180-node / 571-edge concept graph, and wrote 41 architecture and citation checks with the team. Enforcing citation schemas before downstream display adds validation overhead but blocks unsupported recommendations; Artisk retains the private source repository.',
    },
    {
        'slug': 'spartina-studio',
        'short_name': 'Spartina Studio',
        'eyebrow': 'INTERACTIVE 3D WEBGL · SPARTINA TECHNOLOGY',
        'title': 'Spartina Studio 3D Phone-Case Customizer',
        'subtitle': 'Online shoppers inspecting a flat 2D back view of a custom phone case could not judge raised camera-rim lips, curved rigid/TPU edges, or glare across viewing angles before ordering.',
        'role': 'Frontend & 3D WebGL contributor · Spartina Technology',
        'period': '2026',
        'metrics': (
            ('Live 3D PBR', 'Interactive studio at studio.spartina.tech/customize', GREEN),
            ('PRs #97–#99', 'PBR lighting, parametric mold & select hardening', BLUE),
            ('Split Checks', 'Separate viewer vs. mold regressions', ORANGE),
        ),
        'actions': (
            ('Open live 3D studio', 'https://studio.spartina.tech/customize', True),
            ('Artisk React/TS handoffs', 'artisk-agent-product.html', False),
        ),
        'decisions_heading': 'How the 3D customizer makes geometry and finish inspectable',
        'decisions': (
            (
                'PBR lighting and soft contact shadow',
                'Contributed physically based lighting and a soft contact shadow so shoppers can inspect raised camera rims, curved rigid/TPU edges, and surface glare across viewing angles.',
                'Shipped in PR #97 and live at studio.spartina.tech/customize.',
            ),
            (
                'Parametric camera-rim mold and UI resilience',
                'Added parametric empty-case camera-opening mold details, smooth rotation transitions, an editorial empty-card fallback, and hardened selector controls.',
                'Merged across PRs #98 and #99 alongside Yingda Yu and the Spartina Technology team.',
            ),
            (
                'Separate viewer vs. mold regression checks',
                'Separated automated regression checks for interactive viewer behavior from parametric mold geometry so UI or lighting edits cannot silently mask a camera-cutout regression.',
                'Independent viewer and mold assertions verify storefront updates.',
            ),
        ),
        'boundary': 'Collaborating alongside Yingda Yu and the Spartina Technology team on the multi-brand storefront platform, I contributed 3D PBR lighting, soft contact shadows, parametric empty-case camera-opening mold details, smooth rotation transitions, editorial empty-card fallback, select hardening, and separate viewer-vs-mold regression checks across PRs #97, #98, and #99 (live at studio.spartina.tech/customize).',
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
            ('Read Part VI', '../blog-newspulse-cs310.html', True),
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
        'boundary': 'For our Northwestern CS 310 team project, I wrote the Python walk-forward backtest (fitting strictly on prior dates and benchmarking against an always-up baseline to prevent lookahead leakage), built the stage-validated CLI, and published the standalone static demo with synthetic fixtures so anyone can reproduce the pipeline without our team AWS stack.',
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
        'boundary': 'You search one PDF and open another before the results arrive. Which document gets the highlights? In my Northwestern CS 381 project, I gave each document and query an ID so the viewer can discard late results. I separated the status display, record pane and search controls, wrote eight regression tests and ran a smoke check in Chromium on Windows.',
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
                'Who runs the tool?',
                'Qwen proposes a call in JSON. Python checks its arguments and saves a reference to the result.',
                'Fixed suite rose from 0 / 7 to 7 / 7.',
            ),
            (
                'What if the tool is unavailable?',
                'Python rejects unsupported tools and reports which check failed.',
                'The original tests counted a correct refusal as a pass.',
            ),
            (
                'What can slip through?',
                'I added ten tasks to see whether Qwen chose the right tool.',
                'Seven passed. I examined the other three for planning errors.',
            ),
        ),
        'boundary': 'With the Python controller, the system passed all seven original tests. Then I tried ten more tasks. It passed seven. A call can have perfectly valid arguments and still ask the wrong tool to do the job. For this solo CS 461 project at Northwestern, I kept Qwen2.5-3B-Instruct frozen and changed how Python handled its requests.',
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
            ('Read Part V', '../blog-cs496-evidence-agent.html', True),
            ('Audit receipt note', '../blog-cs496-02-audit-the-receipt.html', False),
            ('GitHub', 'https://github.com/1235357/cs496-evidence-agent', False),
            ('Forge × Zebra', 'zebra-techdocs.html', False),
        ),
        'decisions': (
            (
                'Does the fix apply to this release?',
                'The assistant compares the product and release on each support page with the device in the question.',
                'Only matching instructions reach the model.',
            ),
            (
                'When should the assistant ask a question?',
                'Ask for clarification on missing facts. If a known prerequisite fails, halt before generation.',
                'The same rule applies to hardware requirements and numeric limits.',
            ),
            (
                'Where did that instruction come from?',
                'Open the saved record to compare each claim with the passage behind it.',
                'You can check the draft offline without running the model again.',
            ),
        ),
        'boundary': 'A customer asks how to fix a device but leaves out the software version. My assistant asks which version they use. If they give a version that rules out the fix, it stops before drafting instructions. I built this Python prototype for CS 496 independently of the Forge × Zebra team project.',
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
            ('Read Part VI', '../blog-llava-gi.html', True),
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
        'boundary': 'Two questions about the same image can end up on opposite sides of a train-validation split. At Wenzhou-Kean University, I helped prepare Kvasir-VQA image and question pairs and checked the splits for repeated frames. I also helped run LoRA evaluations on GPUs with limited memory. ROUGE-1 and CIDEr measure agreement with reference text. Clinical accuracy would need a separate assessment. My teammate Lareina2441 hosts the code and checkpoint.',
    },
)
