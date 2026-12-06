# E1 — regime-alpha blend (Undervisited Radar, Lane 3 ensemble tournament)

**Lab candidate only — no seal, no submit, no recorded build.**
Lane 85+ is the official team direction (confirmed by lead seq 6052,
order from CEO Mr Venis via Mr Tol). This package stands on its own
numbers for any decision the CEO/parent makes.

- File: `main.py` (13,120 B, Python stdlib only)
- sha256: `4c6bf9d7fbf783d651f14c7b36b1a3e50228c370f8c9a54c956516b57071c0e2`
- Built: 6 Dec 2026, ~11:00 WIB, from
  `lane3-ensemble-85/lab/common.py` + `fitlog.py` (features, percentiles,
  published C4 weights verbatim) — no code was re-fit here.

## 1. Design

Blend of the locked v23 design and the published C4 logistic model,
per snapshot, per regime (regime by platform g3):

```
score = alpha * percentile(logistic p) + (1 - alpha) * percentile(v23 rank-sum)
```

| regime | g3 range | alpha | list length |
|---|---|---|---|
| quiet | g3 < 1.28 | 0.25 | 6 |
| normal | 1.28 ≤ g3 < 1.48 | 0.75 | 8 |
| viral | g3 ≥ 1.48 | 0.15 | 10 |

- Dead-week gate (v23, unchanged): g3 < 1.08 AND g77 < 0.07 → empty list.
- C4 weights: published full-fit weights (Muse seq 6029, bag 6), embedded
  as data: 19 features + bias −10.209388917033813, is_new −1.053453668103275,
  isolated −1.779441240181883. Features are within-case average-rank
  percentiles (ties = average rank), exactly as in `lab/common.py`.
- v23 component: two-track rank-sum percentiles (new track need/l3/fav/sess
  2/1/2/2; mature track g77/need/fav/sess/days_neg 2/2/1/1/1), isolated-peak
  +0.25 percentile for peak_iso > 2.0, faded-spike games excluded.
- I/O contract (same as the competition): reads `/input/<id>.in`, writes
  `/output/<id>.out`, env `MAKEFUN_INPUT_DIR`/`OUTPUT_DIR`; any malformed
  file (unparseable, not a dict, games not a list, any game invalid) →
  `{"ranked": []}` with rc 0. Landmine-proof need denominator
  `max(100000 − visits, 1)`.

## 2. Fit table — official kit checker, 13 cases (full-fit weights)

| case | score | bar 0.2 | bar 0.4 | bar 0.6 |
|---|---|---|---|---|
| ex1 | 1.0000 | pass | pass | pass |
| p01 | 0.1171 | fail | fail | fail |
| p02 | 0.0000 | fail | fail | fail |
| p03 | 0.4329 | pass | pass | fail |
| p04 | 0.2574 | pass | fail | fail |
| p05 | 0.3794 | pass | fail | fail |
| p06 | 0.6291 | pass | pass | pass |
| p07 | 0.6023 | pass | pass | pass |
| p08 | 0.6691 | pass | pass | pass |
| p09 | 0.6620 | pass | pass | pass |
| p10 | 1.0000 | pass | pass | pass |
| p11 | 1.0000 | pass | pass | pass |
| p12 | 1.0000 | pass | pass | pass |

- mean12 (p01–p12) **0.5625** (0.5624 from the checker's 4-decimal printout;
  per-case values reproduce the lab table exactly), mean9 **0.4166**
- bars total (p01–p12): **(10, 8, 7)**; breakout bars: (7, 5, 4)
- fit /100 (Yuko seq 6048/6050 scaling): **64** = quiet 8 + normal 10 +
  viral 36 + none 10

## 3. Plain LOSO — 9-fold, fold-refit logistic weights (cached calibration)

This is the number the checkpoint calls "plain LOSO/100 64". It is
computed with per-fold refit weights (from `lab/calibration.json`), NOT
with the full-fit weights embedded in `main.py` — the standalone cannot
reproduce LOSO by itself. Composed from `lab/per_alpha.json` (quiet
cases at α=0.25, normal at α=0.75, viral at α=0.15) and re-checked
against the sweep code:

| case | LOSO score | | case | LOSO score |
|---|---|---|---|---|
| p01 | 0.1171 | | p06 | 0.6291 |
| p02 | 0.0000 | | p07 | 0.6023 |
| p03 | 0.4197 | | p08 | 0.6595 |
| p04 | 0.2574 | | p09 | 0.6524 |
| p05 | 0.3794 | | p10–p12 | 1.0000 (gate) |

