"""Short project introductions and diagram captions, keyed by public résumé slug."""
from html import escape
import re


# Title, responsibility, what is visible in the drawing.
CASES = {
    'agent-continue': (
        'Following a command from browser to Linux',
        '',
        'Windows rejects the browser’s key before it sends anything to Linux. The first place to look is the pairing on Windows.'),
    'artisk-agent-product': (
        'One case history for four specialists',
        'Customers can pick up where they left off when a new specialist takes over. I built four React views at Artisk that share the same case history.',
        'Each specialist sees the same case through a different view. My teammates and I wrote 41 checks for the app’s structure and citations.'),
    'browser-rag-evidence-inspector': (
        'Keeping search highlights on the right PDF',
        'I gave each document and search its own ID. When a slow result arrives, the viewer checks both IDs before it highlights a passage.',
        'A reader switches to file B while the search in A is still running. The old result arrives too late to change the screen.'),
    'cs496-support-evidence-gate': (
        'Checking a device before suggesting a fix',
        'For my CS 496 project I built a Python assistant that checks the device and software version before it drafts instructions.',
        'If the version is missing, the assistant asks for it. If the guide covers a different version, the assistant stops.'),
    'debate-engine': (
        'Does the order of two answers change a review?',
        'JerryshuaiwuDong and I built DebateEngine to track which suggestions survived a revision. I built ReviewReceipt to see whether a reviewer would choose the same answer twice.',
        'The reviewer sees the answers in both orders, with the authors hidden. I match each vote to the original answer before comparing them.'),
    'financial-rag': (
        'Finding the number behind a financial answer',
        '',
        'In this sample report, both years share a row. The column heading tells us which number to use.'),
    'heterogeneous-systems': (
        'Running a large model on a 24 GB graphics card',
        'Yingda Yu and I built a local service for AI models. I worked out which parts of the model to keep on the graphics card and which to store in system memory.',
        'Keeping rarely used parts in system memory leaves more room on the GPU for the current conversation.'),
    'llava-gi': (
        'Finding repeated images in a medical dataset',
        'At Wenzhou-Kean University, I helped prepare endoscopy images and questions for LLaVA-GI. I checked whether images appeared in both training and validation.',
        'A new question can reuse a familiar frame. Splitting the data by question alone can hide that overlap.'),
    'newspulse-cs310': (
        'Testing a forecast with yesterday’s news',
        'I wrote the backtest for our NewsPulse team. It uses past headlines to predict the next market move and compares the result with always predicting a rise.',
        'At each cutoff the model sees only earlier data. I move the cutoff forward one trading day at a time.'),
    'osef-video-evidence': (
        'OSEF finds the video clips behind an action plan',
        'I studied how to combine overlapping clips into action sequences and tested how a reviewer’s choice of start and end times affects the score.',
        'The prediction stays put. Moving the reference interval changes how much of the predicted clip counts as a match.'),
    'qwen-tool-call-controller': (
        'Helping Qwen choose and call a tool',
        'I wrote a Python controller that checks a tool request before it runs. I kept the model fixed so I could see what the extra checks changed.',
        'With the controller, Qwen passed all seven original tests and seven of ten new ones. Even a well-formed request can name the wrong tool.'),
    'weflow-harness': (
        'Who can see a private chat in WeFlow?',
        '',
        'With access to the packaging chat, the assistant sees Thursday’s proposed shipping date. The training message stays private.'),
    'wku-ecommerce-agent': (
        'Planning stock for unusually busy days',
        'I designed a way to test inventory forecasts against past demand. Each forecast uses the information a planner would have had that day.',
        'A well-calibrated 90th percentile forecast should cover demand about nine times in ten. The dots illustrate that target.'),
    'wku-overseas-lead-qualification': (
        'Which sales leads deserve a second look?',
        'I designed a prototype scorecard and built a dashboard to compare leads from five data providers. Reviewers can check the buyer and the contact details before reaching out.',
        'A good product match can come with an outdated email address. The scorecard keeps those checks separate.'),
    'zebra-techdocs': (
        'Finding the right Zebra guide for a scanner',
        '',
        'The newer guide lists a text recognition setting. I used this kind of version mismatch as the starting point for a separate CS 496 prototype.'),
}


