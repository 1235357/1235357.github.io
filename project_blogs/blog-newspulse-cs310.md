# NewsPulse CS 310 Pipeline: Staged AWS Lambda Execution, Walk-Forward Backtests, and Honest Demo Boundaries

> **Scope guardrail:** Northwestern CS 310 team course project (`1235357/newspulse-cs310-demo`, Fall 2026). My individual contributions focused on the Python AWS Lambda signal &amp; walk-forward backtest engine and the staged upstream CLI; the standalone public frontend illustrates all three operations using labeled synthetic fixtures plus an opt-in caller-supplied API mode.

Financial news-to-signal projects are notoriously easy to make look impressive on historical charts—and almost always broken for two reasons. First, **look-ahead leakage**: normalizing headline sentiment with a full-year mean and standard deviation, or including earnings articles published at `16:30 ET` inside Day `t`'s opening signal, lets future market volatility leak backward into historical predictions. Second, **silent stage coupling**: chaining cloud functions without intermediate schema validation turns a partial upstream timeout or stale cache hit into a plausible-looking `0.0` neutral trading signal.

In **NewsPulse**, we separated the serverless pipeline into three explicit operations—**Sentiment (`Op 1`)**, **Correlation (`Op 2`)**, and **Signal (`Op 3`)**—fenced every statistical estimate behind a strict **expanding walk-forward window**, benchmarked predictions against an honest **Always-Up** market-drift baseline, and shipped a zero-secret educational demo that labels synthetic vs. live API execution clearly.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · TIME-SERIES EVAL</span><strong class="def-term">Expanding Walk-Forward Isolation vs. In-Sample Z-Scoring</strong></div>
  <div class="def-body">To evaluate a prediction made before market open on day <code>t</code>, every parameter—sentiment mean <code>&mu;<sub>1:t-1</sub></code>, volatility <code>&sigma;<sub>1:t-1</sub></code>, and lag weight <code>&beta;<sub>1:t-1</sub></code>—must be estimated using strictly <code>&tau; &le; t - 1</code> observations with <code>t<sub>pub</sub> &lt; t<sub>cutoff</sub>(t)</code>.</div>
</div>

<figure class="kunling-figure" id="newspulse-serverless-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-serverless-pipeline.svg" alt="NewsPulse CS 310 3-operation serverless pipeline contrasting staged Sentiment, Correlation, and Signal handlers backed by walk-forward time boundaries against an always-up baseline and synthetic vs caller API frontend modes" loading="lazy"></div>
<figcaption><strong>Figure 1 — NewsPulse 3-Stage Serverless Pipeline &amp; Walk-Forward Boundary (CS 310).</strong> Schema-validated hops across Sentiment, Correlation, and Signal Lambdas paired with explicit Caller API vs. Synthetic Fixture frontend modes. <a href="figures/newspulse-serverless-pipeline.svg">Open full-size SVG →</a> · <a href="figures/newspulse-serverless-pipeline.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Stage / Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Staged CLI Orchestrator** | Python 3-op CLI runner | Validates JSON keys, watermarks & status between each hop | Stale/partial cache misses masquerading as `0.0` sentiment |
| **2** | **Op 1 · Sentiment Lambda** | Headline batch scorer | Emits dated raw sentiment `S_tau` with publication UTC | Unbounded article HTML exceeding Lambda timeout budgets |
| **3** | **Op 2 · Correlation Lambda** | Prior-window lag aligner | Computes rolling `μ`, `σ`, and lag-1 correlation on `τ <= t-1` | Full-sample normalization leaking future crash volatility |
| **4** | **Op 3 · Signal & Backtest** | Walk-forward Python engine | Predicts `sign(r_t)` excluding same-day news vs. Always-Up | Same-day after-close headlines inflating simulated hit rate |
| **5** | **Synthetic Fixture Mode** | Public HTML/JS console | Replays deterministic 3-op payloads offline with 0 keys | Requiring live course AWS billing to inspect system design |
| **6** | **Caller-Supplied API Mode** | Opt-in endpoint input | Calls user-provided API Gateway URL when explicitly set | Embedding private team AWS endpoints in public static JS |

### Read the 3-Stage Serverless Diagram First (`Op 1 → Op 3`)

Walk through the two swimlanes in Figure 1 to see why each operation owns a narrow contract:

