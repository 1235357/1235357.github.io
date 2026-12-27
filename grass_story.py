"""A synthetic, browser-only Grass walkthrough for the portfolio."""
from visual_resume import BOOK, BRUSH_UNDERLINE_SVG, PAPER_BOOT_SCRIPT, masthead


CASES = (
    ('lost', 'Unknown', 'r1', 'unknown', 'Still waiting',
     'The gateway has no outcome for r1 yet. Check that same request again before sending another copy.'),
    ('foreign', 'Different ID', 'r2', 'sent', 'Wrong receipt',
     'The gateway recorded a send for r2. Our reply was r1. We still need the receipt for that attempt.'),
    ('matched', 'Same ID', 'r1', 'sent', 'Send recorded',
     'The gateway recorded a send for r1. I’d leave the reply alone. Only the people in the chat can tell me whether they read it.'),
)


def grass_page():
    controls = ''.join(
        f'<button type="button" aria-controls="receipt-{key}" aria-pressed="{str(key == "foreign").lower()}">{label}</button>'
        for key, label, *_ in CASES)
    outcomes = ''.join(f"""
      <section class="reading {key}" id="receipt-{key}">
        <div class="stamp"><span>Returned receipt</span><b>{receipt}</b> <code>{status}</code></div>
        <div><h3>{verdict}</h3><p>{meaning}</p></div>
      </section>""" for key, _, receipt, status, verdict, meaning in CASES)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light"><meta name="theme-color" content="#fbfaf8">
<title>Grass · Did my reply go through? · Tony Ye</title>
<meta name="description" content="Follow a WeChat agent through a lost connection. Switch between three receipts to see when a second reply could be a mistake.">
{PAPER_BOOT_SCRIPT}
<link rel="stylesheet" href="../paper.css"><link rel="stylesheet" href="../resume.css">
<link rel="stylesheet" href="../grass.css">
<script defer src="../paper-variant.js"></script><script defer src="../grass.js"></script>
</head><body class="folio">
<a class="skip" href="#main-content">Skip to content</a>{masthead('../')}
<main class="wrap grass" id="main-content">
  <div class="case-head">
    <div>
      <p class="edition"><a href="../index.html#sky-grass">← Agent map</a> / Grass <span>Private beta</span></p>
      <h1>Did my reply <em class="brush-accent">go through?{BRUSH_UNDERLINE_SVG}</em></h1>
      <p>I’m building Grass, a WeChat agent that answers questions about a team’s work. When a connection drops mid-reply, a second attempt could put the same message in the chat twice.</p>
    </div>
    <figure class="paper-scene">
      <svg viewBox="0 0 384 190" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M26 29Q104 24 239 27Q252 27 251 41L250 73Q249 84 237 84L75 87L49 103L51 86L25 85Q14 86 15 73L14 42Q13 29 26 29Z" fill="var(--elevated)"/>
        <path d="M134 100L348 96Q363 94 364 111L365 143Q366 155 349 155L340 154L344 174L314 155L134 158Q119 158 120 144L119 115Q119 102 134 100Z" fill="var(--role-v-bg)" stroke="var(--role-v)"/>
        <path d="M15 35Q110 22 235 30M130 158Q212 153 311 156" opacity=".27"/>
        <g stroke="var(--role-e)" transform="translate(303 55) rotate(-10)">
          <path d="M-27 0C-27-34 27-34 27 1C27 32-28 36-27 0ZM-24-11Q-12-32 11-21" fill="var(--role-e-bg)"/>
          <path d="M0-13V1L10 7M-34-16L-43-21M30-22L37-31M1-36L3-44"/>
        </g>
        <path d="M35 126Q50 144 70 126M73 145L92 124M83 125L93 123L91 135" stroke="var(--blue)" stroke-dasharray="4 5"/>
        <g stroke="none" font-size="18" font-weight="550">
          <text x="34" y="62" fill="currentColor">Is the report ready?</text>
          <text x="139" y="134" fill="var(--role-v)">The report is ready.</text>
        </g>
        <path d="M324 129h.5M332 129h.5M340 129h.5" stroke="var(--role-v)"/>
      </svg>
      <figcaption>At timeout · Delivery unknown</figcaption>
    </figure>
  </div>
  <section class="receipt-lab" aria-labelledby="lab-title">
    <div class="lab-head">
      <h2 id="lab-title">One reply, three possible receipts</h2>
      <span>Synthetic replay · No live messages</span>
    </div>
    <p>Grass asked the chat gateway to send <strong>r1</strong>. The request timed out. Change the receipt the gateway returns.</p>
    <div class="receipt-controls" role="group" aria-label="Change the gateway response" hidden>{controls}</div>
    <div class="paper-trail">
      <div class="origin"><span>Original request</span><b>r1</b> <code>timeout</code></div>
      <svg width="80" height="42" viewBox="0 0 80 42" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round">
        <path d="M4 24Q42 10 72 22M59 10L73 22Q68 22 56 30" stroke-width="2.4"/><path d="M11 25Q45 13 71 21"/>
      </svg>
      <div class="outcomes" aria-live="polite" aria-atomic="true">{outcomes}</div>
    </div>
    <p class="tally">1 send attempt <span>·</span> 1 status lookup <span>·</span> 0 retries</p>
  </section>
  <section class="why-grass">
    <div>
      <h2>What I worked on</h2>
      <p>Working with coding agents, I built a way to replay a dropped connection without sending a real chat message. I kept the outgoing request the same and changed one character in the receipt. Both receipts say “sent.” Only one belongs to this reply.</p>
      <p>There’s a second question at the other end of the conversation. When a teammate asks about a report, which project can Grass look up? The chat’s access rules determine which records the agent can use.</p>
    </div>
    <div>
      <h2>Why keep two IDs?</h2>
      <p><strong>Incoming message.</strong> If the same chat hands Grass the same message after a restart, it can find the earlier record. Another chat can use the same number for a different message.</p>
      <p><strong>Outgoing reply.</strong> The request ID follows a specific attempt to send a reply. This example checks the ID. When Grass recovers a real reply, it also checks the chat and the exact text, and rules out a test run.</p>
    </div>
  </section>
  <nav class="grass-next" aria-label="Explore related work">
    <a href="agent-continue.html">← Agent Continue</a>
    <a href="../index.html#sky-grass">Grass on the agent map ↗</a>
    <a href="../grass.excalidraw" download>Editable sketch ↓</a>
    <a href="{BOOK}blog-weflow-05-evidence-and-completion.html">Read the engineering note ↗</a>
    <a href="qwen-tool-call-controller.html">Qwen Tool Controller →</a>
  </nav>
</main></body></html>"""
