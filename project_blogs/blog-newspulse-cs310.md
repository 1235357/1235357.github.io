---
title: "NewsPulse CS 310 Pipeline: Staged AWS Lambda Execution, Walk-Forward Backtests, and Honest Demo Boundaries"
category: "Evaluation & Systems"
domain: "serverless-time-series"
status: "published"
created: "2026-11-28"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - NewsPulse
  - CS 310
  - AWS Lambda
  - Walk-Forward Backtest
  - Look-Ahead Bias
  - Serverless
---

# NewsPulse CS 310 Pipeline: Staged AWS Lambda Execution, Walk-Forward Backtests, and Honest Demo Boundaries

> **Scope & attribution guardrail:** Northwestern CS 310 team cloud-computing project (`hhhhaa19/newspulse`, 22/31 commits authored on the Python AWS Lambda signal/backtest engine and staged CLI, plus standalone public educational frontend `1235357/newspulse-cs310-demo`). This is a course architecture study—not financial advice, live trading software, or an alpha claim.

Start with the classic silent bug that makes almost every student "AI news trading bot" look magically profitable in a slide deck—and crash immediately in real time.

Suppose you download 180 days of financial headlines and daily stock returns, compute the mean $\mu$ and standard deviation $\sigma$ of sentiment across the **entire 180-day dataset**, and evaluate whether a day's news headline predicts that same day's closing return $r_t$. Your notebook prints a dazzling `68%` directional accuracy!

It is completely fake—for two independent reasons:
1. **Full-sample normalization leakage:** Using day `180`'s sentiment to compute the $\mu$ and $\sigma$ that z-scores day `12` smuggles future market regimes backward in time.
2. **Same-day timestamp leakage:** A headline published at `16:05 EST` *after* the market closes explains *why* the stock already moved today—using it to "predict" today's close $r_t$ is reading tomorrow's newspaper.

In **NewsPulse (CS 310)**, we engineered both the **3-stage AWS Lambda pipeline** (`Sentiment -> Correlation -> Signal & Backtest`) and a **strictly causal walk-forward evaluation boundary** so every prediction on day $t$ sees *only* news and normalization statistics strictly up to $\tau \le t - 1$, compared honestly against an **Always-Up** naive baseline—and we separated the live authenticated AWS API from a zero-credential public HTML/JS demo console so anyone can inspect the pipeline safely offline.

---

## 1. Three-Stage Serverless Architecture (`Op 1 -> Op 3`)

Read **Figure 1** to see why the system splits work across three explicit stateless AWS Lambda stages coordinated by a staged CLI / API Gateway boundary instead of one monolithic timeout-prone script:

<figure class="kunling-figure" id="newspulse-serverless-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-serverless-pipeline.svg" alt="NewsPulse CS 310 three-operation AWS Lambda architecture showing Staged CLI Orchestrator, Op 1 Sentiment Lambda, Op 2 Prior-Window Correlation Lambda, Op 3 Walk-Forward Signal and Backtest Lambda, and standalone Synthetic versus Live API educational frontend" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — NewsPulse 3-Operation Serverless Pipeline &amp; Honest Demo Boundary.</strong> Separating headline sentiment scoring, strictly causal lag-1 correlation, and walk-forward backtesting keeps each Lambda bounded, inspectable, and testable offline. <a href="figures/newspulse-serverless-pipeline.svg">Open full-size SVG →</a> · <a href="figures/newspulse-serverless-pipeline.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Stage | Subsystem Component | Boundary | Input / Output Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Staged CLI Orchestrator** | Python 3-op CLI runner | Validates JSON schema, date watermarks, and HTTP status between hops | Silently feeding truncated or stale Stage 1 data into Stage 2 |
| **2** | **Op 1 · Sentiment Lambda** | Headline batch scorer | Emits dated raw sentiment $S_\tau$ pinned to UTC publication timestamp | Unbounded article HTML scraping blowing Lambda memory/timeouts |
| **3** | **Op 2 · Correlation Lambda** | Prior-window lag aligner | Computes rolling $\mu_{t-1}, \sigma_{t-1}$ and lag-1 correlation strictly on $\tau \le t - 1$ | Full-sample look-ahead leakage during feature normalization |
| **4** | **Op 3 · Signal & Backtest** | Walk-forward Python engine | Predicts $\mathrm{sign}(r_t)$ excluding same-day headlines vs. Always-Up baseline | Same-day after-hours headline leakage and uncalibrated headline claims |
| **5** | **Dual-Mode Demo Console** | `newspulse-cs310-demo` (HTML/JS) | Switches explicitly between labeled `Synthetic Mode` and user-supplied API URL | Hardcoding AWS credentials or disguising mock data as live market feeds |