def revise(text, slug, work):
    title, role, caption = CASES[slug]
    title, role, caption = map(escape, (title, role or work.role, caption))
    if work:
        # Identify the project even when the title leads with a specific question.
        text = re.sub(r'<p class="brief-breadcrumb">.*?</p>',
                      lambda _:f'<p class="brief-breadcrumb"><a href="../index.html#{work.key}">{work.title}</a> / {work.subject}</p>',
                      text, count=1, flags=re.S)
    text = re.sub(r'<title>.*?</title>', f'<title>{title} · Zhentong Ye</title>', text, count=1)
    text = re.sub(r'(<h1[^>]*>).*?</h1>', lambda m: m[1]+title+'</h1>', text, count=1, flags=re.S)
    text = re.sub(r'<p class="(?:hero-intro|case-path-link)">.*?</p>', '', text, flags=re.S)
    text = re.sub(r'(<p class="course-bridge showcase-boundary">).*?</p>',
                  lambda m:m[1]+role+'</p>', text, count=1, flags=re.S)
    text = text.replace('Practicum contributor (Forge) &amp; author (CS 496)', 'Northwestern Forge contributor · CS 496 prototype author')
    text = text.replace('Builder · Zhentong Ye','Independent project')
    if not work:
        if slug in {'artisk-agent-product','qwen-tool-call-controller','wku-ecommerce-agent','wku-overseas-lead-qualification'}:
            # Cross-project links belong below the work, not on the main button.
            link = re.search(r'<div class="hero-actions">(.*?)</div>',text,re.S)
            if link:
                dest = re.search('href="([^"]+)"',link[1])[1]
                label = {
                    'artisk-agent-product': 'Related project · Search a financial report',
                    'qwen-tool-call-controller': 'Related project · Running a large model locally',
                    'wku-ecommerce-agent': 'Related project · Checking sales leads',
                    'wku-overseas-lead-qualification': 'Related project · Forecasting inventory',
                }[slug]
                text = text.replace(link[0], '').replace('<a class="return"',
                    f'<a class="related-case" href="{dest}">{label} →</a><a class="return"',1)
        def more_links(m):
            actions = re.findall('<a .*?</a>', m[1], re.S)
            if not actions:
                return m[0]
            if slug == 'heterogeneous-systems':
                actions.insert(0,'<a href="../blog-strata-01-moe-offload.html">Where the model fits →</a>')
            if slug == 'osef-video-evidence':
                actions.sort(key=lambda a:'arxiv.org/abs/2607.29401v3' not in a)
            first = re.sub(r' class="primary-link"', '', actions.pop(0))
            first = first.replace('<a ', '<a class="primary-link" ', 1)
            first = re.sub('Read Part [IVX]+', 'Read my notes', first)
            extra = '<details><summary>More links</summary><div>'+''.join(actions)+'</div></details>' if actions else ''
            return '<div class="hero-actions">'+first+extra+'</div>'
        text = re.sub(r'<div class="hero-actions">(.*?)</div>',more_links,text,count=1,flags=re.S)
    # Show every observation and the denominator without horizontal scrolling.
    compact = ''
    if slug in {'qwen-tool-call-controller', 'wku-ecommerce-agent'}:
        tests = slug == 'qwen-tool-call-controller'
        samples = [('Direct prompt', 0, 7), ('With controller', 7, 7), ('New tasks', 7, 10)] if tests else [
            ('Demand within forecast', 9, 10)]
        label = 'Tests passed' if tests else 'Illustrative target'
        compact = f'<div class="phone-score"><strong>{label}</strong>'
        for stage, passed, total in samples:
            marks = ''.join('<i class="ok"></i>' if i < passed else '<i></i>' for i in range(total))
            compact += (f'<div><span>{stage}</span><b>{passed} / {total}</b></div>'
                        f'<div class="dots" aria-hidden="true">{marks}</div>')
        compact += '<small>' + ('A cross marks a failed test.' if tests else
                                'The cross marks a day when demand exceeds the forecast.') + '</small></div>'
    drawing = f'''<figure class="sketch">
    <div class="sketch-scroll" role="region" aria-label="Project drawing" tabindex="0">
      <a href="../{slug}.svg" aria-label="Open the full drawing"><img src="../{slug}.svg" alt="{caption}"></a>
    </div>
    {compact}
    <figcaption>{caption} <a download href="../{slug}.excalidraw">Edit in Excalidraw ↓</a></figcaption>
    </figure>'''
    text = re.sub(r'<nav class="case-reading-nav".*?</nav>',lambda _:drawing,text,count=1,flags=re.S)
    text = re.sub(r'<section class="gz-stats" id="project-summary"[^>]*>|<section id="project-summary" class="gz-stats"[^>]*>',
                  lambda m:'<details class="background"><summary>How it works</summary>'+m[0],text,count=1)
    if '<details class="background">' not in text:
        raise ValueError('Missing overview for '+slug)
    return re.sub(r'(?=<nav class="pair"|<a class="related-case"|<a class="return")','</details>',text,count=1)
