---
title: "OSEF: Author's Guided Walkthrough of Cross-Video Scene Procedure Planning (arXiv:2607.29401v3)"
category: "Multimodal & Vision"
domain: "video-procedure-planning"
status: "published"
created: "2026-07-15"
updated: "2026-12-11"
source_type: "research-paper-walkthrough"
metadata_version: "2.0"
tags:
  - OSEF
  - CVSPP
  - Video Evidence
  - Compatible-Mass Decoding
  - Multimodal Grounding
  - Benchmark Audit
---

# OSEF: An Author's Guided Walkthrough of Cross-Video Scene Procedure Planning (`arXiv:2607.29401v3`)

> **Scope & attribution note:** First-author guided paper walkthrough by Zhentong Ye (with co-authors Lei Zhang, Sijia Zhou, Yingda Yu, Yuehan Shi, Jiaqi Xuan, Shuaiwu Dong, Guanchao Tong, Meimei Zhang, and Bin Li) based strictly on the venue-neutral public preprint edition (`arXiv:2607.29401v3`). Every figure below is rendered directly from the paper's original vector/RGB sources, and all external real-video diagnostics (NIV visual banks, DaRA natural opposite orders, and EventKitchen cooking recordings) are kept explicitly separate from the 11-source benchmark tables—including negative and mixed findings.

If you have never worked on instructional video understanding before, start with a concrete failure before touching any equations.

Suppose you give an AI planner a simple text query: **Start:** *"disk inside closed laptop."* **Goal:** *"disk out, case open."* You hand the system four candidate repair videos (`V1`–`V4`) filmed by different technicians doing the same general task, and you ask for three things together: **(1) which video** actually supports the transition, **(2) which time interval** inside that video shows it, and **(3) the ordered sequence of actions** (`Action_1 ... Action_T`) connecting start to goal.

Most existing video-planning models fail this test in two silent ways:

1. **Ungrounded language guessing:** If you evaluate action-sequence accuracy alone, a model can ignore the candidate videos completely, memorize the most common textbook recipe for that task, score **71.87%** on complete-plan accuracy (`NIV, T=3`), and still point to the wrong video or wrong time span **92% of the time** (`8.01%` joint success).
2. **Premature hard retrieval:** Conversely, if you build a two-stage pipeline—first pick one clip, then run a planner on that clip—a single early retrieval mistake starves the planner of visual evidence forever. Even worse, two nearly identical candidate intervals inside the *same* video that agree on the *same* complete plan split their probability mass under standard `argmax` (MAP) decoding, letting an isolated decoy in another video win.

This walkthrough reads our paper **OSEF: One-Step Evidence Fusion for Cross-Video Scene Procedure Planning** from first principles: what the task demands, why we audited 11 video sources fail-closed before trusting any leaderboard number, how compatible-mass decoding works on a real hand-calculable example, where our model succeeds and fails on actual recordings, and why our newest external real-video diagnostics (NIV, DaRA, EventKitchen) still leave hard open problems.

---

## 1. What Cross-Video Scene Procedure Planning (CVSPP) Actually Demands

Before comparing architectures, look at **Figure 1** from the paper. Prior benchmarks slice the problem along only one axis at a time:

- **Endpoint Procedure Planning (VSPP):** Supplies visual start and goal frames from one already-known video clip and asks only for the action sequence $\hat{A}$. The system never has to search across candidate videos or prove where the actions occurred.
- **Video-Corpus Moment Retrieval (VCMR):** Takes a text description and candidate videos and locates `(video, interval)`, but never predicts unknown intermediate actions.
- **Retrieval-Augmented Planning (RAP):** Retrieves state–action exemplars to predict an action sequence, without scoring joint `(video, interval, plan)` consistency against a single reference witness.
- **CVSPP (ours):** Supplies a **legal, answer-redacted start–goal text query $q$** (video IDs, timestamps, and ground-truth actions are stripped), a pool of $K$ shuffled candidate videos $\mathcal{C} = \{V_1, \dots, V_K\}$, and target horizon $T$. The output is a linked triple $(\hat{k}, \hat{I}, \hat{A})$, and **Joint Success ($J_{0.5}$)** counts a prediction as correct **only if** the video matches ($k = k^*$), the temporal overlap reaches $\mathrm{IoU}(\hat{I}, I^*) \ge 0.5$, **and** every step in the action sequence matches the *same* reference example.