---

## 2. Worked Causal Boundary: Walk-Forward Window at Day $t$

Look closely at **Figure 2** to see the exact causal cutoff enforced inside `Op 2` and `Op 3`:

<figure class="kunling-figure" id="newspulse-walkforward-window-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-walkforward-window.svg" alt="Micro execution trace of NewsPulse walk-forward backtest window showing historical days tau less than or equal to t-1 used for rolling mean mu, standard deviation sigma, and lag-1 correlation, separated by a strict causal barrier from target return day t" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Strictly Causal Walk-Forward Barrier (<code>τ ≤ t − 1</code>).</strong> All z-score statistics and lag correlations are computed strictly left of the day-<code>t</code> cutoff before predicting <code>sign(r_t)</code>. <a href="figures/newspulse-walkforward-window.svg">Open full-size SVG →</a> · <a href="figures/newspulse-walkforward-window.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Trace one concrete evaluation step for target trading day $t = \text{2026-10-15}$ with rolling window $W = 20$:

1. **Admissible history (`τ ∈ [t-20, t-1]`):** Collect ONLY dated sentiment scores $S_\tau$ whose UTC publication timestamp precedes market close on `t-1` (`2026-10-14`).
2. **Causal z-score normalization:** Compute $\mu_{t-1}$ and $\sigma_{t-1}$ exclusively over that prior 20-day slice—never touching `2026-10-15` or later:
   $$z_{t-1} = \frac{S_{t-1} - \mu_{t-1}}{\max(\sigma_{t-1}, \varepsilon)}$$
3. **Lag-1 directional sign & honest benchmark:** Compare the predicted direction $\hat{y}_t = \mathrm{sign}(\rho_{t-1} \cdot z_{t-1})$ against realized return $\mathrm{sign}(r_t)$, and print accuracy side-by-side with the **Always-Up** baseline (`predict +1 every day`). On strongly trending equities, Always-Up alone often exceeds `55%`—so any news signal that beats `50%` coin-flip while trailing Always-Up is immediately exposed as weak rather than celebrated.

| Backtest Practice | Information Available for Predicting Day $t$ | Typical Apparent Accuracy | Real-World Validity |
| :--- | :--- | :---: | :--- |
| **Leaky full-sample pipeline** | Global $\mu, \sigma$ over `[1..N]` + same-day headlines at `t` | Artificially inflated (`60–70%+`) | **Invalid** — collapses live because future stats & post-close news do not exist at market open |
| **NewsPulse causal walk-forward** | Rolling $\mu_{t-1}, \sigma_{t-1}$ & lag-1 $\rho_{t-1}$ strictly on `τ <= t-1` | Modest, often near or below Always-Up on noisy stocks | **Honest** — reflects genuine out-of-sample difficulty of headline-only daily prediction |

---

## 3. Why the Public Demo Separates `Synthetic Mode` from Live AWS API Mode

