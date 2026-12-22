"""MuMoMet figure data (v4): the data contract (readers and writers for the files each figure
script expects, spec section 4) and REFERENCE implementations of the analysis steps the
figures depend on.

The reference implementations follow the Draft 51 Methods text and Rainer's weighting rule
("pieces weighted equally; takes within a piece not weighted, events pooled across the takes
of a piece"). They have NOT been validated against Sagar's pipeline: use them to check
results or as a starting point, not as the analysis of record. Kernel, bandwidth, band type
and resampling scheme are open (spec D19, D8; Nori Jacoby decides on bands).
"""
import os, json, csv
import numpy as np

# ================================================================ curves.csv / takes_curves.csv / n.csv
CURVE_COLS = ['panel', 'row', 'variant', 'x', 'y', 'lo', 'hi']
TAKE_COLS = ['panel', 'row', 'variant', 'take', 'x', 'y']

def write_curves(path, records):
    """records: iterable of dicts panel, row, [variant], x, y, [lo], [hi] (arrays on one grid).
    y is the density as estimated (NOT scaled); scaling is done by the plotting code."""
    with open(path, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(CURVE_COLS)
        for r in records:
            x = np.asarray(r['x']); n = len(x)
            lo = r.get('lo'); hi = r.get('hi')
            for i in range(n):
                w.writerow([r['panel'], r['row'], r.get('variant', 'main'), f'{x[i]:.6g}', f'{r["y"][i]:.6g}',
                            '' if lo is None else f'{lo[i]:.6g}', '' if hi is None else f'{hi[i]:.6g}'])

def write_take_curves(path, records):
    """records: dicts panel, row, [variant], take, x, y (one per take)."""
    with open(path, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(TAKE_COLS)
        for r in records:
            for xi, yi in zip(r['x'], r['y']):
                w.writerow([r['panel'], r['row'], r.get('variant', 'main'), r['take'], f'{xi:.6g}', f'{yi:.6g}'])

def write_n(path, records):
    """records: dicts panel, row, n_takes, n_cycles, n_events (n_events = events, IOIs or estimates)."""
    with open(path, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['panel', 'row', 'n_takes', 'n_cycles', 'n_events'])
        for r in records:
            w.writerow([r['panel'], r['row'], r.get('n_takes', ''), r.get('n_cycles', ''), r.get('n_events', '')])

def _f(v):
    return np.nan if v in ('', None) else float(v)

class Curves:
    """All curves of one figure: Curves(folder).row(panel, row, label, colour) -> row dict for
    the mumomet_style templates (keys label, colour, x, y, [lo, hi], [takes], n_takes)."""
    def __init__(self, folder):
        self.folder = folder; self.c = {}; self.t = {}; self.n = {}
        with open(os.path.join(folder, 'curves.csv')) as f:
            for r in csv.DictReader(f):
                k = (r['panel'], r['row'], r.get('variant') or 'main')
                d = self.c.setdefault(k, {'x': [], 'y': [], 'lo': [], 'hi': []})
                for col in ('x', 'y', 'lo', 'hi'): d[col].append(_f(r.get(col)))
        tp = os.path.join(folder, 'takes_curves.csv')
        if os.path.exists(tp):
            with open(tp) as f:
                for r in csv.DictReader(f):
                    k = (r['panel'], r['row'], r.get('variant') or 'main')
                    d = self.t.setdefault(k, {}).setdefault(r['take'], ([], []))
                    d[0].append(float(r['x'])); d[1].append(float(r['y']))
        npth = os.path.join(folder, 'n.csv')
        if os.path.exists(npth):
            with open(npth) as f:
                for r in csv.DictReader(f): self.n[(r['panel'], r['row'])] = {k: _f(v) for k, v in r.items() if k not in ('panel', 'row')}
    def keys(self): return list(self.c)
    def row(self, panel, row, label=None, colour=None, variant='main', phase=False):
        k = (panel, row, variant)
        if k not in self.c: raise KeyError(f'{self.folder}/curves.csv has no curve panel={panel!r} row={row!r} variant={variant!r}')
        d = {kk: np.array(v, float) for kk, v in self.c[k].items()}
        out = dict(label=label or row, colour=colour, x=d['x'], y=d['y'])
        if np.isfinite(d['lo']).all() and np.isfinite(d['hi']).all(): out['lo'], out['hi'] = d['lo'], d['hi']
        if k in self.t: out['takes'] = [(np.array(a), np.array(b)) for a, b in self.t[k].values()]
        nn = self.n.get((panel, row), {})
        out['n_takes'] = nn.get('n_takes', len(self.t.get(k, {})) or np.nan); out['n'] = nn
        if phase: out['phase'] = out['x']
        return out

# ================================================================ events (Fig. 2a, b)
EVENT_STREAMS = ('Djembe 1', 'Djembe 2', 'Dundun', 'Left foot', 'Right foot')

def write_events(path, rows):
    """rows: (take, piece, cycle, stream, phase); cycle = index within the take (0, 1, ...),
    phase in [0, 1). Both feet landing together: one row per foot."""
    with open(path, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['take', 'piece', 'cycle', 'stream', 'phase'])
        for r in rows: w.writerow([r[0], r[1], int(r[2]), r[3], f'{r[4]:.5f}'])

def read_events(path):
    out = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            out.setdefault(r['take'], {}).setdefault(r['stream'], {}).setdefault(int(r['cycle']), []).append(float(r['phase']))
    return out   # out[take][stream][cycle] -> list of phases

def read_table(path):
    with open(path) as f: return list(csv.DictReader(f))

# ================================================================ reference: weighting
def piece_event_weights(pieces):
    """Event weights for 'pieces weighted equally, events pooled across the takes of a piece':
    w = 1 / (number of pieces x number of events of its piece). Takes inside a piece are NOT
    equalised (a long take contributes more events). Sum of weights = 1."""
    pieces = np.asarray(pieces); u, inv, cnt = np.unique(pieces, return_inverse=True, return_counts=True)
    return 1.0 / (len(u) * cnt[inv])

def take_weights_for_spread(take_piece, take_nevents):
    """Weights of per-take curves when a spread across takes (IQR, take lines) is summarised:
    the share of the take's events in its piece, divided by the number of pieces. Consistent
    with piece_event_weights (a take counts as much as its events count in the pooled curve)."""
    tp = np.asarray(take_piece); ne = np.asarray(take_nevents, float)
    u = np.unique(tp); w = np.zeros(len(tp))
    for p in u:
        k = tp == p; w[k] = ne[k] / ne[k].sum() / len(u)
    return w

# ================================================================ reference: KDEs
PHASE_GRID = np.linspace(0, 1, 720, endpoint=False)

def circular_kde(phase, weights=None, grid=PHASE_GRID, bw=0.012):
    """Wrapped-Gaussian KDE on the cycle [0, 1); bw = kernel SD in cycles (placeholder value,
    D19). Integral over one cycle = 1."""
    x = np.asarray(phase, float) % 1
    w = np.ones(len(x)) if weights is None else np.asarray(weights, float)
    w = w / w.sum(); out = np.zeros(len(grid))
    for k in (-1, 0, 1):
        for i0 in range(0, len(x), 20000):
            d = grid[:, None] - x[None, i0:i0 + 20000] - k
            out += (np.exp(-0.5 * (d / bw) ** 2) * w[None, i0:i0 + 20000]).sum(1)
    return out / (bw * np.sqrt(2 * np.pi))

def linear_kde(x, weights=None, grid=None, bw=0.01):
    """Gaussian KDE on a linear cycle axis (IOIs, periodicities); bw in cycles (placeholder, D19)."""
    grid = np.linspace(0, 4.3, 2000) if grid is None else grid
    x = np.asarray(x, float); w = np.ones(len(x)) if weights is None else np.asarray(weights, float)
    w = w / w.sum(); out = np.zeros(len(grid))
    for i0 in range(0, len(x), 20000):
        d = grid[:, None] - x[None, i0:i0 + 20000]
        out += (np.exp(-0.5 * (d / bw) ** 2) * w[None, i0:i0 + 20000]).sum(1)
    return out / (bw * np.sqrt(2 * np.pi))

# ================================================================ reference: bands
def bootstrap_band(values, takes, pieces, kde, nboot=2000, level=0.95, seed=0):
    """95% pointwise CI by resampling takes with replacement WITHIN pieces (number of takes per
    piece kept fixed), recomputing the piece-weighted KDE each time. kde(values, weights) ->
    curve. Returns (estimate, lo, hi)."""
    values, takes, pieces = np.asarray(values), np.asarray(takes), np.asarray(pieces)
    est = kde(values, piece_event_weights(pieces))
    r = np.random.default_rng(seed)
    by_piece = {p: np.unique(takes[pieces == p]) for p in np.unique(pieces)}
    idx_of = {t: np.where(takes == t)[0] for t in np.unique(takes)}
    B = []
    for _ in range(nboot):
        idx, pc = [], []
        for p, tk in by_piece.items():
            for t in r.choice(tk, len(tk), replace=True):
                idx.append(idx_of[t]); pc.append(np.full(len(idx_of[t]), p))
        idx = np.concatenate(idx); pc = np.concatenate(pc)
        B.append(kde(values[idx], piece_event_weights(pc)))
    a = (1 - level) / 2 * 100
    lo, hi = np.percentile(np.array(B), [a, 100 - a], axis=0)
    return est, lo, hi

def weighted_quantile(Y, w, q):
    """Pointwise weighted quantile across rows of Y (takes x grid)."""
    Y = np.asarray(Y, float); w = np.asarray(w, float)
    o = np.argsort(Y, 0); Ys = np.take_along_axis(Y, o, 0); ws = w[o]
    cw = np.cumsum(ws, 0) - 0.5 * ws; cw /= ws.sum(0)
    out = np.empty(Y.shape[1])
    for j in range(Y.shape[1]): out[j] = np.interp(q, cw[:, j], Ys[:, j])
    return out

def iqr_band(take_curves, weights):
    """Interquartile range across takes (the 4 Dec proposal to Nori): weighted 25th and 75th
    percentiles of the per-take curves at each grid point."""
    return weighted_quantile(take_curves, weights, 0.25), weighted_quantile(take_curves, weights, 0.75)

# ================================================================ reference: IOIs
def iois_in_cycles(onsets, bounds):
    """IOIs between successive onsets of ONE performer (one drum, or one dancer's footfalls with
    simultaneous landings already merged), in units of the local cycle duration = duration of
    the cycle in which the IOI begins (Methods placeholder, D20). bounds: cycle boundaries (s)."""
    t = np.sort(np.asarray(onsets, float)); b = np.asarray(bounds, float)
    if len(t) < 2: return np.array([])
    k = np.clip(np.searchsorted(b, t[:-1], side='right') - 1, 0, len(b) - 2)
    ok = (t[:-1] >= b[0]) & (t[:-1] < b[-1])
    return (np.diff(t) / np.diff(b)[k])[ok]

def pooled_drum_iois(onsets_by_drum, bounds):
    """IOIs computed within each drum and pooled across the three drums, each interval counted
    once (Methods: each drum contributes in proportion to its number of strokes)."""
    return np.concatenate([iois_in_cycles(v, bounds) for v in onsets_by_drum.values()])

def merge_simultaneous(times, feet, tol=0.05):
    """Pooled footfalls: landings of both feet within tol s count as one footfall."""
    o = np.argsort(times); t = np.asarray(times, float)[o]
    keep = [0]
    for i in range(1, len(t)):
        if t[i] - t[keep[-1]] > tol: keep.append(i)
    return t[keep]

# ================================================================ reference: tempo (ED Fig. 1)
def tempo_per_cycle(bounds, start, end):
    """Tempo of each complete cycle inside [start, end]: T = 240 / d bpm (four beats per cycle);
    x = cycle midpoint as % of the curated take duration."""
    b = np.asarray(bounds, float)
    s, e = b[:-1], b[1:]; ok = (s >= start) & (e <= end)
    s, e = s[ok], e[ok]
    return 100 * ((s + e) / 2 - start) / (end - start), 240.0 / (e - s)

def spike_flags(T, k=9, hi=1.5, lo=0.67):
    """Cycles whose tempo differs from the centred running median over k cycles by a factor
    >= hi or <= lo (missed or extra cycle boundaries)."""
    T = np.asarray(T, float); h = k // 2
    med = np.array([np.nanmedian(T[max(0, i - h): i + h + 1]) for i in range(len(T))])
    ratio = T / med
    return (ratio >= hi) | (ratio <= lo), ratio