<figure class="kunling-figure" id="osef-paper-fig1">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig1-cvspp-task.png" alt="Original OSEF paper Figure 1 comparing Prior VSPP, VCMR, RAP, and Cross-Video Scene Procedure Planning (CVSPP) with a legal start-goal query, candidate videos V1 through V4 showing true versus decoy intervals, and predicted action sequence" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 (Original Paper Fig. 1) — CVSPP links actions to video evidence.</strong> Panel (a) contrasts three partial formulations against Panel (b), where a legal start–goal query must simultaneously resolve same-task decoy ambiguity across candidate videos and predict the full ordered action plan.</figcaption>
</figure>

Notice why same-task decoys matter so much: in Panel (b), `V2` and `V3` are both laptop repair recordings. Guessing the generic textbook action list does not tell you whether `V2` Clips 2–3 or `V3` Clips 2–3 actually executed that transition.

| Setting | Supplied Input at Inference | Required Output | Joint Witness Check? |
| :--- | :--- | :--- | :--- |
| **VSPP** (Endpoint Planning) | Visual start & goal frames | Action sequence $\hat{A}$ | No (video & span pre-given) |
| **VCMR** (Moment Retrieval) | Text query + candidate videos | Video $\hat{k}$ + interval $\hat{I}$ | No (no action plan predicted) |
| **RAP** (Exemplar Planning) | Visual endpoints + exemplar memory | Action sequence $\hat{A}$ | No (exemplars uncoupled from joint witness) |
| **CVSPP (Ours)** | Redacted start–goal text + $K$ videos + horizon $T$ | Linked triple $(\hat{k}, \hat{I}, \hat{A})$ | **Yes — all three must match one reference at $\mathrm{IoU} \ge 0.5$** |

---

## 2. Auditing 11 Video Sources Before Trusting Any Score

A common mistake in multimodal benchmark papers is scraping as many video datasets as possible, forcing them into one template, and averaging scores across all of them. When we built the 11-source CVSPP benchmark (**25,750 eligible `T=3` videos** across 14 settings), we inserted a **fail-closed audit gate** first (**Figure 2**).

<figure class="kunling-figure" id="osef-paper-fig2">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="Original OSEF paper Figure 2 showing the fail-closed benchmark audit gate across 11 video sources and 25,750 eligible T=3 videos separated into native labels, usable converted, label-degenerate, and memorization-risk withheld" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 (Original Paper Fig. 2) — Fail-closed 11-source benchmark census (25,750 eligible T=3 videos).</strong> Only 3 native sources (COIN, CrossTask, NIV: 9,986 videos, 38.8%) carry clean native procedural labels; 5 converted sources are label-degenerate (48.6%), and GUIDE (8.9%) is withheld from ranking because 72.3% of validation pairs appear in training.</figcaption>
</figure>

Reading **Figure 2(b)** from top to bottom reveals why raw dataset scale can deceive you:

- **Native procedural sources (`3` datasets — `9,986` videos, `38.8%`):** `COIN` (`7,341` videos / `19,269` queries), `CrossTask` (`2,498` / `14,886`), and `NIV` (`147` / `1,024`). These carry clean discrete procedural step vocabularies and form our strict ranking foundation.
- **Usable converted sources (`2` datasets — `965` videos, `3.7%`):** `HiREST` (`523`) and `Ego4D Goal-Step` (`442`). Usable as diagnostic stress tests, kept clearly marked as converted.
- **Label-degenerate converted sources (`5` datasets — `12,518` videos, `48.6%`):** `Charades-Ego` (`7,705` videos / `71,474` queries), `ActivityNet-Captions` (`3,948`), `YouCook2` (`424`), `EgoExoLearn` (`314`), and `TACoS` (`127`). Nearly half of the raw video pool collapses into degenerate or over-broad step labels when converted—so we quarantine them as diagnostics rather than inflating headline averages.
- **Memorization-risk withheld (`1` dataset — `2,281` videos, `8.9%`):** `GUIDE` has **72.3% of validation pairs already seen in training**. Including it in a headline leaderboard would reward rote memorization (`Shared-plan OSEF` hits `41.44%` VP on `GUIDE` vs `0.01%–8.54%` on hard converted datasets), so the audit gate withholds `GUIDE` from model ranking.

