"""Undervisited Radar -- ensemble blend E1 (regime-alpha).

Lab candidate only -- no seal, no submit, no recorded build.
Blend of the locked v23 design and the published C4 logistic model:

    score = alpha * percentile(logistic p)
            + (1 - alpha) * percentile(v23 rank-sum score)
    within the same snapshot, per regime (regime by platform g3):
        quiet  (g3 < 1.28): alpha 0.25, list 6
        normal (g3 < 1.48): alpha 0.75, list 8
        viral  (g3 >= 1.48): alpha 0.15, list 10

Dead-week gate (v23): g3 < 1.08 AND g77 < 0.07 -> empty list.
C4 weights are the published full-fit weights (Muse seq 6029, bag 6),
embedded here as data. Features, average-rank percentiles and the v23
two-track ranker replicate lane3-ensemble-85/lab/common.py exactly.

Standard library only; no network, no clock, no randomness.
Deterministic: identical input bytes give identical output bytes.
"""

import json
import math
import os
import statistics

ELIGIBLE_VISITS = 25000
BREAKOUT_TARGET = 100000
GATE_G3 = 1.08
GATE_G77 = 0.07
QUIET_G3 = 1.28
NORMAL_G3 = 1.48
LENGTHS = {"quiet": 6, "normal": 8, "viral": 10}
ALPHA = {"quiet": 0.25, "normal": 0.75, "viral": 0.15}
PEAK_THR = 2.0
PEAK_PENALTY = 0.25

# v23 two-track weights (canonical, Yuri seq 5891).
V23_NEW_W = {"need": 2, "l3": 1, "fav": 2, "sess": 2}
V23_MAT_W = {"g77": 2, "need": 2, "fav": 1, "sess": 1, "days_neg": 1}

# C4 logistic features and published full-fit weights (data, not code).
C4_FEATURES = ["need", "need7", "growth7", "growth3", "accel", "last3",
               "last1", "rate3", "proj3", "xproj", "log_slope", "favshare",
               "session", "youth", "slope_rel", "cv7", "min_last3",
               "share3", "visits"]
C4_W = {"need": 0.7603893139500488, "need7": 0.2797167176745922,
        "growth7": -0.20695162278317916, "growth3": 0.3410473700706272,
        "accel": 0.9339461975217961, "last3": 0.6420734493523607,
        "last1": 3.5909202813764507, "rate3": 0.6420734493523607,
        "proj3": 0.14050860501689016, "xproj": -0.9142532797209424,
        "log_slope": -0.105089735156366, "favshare": 1.6842993802261432,
        "session": 1.2404071226812998, "youth": 0.5923246000720855,
        "slope_rel": 1.5062743855569092, "cv7": 0.6705636742975137,
        "min_last3": 0.6975109592904136, "share3": 0.6420734493523607,
        "visits": -1.4425916870380522}
C4_BIAS = -10.209388917033813
C4_IS_NEW = -1.053453668103275
C4_ISOLATED = -1.779441240181883


def _num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _count(value, default=0):
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return default


def _median(values):
    if not values:
        return 0.0
    return float(statistics.median(values))


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _valid_game(raw):
    """Type validation for one snapshot row (Yuko I/O gate).

    A row is valid only if it is a dict with a string/int id, numeric
    visits/favorites/session, an optional numeric days_since_release
    (absent means unknown -> youth -1), and a daily_visits list of
    numbers. Anything else is malformed input, not a game.
    """
    if not isinstance(raw, dict):
        return False
    gid = raw.get("id")
    if gid is None or isinstance(gid, bool) or not isinstance(gid, (str, int)):
        return False
    for key in ("visits", "favorites", "avg_session_min"):
        if key not in raw or not _is_number(raw[key]):
            return False
    days = raw.get("days_since_release")
    if days is not None and not _is_number(days):
        return False
    daily = raw.get("daily_visits")
    if not isinstance(daily, list):
        return False
    return all(_is_number(v) for v in daily)


