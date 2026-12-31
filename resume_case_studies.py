"""Public case studies for work named in the one-page resumes."""

GREEN = '#155e4a'
BLUE = '#002fa7'
ORANGE = '#9e3b28'

RESUME_CASE_STUDIES = (
    {
        'slug': 'wku-overseas-lead-qualification',
        'short_name': 'Sales Lead Review',
        'eyebrow': 'University–Industry Prototype',
        'title': 'Sales Lead Review',
        'subtitle': 'Imagine two search tools find the same buyer. One lists ten outdated email addresses. The other lists one current address. Which result would you give the sales team?',
        'role': 'Technical contributor · Wenzhou-Kean University',
        'period': '2026',
        'metrics': (
            ('5 providers', 'Compared side by side', GREEN),
            ('3 checks', 'Product fit, buyer identity, contact details', BLUE),
            ('Human review', 'Before anyone sends a message', ORANGE),
        ),
        'actions': (
            ('Follow an agent handoff', 'artisk-agent-product.html', True),
        ),
        'figure': {
            'stem': 'sales-lead-scorecard-decoupling',
            'heading': 'Blended email counts vs. a three-check scorecard',
            'caption': 'Provider A lists ten outdated emails; separating product fit from contact checks keeps the buyer on the shortlist for human review.',
            'requires_file': True,
        },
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
                'Flag stale contacts',
                'An old address stays visible for review.',
                'The reviewer can keep the buyer on the shortlist while checking a better contact.',
            ),
        ),
        'boundary': 'I designed the weighted proof-of-concept scorecard and built the review dashboard, CSV templates and field mappings for the sales team’s customer relationship management system.',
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
        'figure': {
            'stem': 'artisk-shared-intake-citation-gate',
            'heading': 'Shared intake history and concept-graph citation check',
            'caption': 'Four React and TypeScript views share one intake state across 180 graph nodes while blocking uncited draft cards.',
            'requires_file': True,
        },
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
                'The citation guard blocks any draft missing a source ID.',
                'Binding each card to its graph node ID lets specialists inspect the supporting record directly.',
            ),
        ),
        'boundary': 'I built the four specialist views and modeled the concept graph. My teammates and I wrote 41 checks covering the app’s structure and citation rules. Artisk keeps the source code private.',
    },
    {
        'slug': 'spartina-studio',
        'short_name': 'Spartina Studio',
        'eyebrow': 'STUDIO V28 · 3D PBR CUSTOMIZER, MUSEUM & SILENT CINEMA · SPARTINA-TECHNOLOGY GITHUB ORG',
        'title': 'Spartina Studio V28 3D Customizer & Cinema Platform',
        'subtitle': 'Shoppers inspect camera-rim depth, live 2D/3D Avoid Camera Cutout framing, Art-to-Product depth lockscreens, and 48 fps Silent Cinema playback in one browser studio.',
        'role': 'Open-source contributor · Spartina-Technology GitHub organization project',
        'period': '2026',
        'metrics': (
            ('21 models · V28', '3D PBR Customizer + 2D print preflight (81.6 × 167.0 mm, 3 mm wrap, 469 DPI) + Avoid Camera Cutout (100% → 115%, Y 0 → 14%) · 2,417+ tests', GREEN),
            ('20/20 Museum', 'Art-to-Product poetry editions (Dream Among Lotuses, Solitude in Snow) · 4K → BiRefNet depth lockscreen → 3D case → 20-room 38–46 s Museum · trilingual EN/ES/ZH links', BLUE),
            ('3× 65 s+ 48 fps', 'Original IP Silent Comedy cinema · 13/13 16:9 loops (seam_ssim 0.9345–0.9865) · −70.8% jerk (RIFE v4.26) · typed ArtworkAsset union (native_video | still_only)', ORANGE),
            ('My PRs', 'PRs #97, #109–#110, commits in #98–#99 (opened by Yingda Yu), and open PR #170 (not yet merged)', '#7d5612'),
        ),
        'actions': (
            ('Open live Studio V28', 'https://studio.spartina.tech/', True),
            ('Open 3D customizer', 'https://studio.spartina.tech/customize', False),
            ('Artisk React/TS handoffs', 'artisk-agent-product.html', False),
        ),
        'figure': {
            'stem': 'spartina-studio-3d-pbr-verification',
            'heading': 'Separating lighting reflections from camera-rim height',
            'caption': 'Viewer lighting checks across the V28 21-model customizer, Split View, Avoid Camera Cutout (scale 100% → 115%, Y 0 → 14%), and 2D print guide run separately from camera-opening geometry bounds across 2,417+ automated tests.',
            'requires_file': True,
        },
        'secondary_figure': {
            'stem': 'spartina-v26-cinema-curator-gate',
            'heading': '48 fps cinema post engine, 20/20 Virtual Museum and CPU curator QA',
            'caption': 'Built by Yingda Yu and the Spartina Technology team (documented in bilingual Post #19 EN/ZH): 20/20 38–46 s 3-Act Virtual Museum documentaries, 3× 65 s+ 48 fps Original IP Silent Comedy episodes, 13/13 16:9 desktop loops with VAE same-decode seam anchoring (seam_ssim 0.9345–0.9865), Real-CUGAN + optical-flow deflicker + CIE-LAB continuity + Practical-RIFE v4.26 cut guard (17.1×–31.5× faster than RelayVSR, −70.8% flow jerk, 0 teleports on 62.75 s 12-shot Ep03, max_fb_occ 0.0449), and CPU CLIP+DINOv2 face and 5-voice pitch QA.',
            'requires_file': True,
        },
        'decisions_heading': 'What changes across PBR lighting, 2-shard CI, and R26 playback?',
        'decisions': (
            (
                'PBR lighting, shadows & camera rim (PR #97, commits in #98–#99)',
                'Light sweeps across the coastal-kintsugi back as shoppers rotate the 21-model PBR viewer, toggle Avoid Camera Cutout (shifting scale 100% → 115% and Y 0 → 14% while syncing the 2D print guide DPI and 3D render together), or inspect Split View at 81.6 × 167.0 mm / 3 mm wrap / 469 DPI.',
                'My commits contributed Three.js PBR lighting and a soft contact shadow in PR #99 alongside parametric camera-rim mold details, changed the page description in #97 (/llms.txt + GEO/SEO E2E), and hardened selection controls and empty product cards in #98 (PRs #98–#99 were opened by Yingda Yu containing my commits).',
            ),
            (
                'Studio V6 guide & 2-shard serial Playwright CI (PRs #109–#110)',
                'Splitting browser verification into 2 deterministic serial shards keeps WebGL, 2D print preflight, and trilingual (EN/ES/ZH) shared matching-set links reproducible without concurrent GPU contention.',
                'My merged PRs #109–#110 added the Studio V6 guide and 2-shard serial Playwright CI to the team’s 2,417+ automated test workspace.',
            ),
            (
                'R26 Silent Cinema playback state machine (open PR #170, not yet merged) & V28 platform',
                'Yingda Yu and the Spartina Technology team built the V28 storefront, Art-to-Product poetry editions (such as Dream Among Lotuses and Solitude in Snow) flowing from 4K artwork → BiRefNet depth lockscreen → 3D case → 20/20 38–46 s 3-Act Virtual Museum, trilingual (EN/ES/ZH) shared matching-set links, 3× 65 s+ 48 fps Silent Comedy cinema, 210+ 4K originals, 13/13 VAE seam-anchored loops (seam_ssim 0.9345–0.9865), and typed ArtworkAsset union (native_video | still_only).',
                'My open PR #170 (not yet merged or live) proposes a deterministic playback state machine in SilentIpShowcaseSlot.tsx: holding key art and status when unmuted autoplay is rejected, running a single muted fallback, offering explicit retry, and discarding stale async completions on episode switch.',
            ),
        ),
        'boundary': 'Open-source collaborative project under the Spartina-Technology GitHub organization, separate from employment. Yingda Yu and the Spartina Technology team built the V28 storefront, Virtual Museum, and AIGC cinema platform. My verified contributions are PRs #97, #109–#110 (GEO/SEO E2E + /llms.txt, Studio V6 guide + 2-shard serial Playwright CI), commits in #98–#99 (opened by Yingda Yu: CI governance + empty-card fallback, Three.js PBR lighting, contact shadows and camera-rim details), and open PR #170 (not yet merged: R26 silent-cinema playback state machine in SilentIpShowcaseSlot.tsx).',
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
        'figure': {
            'stem': 'newspulse-walkforward-window',
            'heading': 'Expanding walk-forward cutoff vs. lookahead leakage',
            'caption': 'Each fold fits on prior dates (< t) and compares Day t against an always-up baseline while blocking after-close leakage.',
            'requires_file': True,
        },
        'decisions': (
            (
                'Which headlines count?',
                'The backtest fits on earlier news dates, scores one day at a time and checks the outcome on a later trading day.',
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
                'Bundled fixtures run the full pipeline locally without requiring our team’s AWS stack.',
            ),
        ),
        'boundary': 'For our Northwestern CS 310 project, I wrote the Python walk-forward backtest, added checks to the command line and published a demo with sample news. I fit each rule on earlier dates. A full UTC day can still include news that arrived after the New York close.',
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
        'figure': {
            'stem': '07-browser-execution-lifecycle',
            'heading': 'Document and query ID checks across async workers',
            'caption': 'Late worker replies carry their originating document and query IDs so switching PDFs never paints stale highlights.',
            'requires_file': True,
        },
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
        'subtitle': 'I gave Qwen a calculator. Could it work out which calculation the customer needed?',
        'role': 'Individual project · Northwestern',
        'period': 'Fall 2026',
        'metrics': (
            ('0 / 7', 'Direct prompts', GREEN),
            ('7 / 7', 'Controller, including one refusal', BLUE),
            ('7 / 10', 'New tasks', ORANGE),
        ),
        'actions': (
            ('Heterogeneous Systems Brief', 'heterogeneous-systems.html', True),
        ),
        'figure': {
            'stem': 'qwen-controller-handle-vs-order-bug',
            'heading': 'Where the controller stops checking',
            'caption': 'The first seven tasks compare two complete setups. The book example isolates one mistake from the new tasks using made-up prices.',
            'requires_file': True,
        },
        'decisions': (
            (
                'Who runs the tool?',
                'Qwen proposes a call in JSON. Python checks the arguments and records the result.',
                'The original seven cases went from zero passes to seven.',
            ),
            (
                'What if the tool is unavailable?',
                'Python flags an invalid call so Qwen can try again.',
                'On one of the seven tasks, the available tools could not do the calculation. Qwen passed by saying so.',
            ),
            (
                'What can slip through?',
                'I checked the inputs to each step on ten more tasks.',
                'Seven passed. The other three returned incorrect numbers with no tool errors.',
            ),
        ),
        'boundary': 'With the Python controller, the system passed all seven original tests. Then I tried ten more tasks. It passed seven. One calculation charged a per-item cost only once per row. I could see where the calculation went wrong because the controller recorded the inputs to each step. The model weights stayed fixed.',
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
        'figure': {
            'stem': 'cs496-version-precondition-gate',
            'heading': 'Pre-synthesis device, OS and memory gate',
            'caption': 'Missing prerequisites trigger a clarifying question and incompatible builds stop before any model prompt runs.',
            'requires_file': True,
        },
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
        'figure': {
            'stem': 'llava-gi-lora-pipeline',
            'heading': 'Image-grouped splits and LoRA VQA evaluation',
            'caption': 'Grouping questions by endoscopy frame ID keeps duplicate images out of validation during LoRA rank-128 evaluation.',
            'requires_file': True,
        },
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
        'boundary': 'At Wenzhou-Kean University, I prepared Kvasir-VQA image-question pairs, audited train-validation splits for repeated endoscopy frames, and ran memory-bounded LoRA evaluations. ROUGE-1 and CIDEr measure wording overlap against reference captions rather than clinical diagnosis. My teammate Lareina2441 hosts the training code and checkpoint.',
    },
)