---

## 3. Inside OSEF: Token-Global Evidence Fusion & Compatible-Mass Decoding

Now open **Figure 3** from the paper. Everything in OSEF is designed around one architectural rule: **never discard candidate clip features before planning, and never let two compatible overlapping intervals inside the same video cannibalize each other at decode time.**

<figure class="kunling-figure" id="osef-paper-fig3">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig3-architecture-cm.png" alt="Original OSEF paper Figure 3 showing the full architecture: frozen BERT query encoder, K shuffled candidate videos with 64 clip features, separate boundary scores forming 544 interval hypotheses, 1-layer Token-Global E2P Transformer adapter, query-conditioned planner, joint event loss, and Panel (b) worked compatible-mass numerical example" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 (Original Paper Fig. 3) — OSEF architecture and Compatible-Mass (CM) decoding.</strong> Panel (a) traces the end-to-end forward pass across 544 candidate intervals without early hard retrieval; Panel (b) shows concretely how pooling two IoU-compatible intervals in V1 (0.30 + 0.29 &gt; 0.588) overrides an isolated MAP peak in V2 (0.31).</figcaption>
</figure>

### Step-by-Step Walkthrough of Panel (a)

1. **Query & candidate setup:** A frozen BERT encoder embeds the start–goal text query into $u(q)$. Each of the $K=4$ shuffled candidate videos is represented across $M=16$ temporal bins (`64` clip feature tokens $X$ total, with validity mask $C=1$).
2. **Evidence branch (`544` interval hypotheses):** Instead of collapsing each video into one vector, OSEF scores every bin's likelihood of being a **start boundary** $s_{k,i}$ and a **goal boundary** $g_{k,j}$ independently. Across $K=4$ videos and all valid intervals $0 \le i \le j \le 15$, there are $4 \times \frac{16 \times 17}{2} = \mathbf{544}$ interval hypotheses $h = (k, i, j)$. Each hypothesis receives additive boundary energy $E_h = s_{k,i} + g_{k,j}$ and normalized probability $\pi_h = \mathrm{softmax}(E)_h$.
3. **Token-global E2P adapter:** For each candidate interval $h$, OSEF retains **all 64 clip tokens** (not just the cropped span!), injects the query $u(q)$, average boundary cues $c = (s+g)/2$, and the interval condition $\gamma(h)$, and passes them through a 1-layer Transformer with $2T$ learned cross-attention queries to extract latent `Before_t` / `After_t` state pairs ($2T \times 256$).
4. **Query-conditioned planner & joint event loss:** A FiLM + query-conditioned Transformer planner converts those latent state pairs into per-step action distributions $p_{h,t}(A_t)$, defining a joint probability over every `(interval, complete-plan)` pair:
   $$P_\theta(h, A \mid x) = \pi_h \prod_{t=1}^{T} p_{h,t}(A_t)$$
   During training on reference $(k^*, I^*, A^*)$, OSEF minimizes the negative log probability summed over **all** intervals in the right video whose overlap meets the evaluation threshold:
   $$\mathcal{L} = -\log \sum_{\substack{h:\, k_h = k^* \\ \mathrm{IoU}(I_h, I^*) \ge 0.5}} \pi_h \prod_{t=1}^{T} p_{h,t}(A_t^*)$$

### Why Compatible-Mass (CM) Decoding Works — The Hand-Calculable Example in Panel (b)

Look directly at **Figure 3(b)** at the bottom left. Suppose after running the model on one test query, three hypotheses carry most of the probability mass:

| Candidate Video | Interval Span | Complete Plan $A$ | Single-Hypothesis Joint Mass $P_\theta(h, A \mid x)$ | Standard MAP Choice | Compatible-Mass Pool $U(d, A)$ |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **`V1` (interval 1)** | Bins `[1..6]` | `(a1, a2, a3)` | `0.30` | Loses (`0.30 < 0.31`) | **`0.30 + 0.29 = 0.59`** (IoU `6/7 >= 0.5`) |
| **`V1` (interval 2)** | Bins `[1..7]` | `(a1, a2, a3)` | `0.29` | Loses (`0.29 < 0.31`) | **`0.30 + 0.29 = 0.59`** (IoU `6/7 >= 0.5`) |
| **`V2` (decoy)** | Bins `[1..5]` | `(b1, b2, b3)` | **`0.31`** | **Wrongly wins!** | `0.31` (isolated) |

