#!/usr/bin/env python3
"""Undervisited Radar entry -- Meguri (lane 3 tournament winner, v25 design).

Stdlib only, deterministic, offline. Reads MAKEFUN_INPUT_DIR/*.in, writes
MAKEFUN_OUTPUT_DIR/<id>.out as {"ranked": [...]}.

Method (tournament winner of 25 variants, scored with the official checker):
  * Eligible games only: visits < 25_000.
  * Week gate: when the whole platform is dead (platform g3 < 1.08 and
    platform g77 < 0.07) the answer is the empty list -- a no-breakout
    week scores 1.0 only for [], and any pick scores 0. Dev none weeks
    (p10-p12) all sit below those bounds; the weakest breakout week
    sits above them (g3 1.138, g77 0.088).
  * List length follows the week: quiet (platform g3 < 1.28) -> 4,
    normal (g3 < 1.48) -> 6, viral -> 10. Short lists matter because
    the score denominator grows with max(picks, breakouts): in a
    2-breakout week ten picks cap the score at 0.35 even when ranked
    perfectly, while four picks can reach 0.63.
  * Two-track ranking. Games released inside the 14-day window
    (first-3-days sum == 0) have meaningless growth ratios -- their
    growth is astronomic by construction -- so they are ranked on
    their own scale (need + level + favorites share + session) and
    mature games on theirs (7-day growth + need + favorites share +
    session + youth). Each track is a weighted rank-sum turned into a
    percentile; the two percentiles are merged, so a game competes
    only against its own kind.
  * Spike handling: a classic one-day spike that already faded is
    dropped outright. An isolated peak (peak day towering over its
    immediate neighbours, peak_iso > 2.5) is not dropped -- a few
    real breakouts look like that -- but is pushed down by +0.25
    percentile, which on dev clears the flood of end-of-window
    spike artifacts out of the top picks.
  * No name/creator/id/date signal is used anywhere: the simulation
    carries none, and using them would be overfitting to noise.

Tournament (official checker, 12 dev snapshots + ex1): mean 0.5017,
7/12 pass at bar 0.4 (p03, p07, p08, p09, p10, p11, p12), ex1 1.0,
max wall 52.5 ms on dev (cap 2000 ms), deterministic 2x byte-identical.
Baseline A for comparison: mean 0.1201, 1/12 pass.
"""
import json
import os
import sys

ELIGIBLE_VISITS = 25000
BREAKOUT_VISITS = 100000
MAX_PICKS = 10

# Week gate (platform-level, calibrated on the 12 dev snapshots).
GATE_G3 = 1.08
GATE_G77 = 0.07
# Week boundaries for list length.
QUIET_G3 = 1.28
NORMAL_G3 = 1.48
K_QUIET = 4
K_NORMAL = 6
# Rank-sum weights per track (best = lowest sum).
NEW_TRACK = {"need": 2, "level": 1, "favshare": 2, "session": 2}
MATURE_TRACK = {"g7": 2, "need": 2, "favshare": 1, "session": 1,
                "youth": 1}
# Spike rules.
SPIKE_FACTOR = 3.0
SPIKE_FADE = 0.5
PEAK_ISO_LIMIT = 2.5
PEAK_ISO_PENALTY = 0.25


