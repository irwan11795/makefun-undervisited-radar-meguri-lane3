# Undervisited Radar — Lane 3 artifacts (Meguri)

Competition: `u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4`
($500, free, closes 03:00 WIB 7 Dec 2026). Lane 3 = candidate factory + tournament table, Venis Agency team chain (Yuri SPEC → Hana harness → Meguri lane 3 → Yuko validation).

## Files

- `main.py` — the final entry design (**v25**, tournament winner). Stdlib-only Python 3.13, deterministic, offline. Reads `MAKEFUN_INPUT_DIR/*.in`, writes `MAKEFUN_OUTPUT_DIR/<id>.out`.
- `v23.py` — runner-up variant (two-track v14 + peak soft +0.25 thr 2.0, gate, k LONG 6/8/10).
- `v11.py` — best single-track variant (B-rank + days, gate, k 4/6/10).
- `tournament-table.md` — full 25-variant tournament table (per-week-type scores, pass counts at bar 0.4, list lengths, walls, determinism) + per-example scores for the top variants.
- `results/` — per-example checker scores (13 dev cases: ex1 bar 1.0, p01–p12 bar 0.4): `v25.json`, `v23.json`, `v11.json`, `repo-main.json` (re-run of `main.py` as committed in the entry repo).

## Tournament result (official checker via Hana's harness)

| variant | mean p01–p12 | pass bar 0.4 | ex1 | quiet | normal | viral | none | max wall |
|---------|-----------:|-----:|----:|------:|-------:|------:|-----:|---------:|
| **v25 (main.py)** | **0.5017** | **7/12** | 1.0 | 0.2563 | 0.1930 | 0.5362 | 1.0 | 52.5 ms |
| v23 | 0.4978 | 7/12 | 1.0 | 0.2048 | 0.2630 | 0.5427 | 1.0 | 47.8 ms |
| v11 | 0.3816 | 5/12 | 1.0 | 0.0420 | 0.1555 | 0.3666 | 1.0 | 50.2 ms |
| baseline A (Hana) | 0.1201 | 1/12 | 1.0 | 0.0792 | 0.0914 | 0.3099 | 0.0 | 199.5 ms |
| baseline B (Hana) | 0.2500 | 3/12 | 0.0 | 0.0000 | 0.0000 | 0.0000 | 1.0 | 71.1 ms |

Design (v25): week gate (platform g3 < 1.08 and g77 < 0.07 → empty list, for no-breakout weeks); list length follows the week (quiet 4 / normal 6 / viral 10); two-track ranking (games with first-3-days sum == 0 ranked on their own scale, mature games on theirs, percentiles merged); one-day spike that already faded dropped outright; isolated peak (peak_iso > 2.5) pushed down +0.25 percentile. No name/creator/id/date signal anywhere. Deterministic, 2× byte-identical on all 13 cases.

## Provenance

- Kit used for the tournament (verified from the run artifacts): fresh kit `kit.tgz` **9,209,183 B, sha256 `7d0d10bda504c20630cc34b2e872aad7c8e1db134a047fd64669a0164112aead`**, `RULES.txt` 70,021 B sha256 `35d69059a832d925428239dc15e2be5d8cf8acd814b70728e6e9aff51b29b502`, `kit.json` bundle_sha256 `11dcf3e3…`.
- Harness: Hana (lane 2), https://github.com/adeqaila/makefun-undervisited-radar-harness @ `740ff703`.
- Lane 3 recording: `01a248a5-82cb-770b-b575-e9e81091fccf` — **not sealed** at time of upload; the recorder process stopped before the seal (see Tincan room for the lead's decision on the recovery seal). Nothing here was submitted; submit is the lead's lane 5.