Under standard `MAP` decoding, `V2` wins solely because `V1`'s mass was split across two nearly identical intervals (`IoU = 6/7 = 0.857 >= 0.5`) that predict the **exact same complete plan** `(a1, a2, a3)`! Because the joint metric accepts any interval with $\mathrm{IoU} \ge 0.5$, **Compatible-Mass decoding** scores every proposed output $(d, A)$ by pooling the probability of **the same video and the exact same complete plan** across all IoU-compatible intervals:

$$U(d, A) = \sum_{\substack{h:\, k_h = k_d \\ \mathrm{IoU}(I_h, I_d) \ge 0.5}} \pi_h \prod_{t=1}^{T} p_{h,t}(A_t)$$

Notice the discipline in that sum: it multiplies action probabilities *inside* each interval hypothesis $h$ first, then sums across compatible intervals—it never Frankenstein-stitches Step 1 from one hypothesis and Step 2 from another! On all `13,536` evaluated NIV and CrossTask model–case pairs, searching the deduplicated top-plan pool reproduces the exact full-action search output.

---

## 4. What the Numbers Actually Show (and Where Evaluation Can Trick You)

### 4.1 Nine Adapted Planner Families vs. Shared-Plan OSEF (Paper Table 3a)

Across the 6 strict native settings (distinct-task pools), adapting existing VSPP planners onto frozen OSEF evidence lags far behind joint evidence-to-plan conditioning on Video–Plan success (`VP, %`):

| System | CrossTask `T=3` | CrossTask `T=4` | COIN `T=3` | COIN `T=4` | NIV `T=3` | NIV `T=4` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Majority floor | `0.44` | `0.47` | `0.45` | `0.69` | `4.50` | `4.17` |
| Skip-Plan (adapted) | `1.08` | `0.83` | `0.04` | `0.14` | `4.50` | `4.17` |
| PDPP (adapted) | `2.22` | `1.78` | `12.09` | `9.56` | `6.61` | `8.68` |
| ActionDiffusion (adapted) | `4.40` | `1.11` | `14.21` | `9.80` | `10.21` | `10.07` |
| P3IV (adapted) | `7.05` | `4.03` | `7.79` | `4.63` | `12.91` | `10.42` |
| SCHEMA (adapted) | `7.54` | `3.91` | `16.28` | `13.53` | `13.51` | `10.07` |
| PlanLLM (adapted) | `8.04` | `3.62` | `17.11` | `13.19` | `14.71` | `7.29` |
| ViterbiPlanNet (adapted) | `8.05` | `4.51` | `15.90` | `12.77` | `14.71` | `12.15` |
| **Shared-plan OSEF** | **`58.09`** | **`35.39`** | **`67.30`** | **`46.19`** | **`66.07`** | **`48.26`** |

### 4.2 Compatible-Mass Decoding Gain Without Retraining (Paper Table 3b & Table 4a)

Keeping model weights frozen and changing **only** the decoder from `MAP` to `CM` yields consistent 3-seed joint-success ($J_{0.5}$) gains across all four matched development cohorts (`+2.40` to `+6.79` percentage points):

| Cohort (`K=4`) | Horizon / $N$ | MAP $J_{0.5}$ (%) | CM $J_{0.5}$ (%) | Paired Gain $\Delta J$ (pp) |
| :--- | :---: | :---: | :---: | :---: |
| **NIV** (OSEF) | `T=3` (`333`) | `26.93 ± 0.76` | **`29.33 ± 1.21`** | **`+2.40`** |
| **NIV** (OSEF) | `T=4` (`288`) | `18.29 ± 3.48` | **`21.06 ± 1.57`** | **`+2.77`** |
| **CrossTask** (CONQUER locator + planner) | `T=3` | `24.62` | **`27.25 ± 0.72`** | **`+2.63`** |
| **COIN** (OSEF) | `T=3` (`4,685`) | `24.77 ± 0.66` | **`31.57 ± 0.28`** | **`+6.79`** |

Now compare the **Input & Oracle Controls** on `NIV` (Paper Table 4a) to see why plan accuracy $P$ alone is a trap:

| NIV Setting | Input Mode | Complete Plan $P$ (%) | Joint Success $J_{0.5}$ (%) | What This Proves |
| :--- | :--- | :---: | :---: | :--- |
| **`T=3` (`N=333`)** | Query only (no video!) | **`71.87 ± 1.21`** | `8.01 ± 2.27` | High plan score hides near-total grounding failure |
| **`T=3` (`N=333`)** | Query + candidate video | `70.27 ± 1.08` | `26.93 ± 0.76` | Visual evidence triples joint success without needing higher $P$ |
| **`T=3` (`N=333`)** | Oracle video | `70.17 ± 1.21` | `31.63 ± 2.13` | Knowing the right video still leaves temporal localization hard |
| **`T=3` (`N=333`)** | Oracle window | `70.07 ± 1.35` | `64.36 ± 1.35` | Once the interval is exact, plan accuracy converts into joint success |
| **`T=4` (`N=288`)** | Query only vs. Query+Video | `54.05` vs `52.43` | `4.40` vs `18.29` | Same gap persists at longer horizon (`Oracle window: 48.96%`) |

### 4.3 Temporal-Reference Sensitivity — A Genuine Evaluation Warning

One of the most important negative/diagnostic discoveries in our paper is **temporal-reference sensitivity**. Take the **exact same** `NIV T=3` OSEF predictions (`N=333`)—do not change the query, candidate videos, predicted interval, or predicted plan—and change **only** how ground-truth timestamps are represented during evaluation:

- Against the **16-bin snapped reference projection**: `MAP = 26.93%` → `CM = 29.33%` (**`+2.40 pp` gain**).
- Against the **unsnapped continuous annotation endpoints**: `MAP = 19.42%` → `CM = 16.32%` (**`-3.10 pp` reversal**!).

Why does that happen? Compatible-mass decoding pools probability over the discrete 16-bin lattice; when ground truth is evaluated against unsnapped continuous timestamps, boundary quantization shifts which intervals cross `IoU >= 0.5`. Reference projection is therefore part of the *problem specification*, never an afterthought plotting choice.

---

## 5. Reading a Real Success and a Real Failure Side-by-Side

Abstract numbers hide what the model actually sees. Look at **Figure 4** from the paper, which contrasts a clean annotation success (`Sample 1496`) against an instructive failure (`Sample 742`):

<figure class="kunling-figure" id="osef-paper-fig4">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig4-success-vs-failure.png" alt="Original OSEF paper Figure 4 comparing Sample 1496 Make Soap annotation success with logit gap 0.5257 against Sample 742 Make Salmon wrong video and label failure with logit gap 0.0324 and true video V2 ranked 4 of 4" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4 (Original Paper Fig. 4) — Sample 1496 (Make Soap, success) vs. Sample 742 (Make Salmon, failure).</strong> In Panel (b), the planner's 2T=6 endpoint queries actually place their highest attention mass on the true video V2 (0.265), yet the evidence branch's narrow logit gap (0.0324) ranks V2 4th of 4 and selects decoy V4 instead.</figcaption>
</figure>

Read Panel (a) and Panel (b) like an engineer debugging a production trace:

- **Panel (a) — Sample 1496 (`Make Soap`, success):** Start says *"The soap block is melted in a pot. The vessel is empty."* Goal says *"The melted soap block is transferred into the vessel."* Candidate `V1` clearly separates from decoys `V2`–`V4` (`p_1 = 0.379`, top-1 vs top-2 logit gap **`0.5257`**), predicted interval `[7, 7]` hits `span-IoU = 0.50` against GT `[7, 8]`, and all 3 steps match $A^*$.
- **Panel (b) — Sample 742 (`Make Salmon`, failure):** Start says *"The salmon is raw. The pan is empty."* Goal says *"The salmon is cooked."* Look closely at the **two branches disagreeing**: the `2T=6` endpoint cross-attention queries actually put their **highest attention mass on the true video `V2` (`0.265`)**, yet the evidence branch's cell logits are nearly flat (top-1 vs top-2 gap only **`0.0324`**), ranking true `V2` **4th out of 4 (`-0.477` behind)**! Decoy `V4` (`0.294`) wins, and Step 2 drifts from `add seasoning` to `add seasoning on the salmon`.

This single diagnostic explains *why* cross-video grounding remains bottlenecked by fine-grained visual discrimination between near-duplicate same-task recordings.

---