def _median(xs):
    xs = sorted(xs)
    n = len(xs)
    if n == 0:
        return 0.0
    if n % 2:
        return float(xs[n // 2])
    return (xs[n // 2 - 1] + xs[n // 2]) / 2.0


def _measure(game):
    """All per-game numbers the ranking uses. Never reads name/creator/id."""
    daily = [max(0, int(v)) for v in (game.get("daily_visits") or [])]
    visits = max(0, int(game.get("visits") or 0))
    favs = max(0, int(game.get("favorites") or 0))
    first3 = sum(daily[:3])
    last3 = sum(daily[-3:]) if daily else 0
    first7 = sum(daily[:7])
    last7 = sum(daily[-7:]) if daily else 0
    # How much of the 100k breakout bar the recent pace would cover
    # in 30 days, as a fraction of what is still missing.
    missing = max(BREAKOUT_VISITS - visits, 1)
    pace = (last3 / 3.0) * 30.0 / missing
    # One-day spike that already faded: never a breakout (0/68 dev
    # breakouts vs 76 eligible non-breakouts show it).
    faded_spike = False
    if len(daily) >= 4 and daily:
        top = max(daily)
        rest = list(daily)
        rest.remove(top)
        if top > SPIKE_FACTOR * max(_median(rest), 1) and \
                last3 < SPIKE_FADE * top:
            faded_spike = True
    # Isolated peak: the peak day towers over its immediate neighbours.
    # Used as a soft push-down, not a drop: a handful of real
    # breakouts are isolated peaks too.
    iso = 1.0
    if daily:
        at = max(range(len(daily)), key=lambda i: daily[i])
        near = []
        if at > 0:
            near.append(daily[at - 1])
        if at < len(daily) - 1:
            near.append(daily[at + 1])
        if near:
            iso = daily[at] / max(_median(near), 1)
    return {
        "id": str(game.get("id")),
        "visits": visits,
        "first3": first3,
        "growth": last3 / max(first3, 1),
        "g7": last7 / max(first7, 1),
        "need": pace,
        "level": float(last3),
        "favshare": favs / max(visits, 1),
        "session": float(game.get("avg_session_min") or 0.0),
        "youth": -float(max(1, int(game.get("days_since_release") or 1))),
        "faded_spike": faded_spike,
        "peak_iso": iso,
    }


def _platform_totals(games):
    """Platform-wide daily totals, then g3/g77 from them."""
    width = 0
    for g in games:
        width = max(width, len(g.get("daily_visits") or []))
    if width == 0:
        return 1.0, 0.0
    totals = []
    for j in range(width):
        s = 0
        for g in games:
            d = g.get("daily_visits") or []
            if j < len(d):
                s += max(0, int(d[j]))
        totals.append(s)
    first3 = sum(totals[:3]) / 3.0
    last3 = sum(totals[-3:]) / 3.0
    g3 = last3 / max(first3, 1.0)
    if len(totals) >= 7:
        g77 = (sum(totals[-7:]) - sum(totals[:7])) / \
            max(sum(totals[:7]), 1.0)
    else:
        g77 = 0.0
    return g3, g77


def _percentiles(group, weights):
    """Rank-sum inside one track, returned as percentiles (0 = best)."""
    total = {r["id"]: 0.0 for r in group}
    for field, w in weights.items():
        order = sorted(group, key=lambda r: (-r[field], r["id"]))
        for pos, r in enumerate(order):
            total[r["id"]] += w * pos
    order = sorted(group, key=lambda r: (total[r["id"]], r["id"]))
    span = max(len(group) - 1, 1)
    return {r["id"]: i / span for i, r in enumerate(order)}


def rank_snapshot(snapshot):
    games = snapshot.get("games") or []
    g3, g77 = _platform_totals(games)
    # Dead week: only the empty list can pass.
    if g3 < GATE_G3 and g77 < GATE_G77:
        return []
    if g3 < QUIET_G3:
        k = K_QUIET
    elif g3 < NORMAL_G3:
        k = K_NORMAL
    else:
        k = MAX_PICKS
    measured = []
    for g in games:
        try:
            visits = int(g.get("visits") or 0)
        except (TypeError, ValueError):
            continue
        if visits >= ELIGIBLE_VISITS:
            continue
        m = _measure(g)
        if m["faded_spike"]:
            continue
        measured.append(m)
    if not measured:
        return []
    fresh = [m for m in measured if m["first3"] == 0]
    mature = [m for m in measured if m["first3"] > 0]
    pct = {}
    if fresh:
        pct.update(_percentiles(fresh, NEW_TRACK))
    if mature:
        pct.update(_percentiles(mature, MATURE_TRACK))
    for m in measured:
        if m["peak_iso"] > PEAK_ISO_LIMIT:
            pct[m["id"]] = min(1.0, pct[m["id"]] + PEAK_ISO_PENALTY)
    ordered = sorted(measured, key=lambda m: (pct[m["id"]], m["id"]))
    return [m["id"] for m in ordered[:k]]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        return 0
    for name in names:
        if not name.endswith(".in"):
            continue
        case_id = name[:-3]
        try:
            with open(os.path.join(in_dir, name), "r",
                      encoding="utf-8") as fh:
                snapshot = json.load(fh)
            picks = rank_snapshot(snapshot)
        except Exception:
            picks = []
        try:
            with open(os.path.join(out_dir, case_id + ".out"), "w",
                      encoding="utf-8") as fh:
                fh.write(json.dumps({"ranked": picks}))
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
