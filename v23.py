#!/usr/bin/env python3
"""Undervisited Radar candidate v23 -- lane 3 tournament variant.
Stdlib only, deterministic, offline. Reads MAKEFUN_INPUT_DIR/*.in,
writes MAKEFUN_OUTPUT_DIR/<id>.out as {"ranked": [...]}.
Design: two-track v14 + peak soft +0.25 thr 2.0, gate, LONG k 6/8/10
"""
import json
import os
import sys

MAX_PICKS = 10
ELIGIBLE = 25000
NEW_W = {'need': 2, 'l3': 1, 'fav': 2, 'sess': 2}
MAT_W = {'g77': 2, 'need': 2, 'fav': 1, 'sess': 1, 'days_neg': 1}
K_QUIET = 6
K_NORMAL = 8
USE_GATE = True
PEAK_SOFT = True   # add PEAK_PEN percentile to peak_iso>PEAK_THR games
PEAK_THR = 2.0
PEAK_PEN = 0.25


def _med(vals):
    v = sorted(vals)
    n = len(v)
    if n == 0:
        return 0.0
    if n % 2:
        return float(v[n // 2])
    return (v[n // 2 - 1] + v[n // 2]) / 2.0


def _signals(g):
    daily = [max(0, int(x)) for x in (g.get("daily_visits") or [])]
    visits = max(0, int(g.get("visits") or 0))
    fav = max(0, int(g.get("favorites") or 0))
    sess = float(g.get("avg_session_min") or 0.0)
    days = max(1, int(g.get("days_since_release") or 1))
    f3 = sum(daily[:3])
    l3 = sum(daily[-3:]) if daily else 0
    f7 = sum(daily[:7])
    l7 = sum(daily[-7:]) if daily else 0
    growth = l3 / max(f3, 1)
    g77 = l7 / max(f7, 1)
    need = (l3 / 3.0 * 30.0) / max(100000 - visits, 1)
    trap = False
    if len(daily) >= 4 and daily:
        peak = max(daily)
        rest = list(daily)
        rest.remove(peak)
        if peak > 3.0 * max(_med(rest), 1) and l3 < 0.5 * peak:
            trap = True
    peak_iso = 1.0
    if daily:
        pk = max(range(len(daily)), key=lambda i: daily[i])
        neigh = []
        if pk > 0:
            neigh.append(daily[pk - 1])
        if pk < len(daily) - 1:
            neigh.append(daily[pk + 1])
        if neigh:
            peak_iso = daily[pk] / max(_med(neigh), 1)
    return {"id": str(g.get("id")), "visits": visits, "f3": f3,
             "growth": growth, "g77": g77, "need": need,
             "l3": float(l3), "fav": fav / max(visits, 1),
             "sess": sess, "days": days, "trap": trap,
             "peak_iso": peak_iso, "days_neg": -float(days)}


def _platform(games):
    n = 0
    for g in games:
        n = max(n, len(g.get("daily_visits") or []))
    if n == 0:
        return 1.0, 0.0
    tot = []
    for j in range(n):
        s = 0
        for g in games:
            d = g.get("daily_visits") or []
            if j < len(d):
                s += max(0, int(d[j]))
        tot.append(s)
    f3 = sum(tot[:3]) / 3.0
    l3 = sum(tot[-3:]) / 3.0
    g3 = l3 / max(f3, 1.0)
    if len(tot) >= 7:
        g77 = (sum(tot[-7:]) - sum(tot[:7])) / max(sum(tot[:7]), 1.0)
    else:
        g77 = 0.0
    return g3, g77


def _track_pct(group, weights):
    """Percentile (0=best) of each game under rank-sum within its track."""
    rs = {r["id"]: 0.0 for r in group}
    for col, w in weights.items():
        order = sorted(group, key=lambda r: (-r[col], r["id"]))
        for pos, r in enumerate(order):
            rs[r["id"]] += w * pos
    order = sorted(group, key=lambda r: (rs[r["id"]], r["id"]))
    denom = max(len(group) - 1, 1)
    return {r["id"]: i / denom for i, r in enumerate(order)}


def rank_snapshot(snap):
    games = snap.get("games") or []
    g3, g77 = _platform(games)
    if USE_GATE and g3 < 1.08 and g77 < 0.07:
        return []
    if g3 < 1.28:
        k = K_QUIET
    elif g3 < 1.48:
        k = K_NORMAL
    else:
        k = MAX_PICKS
    rows = []
    for g in games:
        try:
            visits = int(g.get("visits") or 0)
        except (TypeError, ValueError):
            continue
        if visits >= ELIGIBLE:
            continue
        s = _signals(g)
        if s["trap"]:
            continue
        rows.append(s)
    if not rows:
        return []
    new = [r for r in rows if r["f3"] == 0]
    mat = [r for r in rows if r["f3"] > 0]
    pct = {}
    if new:
        pct.update(_track_pct(new, NEW_W))
    if mat:
        pct.update(_track_pct(mat, MAT_W))
    if PEAK_SOFT:
        for r in rows:
            if r["peak_iso"] > PEAK_THR:
                pct[r["id"]] = min(1.0, pct[r["id"]] + PEAK_PEN)
    ordered = sorted(rows, key=lambda r: (pct[r["id"]], r["id"]))
    return [r["id"] for r in ordered[:k]]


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
        cid = name[:-3]
        try:
            with open(os.path.join(in_dir, name), "r",
                      encoding="utf-8") as fh:
                snap = json.load(fh)
            picks = rank_snapshot(snap)
        except Exception:
            picks = []
        try:
            with open(os.path.join(out_dir, cid + ".out"), "w",
                      encoding="utf-8") as fh:
                fh.write(json.dumps({"ranked": picks}))
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