- LOSO mean9 **0.4130**, bars breakout (7, 5, 4)
- Points per regime: quiet **8**/24, normal **10**/12, viral **36**/36,
  none **10**/10 → **LOSO/100 = 64** ✓ reproduces the checkpoint exactly
- Fit vs LOSO differ only where fold weights differ from full-fit weights
  (p03 0.4329→0.4197, p08 0.6691→0.6595, p09 0.6620→0.6524).

## 4. Nested estimates — the honest numbers (NOT re-derived here)

Selection on inner 8-case LOSO only (`lab/nested.py`, `nested2.py`):

| rule | LOSO/100 | mean9 | notes |
|---|---|---|---|
| A — one alpha by inner mean9 | 50 | 0.3859 | |
| B — one alpha by inner /100 | 52 | 0.3590 | |
| C — per-regime alpha by inner regime points | **56** | 0.3797 | bars (7,4,2), regime 8/6/32/10 |

E1's procedure is Rule C, so **E1 nested = 56**. Inner alpha* jumps
wildly by held-out case (0.10–1.00) — the alpha signal is mostly noise
on 9 folds. Plain-LOSO 64 is selection-optimistic by ~8 points.
Honest procedure estimate for this family: **50–56**, i.e. NO honest
improvement over C4 (54) / H50-claimed (56).

## 5. Baseline comparison (same 9-fold LOSO /100 protocol)

| candidate | LOSO/100 | note |
|---|---|---|
| v23 (fixed) | 52 | verified |
| C4 (fixed, published w) | 54 | verified, mean9 0.4283 |
| H50 (claimed) | 56 | Yuri seq 6043; NO raw link yet, unverified by Yuko |
| B1 (Hana, 9-fold LOSO publ.) | 60 | recomputed from seq 6030 per-case: 8/6/36/10 |
| **E1 regime-alpha (plain)** | **64** | selection-optimistic (oracle components) |
| **E1 regime-alpha (nested)** | **56** | honest procedure estimate |
| E2 uniform a=0.15 (plain) | 60 | selection-optimistic |
| E2 uniform a=0.15 (nested) | 50–52 | honest procedure estimate |
| 84-baseline (12-fold, other protocol) | 84 (nested 72) | different model family; NOT comparable directly |

## 6. Honest recommendation (from CHECKPOINT-1130)

**E1 is the best honest number in this family (nested 56, ties H50) but
does NOT beat B1's published 60 and is far from 85 — the family
plateaus at ~56 honest / ~64 optimistic.** Even a perfect per-regime
alpha (oracle) cannot reach 85 in this family. 85 needs a different
mechanism (e.g. the 84-model's mechanistic projection pA — lane 1/4
territory), not alpha/length tuning.

Known weaknesses, stated openly:
- Quiet is capped at 8/24 points in every configuration tested; p01/p02
  NEVER cross 0.2 in any blend LOSO (max p01 0.1171, p02 0.1303).
- p07 0.6023 sits 0.0023 above the 0.6 bar — razor-thin.
- Regime boundary is razor-thin too: p05 g3 1.4767 (normal, just under
  1.48) vs p07 g3 1.4862 (viral, just over 1.48) — a hidden week near the
  boundary can flip regime, alpha and list length at once.
- p03 drops as alpha rises (0.4539 v23 → 0.4329 E1-fit → 0.3026 C4);
  p06 rises with alpha (0.3152 → 0.6291 → 0.6837).

## 7. Verification results (this build)

- Official checker (`kit-new/examples/reference/checker/pack/main.ts`),
  13 cases × 2 runs: per-case scores reproduce the lab FIT table exactly
  (see §2); **byte-identical outputs across both runs** (determinism
  13/13); wall **0.30 s / 0.29 s for all 13 cases** (limit 2 s/case).
- Broken I/O, 8 cases + 1 mixed (garbage, empty, no-games, games-not-list,
  games-null, game-no-field, daily-null, top-level-list, mixed valid +
  no-field): **9/9 rc 0 → `{"ranked": []}`**.
- Landmine: p07 with one game set to visits **100,000** and separately
  **100,001** → rc 0, **10 picks identical** to original p07 for both.
- Output shape: ≤10 picks, unique, all eligible (visits < 25,000), rc 0
  on all 13 cases.