Cloud coursework often dies the day the AWS student sandbox expires or credentials get rotated—or worse, students accidentally commit API keys into public frontend JavaScript. The standalone [`newspulse-cs310-demo`](https://github.com/1235357/newspulse-cs310-demo) solves both problems cleanly:

- **Zero hardcoded secrets:** No AWS keys or private endpoints appear anywhere in the public repository.
- **Explicit mode banner:** By default the page runs in clearly badged **`Synthetic Demo Mode`**, walking readers interactively through `Op 1 -> Op 2 -> Op 3` JSON payloads with zero backend cost; anyone deploying their own CS 310 AWS API Gateway can paste their endpoint URL at runtime to switch to Live API mode.

---

## 4. Concrete Stage-to-Stage JSON Contracts (`Op 1 -> Op 2 -> Op 3`)

Splitting NewsPulse across three stateless AWS Lambda functions forced us to define explicit JSON handoff contracts with UTC watermarks so no stage could silently mix time zones or stale cache files:

```json
// Op 1 (Sentiment Lambda) -> Op 2 (Correlation Lambda)
{
  "ticker": "NVDA",
  "window_end_utc": "2026-10-14T20:00:00Z",
  "daily_sentiment": [
    { "date": "2026-10-13", "headline_count": 14, "mean_score": 0.18, "cutoff_verified": true },
    { "date": "2026-10-14", "headline_count": 19, "mean_score": 0.41, "cutoff_verified": true }
  ]
}

// Op 3 (Walk-Forward Signal & Backtest Lambda) Output for target day t = 2026-10-15
{
  "target_date": "2026-10-15",
  "causal_window_days": 20,
  "mu_prior": 0.12,
  "sigma_prior": 0.19,
  "z_t_minus_1": 1.526,
  "lag1_rho_prior": 0.14,
  "predicted_direction": 1,
  "realized_direction": 1,
  "always_up_baseline_acc": 0.562,
  "walk_forward_acc": 0.548
}
```

Inspecting that `Op 3` receipt makes the core lesson impossible to hide: even when `2026-10-15` happens to predict correctly (`+1 == +1`), the rolling summary immediately surfaces `walk_forward_acc: 0.548` next to `always_up_baseline_acc: 0.562`, preventing false confidence.

### Failure-Mode Guards Across Serverless Hops

- **Missing trading-day alignment:** Weekends and market holidays have news headlines but no closing return $r_t$. `Op 2` aggregates weekend headlines strictly into the prior causal bucket before Monday's open rather than dropping them or aligning them to Friday's already-closed bar.
- **Zero-variance protection:** When a quiet ticker has identical neutral scores across a 20-day window ($\sigma_{t-1} = 0$), $\max(\sigma_{t-1}, \varepsilon)$ prevents `NaN`/`Infinity` z-scores from crashing `Op 3` and routes the day to a neutral `0` hold signal.

---

## 5. Honest Operational Boundaries & Course Scope

- **Educational cloud systems study only:** NewsPulse was built for Northwestern CS 310 to practice stateless AWS Lambda orchestration, API Gateway staging, and leakage-free time-series evaluation. It omits transaction costs, bid-ask slippage, intraday order-book microstructure, and portfolio risk limits—and is **never** intended for live trading.
- **Headline-only signal ceiling:** Daily aggregated news sentiment is a coarse, noisy feature that rarely beats strong market-trend baselines after costs. Publishing honest modest numbers alongside the Always-Up baseline is an intentional engineering standard, not a bug.

---

## 6. Unseen Diagnostic Self-Check (`学习观` Transfer Test)

> **Check your model on an unseen scenario:**
>
> A classmate modifies `Op 2` so that before the walk-forward loop starts, they run `sklearn.preprocessing.StandardScaler().fit_transform(all_sentiment_scores)` once on the full year of headlines to "save Lambda compute time," while still correctly lagging the scaled feature by 1 day (`tau = t - 1`) inside `Op 3`.
>
> 1. Did lagging `tau = t - 1` eliminate look-ahead bias? Why or why not?
> 2. Suppose their backtest achieves `53.2%` directional accuracy on a stock that rose on `57.0%` of trading days that year. Did their news signal beat the naive benchmark?
>
> *Check yourself:* (1) **No** — calling `fit_transform` across the whole year leaks future sentiment means and variances (`t .. N`) into every earlier day's z-score, even when the feature is lagged by 1 day; scaling MUST be recomputed inside the causal rolling window `τ <= t - 1`. (2) **No** — `53.2%` trails the `57.0%` Always-Up baseline by `-3.8` percentage points, which is why comparing only against `50%` hides underperformance.
