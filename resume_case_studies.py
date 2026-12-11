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
        'subtitle': (
            'I designed shared interfaces for customer support, inventory forecasts and product descriptions. '
            'My data audit identified nine repeated product IDs and a restocking rule that needed clarification.'
        ),
        'role': 'Agent Engineer / AI Technical Lead · Wenzhou-Kean University',
        'period': 'August 2026 – Present',
        'metrics': (
            ('3 Workflows', 'Support, inventory, and product content', GREEN),
            ('9 SKUs', 'Repeated identifiers surfaced during the data audit', BLUE),
            ('P50 / P80 / P90', 'Quantiles specified for the planned forecast evaluation', ORANGE),
        ),
        'actions': (
            ('Read the related lead-qualification case', 'wku-overseas-lead-qualification.html', True),
        ),
        'decisions': (
            (
                'Shared interfaces across workflows',
                'I led the technical design of common interfaces for retrieval, inference, and tool calls. Each workflow keeps its own inputs and rules while using the same handoff boundaries.',
                'The design covers support, inventory, and product-content requests.',
            ),
            (
                'Resolve inventory definitions before modeling',
                'The audit identified nine repeated SKU identifiers and an ambiguous replenishment rule. I separated data-cleaning issues from business definitions that the client team needed to clarify.',
                'The audit fed back into the proposed inventory workflow and evaluation plan.',
            ),
            (
                'Evaluate forecasts in chronological order',
                'I specified rolling-origin checks for P50, P80, and P90 forecasts, with explicit treatment of stockouts and promotions.',
                'These are planned evaluation conditions.',
            ),
        ),
        'boundary': 'The client is anonymous. This case documents my requirements, data audit, and design work.',
    },
    {
        'slug': 'wku-overseas-lead-qualification',
        'short_name': 'Overseas Lead Qualification',
        'eyebrow': 'UNIVERSITY–INDUSTRY RESEARCH',
        'title': 'Overseas Lead Qualification System',
        'subtitle': (
            'A company can match the product search even when its buyer or contact details are unclear. '
            'I helped compare five providers and mapped the results to CRM fields so sales staff could trace each lead to its source.'
        ),
        'role': 'Agent Engineer and technical contributor · Wenzhou-Kean University',
        'period': 'August 2026 – Present',
        'metrics': (
            ('5 Providers', 'Compared using a weighted proof-of-concept scorecard', GREEN),
            ('3 Checks', 'Product relevance, buyer identity, and contact verification', BLUE),
            ('Human Review', 'Proposed review step before outreach', ORANGE),
        ),
        'actions': (
            ('Read the related e-commerce agent case', 'wku-ecommerce-agent.html', True),
        ),
        'decisions': (
            (
                'Keep relevance, identity, and verification separate',
                'A result can match the product yet identify an unclear buyer or contain an unverified contact. I helped compare providers using weighted criteria and source-linked examples for those distinct checks.',
                'The proof of concept compares five providers.',
            ),
            (
                'Make sources usable at the handoff',
                'I contributed to the dashboard, CSV templates, and CRM field mapping so a reviewer could trace the reason a lead appeared in the queue.',
                'A founder delivered the stakeholder demonstration.',
            ),
            (
                'Specify the decisions that require review',
                'The proposed workflow covers lead scoring, multilingual content, and request-for-quotation drafting. It places a person at the outreach decision.',
                'The feature descriptions cover the prototype and proposed workflow.',
            ),
        ),
        'boundary': 'The manufacturing client and underlying records are private. This case covers my evaluation and prototype contributions.',
    },
    {
        'slug': 'artisk-agent-product',
        'short_name': 'Artisk Agent Product',
        'eyebrow': 'SOFTWARE ENGINEERING INTERNSHIP',
        'title': 'Artisk AI-Agent Product Project',
        'subtitle': (
            'I helped build four specialist views that share the same case and flag recommendations missing a source. '
            'Our team recorded 41 tests covering the application architecture and citation rules.'
        ),
        'role': 'Engineer Intern · Artisk Inc. · Remote',
        'period': 'June–August 2026',
        'metrics': (
            ('4 Expert Views', 'React and TypeScript views with explicit handoffs', GREEN),
            ('180 Nodes', '571 edges, 21 relation types, and 68 canonical concepts', BLUE),
            ('41 Tests', 'Documented architecture and citation-contract checks', ORANGE),
        ),
        'actions': (
            ('Explore a separate public retrieval prototype', 'financial-rag.html', True),
        ),
        'decisions': (
            (
                'Hand off the same case across expert views',
                'I helped develop four React and TypeScript views that share a case context. Explicit handoffs carry the information a specialist needs into the next view.',
                'This was a contribution to a collaborative product project.',
            ),
            (
                'Represent relationships explicitly',
                'I worked on structured knowledge-graph data with typed relationships and canonical terms. These types make the expected relation and supporting concepts inspectable.',
                'The project snapshot recorded 180 nodes, 571 edges, 21 relation types, and 68 canonical concepts.',
            ),
            (
                'Guard recommendations that lack a source',
                'The citation contract lets the interface detect missing support before using a recommendation in the next part of the workflow.',
                'The repository snapshot recorded 41 architecture and citation-contract checks.',
            ),
        ),
        'boundary': (
            'This was an unpaid, collaborative internship with AI-assisted implementation. The figures document '
            'the project snapshot. The company repository and product data are private.'
        ),
    },
    {
        'slug': 'newspulse-cs310',
        'short_name': 'NewsPulse',
        'eyebrow': 'NORTHWESTERN CS 310 · TEAM PROJECT',
        'title': 'NewsPulse Serverless News-to-Signal Pipeline',
        'subtitle': (
            'Can a news signal beat a rule that always predicts a rise? I built a walk-forward backtest that fits the lag '
            'on past observations and scores both rules on the same later trading dates.'
        ),
        'role': 'Signal/backtest and CLI contributor · Northwestern University',
        'period': 'Fall 2026',
        'metrics': (
            ('3 Operations', 'Sentiment, correlation, and signal in the public educational demo', GREEN),
            ('Walk-forward', 'Fit the backtest only on earlier observations', BLUE),
            ('Always-up', 'Comparison baseline in the team backtest', ORANGE),
        ),
        'actions': (
            ('Open the public educational demo source', 'https://github.com/1235357/newspulse-cs310-demo', True),
            ('Read Engineering Deep-Dive Blog', '../blog-newspulse-cs310.html', False),
        ),
        'decisions': (
            (
                'Respect the time boundary',
                'I implemented the signal and walk-forward backtest in Python. The lag fit uses only earlier observations. '
                'The signal can include news from the decision date and is scored against a later return.',
                'The workflow includes an always-up comparison baseline.',
            ),
            (
                'Make the pipeline runnable in stages',
                'I added a CLI that follows the sentiment, correlation, and signal sequence. I validated the response before using it in the next operation.',
                'Checks cover incomplete cache inputs and ambiguous retry outcomes.',
            ),
            (
                'Show the workflow with a public fixture',
                'The standalone public frontend illustrates the three operations with synthetic data and includes an API mode for a caller-supplied service.',
                'The public demo source can be run independently of the team environment.',
            ),
        ),
        'boundary': 'This is course engineering evidence. The public artifact illustrates the workflow with an educational fixture.',
    },
    {
        'slug': 'browser-rag-evidence-inspector',
        'short_name': 'Browser RAG Evidence Inspector',
        'eyebrow': 'NORTHWESTERN CS 381 · INDIVIDUAL PROJECT',
        'title': 'Browser RAG Evidence Inspector',
        'subtitle': (
            'I changed the browser interface to discard late search results when you switch PDFs or ask another question. '
            'Eight new regression tests passed on the course version.'
        ),
        'role': 'Individual engineering project · Northwestern University',
        'period': 'Fall 2026',
        'metrics': (
            ('3 Modules', 'Status projection, record-pane lifetime, and query-inspection bindings', GREEN),
            ('8 Cases', 'New lifecycle and ownership regression tests', BLUE),
            ('2 Pages', 'Controlled PDF used in the native Windows smoke check', ORANGE),
        ),
        'actions': (
            ('Try the public browser RAG inspector', '../browser-rag/inspector.html', True),
            ('See the larger retrieval project', 'financial-rag.html', False),
        ),
        'decisions': (
            (
                'Make state ownership explicit',
                'I separated status projection, record-pane lifetime, and query-inspection bindings to identify which operation owns the displayed state.',
                'The tests cover a new document or query arriving while earlier work is still pending.',
            ),
            (
                'Discard obsolete results at the view boundary',
                'The view verifies that an asynchronous result still corresponds to the active document and question before applying it.',
                'Eight new lifecycle and ownership cases passed on the course snapshot.',
            ),
            (
                'Exercise the evidence path through the UI',
                'A two-page PDF fixture checked ranked passages, source links, record export, and clearing old evidence when a replacement document loads.',
                'The smoke check ran in the native Windows browser environment.',
            ),
        ),
        'boundary': 'This case describes UI state and regression coverage on the tested snapshot and fixture.',
    },
    {
        'slug': 'qwen-tool-call-controller',
        'short_name': 'Qwen Tool-Call Controller',
        'eyebrow': 'NORTHWESTERN CS 461 · INDIVIDUAL PROJECT',
        'title': 'Qwen2.5-3B Tool-Call Controller',
        'subtitle': (
            'I built a Python controller to validate tool calls and reuse earlier results. '
            'On seven fixed course tasks, the same frozen model passed none with direct prompting and all seven with the controller, '
            'including one expected refusal.'
        ),
        'role': 'Individual model-systems experiment · Northwestern University',
        'period': 'Fall 2026',
        'metrics': (
            ('0 / 7', 'Fixed course tasks passed using direct prompting', GREEN),
            ('7 / 7', 'Same tasks passed with the controller, including an expected refusal', BLUE),
            ('7 / 10', 'Separate exploratory extension with a different task set', ORANGE),
        ),
        'actions': (
            ('Read a separate local inference case', 'heterogeneous-systems.html', True),
        ),
        'decisions': (
            (
                'Keep execution in the controller',
                'The model proposes actions through a strict JSON interface. Python validates arguments, handles execution, and makes typed results available by reference.',
                'The design separates plan generation from execution and state.',
            ),
            (
                'Give the model actionable failures',
                'The controller returns explicit validation errors and guards stopping behavior. It can report an unavailable operation without making up a result.',
                'The fixed suite includes an expected refusal.',
            ),
            (
                'Probe failures beyond syntactic correctness',
                'I ran a second exploratory set to see where valid tool calls still produced semantic errors. Those results exposed limits in the model’s choices even when the requests passed validation.',
                'The controller passed seven of ten exploratory tasks.',
            ),
        ),
        'boundary': 'The results are from bounded course experiments with the frozen checkpoint and the stated task sets.',
    },
    {
        'slug': 'cs496-support-evidence-gate',
        'short_name': 'CS 496 Evidence Gate',
        'eyebrow': 'NORTHWESTERN CS 496 · INDIVIDUAL PROJECT',
        'title': 'Version-Aware Support Evidence Gate',
        'subtitle': (
            'I built a prototype that checks a device and its software version against a guide before drafting support advice. '
            'It asks for missing details and stops when a known requirement fails.'
        ),
        'role': 'Individual evidence-agent prototype · Northwestern University',
        'period': 'Fall 2026',
        'metrics': (
            ('Version', 'Check applicability to the caller’s product and release', GREEN),
            ('Preconditions', 'Check hardware and numeric requirements before inference', BLUE),
            ('Review', 'Route each draft to a person before use', ORANGE),
        ),
        'actions': (
            ('Open the prototype source', 'https://github.com/1235357/cs496-evidence-agent', True),
            ('Read Engineering Deep-Dive Blog', '../blog-cs496-evidence-agent.html', False),
            ('Audit an answer from its evidence receipt', '../blog-cs496-02-audit-the-receipt.html', False),
            ('See the separate Forge × Zebra team practicum', 'zebra-techdocs.html', False),
        ),
        'decisions': (
            (
                'Resolve applicability before drafting',
                'I modeled explicit product and version checks so evidence from one release does not silently become instructions for another.',
                'The caller reviews the product and version context.',
            ),
            (
                'Treat missing and failed prerequisites differently',
                'If a required fact is unknown, the tool asks for clarification. If a known prerequisite fails, the workflow stops before generation.',
                'The same gate covers hardware and numeric conditions.',
            ),
            (
                'Leave the final judgment to a reviewer',
                'When evidence meets the checks, the model can produce a source-grounded draft for review. The reviewer can inspect where the evidence came from and how it applies.',
                'The public artifact demonstrates the individual course prototype.',
            ),
        ),
        'boundary': 'The separate Forge × Zebra practicum page documents the team delivery and its human-reviewed findings.',
    },
    {
        'slug': 'llava-gi',
        'short_name': 'LLaVA-GI',
        'eyebrow': 'WKU STUDENT PARTNERING WITH FACULTY',
        'title': 'Fine-Tuning LLaVA-GI for Medical Visual Question Answering',
        'subtitle': (
            'Our team adapted LLaVA-13B to answer research questions about gastrointestinal images. '
            'I helped prepare the examples and wrote scripts to generate answers for comparison with the Kvasir-VQA references.'
        ),
        'role': 'Research collaborator · Wenzhou-Kean University',
        'period': 'September 2024 – September 2025',
        'metrics': (
            ('LLaVA-13B', 'Base vision-language model', GREEN),
            ('Kvasir-VQA', 'Image, question, and answer examples', BLUE),
            ('LoRA', 'PyTorch-based parameter-efficient fine-tuning', ORANGE),
        ),
        'actions': (
            ('Open the team training code', 'https://github.com/Lareina2441/LLaVA-GI', True),
            ('Read Research Deep-Dive Blog', '../blog-llava-gi.html', False),
            ('Open the team checkpoint', 'https://huggingface.co/Lareina2441/LLaVA-GI', False),
        ),
        'decisions': (
            (
                'Prepare examples with traceable visual inputs',
                'I helped prepare image–question–answer pairs and configure the fine-tuning workflow.',
                'The study used Kvasir-VQA as its task dataset.',
            ),
            (
                'Adapt the baseline and inspect generated answers',
                'The team used LoRA to adapt LLaVA-13B with PyTorch. I contributed inference scripts and comparisons of generated answers using ROUGE-1 recall and CIDEr.',
                'The metrics cover research answer generation under the study setup.',
            ),
            (
                'Credit the public artifacts',
                'A teammate released the public training code and checkpoint under the Lareina2441 account.',
                'Both releases are linked above.',
            ),
        ),
        'boundary': 'This was collaborative, non-clinical visual question-answering research.',
    },
)
