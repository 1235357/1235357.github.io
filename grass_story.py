"""A sanitized deployment example within the public WeFlow Harness case study."""
from visual_resume import BOOK


CASES = (
    ('lost', 'Unknown', 'r1', 'unknown', 'Still waiting',
     'The gateway has no outcome for r1 yet. Check that same request again before sending another copy.'),
    ('foreign', 'Different ID', 'r2', 'sent', 'Wrong receipt',
     'The gateway recorded a send for r2. Our reply was r1. We still need the receipt for that attempt.'),
    ('matched', 'Same ID', 'r1', 'sent', 'Send recorded',
     'The gateway recorded a send for r1. I’d leave the reply alone. Only the people in the chat can tell me whether they read it.'),
)


def deployment_replay():
    controls = ''.join(
        f'<button type="button" aria-controls="receipt-{key}" aria-pressed="{str(key == "foreign").lower()}">{label}</button>'
        for key, label, *_ in CASES)
    outcomes = ''.join(f"""
      <section class="reading {key}" id="receipt-{key}">
        <div class="stamp"><span>Returned receipt</span><b>{receipt}</b> <code>{status}</code></div>
        <div><h3>{verdict}</h3><p>{meaning}</p></div>
      </section>""" for key, _, receipt, status, verdict, meaning in CASES)
    return f"""
  <section class="grass" id="deployment-replay" tabindex="-1" aria-labelledby="lab-title">
    <div class="lab-head">
      <span>WeFlow Harness · Private deployment</span>
      <h2 id="lab-title">Did my reply go through?</h2>
    </div>
    <p>Imagine sending a reply and seeing the gateway time out. Would sending it again give the group two copies?
    In the Spartina-Technology GitHub organization project deployment with Yingda Yu, Grass R42 pairs an append-only DAG + FTS5 memory ledger and PreparedContext compaction with a unified six-bucket <code>0600</code> asset router, a 3-state local vision circuit breaker (2 failures open a 300 s cooldown), single-retry MCP 404 session recovery, stepped poller backoff (3, 15, 60 s), pre-send paste-readback and <code>healthy != ready</code> guards. Forge R42 tracks revisions in a visual-first console with 80% less text noise and 0 raw internal ports via the same-origin <code>/api/wb/</code> proxy (493 FE + 1,521 BE tests).
    The <a href="https://1235357.github.io/weflow-harness/team.html">Linux replay</a> shows which version the editor approved.</p>
    <div class="receipt-lab">
      <p class="demo-label">Synthetic replay · No live messages</p>
      <p>I built this replay with coding agents. The original reply is <strong>r1</strong>. Which receipt would you trust?</p>
    <div class="receipt-controls" role="group" aria-label="Change the gateway response" hidden>{controls}</div>
    <div class="paper-trail">
      <div class="origin"><span>Original request</span><b>r1</b> <code>timeout</code></div>
      <svg width="80" height="42" viewBox="0 0 80 42" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round">
        <path d="M4 24Q42 10 72 22M59 10L73 22Q68 22 56 30" stroke-width="2.4"/><path d="M11 25Q45 13 71 21"/>
      </svg>
      <div class="outcomes" aria-live="polite" aria-atomic="true">{outcomes}</div>
    </div>
    <p class="tally">1 send attempt <span>·</span> 1 status lookup <span>·</span> 0 retries</p>
    </div>
    <details class="technical-figures" id="reconnect-example">
      <summary>Six messages arrived offline. Who still needs an answer?</summary>
      <p>Two messages say “Ready yet?” One repeats the assistant’s own words.
      The other quotes the assistant and asks for an update. Treat them as copies
      and the editor misses a real question.</p>
      <p>In the replay, one teammate already answered the question about the title cards.
      That leaves <strong>two messages in one brief</strong>. Move that answer to another room.
      Three messages now need attention, yet the editor still gets one case to review.</p>
      <p class="notice-sources">
        <a href="https://1235357.github.io/weflow-harness/reconnect.html">Move the reply to another room ↗</a>
        <a href="https://github.com/1235357/weflow-harness/blob/self-host-v1.3.9/docs/RECONNECT.md">See what survives a restart ↗</a>
      </p>
    </details>
    <details class="technical-figures" id="pickup-example">
      <summary>Why does the old reply still say Thursday?</summary>
      <p>A customer turns up a day early. The agent told them Thursday, but the depot now says Friday.
      Look up the saved reply to see what happened. Ask again with a fresh ID to get the current date. Neither action sends a chat message.</p>
      <p class="notice-sources">
        <a href="https://1235357.github.io/weflow-harness/pickup.html">Compare the two answers ↗</a>
        <a href="https://github.com/1235357/weflow-harness/blob/main/docs/LOCAL-INBOX.md">Run it locally ↗</a>
      </p>
    </details>
    <details class="technical-figures" id="launch-example">
      <summary>Could a running service start again?</summary>
      <p>During a review of the private Grass deployment, a desktop helper showed <code>running</code>.
      Its startup settings pointed to a missing script. We left the service running,
      so we don’t know whether it would have started again.</p>
      <p class="notice-sources">
        <a href="https://github.com/1235357/weflow-harness/blob/main/docs/CASE-RESTART.md">Read the anonymized operations note ↗</a>
      </p>
    </details>
    <details class="technical-figures" id="scheduled-example">
      <summary>How does this compare with a scheduled post?</summary>
      <p>The public example tracks a scheduled post. In a local test, leaving the post ID blank
      flagged the job for review. Supplying the sample ID <code>post-42</code> changed the same
      job to <code>PUBLISHED</code>. The registry saved the ID it received. To verify that the post
      appeared, someone still needs to check the platform.</p>
      <p class="notice-sources">
        <a href="https://github.com/1235357/weflow-harness/blob/bcfd82f5d3bc3f9ac56795f203ea0fdb7eb97845/weflow/distribution/growth_registry.py#L249-L287">See the public registry ↗</a>
      </p>
    </details>
    <p class="notice-sources">
      <a href="https://github.com/1235357/weflow-harness/blob/main/DEPLOY.md">Deploy on Linux ↗</a>
      <a href="https://github.com/1235357/weflow-harness/blob/main/examples/receipt_replay.py">Run the receipt example ↗</a>
      <a href="{BOOK}blog-weflow-05-evidence-and-completion.html">The missing delivery confirmation ↗</a>
      <a href="../grass.excalidraw" download>Editable sketch ↓</a>
      <a href="../index.html#sky-weflow-harness">Return to the agent map ↗</a>
    </p>
  </section>"""
