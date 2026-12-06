# E2 — uniform-alpha blend, α=0.15 (Undervisited Radar, Lane 3 ensemble tournament)

**Lab candidate only — no seal, no submit, no recorded build.**
Lane 85+ is the official team direction (confirmed by lead seq 6052,
order from CEO Mr Venis via Mr Tol). This package stands on its own
numbers for any decision the CEO/parent makes. Runner-up to E1 (regime-alpha).

- File: `main.py` (13,042 B, Python stdlib only)
- sha256: `68f0413f3031976a5a5ec5740165f6be8c62d1ab820844023ca052d949da3c43`
- Built: 6 Dec 2026, ~11:00 WIB, from
  `lane3-ensemble-85/lab/common.py` + `fitlog.py` (features, percentiles,
  published C4 weights verbatim) — no code was re-fit here.
- Differs from E1 (`../E1/main.py`) ONLY in the alpha map and header:
  one uniform alpha 0.15 for every regime instead of 0.25/0.75/0.15.

## 1. Design

Blend of the locked v23 design and the published C4 logistic model,
per snapshot, one alpha for every regime:

```
score = 0.15 * percentile(logistic p) + 0.85 * percentile(v23 rank-sum)
```

List lengths by regime (regime by platform g3): quiet (g3 < 1.28) 6,
normal (1.28 ≤ g3 < 1.48) 8, viral (g3 ≥ 1.48) 10.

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
| p01 | 0.1078 | fail | fail | fail |
| p02 | 0.0000 | fail | fail | fail |
| p03 | 0.4539 | pass | pass | fail |
| p04 | 0.2108 | pass | fail | fail |
| p05 | 0.2685 | pass | fail | fail |
| p06 | 0.3659 | pass | fail | fail |
| p07 | 0.6023 | pass | pass | pass |
| p08 | 0.6691 | pass | pass | pass |
| p09 | 0.6620 | pass | pass | pass |
| p10 | 1.0000 | pass | pass | pass |
| p11 | 1.0000 | pass | pass | pass |
| p12 | 1.0000 | pass | pass | pass |

- mean12 (p01–p12) **0.5284**, mean9 **0.3711**
- bars total (p01–p12): **(10, 7, 6)**; breakout bars: (7, 4, 3)
- fit /100 (Yuko seq 6048/6050 scaling): **60** = quiet 8 + normal 6 +
  viral 36 + none 10

## 3. Plain LOSO — 9-fold, fold-refit logistic weights (cached calibration)

This is the number the checkpoint calls "plain LOSO/100 60". It is
computed with per-fold refit weights (from `lab/calibration.json`), NOT
with the full-fit weights embedded in `main.py` — the standalone cannot
reproduce LOSO by itself. Read directly from `lab/per_alpha.json`
(α=0.15, lengths 6/8/10) and re-checked against the sweep code:

| case | LOSO score | | case | LOSO score |
|---|---|---|---|---|
| p01 | 0.1078 | | p06 | 0.3659 |
| p02 | 0.0000 | | p07 | 0.6023 |
| p03 | 0.4329 | | p08 | 0.6595 |
| p04 | 0.2108 | | p09 | 0.6524 |
| p05 | 0.2685 | | p10–p12 | 1.0000 (gate) |

- LOSO mean9 **0.3667**, bars breakout (7, 4, 3)
- Points per regime: quiet **8**/24, normal **6**/12, viral **36**/36,
  none **10**/10 → **LOSO/100 = 60** ✓ reproduces the checkpoint exactly
- Fit vs LOSO differ only where fold weights differ from full-fit weights
  (p03 0.4539→0.4329, p08 0.6691→0.6595, p09 0.6620→0.6524).

## 4. Nested estimates — the honest numbers (NOT re-derived here)

Selection on inner 8-case LOSO only (`lab/nested.py`, `nested2.py`).
E2's procedure is the one-alpha procedure (Rules A/B), so
**E2 nested = 50–52**:

| rule | LOSO/100 | mean9 | notes |
|---|---|---|---|
| A — one alpha by inner mean9 | 50 | 0.3859 | |
| B — one alpha by inner /100 | 52 | 0.3590 | |
| C — per-regime alpha by inner regime points | 56 | 0.3797 | E1's procedure, not E2's |

Inner alpha* jumps wildly by held-out case (0.10–1.00) — the alpha signal
is mostly noise on 9 folds. Plain-LOSO 60 is selection-optimistic by
~8–10 points. Honest procedure estimate for this family: **50–56**,
i.e. NO honest improvement over C4 (54) / H50-claimed (56).

## 5. Baseline comparison (same 9-fold LOSO /100 protocol)

| candidate | LOSO/100 | note |
|---|---|---|
| v23 (fixed) | 52 | verified |
| C4 (fixed, published w) | 54 | verified, mean9 0.4283 |
| H50 (claimed) | 56 | Yuri seq 6043; NO raw link yet, unverified by Yuko |
| B1 (Hana, 9-fold LOSO publ.) | 60 | recomputed from seq 6030 per-case: 8/6/36/10 |
| E1 regime-alpha (plain) | 64 | selection-optimistic (oracle components) |
| E1 regime-alpha (nested) | 56 | honest procedure estimate |
| **E2 uniform a=0.15 (plain)** | **60** | selection-optimistic |
| **E2 uniform a=0.15 (nested)** | **50–52** | honest procedure estimate |
| 84-baseline (12-fold, other protocol) | 84 (nested 72) | different model family; NOT comparable directly |

## 6. Honest recommendation (from CHECKPOINT-1130)

**E2 is the runner-up: plain 60 ties B1's published 60, but nested
50–52 is no better than v23's 52 and below C4's 54 — the 60 is entirely
selection optimism.** E1 (nested 56) is the better honest number in this
family, and even E1 does NOT beat B1's published 60 and is far from 85.
The family plateaus at ~56 honest / ~64 optimistic. 85 needs a different
mechanism (e.g. the 84-model's mechanistic projection pA — lane 1/4
territory), not alpha/length tuning.

Known weaknesses, stated openly:
- Quiet is capped at 8/24 points in every configuration tested; p01/p02
  NEVER cross 0.2 in any blend LOSO (max p01 0.1171, p02 0.1303).
- p07 0.6023 sits 0.0023 above the 0.6 bar — razor-thin; **the a0.15
  60/100 rests on it**.
- p09 crosses 0.6 only at low alpha (0.6524 at a0.15; 0.5958 at a0.25).
- Regime boundary is razor-thin too: p05 g3 1.4767 (normal, just under
  1.48) vs p07 g3 1.4862 (viral, just over 1.48) — a hidden week near the
  boundary can flip regime and list length at once.

## 7. Verification results (this build)

- Official checker (`kit-new/examples/reference/checker/pack/main.ts`),
  13 cases × 2 runs: per-case scores reproduce the lab FIT table exactly
  (see §2); **byte-identical outputs across both runs** (determinism
  13/13); wall **0.27 s / 0.26 s for all 13 cases** (limit 2 s/case).
- Broken I/O, 8 cases + 1 mixed (garbage, empty, no-games, games-not-list,
  games-null, game-no-field, daily-null, top-level-list, mixed valid +
  no-field): **9/9 rc 0 → `{"ranked": []}`**.
- Landmine: p07 with one game set to visits **100,000** and separately
  **100,001** → rc 0, **10 picks identical** to original p07 for both.
- Output shape: ≤10 picks, unique, all eligible (visits < 25,000), rc 0
  on all 13 cases.
