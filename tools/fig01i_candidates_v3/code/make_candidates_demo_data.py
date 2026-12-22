"""Write a SYNTHETIC demo input for make_fig01i_candidates.py (../cand_demo_data), in exactly the
file formats the script reads (README_fig01i_candidates.md, section 2). Nothing here is data:
cycle boundaries, sections, vertical positions (and their derivative, velocities) and footfalls are
made up to check layout and code. v2: both takes step mostly R.L. in group dance, as the real takes do.

Each take folder gets a DEMO.txt, which makes every output page carry a red 'synthetic' note.
Run:  python3 make_candidates_demo_data.py
"""
import os
import numpy as np
import mumomet_style as S

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'cand_demo_data')
FS = 240
r = np.random.default_rng(17)

# take, first downbeat (s), first cycle (s), last cycle (s), group dance (s), dominant two-cycle step
# pattern and a few planted variants (cycle index -> one-cycle pattern)
TAKES = [
    ('BKO_E1_D1_01_Suku', 14.10, 2.23, 1.55, (14.0, 49.9), 'R.L.R.L.', {6: 'R.LR', 11: 'RLRL', 12: 'RLRL'}),
    ('BKO_E1_D1_02_Maraka', 11.13, 2.57, 1.80, (11.0, 47.6), 'R.L.R.L.', {3: 'RRLL', 9: 'RRL.', 13: 'L.R.'}),
]

def smooth_noise(n, s, k=40):
    z = np.convolve(r.standard_normal(n + 2 * k), np.ones(k) / k, 'same')[k:-k]; return s * z / z.std()

def write(name, t0, d0, d1, gr, pat2, variants):
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'DEMO.txt'), 'w').write('Synthetic demo data (make_candidates_demo_data.py). Not the take.\n')
    # cycles: continuous acceleration over 60 cycles, small jitter
    n = 60; dur = np.linspace(d0, d1, n) * (1 + 0.006 * r.standard_normal(n))
    b = t0 + np.concatenate([[0], np.cumsum(dur)])
    with open(os.path.join(d, 'cycles.csv'), 'w') as f:
        f.write('take,piece,cycle_start_s,cycle_end_s\n')
        for i in range(n): f.write(f'{name},{name.split("_")[-1]},{b[i]:.4f},{b[i + 1]:.4f}\n')
    # sections: group dance, then solo turns (dancer codes), as in the dance-mode annotation
    with open(os.path.join(d, 'sections.csv'), 'w') as f:
        f.write('label,start_s,end_s\n'); f.write(f'gr,{gr[0]:.2f},{gr[1]:.2f}\n')
        s = gr[1]
        for code in ('om', 'dt', 'fm', 'yk'):
            e = s + 18 + 6 * r.random(); f.write(f'{code},{s:.2f},{e:.2f}\n'); s = e
    # footfalls (cycle units first): dominant pattern with variants, a lag of 0.012 cycles, jitter 8 ms
    t = np.arange(gr[0] - 4, gr[1] + 4, 1 / FS); c = S.time_to_cycles(t, b)
    land = {'R': [], 'L': []}; foot_rows = []
    for i in range(n):
        if b[i + 1] < t[0] or b[i] > t[-1]: continue
        p = variants.get(i, pat2[:4] if i % 2 == 0 else pat2[4:])
        for k, ch in enumerate(p):
            if ch == '.': continue
            for side in (('R', 'L') if ch == 'B' else (ch,)):
                land[side].append(i + k / 4 + 0.012)
        if i == 8: land['L'].append(i + 7 / 12 + 0.01)           # one planted off-beat step
    for side, ps in land.items():
        for p in ps:
            tt = np.interp(p, np.arange(n + 1), b) + 0.008 * r.standard_normal()
            if t[0] <= tt <= t[-1]: foot_rows.append((tt, side))
    foot_rows.sort()
    with open(os.path.join(d, 'footfalls.csv'), 'w') as f:
        f.write('time_s,foot\n')
        for tt, side in foot_rows: f.write(f'{tt:.4f},{side}\n')
    # positions (m): foot lift during the swing before each landing, arms at the half-cycle, pelvis highest just
    # after every beat (synthetic); velocity = derivative
    def bump(pos_list, lead, swing=0.30):
        y = np.zeros_like(c)
        for p in pos_list:
            a0, a1 = p - swing - lead, p - lead; u = (c - a0) / (a1 - a0); k_ = (u > 0) & (u < 1)
            y[k_] += np.sin(np.pi * u[k_]) ** 1.6
        return y
    bob = lambda dl: 0.018 * np.cos(2 * np.pi * 4 * (c - 0.03 - dl))
    cols = {}
    for side, nm_ in (('L', 'Left'), ('R', 'Right')):
        for base, lift, lead, tr, nm in ((0.05, 0.100, 0, 0.0, 'Toe'), (0.09, 0.095, 0, 0.1, 'Ankle'),
                                         (0.50, 0.070, .006, 0.5, 'Knee'), (0.92, 0.025, .014, 1.0, 'Hip')):
            cols[f'{side} leg:{nm_}{nm}'] = base + lift * bump(land[side], lead) + tr * bob(0) + smooth_noise(len(t), 0.0015)
        sg = 1 if side == 'L' else -1
        for base, sw, dl, nm in ((0.95, 0.045, .012, 'Wrist'), (1.15, 0.022, .006, 'Elbow'), (1.45, 0.0, 0, 'Shoulder')):
            cols[f'{side} arm:{nm_}{nm}'] = (base + 0.8 * bob(.008) + sg * sw * np.cos(2 * np.pi * 2 * (c - 0.06 - dl))
                                             + smooth_noise(len(t), 0.0015))
    for base, amp, dl, nm in ((1.00, 1.0, 0, 'Hips'), (1.30, .9, .008, 'T8'), (1.62, .8, .016, 'Head')):
        cols[f'Trunk:{nm}'] = base + amp * bob(dl) + smooth_noise(len(t), 0.001)
    order = ['Trunk:Hips', 'Trunk:T8', 'Trunk:Head'] + [f'{s} {p}:{nm_}{q}' for s, nm_ in (('L', 'Left'), ('R', 'Right'))
             for p, qs in (('arm', ('Shoulder', 'Elbow', 'Wrist')), ('leg', ('Hip', 'Knee', 'Ankle', 'Toe'))) for q in qs]
    for fn, X, fmt in (('position.csv', cols, '%.5f'), ('velocity.csv', {k: np.gradient(v, t) for k, v in cols.items()}, '%.4f')):
        M = np.column_stack([t] + [X[k] for k in order])
        np.savetxt(os.path.join(d, fn), M, delimiter=',', fmt=['%.5f'] + [fmt] * len(order),
                   header='time_s,' + ','.join(order), comments='')
    print(f'{name}: {n} cycles, gr {gr[0]}-{gr[1]} s, {len(foot_rows)} footfalls, {len(t)} position/velocity samples')

if __name__ == '__main__':
    for args in TAKES: write(*args)
    print('demo input written to', os.path.abspath(OUT))