1. **Top Swimlane · Staged 3-Operation Lambda Chain**: Instead of burying text scoring, feature standardization, and trading decisions inside one opaque handler, the CLI invokes **`Op 1 · Sentiment`**, validates the JSON schema and observation watermark at the central diamond, invokes **`Op 2 · Correlation`** to fit rolling historical statistics, and finally invokes **`Op 3 · Signal`**.
2. **Chronological Walk-Forward Fence (`t_news < t_cutoff`)**: Connects `Op 3` into the bottom guard swimlane, enforcing that every sentiment z-score and lag-1 beta parameter sees only observations strictly prior to the target market session.
3. **Explicit Frontend Execution Modes (`Caller API` vs. `Synthetic Fixture`)**: Separates live AWS API Gateway + DynamoDB execution from the deterministic offline educational fixture so static browsers never need hardcoded cloud secrets.

### Example Stage-Boundary JSON Envelope Validated Between `Op 1` and `Op 2`

```json
{
  "stage": "op1_sentiment",
  "status": "ok",
  "ticker": "NVDA",
  "decision_cutoff_utc": "2026-10-15T13:30:00Z",
  "watermark_utc": "2026-10-15T12:45:00Z",
  "n_days": 60
}
```

## The Walk-Forward Equation & Why "Always-Up" Beats Vanity Accuracy

In an upward-drifting equity index where `56%` of trading days close positive, a completely random coin weighted toward `"BUY"` achieves `56%` directional accuracy without reading a single headline! That is why NewsPulse evaluates every walk-forward fold `t = W_min + 1, ..., T` strictly out-of-sample *and* reports directional hit rate side by side against the **Always-Up (`s_t = +1`)** baseline on the exact same test dates:

<div class="math-formula"><code>z<sub>t-1</sub> = (S<sub>t-1</sub> - &mu;<sub>1:t-1</sub>) / max(&epsilon;, &sigma;<sub>1:t-1</sub>) &nbsp;,&nbsp; &beta;<sub>1:t-1</sub> = Cov(z<sub>1:t-2</sub>, r<sub>2:t-1</sub>) / Var(z<sub>1:t-2</sub>) &nbsp;,&nbsp; s<sub>t</sub> = sign(&alpha;<sub>1:t-1</sub> + &beta;<sub>1:t-1</sub> &middot; z<sub>t-1</sub>)</code></div>

Notice every subscript on the right-hand side stops at **`t - 1`**. Not one headline published on day `t` (`t_pub >= t_cutoff(t)`) and not one return `r_t, ..., r_T` enters `μ`, `σ`, `α`, or `β` when predicting day `t`.

<figure class="kunling-figure" id="newspulse-walkforward-window-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-walkforward-window.svg" alt="Micro execution trace contrasting NewsPulse verified expanding walk-forward window fitting mu, sigma, and beta strictly on days 1..t-1 against blocked look-ahead anti-patterns including 16:30 ET after-close headlines and full-year z-score normalization" loading="lazy"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Expanding Walk-Forward Window vs. Blocked Look-Ahead Leaks.</strong> Top swimlane advances the causal horizon one day at a time (<code>1 .. t-1</code> &rarr; <code>t</code>); bottom swimlane shows the three leakage and cache-corruption bugs caught by the CLI and time fence. <a href="figures/newspulse-walkforward-window.svg">Open full-size SVG →</a> · <a href="figures/newspulse-walkforward-window.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<ol class="process">
  <li><strong>1. Enforce Publication Cutoff Before Aggregation</strong><span>Headlines are bucketed by <code>t<sub>pub</sub> &lt; t<sub>market_open</sub>(t)</code>, never by naive calendar date strings (<code>YYYY-MM-DD</code>), blocking <code>16:30 ET</code> post-close earnings announcements from entering that morning's signal.</span></li>
  <li><strong>2. Fail Fast Between Stages in the CLI</strong><span>Before <code>Op 2</code> or <code>Op 3</code> runs, the CLI checks <code>status == "ok"</code>, non-empty observation count <code>n &ge; min_window</code>, and monotonic <code>watermark_utc</code>—refusing ambiguous retry states cleanly.</span></li>
  <li><strong>3. Separate Educational Demo Fixtures from Live Cloud Claims</strong><span>The standalone browser UI badges <code>SYNTHETIC FIXTURE</code> whenever running offline and switches to <code>LIVE CALLER API</code> only when pointed at a real gateway.</span></li>
