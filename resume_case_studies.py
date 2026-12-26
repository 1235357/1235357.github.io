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
            ('Three workflows', 'Support, inventory, copy', GREEN),
            ('Nine product IDs', 'Checked for duplicates', BLUE),
            ('P50 / P80 / P90', 'Planned forecast evaluation', ORANGE),
        ),
        'actions': (
            ('Lead-qualification case', 'wku-overseas-lead-qualification.html', True),
        ),
        'decisions': (
            (
                'One catalog, three jobs',
                'Support staff can look up an item in the same catalog that planners use to make reorder decisions.',
                'Each workflow has its own set of tools.',
            ),
            (
                'The same product ID twice',
                'A repeated ID can point a reorder rule at the wrong row. I flagged nine repeated IDs and tracked unclear rules separately.',
                'A reviewer can check the product before deciding how much to order.',
            ),
            (
                'When zero sales hide demand',
                'An empty shelf gives the store no way to count the people who would have bought the item.',
                'The planned forecast evaluation flags sold-out days and promotions separately.',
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
                'I scored product fit separately from contact quality.',
                'Ten addresses tell us no more about what a company buys than one address does.',
            ),
            (
                'Check the source',
                'The dashboard and CSV export keep a source link with each record.',
                'A reviewer can check whether the contact still works for the buyer.',
            ),
            (
                'Hold the draft',
                'The prototype can draft a request for a quote in the buyer’s language.',
                'A person checks the recipient and decides whether to send it.',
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
            ('Four views', 'Shared case history in React and TypeScript', GREEN),
            ('180 nodes', '571 edges · 21 relations · 68 concepts', BLUE),
            ('41 team checks', 'App structure and citations', ORANGE),
        ),
        'actions': (
            ('Public retrieval prototype', 'financial-rag.html', True),
        ),
        'decisions': (
            (
                'One answer across four views',
                'Each specialist sees the information recorded at intake.',
                'The next person can ask a follow-up question.',
            ),
            (
                'A path back to the source',
                'The graph connects concepts to the records behind a recommendation.',
                'One snapshot held 180 nodes and 571 links.',
            ),
            (
                'A missing citation',
                'A draft needs a citation ID before the view can display it.',
                'A reviewer still checks whether the source supports the recommendation.',
            ),
        ),
        'boundary': 'I built the four specialist views and modeled the concept graph. My teammates and I wrote 41 checks covering the app’s structure and citation rules. Artisk keeps the source code private.',
    },
    {
        'slug': 'spartina-studio',
        'short_name': 'Spartina Studio',
        'eyebrow': 'INTERACTIVE 3D WEBGL · SPARTINA TECHNOLOGY',
        'title': 'Spartina Studio 3D Phone-Case Customizer',
        'subtitle': 'A shopper can see the camera opening from above. Tilting the case reveals how far the rim rises above the back.',
        'role': 'Frontend & 3D WebGL contributor · Spartina Technology',
        'period': '2026',
        'metrics': (
            ('3D preview', 'Inspect the case from several angles', GREEN),
            ('PRs #97–#99', 'Lighting, camera opening and selection controls', BLUE),
            ('Separate tests', 'Viewer behavior and mold geometry', ORANGE),
        ),
        'actions': (
            ('Open live 3D studio', 'https://studio.spartina.tech/customize', True),
            ('Artisk React/TS handoffs', 'artisk-agent-product.html', False),
        ),
        'decisions_heading': 'What changes when you tilt the case?',
        'decisions': (
            (
                'Seeing the finish',
                'Light moves across the back as the shopper rotates the case. A soft shadow helps show the curve along the edge.',
                'I worked on the lighting and shadow in PR #97.',
            ),
            (
                'Seeing the opening',
                'I worked on the shape around the camera, smooth rotation and the preview shown before artwork loads.',
                'PRs #98 and #99 also covered the selection controls.',
            ),
            (
                'Checking the shape separately',
                'A lighting change can make the rim look taller even if the model is unchanged.',
                'Separate tests check the dimensions of the opening and how the viewer responds.',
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
            ('Three stages', 'Sentiment, correlation, signal', GREEN),
            ('Daily cutoff', 'Training uses earlier dates', BLUE),
            ('Benchmark', 'Always predict a rise', ORANGE),
        ),
        'actions': (
            ('Read Part VI', '../blog-newspulse-cs310.html', True),
            ('Demo source', 'https://github.com/1235357/newspulse-cs310-demo', False),
        ),
        'decisions': (
            (
                'Which headlines count?',
                'The Python backtest trains on earlier dates, scores the decision day’s news and checks the outcome on a later trading day.',
                'The comparison uses the same dates for a forecast that always predicts a rise.',
            ),
            (
                'What if a stage stops halfway?',
                'The command-line tool checks the inputs between sentiment, correlation and signal calculations.',
                'A missing field can reveal an incomplete result before the next stage runs.',
            ),
            (
                'What can run locally?',
                'The browser demo replays synthetic data and can also connect to an API.',
                'The sample works independently of the team’s AWS setup.',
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
            ('Three modules', 'Status, viewer and search', GREEN),
            ('Eight tests', 'File changes and late results', BLUE),
            ('Two-page PDF', 'Windows Chromium check', ORANGE),
        ),
        'actions': (
            ('Browser RAG Inspector', '../browser-rag/inspector.html', True),
            ('Financial RAG Brief', 'financial-rag.html', False),
        ),
        'decisions': (
            (
                'Who can update the screen?',
                'Separate modules track the status message, the open document and the active search.',
                'Each update belongs to one search in one document.',
            ),
            (
                'When should a result disappear?',
                'A reply loses its place on the screen as soon as a new file opens or a newer search starts.',
                'Eight new lifecycle and ownership cases check which results can still appear.',
            ),
            (
                'What did the browser check cover?',
                'A two-page PDF made it easy to see whether a link went to the right passage.',
                'The Windows Chromium check covered search, links, exports and cleanup after reload.',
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
            ('0 / 7', 'Direct prompts', GREEN),
            ('7 / 7', 'Controller, including correct refusals', BLUE),
            ('7 / 10', 'New tasks', ORANGE),
        ),
        'actions': (
            ('Heterogeneous Systems Brief', 'heterogeneous-systems.html', True),
        ),
        'decisions': (
            (
                'Who runs the tool?',
                'Qwen proposes a call in JSON. Python checks the arguments and records the result.',
                'The original seven cases went from zero passes to seven.',
            ),
            (
                'What if the tool is unavailable?',
                'Python refuses the call and reports the failed check.',
                'The original suite counted a correct refusal as a pass.',
            ),
            (
                'What can slip through?',
                'The added tasks asked whether Qwen chose an appropriate tool.',
                'Seven passed. In the other three, the request was well formed but the tool choice was wrong.',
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
            ('Release check', 'Excludes mismatched guides', GREEN),
            ('Three outcomes', 'Ask, stop or proceed', BLUE),
            ('Saved records', 'Local decision log', ORANGE),
        ),
        'actions': (
            ('Read Part V', '../blog-cs496-evidence-agent.html', True),
            ('Audit receipt note', '../blog-cs496-02-audit-the-receipt.html', False),
            ('GitHub', 'https://github.com/1235357/cs496-evidence-agent', False),
            ('Forge × Zebra', 'zebra-techdocs.html', False),
        ),
        'decisions': (
            (
                'Does this fix apply?',
                'The prototype compares the product and software release in the manual with the device details in the request.',
                'The same rule applies to memory requirements.',
            ),
            (
                'When does it ask?',
                'A missing fact leads to a follow-up question. If a known prerequisite fails, the assistant stops.',
                'Those decisions happen before a model call.',
            ),
            (
                'Where did the instruction come from?',
                'The saved record keeps the selected passage with the decision.',
                'A reviewer can inspect it offline without running the model again.',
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
            ('Kvasir-VQA', 'Questions about endoscopy images', BLUE),
            ('PEFT LoRA', 'Rank 128, alpha 256', ORANGE),
        ),
        'actions': (
            ('Read Part VI', '../blog-llava-gi.html', True),
            ('Training code', 'https://github.com/Lareina2441/LLaVA-GI', False),
            ('Checkpoint', 'https://huggingface.co/Lareina2441/LLaVA-GI', False),
        ),
        'decisions': (
            (
                'Which frames repeat?',
                'I paired questions with their images and checked for frames that appeared in both training and validation.',
                'The image ID ties each question to its frame.',
            ),
            (
                'What changed after adaptation?',
                'We compared answers from the original LLaVA-13B model and a version adapted with LoRA.',
                'ROUGE-1 and CIDEr compare the wording against reference answers.',
            ),
            (
                'Where is the implementation?',
                'Lareina2441 hosts the team’s training code on GitHub and the adapter weights on Hugging Face.',
                'The scripts show how the team generated and scored the answers.',
            ),
        ),
        'boundary': 'Two questions about the same image can end up on opposite sides of a train-validation split. At Wenzhou-Kean University, I helped prepare Kvasir-VQA image and question pairs and checked the splits for repeated frames. I also helped run LoRA evaluations on GPUs with limited memory. ROUGE-1 and CIDEr measure agreement with reference text. Clinical accuracy would need a separate assessment. My teammate Lareina2441 hosts the code and checkpoint.',
    },
)