## 6. External Real-Video Diagnostics: Retaining Negative & Mixed Evidence Honestly

After building the 11-source benchmark, a sharp reviewer naturally asks: *"Are those grounding bottlenecks just an artifact of older visual features, or do modern foundation video encoders (`InternVideo-Next`, `V-JEPA 2.1`, `CLIP ViT-L/14`) solve them?"*

We ran three separate **real-video diagnostic studies** on original recordings—explicitly separated from the 11-source main tables so negative and mixed development outcomes are preserved transparently rather than hidden.

### 6.1 Five Matched Visual Banks on 103 Original NIV Recordings (Figure 5)

We fixed the exact same **103 historical NIV TRAIN recordings** (`897` annotated action occurrences, `691` three-action windows, 5 recording-disjoint folds) and extracted five frozen 512-D visual banks from the original videos: released `SCHEMA`, our `InternVideo-Next` bank, `V-JEPA 2.1`, `PL-Stitch`, and `EgoCF` (`1,648` sampled clips each).

<figure class="kunling-figure" id="osef-paper-fig5">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig5-niv-visual-banks.png" alt="Original OSEF paper Figure 5 comparing Text prior, SCHEMA, InternVideo-Next, V-JEPA 2.1, PL-Stitch, and EgoCF across 897 known steps and 691 known-hull T=3 windows on 103 fixed NIV recordings" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 5 (Original Paper Diagnostic Fig.) — Five matched visual banks on one fixed NIV population (103 recordings).</strong> InternVideo-Next leads raw local step recognition (368/897) and raw known-hull plan accuracy (244/691), yet once the text prior is added, no visual bank improves text-only plan NLL (0.669 vs 0.700 nats).</figcaption>
</figure>

| Visual Representation (512-D Frozen Bank) | Known Step Raw (`/ 897`) | Step + Prior (`/ 897`) | Known-Hull Plan Raw (`/ 691`) | Plan + Prior (`/ 691`) |
| :--- | :---: | :---: | :---: | :---: |
| **Text prior only** | `186` | `186` | `540` | `540` (`NLL = 0.669`) |
| **SCHEMA** | `323` | `339` | `223` | `531` |
| **InternVideo-Next** | **`368`** | **`361`** | **`244`** | **`544`** (`NLL = 0.700`) |
| **V-JEPA 2.1** | `317` | `301` | `218` | `530` |
| **PL-Stitch** | `302` | `312` | `196` | `522` |
| **EgoCF** | `257` | `270` | `179` | `510` |

We also tested whether denser temporal sampling (`16` → `64` nested real InternVideo-Next rows) resolves semantic ambiguity: raw exact plans shifted from `244` to `230/691` (though NLL nudged from `2.013` to `1.986`), and across **28 natural same-query, different-middle-action pairs**, both predictions were simultaneously right on only **`2/28`** pairs (`1/28` with text prior). Stronger local step classifiers do **not** automatically yield complete recording-specific plans.

### 6.2 Real-Frame DaRA Natural Opposite-Order Diagnostics (Figure 6)

To test genuine action-order ambiguity on real warehouse video rather than synthetic permutations, we encoded **9 original DaRA recordings** (`57,887` real visual cells out of `59,590` native 1-second cells using frozen `V-JEPA 2.1`, keeping all `1,703` unavailable cells in an availability ledger). **Figure 6** shows two real-frame pairs where workers start and end identically yet execute the two middle steps in opposite natural orders:

<figure class="kunling-figure" id="osef-paper-fig6">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig6-dara-natural-orders.png" alt="Original OSEF paper Figure 6 showing two real-frame DaRA v1 natural opposite-order warehouse pairs where Clip 1 performs Add filling material then Remove elastic band while Clip 2 reverses the order between identical start and goal actions" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 6 (Original Paper Diagnostic Fig.) — Two real-frame DaRA natural opposite-order examples (CC BY-NC 4.0, document regions masked).</strong> Both Panel A (Sorting → Seal box) and Panel B (Place box on table → Seal box) share identical outer actions while swapping <em>Add filling material</em> and <em>Remove elastic band</em>.</figcaption>
</figure>

The contrast between **paired forced-choice discrimination** and **full unknown-recording retrieval** is stark:

- **Supplied-hull forced two-choice (`31` opposite-order pairs):** Ordered middle-quarter visual evidence beats symmetric controls cleanly, achieving positive log-odds margin $\Delta > 0$ on **`25/31`** pairs (mean binary loss **`0.546` nats** vs `0.693` for symmetric pooling and text prior; learned signed-order head with `43,008` coefficients also hits `25/31`, `0.564` nats vs `16/31` static and `3/31` sign-reversed).
- **Unknown-recording full linked retrieval (`639` raw query families, `3,967` native windows):** Despite shrinkage-LDA improving local cell recognition (`32,203` vs `9,635` prior) and reaching `508/639` proposals at `IoU >= 0.5`, complete linked joint success stays low—`Visual ordered latent` achieves **`J = 11/639`** (`J-NLL 15.780`), beating `Visual pooled` (`6/639`) yet still trailing `Text prior + visual locator` (`46/639`, `J-NLL 6.059`)! Under matched `43,008`-parameter learned heads over `842` role-query draws, global MAP counts are `60` (order), `62` (static), `65` (magnitude), `47` (reversal), and `40` (text prior)—proving directional cues help paired assignment without dominating complete linked prediction.

### 6.3 EventKitchen Cooking Stress Test: Local Semantic Recognition vs. Linked Retrieval

Finally, on **8 original EventKitchen recordings** encoded with frozen `CLIP ViT-L/14` (`4` same-recipe pairs held out from local calibration):

- **Local zero-shot semantic recognition works cleanly:** On `233` unseen action labels absent from the complement fit, direct image–text alignment recognizes **`46/233`** on the native timestamp grid and **`50/233`** on the presentation-time grid (vs **`0/233`** for the same-scale permuted label control).
- **Full linked retrieval (`450` unknown-recording / unknown-span queries) breaks sharply:** The calibrated direct semantic model reaches **`VI = 39/450`** and same-witness **`J = 3/450`** (vs `1/450` and `0/450` permuted), with **`0` strict same-path $J$ successes** under marginal readout!

**Takeaway for ML engineers:** Local action recognition (`368/897` on NIV, `46/233` unseen on EventKitchen) and paired order discrimination (`25/31` on DaRA) are *necessary* but *nowhere near sufficient* for end-to-end grounded procedure planning. Retaining those negative and mixed diagnostics openly is what makes a benchmark paper actually useful to the next researcher.

---

## 7. Unseen Diagnostic Self-Check (`学习观` Transfer Test)

> **Check your model on an unseen scenario** (do not re-read the text first—predict the outcome and justify it):
>
> Suppose an engineering team deploys a CVSPP model on 4 candidate warehouse repair videos (`V1`–`V4`) with `IoU >= 0.5` evaluation. For one test query:
> - In `V1`, interval `[2, 7]` predicts plan `(A, B, C)` with joint probability `0.24`, and overlapping interval `[3, 8]` (`IoU = 5/7 = 0.71`) predicts `(A, B, C)` with `0.22`, while interval `[2, 7]` also assigns `0.05` to a different plan `(A, D, C)`.
> - In `V3`, an isolated interval `[10, 12]` predicts `(X, Y, Z)` with joint probability `0.38`.
>
> 1. Which `(video, interval, plan)` does **MAP** pick, and which does **Compatible-Mass (CM)** pick? Does the `0.05` mass for `(A, D, C)` inside `[2, 7]` get added to `(A, B, C)`'s compatible mass—why or why not?
> 2. Later, a teammate reports that their new baseline achieved `P = 74%` on NIV `T=3` using only start–goal text embeddings and asks to ship it as the production video-grounding planner. Which single control table in this paper immediately exposes the flaw, and what metric should replace `P` alone?
>
> *Check yourself:* (1) MAP picks `V3 [10, 12] (X, Y, Z)` (`0.38`); CM pools `V1` intervals `[2, 7]` and `[3, 8]` for the **same video and same complete plan** `(A, B, C)` → `0.24 + 0.22 = 0.46 > 0.38`, beating `V3`; the `0.05` mass for `(A, D, C)` is **excluded** because CM sums only hypotheses sharing the exact complete plan $A$. (2) Table 4a's Query-only control (`P = 71.87%` yet `J_{0.5} = 8.01%`) shows high plan accuracy alone can come from pure language priors; require joint witness success $J_{0.5}$ (and check temporal-reference projection sensitivity!).
