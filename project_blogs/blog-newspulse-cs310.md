# NewsPulse CS 310 Pipeline: Staged AWS Lambda Execution, Walk-Forward Backtests, and Honest Demo Boundaries

> **Scope guardrail:** Northwestern CS 310 team project (`1235357/newspulse-cs310-demo`). Author contribution focused on the Python AWS Lambda signal logic, chronological walk-forward backtest, and staged CLI; the standalone web console illustrates all 3 operations with synthetic fixtures and explicit caller-supplied API endpoints.

Financial news sentiment pipelines look deceptively tidy on whiteboards—and fall apart silently under **look-ahead bias** when headlines published after market close leak into same-day evaluation features, or when a single monolithic handler masks partial cache/retry failures across stages. **NewsPulse** separates **Sentiment**, **Correlation**, and **Signal** cleanly across staged contracts and chronological walk-forward rules.

<figure class="kunling-figure" id="newspulse-serverless-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-serverless-pipeline.svg" alt="NewsPulse CS 310 3-operation serverless pipeline contrasting staged Sentiment, Correlation, and Signal handlers backed by walk-forward time boundaries against an always-up baseline and synthetic vs caller API frontend modes" loading="lazy"></div>
<figcaption><strong>Figure 1 — NewsPulse Staged Serverless Pipeline &amp; Walk-Forward Boundary (CS 310).</strong> Separating Sentiment, Correlation, and Signal stages under strict chronological evaluation. <a href="figures/newspulse-serverless-pipeline.svg">Open full-size SVG →</a> · <a href="figures/newspulse-serverless-pipeline.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Stage / Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Upstream CLI Orchestrator** | Python 3-stage CLI (`sentiment -> corr -> signal`) | Validates response payload structure between each Lambda hop | Blindly chaining corrupted/empty cache payloads downstream |
| **2** | **Sentiment Stage** | Operation 1 (news text scoring) | Scores historical headline batch before timestamp cutoff | Unbounded article payloads breaking synchronous response budgets |
| **3** | **Correlation Stage** | Operation 2 (prior-window alignment) | Fits cross-feature statistics strictly on prior observations | Standard in-sample correlations peeking into future returns |
| **4** | **Signal & Walk-Forward Engine** | Operation 3 (Python Lambda signal + backtest) | Excludes same-day news at prediction time vs. always-up baseline | Look-ahead leakage inflating simulated strategy returns |
| **5** | **Synthetic Public Fixture** | Standalone HTML/JS demo (`Synthetic Mode`) | Demonstrates 3-op pipeline reliably with zero cloud secrets | Requiring live team AWS infrastructure to inspect code structure |
| **6** | **Caller-Supplied API Mode** | Opt-in endpoint input (`API Mode`) | Targets caller’s own deployed backend cleanly when configured | Hardcoding private course AWS API Gateway keys in static JS |

## Why Chronological Time Boundaries & Staged Retries Matter

1. **Random train/test splits cheat on time series:** Fitting a sentiment correlation weight across the whole calendar year before testing March prices leaks September regimes backward into March signals.
2. **An "always-up" comparison baseline exposes fake signal edge:** Without comparing against a simple always-up market hold rule on the exact walk-forward window, positive market drift makes useless sentiment weights appear predictive.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · STRICT WALK-FORWARD CUTOFF</p>
<p class="compare-title">Fit strictly on <code>t &lt; target</code>, exclude same-day news, benchmark vs. always-up</p>
<p>Every parameter recalibration uses strictly historical windows, CLI validation guards incomplete cache/retry responses between Sentiment and Signal, and outputs compare transparently against an always-up baseline.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · SHUFFLED IN-SAMPLE BACKTEST</p>
<p class="compare-title">Full-dataset z-scoring &amp; silent swallow on stale cached stages</p>
<p>Normalizing sentiment across the full year leaks future volatility, and ignoring incomplete cache hits lets outdated sentiment scores fire signals against current dates silently.</p>
</div>
</div>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>While modifying the backtest window, a developer normalizes headline sentiment scores using the full 12-month sample mean and standard deviation before calling the Signal stage for Day 45.</p>
<p><strong>Question:</strong> Why does normalizing over all 12 months violate the walk-forward boundary—and why should incomplete Stage 1 cache objects fail CLI schema checks before Stage 3 runs?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: look-ahead leakage &amp; fail-fast stage boundaries</summary>
<p>Full-year mean and variance embed Days 46–365 statistics inside Day 45’s feature value (classic look-ahead leakage). Similarly, letting an incomplete Stage 1 cache proceed silently to Signal blurs missing upstream data with genuine zero-sentiment days instead of halting cleanly at the stage boundary.</p>
</details>

*Explore further:* [NewsPulse Project Brief](projects/newspulse-cs310.html) · [Public Demo Source (`newspulse-cs310-demo`)](https://github.com/1235357/newspulse-cs310-demo) · [Browse All 22 Blogs](blog.html)