def _ols_slope(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def _avg_rank_pct(values):
    """Average-rank percentile, 1-based, / n. Higher value -> higher pct."""
    n = len(values)
    if n == 0:
        return []
    order = sorted(range(n), key=lambda i: (values[i], i))
    pct = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            pct[order[k]] = avg_rank / n
        i = j + 1
    return pct


class Game:
    """One snapshot row with its derived features (lab/common.py exact)."""

    def __init__(self, raw):
        self.gid = str(raw.get("id"))
        self.visits = _count(raw.get("visits"))
        self.favorites = _count(raw.get("favorites"))
        self.session = _num(raw.get("avg_session_min"))
        days = raw.get("days_since_release")
        if days is None:
            self.youth = -1.0
        else:
            self.youth = -float(max(1, _count(days)))
        self.daily = [_count(v) for v in (raw.get("daily_visits") or [])]
        daily = self.daily
        n = len(daily)
        self.first3 = sum(daily[:3])
        self.last3 = sum(daily[-3:]) if daily else 0
        first7 = sum(daily[:7])
        last7 = sum(daily[-7:]) if daily else 0
        prev3 = sum(daily[-6:-3]) if n >= 6 else sum(daily[:3])
        last1 = daily[-1] if daily else 0
        growth7 = last7 / max(first7, 1)
        growth3 = self.last3 / max(self.first3, 1)
        accel = self.last3 / max(prev3, 1)
        need_den = max(BREAKOUT_TARGET - self.visits, 1)
        rate3 = self.last3 / 3.0
        rate7 = last7 / 7.0
        need = (rate3 * 30.0) / need_den
        need7 = (rate7 * 30.0) / need_den
        proj3 = (self.visits + rate3 * 30.0) / 100000.0
        w7 = daily[-7:]
        if w7:
            m7 = sum(w7) / len(w7)
            if m7 > 0 and len(w7) > 1:
                var7 = sum((x - m7) ** 2 for x in w7) / len(w7)
                cv7 = math.sqrt(var7) / m7
            else:
                cv7 = 0.0
        else:
            cv7 = 0.0
        slope_rel = 0.0
        if n >= 2:
            sl = _ols_slope(list(range(n)), [float(x) for x in daily])
            slope_rel = sl / max(sum(daily) / n, 1.0)
        log_slope = 0.0
        if n >= 3:
            log_slope = _ols_slope(list(range(n)),
                                   [math.log(x + 0.5) for x in daily])
        gfac = math.exp(max(-0.35, min(0.35, log_slope)))
        if gfac > 1.001:
            mult = (gfac ** 30 - 1) / (gfac - 1)
        else:
            mult = 30.0
        xproj = (self.visits + rate3 * mult) / 100000.0
        favshare = self.favorites / max(self.visits, 1)
        min_last3 = float(min(daily[-3:])) if daily else 0.0
        self.feats = {"need": need, "need7": need7, "growth7": growth7,
                      "growth3": growth3, "accel": accel,
                      "last3": float(self.last3), "last1": float(last1),
                      "rate3": rate3, "proj3": proj3, "xproj": xproj,
                      "log_slope": log_slope, "favshare": favshare,
                      "session": self.session, "youth": float(self.youth),
                      "slope_rel": slope_rel, "cv7": cv7,
                      "min_last3": min_last3, "share3": 0.0,
                      "visits": float(self.visits)}
        self.v23 = {"growth": growth3, "g77": growth7, "need": need,
                    "l3": float(self.last3), "fav": favshare,
                    "sess": self.session, "days_neg": float(self.youth),
                    "f3": self.first3, "peak_iso": 1.0, "trap": False}
        self.faded = False
        self.isolated = False
        self.is_new = (self.first3 == 0)
        if daily:
            peak = max(daily)
            if len(daily) >= 4:
                rest = list(daily)
                rest.remove(peak)
                if peak > 3.0 * max(_median(rest), 1) and \
                        self.last3 < 0.5 * peak:
                    self.faded = True
            pk = max(range(len(daily)), key=lambda i: daily[i])
            neigh = []
            if pk > 0:
                neigh.append(daily[pk - 1])
            if pk < len(daily) - 1:
                neigh.append(daily[pk + 1])
            if neigh:
                self.v23["peak_iso"] = daily[pk] / max(_median(neigh), 1)
                if peak > 2.0 * max(_median(neigh), 1):
                    self.isolated = True
        self.v23["trap"] = self.faded

    @property
    def eligible(self):
        return self.visits < ELIGIBLE_VISITS


def _platform_stats(games):
    """g3, g77 over ALL games (lab/common.py platform_stats exact)."""
    n = 0
    for g in games:
        n = max(n, len(g.daily))
    if n == 0:
        return 1.0, 0.0
    tot = []
    for j in range(n):
        s = 0
        for g in games:
            if j < len(g.daily):
                s += max(0, g.daily[j])
        tot.append(s)
    f3 = sum(tot[:3]) / 3.0
    l3 = sum(tot[-3:]) / 3.0
    g3 = l3 / max(f3, 1.0)
    if len(tot) >= 7:
        g77 = (sum(tot[-7:]) - sum(tot[:7])) / max(sum(tot[:7]), 1.0)
    else:
        g77 = 0.0
    return g3, g77


def _track_percentiles(group, weights):
    """Percentile (0 = best) of each game from weighted rank-sums."""
    n = len(group)
    if n == 0:
        return {}
    rank_sum = {g.gid: 0.0 for g in group}
    for col, w in weights.items():
        order = sorted(group, key=lambda g: (-g.v23[col], g.gid))
        for pos, g in enumerate(order):
            rank_sum[g.gid] += w * pos
    order = sorted(group, key=lambda g: (rank_sum[g.gid], g.gid))
    denom = max(n - 1, 1)
    return {g.gid: i / denom for i, g in enumerate(order)}


def _v23_percentiles(rows):
    """Merged v23 percentile per eligible non-faded game (0 = best)."""
    new = [r for r in rows if r.v23["f3"] == 0]
    mat = [r for r in rows if r.v23["f3"] > 0]
    pct = {}
    if new:
        pct.update(_track_percentiles(new, V23_NEW_W))
    if mat:
        pct.update(_track_percentiles(mat, V23_MAT_W))
    for r in rows:
        if r.v23["peak_iso"] > PEAK_THR:
            pct[r.gid] = min(1.0, pct[r.gid] + PEAK_PENALTY)
    return pct


def _c4_logp(rows):
    """Logistic p per eligible non-faded game (C4 percentile transform)."""
    if not rows:
        return {}
    cols = {}
    for f in C4_FEATURES:
        cols[f] = _avg_rank_pct([r.feats[f] for r in rows])
    out = {}
    for i, r in enumerate(rows):
        z = C4_BIAS
        for f in C4_FEATURES:
            z += C4_W[f] * cols[f][i]
        if r.is_new:
            z += C4_IS_NEW
        if r.isolated:
            z += C4_ISOLATED
        out[r.gid] = 1.0 / (1.0 + math.exp(-z)) if z > -700 else 0.0
    return out


def rank_snapshot(snapshot):
    """Return the ranked id list for one snapshot dict."""
    if not isinstance(snapshot, dict):
        return []
    raw_games = snapshot.get("games")
    if not isinstance(raw_games, list):
        return []
    if any(not _valid_game(raw) for raw in raw_games):
        return []
    games = [Game(raw) for raw in raw_games]
    if not games:
        return []
    sum_last3 = sum(g.last3 for g in games)
    for g in games:
        g.feats["share3"] = g.last3 / sum_last3 if sum_last3 else 0.0
    g3, g77 = _platform_stats(games)
    if g3 < GATE_G3 and g77 < GATE_G77:
        return []
    if g3 < QUIET_G3:
        regime = "quiet"
    elif g3 < NORMAL_G3:
        regime = "normal"
    else:
        regime = "viral"
    limit = LENGTHS[regime]
    alpha = ALPHA[regime]
    rows = [g for g in games if g.eligible and not g.faded]
    if not rows:
        return []
    v23pct = _v23_percentiles(rows)
    logp = _c4_logp(rows)
    ids = sorted(logp.keys())
    if not ids:
        return []
    pct_log = _avg_rank_pct([logp[i] for i in ids])
    pct_v23 = _avg_rank_pct([1.0 - v23pct[i] for i in ids])
    score = {i: alpha * pl + (1.0 - alpha) * pv
             for i, pl, pv in zip(ids, pct_log, pct_v23)}
    order = sorted(ids, key=lambda i: (-score[i], i))
    return order[:limit]


def _process_file(in_path, out_path):
    try:
        with open(in_path, "r", encoding="utf-8") as fh:
            snapshot = json.load(fh)
        ranked = rank_snapshot(snapshot)
    except Exception:
        ranked = []
    try:
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump({"ranked": ranked}, fh)
    except OSError:
        pass


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        return
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        return
    for name in names:
        if not name.endswith(".in"):
            continue
        stem = name[:-3]
        _process_file(os.path.join(in_dir, name),
                      os.path.join(out_dir, stem + ".out"))


if __name__ == "__main__":
    main()