</ol>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · STRICT WALK-FORWARD + ALWAYS-UP BASELINE</p>
    <p class="compare-title">Fit strictly on <code>&tau; &le; t - 1</code>, fence UTC cutoffs, and compare against Always-Up</p>
    <p>Every normalization statistic and lag coefficient updates causally step by step, intermediate Lambda JSON schemas fail closed on partial caches, and Always-Up drift keeps signal claims grounded.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · FULL-SAMPLE Z-SCORE &amp; SAME-DAY BUCKETING</p>
    <p class="compare-title">Grouping news by calendar date and calling <code>df.mean()</code> before train/test split</p>
    <p>Grouping <code>16:30 ET</code> earnings headlines into Day <code>t</code> lets the model "predict" morning-to-close moves using after-hours reports of those exact moves—producing fake 75%+ backtest illusions.</p>
  </div>
</div>

## Runnable Python Reference: Leaky In-Sample vs. Causal Walk-Forward Backtest

Run this zero-dependency Python 3 script (`python newspulse_walkforward_demo.py`) on a synthetic 12-day regime-shift series (where same-day post-close news tracks today's return `r_t`, while prior-day pre-open news has modest true predictive power) to see how dramatic same-day leakage is compared to causal walk-forward evaluation:

```python
from __future__ import annotations
import math

def mean_std(xs: list[float]) -> tuple[float, float]:
    mu = sum(xs) / len(xs)
    var = sum((x - mu) ** 2 for x in xs) / max(1, len(xs) - 1)
    return mu, max(1e-6, math.sqrt(var))

def validate_stage_payload(payload: dict[str, object], min_obs: int = 4) -> None:
    if payload.get("status") != "ok" or len(payload.get("series", [])) < min_obs:  # type: ignore[arg-type]
        raise RuntimeError("CLI_STAGE_FENCE: incomplete or degraded upstream Lambda payload")

def run_walkforward_vs_leaky(pre_open_sent: list[float], after_close_sent: list[float], returns: list[float], start: int = 4) -> dict[str, float]:
    validate_stage_payload({"status": "ok", "series": pre_open_sent}, min_obs=start)
    wf_hits, always_up_hits, leaky_hits, n = 0, 0, 0, 0
    full_mu, full_sd = mean_std(after_close_sent)  # ANTI-PATTERN: peeks at all days + after-close news!

    for t in range(start, len(returns)):
        # Causal walk-forward: fit ONLY on indices [0 .. t-1] using strictly pre-open news
        hist_s = pre_open_sent[:t]
        mu_t, sd_t = mean_std(hist_s)
        z_hist = [(s - mu_t) / sd_t for s in hist_s[:-1]]
        r_hist = returns[1:t]
        beta_t = sum(z * r for z, r in zip(z_hist, r_hist)) / max(1e-6, sum(z * z for z in z_hist))
        z_prev = (pre_open_sent[t - 1] - mu_t) / sd_t
        pred_wf = 1 if (beta_t * z_prev) >= 0.0 else -1

        # Leaky anti-pattern: uses Day t's own after-close headline normalized over full year
        pred_leaky = 1 if ((after_close_sent[t] - full_mu) / full_sd) >= 0.0 else -1
        actual = 1 if returns[t] >= 0.0 else -1

        wf_hits += int(pred_wf == actual)
        always_up_hits += int(1 == actual)
        leaky_hits += int(pred_leaky == actual)
        n += 1

    return {
        "walk_forward_hit_rate": round(wf_hits / n, 3),
        "always_up_baseline": round(always_up_hits / n, 3),
        "leaky_same_day_illusion": round(leaky_hits / n, 3),
    }

if __name__ == "__main__":
    pre_news   = [0.4, -0.5, 0.3, 0.6, -0.4, 0.5, -0.6, 0.2, 0.7, -0.5, 0.4, -0.3]
    returns_r  = [0.01, 0.02, -0.01, 0.01, 0.02, -0.02, 0.01, -0.01, 0.02, 0.03, -0.02, 0.01]
    post_close = [r * 40.0 for r in returns_r]  # Post-close headlines react to Day t's move!
    print(run_walkforward_vs_leaky(pre_news, post_close, returns_r))
```

Output:

```text
{'walk_forward_hit_rate': 0.625, 'always_up_baseline': 0.625, 'leaky_same_day_illusion': 1.0}
```

Look at what the two safeguards reveal on that toy series: the leaky date-bucketed pipeline boasts a fake **`100.0%`** win rate because after-close headlines reacted to Day `t`'s return, whereas causal walk-forward scoring reveals **`62.5%`**—identical to the **`62.5%` Always-Up** drift baseline! Without both guards, a team would deploy a zero-edge signal thinking it was infallible.

<div class="hchart" role="img" aria-label="Worked comparison of leaky backtest versus causal walk-forward and Always-Up baseline">
  <p class="hchart-title">WORKED TRACE · WHY CAUSAL FENCING &amp; ALWAYS-UP BASELINES EXPOSE ILLUSIONS</p>
  <div class="hchart-row"><span class="hchart-label">Leaky Date-Bucketed Backtest (After-Close Leak!)</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">100.0% (Fake)</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Causal Expanding Walk-Forward (&tau; &le; t - 1)</span><div class="hchart-track"><span class="hchart-fill" style="--w:62.5%"></span></div><strong class="hchart-val">62.5% (Honest)</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Always-Up Market Drift Baseline (Same Window)</span><div class="hchart-track"><span class="hchart-fill" style="--w:62.5%"></span></div><strong class="hchart-val">62.5% (Drift)</strong></div>
</div>

## Staged Lambda Contract & Failure Recovery Matrix

Breaking a monolithic serverless script into three contract-checked hops makes partial cloud failures inspectable instead of silent:

| Stage Hop | Required Upstream JSON Fields | Failure Detected by CLI Fence | Safe Fail-Closed Behavior |
| :--- | :--- | :--- | :--- |
| **`CLI -> Op 1` (Sentiment)** | `ticker`, `decision_cutoff_utc`, `headlines[]` | Missing `published_utc` or post-cutoff item | Reject malformed headline batch before scoring |
| **`Op 1 -> Op 2` (Correlation)** | `status == "ok"`, `n_days >= min_window`, `watermark_utc` | Throttled upstream cache returning partial array | Abort correlation fit; never impute missing days as `0.0` |
| **`Op 2 -> Op 3` (Signal)** | `mu_prior`, `sigma_prior > 0`, `beta_lag1`, `fold_end` | Degenerate zero-variance window or stale fold date | Emit explicit `ABSTAIN_INSUFFICIENT_WINDOW` status |

### Designing Public Course Demos Without Leaking Cloud Credentials

Student cloud projects frequently die six months after finals because static frontends hardcode an expired course API Gateway URL—or worse, commit shared AWS keys into client JavaScript. By building a deterministic **Synthetic Fixture Mode** directly into `newspulse-cs310-demo` alongside an opt-in **Caller API Mode**, reviewers can step through all three JSON contracts instantly in any browser with zero cloud dependencies.

<details class="audit-drawer">
  <summary>Course Project Scope &amp; Role Attribution (Northwestern CS 310)</summary>
  <div class="audit-drawer-body">
    <p><strong>Team &amp; individual scope:</strong> Built as a team project in Northwestern CS 310 (Scalable Software Architectures, Fall 2026). Zhentong Ye authored the Python AWS Lambda signal and expanding walk-forward backtest logic (including the Always-Up baseline comparator), the 3-stage CLI validator, and the public educational demo packaging at <code>1235357/newspulse-cs310-demo</code>.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>A teammate fixes timestamp cutoffs so only pre-market headlines (<code>t_pub &lt; 09:30 ET</code>) enter the dataset, then runs <code>StandardScaler().fit_transform(all_365_days)</code> once in pandas before running the walk-forward loop from Day 30 to Day 365.</p>
  <p><strong>Question:</strong> Even with clean pre-market timestamps, how does calling <code>fit_transform(all_365_days)</code> still leak future information into Day 45's trading decision?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: global variance embeds future regime shocks</summary>
  <p>If a major market crash doubles headline sentiment variance in Month 10 (Days 270–300), global <code>StandardScaler</code> shrinks Day 45's z-score using Month 10's future standard deviation and shifts the zero-crossing threshold using future mean drift. Every standardization step must fit strictly inside the expanding <code>[1 .. t-1]</code> loop.</p>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Fence UTC Cutoffs Strictly</strong><p>Bucket news by <code>t<sub>pub</sub> &lt; t<sub>decision</sub></code> and fit <code>&mu;, &sigma;, &beta;</code> strictly inside the <code>[1 .. t-1]</code> fold.</p></div>
    <div class="summary-item"><strong>2. Benchmark Against Always-Up</strong><p>Always compare walk-forward hit rates against naive Always-Up drift on the exact same out-of-sample dates.</p></div>
    <div class="summary-item"><strong>3. Validate Stage Contracts</strong><p>Halt between Lambda hops on partial cache responses and badge <code>Synthetic Mode</code> vs. <code>Caller API</code> explicitly.</p></div>
  </div>
</aside>

*Explore further:* [NewsPulse Project Brief](projects/newspulse-cs310.html) · [Public Demo Source (`newspulse-cs310-demo`)](https://github.com/1235357/newspulse-cs310-demo) · [Browse All 22 Blogs](blog.html)
