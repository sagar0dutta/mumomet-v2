"""Fig. 1i candidates: every two-cycle window of the group-dance section of selected takes,
drawn exactly like Fig. 1i, so that Rainer can choose the two cycles for Fig. 1h-j.

Windows advance by one cycle (one-cycle overlap): window k shows cycles k and k+1, window k+1
shows cycles k+1 and k+2, and so on. Every cycle of the section is therefore available as the
first cycle of a window.

Drawing: the panel is the Fig. 1i block of make_fig01.py (handover v4.2) at final size, same
signal (v2: vertical position, each joint minus its mean over the two cycles of the window;
--signal velocity gives the v1 plots), rows, colours, line widths, scaling (each region to its own
maximum within the window), trunk mean (2 x mean(Hips, T8) + Head) / 3, footfall ticks and
metric lines. Only a header (take,
cycles, times, video frames, step pattern) and beat numbers under the last row are added.

Inputs, one folder per take under --data (README_fig01i_candidates.md, section 2):
    <TAKE>/cycles.csv     cycle_start_s, cycle_end_s (all cycles of the take, the analysis boundaries;
                          optional take/piece columns, e.g. a copy of edf01/cycles.csv)
    <TAKE>/sections.csv   label, start_s, end_s (dance-mode annotation; 'gr' = group dance)
    <TAKE>/position.csv   time_s + 17 columns Region:JointName, vertical position (m), as fig01/position.csv
    <TAKE>/velocity.csv   (only for --signal velocity, or to be exported along) same columns, vertical velocity
    <TAKE>/footfalls.csv  time_s, foot (L, R or B), as fig01/footfalls.csv
All times in one time base per take (the video/annotation time base, so that times and frame
numbers can be found in the video).

Run (from code/):
    python3 make_fig01i_candidates.py --data ../cand_data --out ../output_candidates
    python3 make_fig01i_candidates.py --data ../cand_data --out ../output_candidates \
            --export BKO_E1_D1_02_Maraka 7 --fig01-out ../data/fig01
The second form writes the chosen window (cycles 7 and 8) into the fig01 data folder
(meta.json, position.csv, footfalls.csv, still_times.csv; velocity.csv too if the take folder has it);
see the README.
"""
import os, sys, json, csv, argparse, datetime, textwrap
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import mumomet_style as S
import mumomet_data as D

S.use_style()

TAKES_DEFAULT = ['BKO_E1_D1_01_Suku', 'BKO_E1_D1_02_Maraka']
NC = 2                                   # cycles per window (as Fig. 1h-j)
# ---- Fig. 1i geometry, copied from make_fig01.py (v4.2); x in mm from the left edge of the 180 mm figure
W_FIG = 180
PX0, PX1 = 21, 178
RH_I, GP_I = 5.6, 0.7
REGIONS = ['Trunk', 'L arm', 'R arm', 'L leg', 'R leg']
MARGIN_CYCLES = 0.03                     # meta.json default of Fig. 1 (left margin before beat 1)
# ---- candidate panel layout (mm, relative to the top-left corner of one candidate)
HDR = 10.6                               # header height (3 text lines)
PANEL_H = HDR + 5 * (RH_I + GP_I) + 8.0  # + beat numbers and 'Beat' label
# ---- A4 contact sheet
PAGE_W, PAGE_H, PAGE_X, PAGE_TOP, PAGE_PITCH, PER_PAGE = 210, 297, 15, 16, 54, 5
RED = '#C00000'; GREY = '#555555'
SWAP = str.maketrans('RL', 'LR')

# ================================================================ reading
def _num(v):
    return np.nan if v in ('', None) else float(v)

def read_cycles(path, take):
    rows = D.read_table(path)
    if rows and 'take' in rows[0]:
        rows = [r for r in rows if r['take'] == take]
    cyc = np.array([[_num(r['cycle_start_s']), _num(r['cycle_end_s'])] for r in rows], float)
    piece = rows[0].get('piece', '') if rows else ''
    order = np.argsort(cyc[:, 0]); return cyc[order], piece

def read_sections(path, labels):
    rows = D.read_table(path)
    secs = [(r['label'].strip(), _num(r['start_s']), _num(r['end_s'])) for r in rows]
    return [s for s in secs if s[0].lower() in labels], secs

def read_signal(path):
    with open(path) as f:
        hdr = f.readline().strip().split(','); arr = np.loadtxt(f, delimiter=',', ndmin=2)
    V = {h: arr[:, i] for i, h in enumerate(hdr)}
    return V, [c for c in hdr if c != 'time_s']

def read_footfalls(path):
    rows = D.read_table(path)
    return [(float(r['time_s']), r['foot'].strip().upper()) for r in rows]

# ================================================================ helpers
def fmt_tc(t, fps):
    """Time as m:ss.sss and as video frame number at fps (frame 0 = time 0)."""
    m_, s_ = divmod(t, 60); return f'{int(m_)}:{s_:06.3f}', int(round(t * fps))

def beat_times(b):
    """Times of the 8 beat onsets and the closing downbeat of a window (bounds b: 3 values):
    beat k at phase k/4 of its cycle, the same piecewise-linear mapping as time_to_cycles."""
    return np.interp(np.arange(0, NC + 1e-9, 0.25), np.arange(NC + 1), b)

def cycle_pattern(ff, b, tol):
    """Beat-grid step pattern of one cycle (bounds b: 2 values), corpus notation: R, L, B (both feet,
    or R and L in the same beat bin), '.' (no footfall). A footfall counts for beat k if its phase
    lies within +-tol cycles of k/4. Returns (pattern, n_off_beat)."""
    slots = [set() for _ in range(4)]; off = 0
    for t, foot in ff:
        p = (t - b[0]) / (b[1] - b[0])
        if not (-tol <= p < 1 - tol): continue
        k = int(np.round(p * 4)); d = p - k / 4
        if abs(d) <= tol and k < 4:
            slots[k].update(('R', 'L') if foot == 'B' else (foot,))
        else:
            off += 1
    pat = ''.join('B' if s >= {'R', 'L'} else (next(iter(s)) if s else '.') for s in slots)
    return pat, off

# ================================================================ one take
class Take:
    def __init__(self, data, name, labels, tol, log, signal='position'):
        self.name, self.log, self.signal = name, log, signal
        self.fn = f'{signal}.csv'
        d = os.path.join(data, name); self.dir = d
        self.demo = os.path.exists(os.path.join(d, 'DEMO.txt'))
        self.cyc, self.piece = read_cycles(os.path.join(d, 'cycles.csv'), name)
        self.piece = self.piece or name.split('_')[-1]
        self.gr, self.all_secs = read_sections(os.path.join(d, 'sections.csv'), labels)
        self.V, self.cols = read_signal(os.path.join(d, self.fn))
        self.ff = read_footfalls(os.path.join(d, 'footfalls.csv'))
        if len(self.cols) != 17:
            log(f'WARNING {name}: {self.fn} has {len(self.cols)} joint columns, expected 17')
        if not self.gr:
            raise SystemExit(f'{name}: no section labelled {"/".join(labels)} in sections.csv '
                             f'(labels found: {sorted({s[0] for s in self.all_secs})})')
        self.pat = [cycle_pattern(self.ff, c, tol) for c in self.cyc]
        self.windows = self._windows()

    def _in_section(self, i):
        """Section index containing the midpoint of cycle i, or None."""
        mid = self.cyc[i].mean()
        for j, (_, s, e) in enumerate(self.gr):
            if s <= mid <= e: return j
        return None

    def _windows(self):
        t = self.V['time_s']; out = []
        for i in range(len(self.cyc) - 1):
            j0, j1 = self._in_section(i), self._in_section(i + 1)
            if j0 is None or j1 is None or j0 != j1: continue
            c0, c1 = self.cyc[i], self.cyc[i + 1]
            if abs(c0[1] - c1[0]) > 1e-3:
                self.log(f'WARNING {self.name}: cycles {i + 1} and {i + 2} not contiguous '
                         f'({c0[1]:.3f} vs {c1[0]:.3f} s), window skipped'); continue
            b = np.array([c0[0], c1[0], c1[1]])
            lo = b[0] - MARGIN_CYCLES * (b[1] - b[0])
            if t[0] > lo + 0.01 or t[-1] < b[2] - 0.01:
                self.log(f'WARNING {self.name}: {self.fn} does not cover cycles {i + 1}-{i + 2} '
                         f'({b[0]:.2f}-{b[2]:.2f} s), window skipped'); continue
            _, s, e = self.gr[j0]; flags = []
            if b[0] < s - 1e-3: flags.append(f'starts {s - b[0]:.2f} s before {self.gr[j0][0]}')
            if b[2] > e + 1e-3: flags.append(f'ends {b[2] - e:.2f} s after {self.gr[j0][0]}')
            d1, d2 = np.diff(b); ratio = d2 / d1
            if not 0.85 <= ratio <= 1.15:
                flags.append(f'durations {d1:.2f} / {d2:.2f} s')
                self.log(f'WARNING {self.name}: cycles {i + 1}-{i + 2}: durations {d1:.3f} and {d2:.3f} s')
            out.append(dict(i=i, b=b, sec=j0, flags=flags))
        # step-pattern summaries
        two = [self.pat[w['i']][0] + self.pat[w['i'] + 1][0] for w in out]
        for w, p2 in zip(out, two):
            i = w['i']; p1, q1 = self.pat[i][0], self.pat[i + 1][0]
            nxt = self.pat[i + 2][0] + self.pat[i + 3][0] if i + 3 < len(self.pat) else None
            prv = self.pat[i - 2][0] + self.pat[i - 1][0] if i >= 2 else None
            w.update(p1=p1, p2=q1, two=p2, off=self.pat[i][1] + self.pat[i + 1][1],
                     rep1=(p1 == q1), mirror=(q1 == p1.translate(SWAP) and p1 != q1),
                     rep2_next=(nxt == p2), rep2_prev=(prv == p2),
                     freq=sum(x == p2 for x in two), nwin=len(two))
        return out

    def window_data(self, w):
        b = w['b']; XL = (-MARGIN_CYCLES, float(NC))
        t = self.V['time_s']; c = S.time_to_cycles(t, b); keep = (c >= XL[0]) & (c <= XL[1])
        ffc = [(S.time_to_cycles([tt], b)[0], foot) for tt, foot in self.ff]
        return XL, c, keep, ffc

def _bbox_mm(m, t):
    bb = t.get_window_extent(renderer=m.fig.canvas.get_renderer())
    return bb.x0 / m.fig.dpi * 25.4 - m.ox, bb.x1 / m.fig.dpi * 25.4 - m.ox

def right_mm(m, t): return _bbox_mm(m, t)[1]
def left_mm(m, t): return _bbox_mm(m, t)[0]

# ================================================================ drawing
def draw_panel(m, take, w, fps, demo):
    """One candidate at (m.ox, m.oy): header + the Fig. 1i block of make_fig01.py."""
    XL, c, keep, ffc = take.window_data(w)
    i, b = w['i'], w['b']
    nsec = sum(1 for x in take.windows if x['sec'] == w['sec'])
    first = min(x['i'] for x in take.windows if x['sec'] == w['sec'])
    lab, s, e = take.gr[w['sec']]
    # ---- header (text positions measured, so nothing overlaps)
    t1 = m.text(0, 0.2, f'{take.name}   cycles {i + 1}-{i + 2}', fontsize=7, fontweight='bold', va='top', ha='left')
    t2 = m.text(PX1, 0.2, f'window {i - first + 1} of {nsec}  ({lab} {s:.2f}-{e:.2f} s)', fontsize=6, va='top',
                ha='right', color=GREY)
    if w['flags']:
        x = right_mm(m, t1) + 4
        tf = m.text(x, 0.2, 'CHECK: ' + '; '.join(w['flags']), fontsize=6, va='top', ha='left', color=RED,
                    fontweight='bold')
        if right_mm(m, tf) > left_mm(m, t2) - 2: t2.remove()       # the window count is also on the summary page
    tcs = [fmt_tc(x, fps) for x in b]
    m.text(0, 3.7, f'cycle {i + 1} starts {tcs[0][0]} (frame {tcs[0][1]}), cycle {i + 2} {tcs[1][0]} ({tcs[1][1]}), '
                   f'end {tcs[2][0]} ({tcs[2][1]}); {fps:g} fps.  Cycle durations {b[1] - b[0]:.3f}, {b[2] - b[1]:.3f} s',
           fontsize=6, va='top', ha='left')
    rep = []
    if w['rep1']: rep.append('repeats every cycle')
    if w['mirror']: rep.append('cycle 2 = cycle 1, feet swapped')
    if w['rep2_next']: rep.append(f'same 2 cycles follow ({i + 3}-{i + 4})')
    if w['rep2_prev']: rep.append(f'same 2 cycles precede ({i - 1}-{i})')
    rep.append(f'pattern in {w["freq"]} of {w["nwin"]} windows')
    if w['off']: rep.append(f'off-beat footfalls: {w["off"]}')
    t3 = m.text(0, 7.2, 'Steps', fontsize=6, va='top', ha='left')
    t4 = m.text(right_mm(m, t3) + 1.5, 7.0, f'{w["p1"]} {w["p2"]}', fontsize=6.5, va='top', ha='left',
                family='DejaVu Sans Mono', fontweight='bold')
    t5 = m.text(right_mm(m, t4) + 3, 7.2, ';  '.join(rep), fontsize=6, va='top', ha='left')
    if right_mm(m, t5) > PX1: t5.set_text('; '.join(rep)); t5.set_fontsize(5.5)
    # ---- signal rows (make_fig01.py v4.2, panel i)
    yi = HDR; cols = take.cols; V = take.V; inwin = (c[keep] >= 0) & (c[keep] <= NC)
    for j, reg in enumerate(REGIONS):
        col = S.REG[reg]; yy = yi + j * (RH_I + GP_I)
        ax = m.axes(PX0, yy, PX1 - PX0, RH_I); S._bare(ax); S.no_x(ax); ax.set_xlim(*XL)
        S.metric_lines(ax, lo=0, hi=NC); ax.axhline(0, color=S.GRID_SUB, lw=S.LW_SUB, zorder=0.5)
        names = [cn for cn in cols if cn.split(':')[0] == reg]
        Y = np.array([V[cn][keep] for cn in names])
        if len(Y):
            if take.signal == 'position':                         # v2: relative to each joint's mean over the window
                Y = Y - np.nanmean(Y[:, inwin], axis=1, keepdims=True)
            sc = 1 / np.nanmax(np.abs(Y)); jn = [cn.split(':')[1] for cn in names]
            if reg == 'Trunk' and {'Hips', 'T8', 'Head'} <= set(jn):
                g = lambda n: Y[jn.index(n)]
                mean = (2 * (g('Hips') + g('T8')) / 2 + g('Head')) / 3
            else:
                mean = np.nanmean(Y, 0)
            for y_ in Y: ax.plot(c[keep], y_ * sc, color=S.tint(col, S.DECISIONS['FIG1_THIN_TINT']), lw=0.4, zorder=1.5)
            ax.plot(c[keep], mean * sc, color=col, lw=1.0, zorder=2)
        ax.set_ylim(-1.18, 1.05)
        if reg.endswith('leg'):
            side = reg[0]
            for p, foot in ffc:
                if foot in (side, 'B') and XL[0] <= p <= XL[1]:
                    ax.plot([p, p], [-1.18, -0.62], color=S.shade(col, 0.85) if side == 'R' else col, lw=1.1,
                            zorder=3, solid_capstyle='butt')
        S._row_label(ax, None, S.REGION_NAMES[reg], x_mm=5.0)
        m.hline(PX0 - 4.0, PX0 - 1.2, yy + RH_I / 2, col, 2.2)
        if j == len(REGIONS) - 1: S.beat_ticks(ax, NC)
    m.text(PX0 - 18.5, yi + 2.5 * (RH_I + GP_I), f'Vertical {take.signal}', ha='center', va='center', fontsize=S.FS_SMALL,
           rotation=90)

def demo_note(m, y):
    m.text(0, y, 'SYNTHETIC DEMO DATA: layout and code check only, not the take named here.', fontsize=6.5,
           color=RED, fontweight='bold', va='top', ha='left')

def summary_lines(take, fps):
    L = [f'{"cyc":>7}  {"start":>9} {"frame":>6}  {"steps":9}  {"1c":>2} {"mir":>3} {"2c+":>3} {"2c-":>3} {"freq":>5}  check']
    for w in take.windows:
        i = w['i']; tc, fr = fmt_tc(w['b'][0], fps)
        yn = lambda v: 'y' if v else '.'
        L.append(f'{i + 1:>3}-{i + 2:<3}  {tc:>9} {fr:>6}  {w["p1"]} {w["p2"]}  {yn(w["rep1"]):>2} {yn(w["mirror"]):>3} '
                 f'{yn(w["rep2_next"]):>3} {yn(w["rep2_prev"]):>3} {w["freq"]:>2}/{w["nwin"]:<2}  {"; ".join(w["flags"])}')
    return L

def contact_sheet(take, out, fps, png):
    path = os.path.join(out, f'{take.name}_fig01i_candidates.pdf')
    pngdir = os.path.join(out, f'{take.name}_png'); os.makedirs(pngdir, exist_ok=True)
    npg = int(np.ceil(len(take.windows) / PER_PAGE))
    with PdfPages(path) as pdf:
        # ---- summary page
        m = S.MMFigure(PAGE_W - 2 * PAGE_X, PAGE_H, ox=PAGE_X, oy=0, page_W=PAGE_W, page_H=PAGE_H)
        m.text(0, 12, f'Fig. 1i candidates: {take.name} ({take.piece})', fontsize=9, fontweight='bold', va='top')
        secs = ', '.join(f'{l} {s:.2f}-{e:.2f} s' for l, s, e in take.gr)
        m.text(0, 18, f'Section(s): {secs}.  {len(take.windows)} two-cycle windows, one-cycle overlap.  '
                      f'Written {datetime.datetime.now():%Y-%m-%d %H:%M}.', fontsize=7, va='top')
        expl = ('steps: beat-grid footfall pattern of the two cycles (R right, L left, B both, . none; a footfall counts '
                'for a beat if it lies within half a pulse of it). 1c: cycle 2 = cycle 1. mir: cycle 2 = cycle 1 with feet '
                'swapped. 2c+ / 2c-: the same two cycles follow / precede. freq: windows of this section with the same '
                'two-cycle pattern. Selection aid only; the analysis of record uses the drum-derived pulse bins.')
        lines = textwrap.wrap(expl, 112)
        for k, ln in enumerate(lines):
            m.text(0, 23.5 + 3.6 * k, ln, fontsize=7, va='top', color=GREY)
        y0 = 23.5 + 3.6 * len(lines) + 3
        SL = summary_lines(take, fps); y = y0
        for k, ln in enumerate(SL):
            if y > PAGE_H - 20:                                       # long section: table continues on a new page
                if take.demo: demo_note(m, PAGE_H - 12)
                pdf.savefig(m.fig); plt.close(m.fig)
                m = S.MMFigure(PAGE_W - 2 * PAGE_X, PAGE_H, ox=PAGE_X, oy=0, page_W=PAGE_W, page_H=PAGE_H)
                m.text(0, 12, f'{take.name}: summary (continued)', fontsize=7, va='top', color=GREY); y = 20
                m.text(0, y, SL[0], fontsize=7, va='top', family='DejaVu Sans Mono', fontweight='bold'); y += 3.6
            m.text(0, y, ln, fontsize=7, va='top', family='DejaVu Sans Mono', fontweight='bold' if k == 0 else 'normal')
            y += 3.6
        if take.demo: demo_note(m, PAGE_H - 12)
        pdf.savefig(m.fig); plt.close(m.fig)
        # ---- candidate pages
        for pg in range(npg):
            m = S.MMFigure(W_FIG, PAGE_H, ox=PAGE_X, oy=0, page_W=PAGE_W, page_H=PAGE_H)
            m.text(0, 8, f'{take.name}: Fig. 1i candidates, page {pg + 1} of {npg}', fontsize=7, va='top', color=GREY)
            for k, w in enumerate(take.windows[pg * PER_PAGE:(pg + 1) * PER_PAGE]):
                m.oy = PAGE_TOP + k * PAGE_PITCH
                draw_panel(m, take, w, fps, take.demo)
            m.oy = 0
            if take.demo: demo_note(m, PAGE_H - 10)
            pdf.savefig(m.fig); plt.close(m.fig)
    if png:
        for w in take.windows:
            m = S.MMFigure(W_FIG, PANEL_H, ox=3, oy=2, page_W=W_FIG + 6, page_H=PANEL_H + 3 + (5 if take.demo else 0))
            draw_panel(m, take, w, fps, take.demo)
            if take.demo: demo_note(m, PANEL_H)
            m.fig.savefig(os.path.join(pngdir, f'{take.name}_c{w["i"] + 1:03d}-{w["i"] + 2:03d}.png'), dpi=300)
            plt.close(m.fig)
    return path

def write_index(takes, out, fps):
    path = os.path.join(out, 'fig01i_candidates_index.csv')
    with open(path, 'w', newline='') as f:
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(['take', 'piece', 'section', 'cycle_1', 'cycle_2', 'start_s', 'mid_s', 'end_s', 'start_frame',
                     'end_frame', 'dur_1_s', 'dur_2_s', 'steps', 'repeats_every_cycle', 'feet_swapped', 'same_2_follow',
                     'same_2_precede', 'pattern_windows', 'section_windows', 'off_beat_footfalls', 'check',
                     'beat_onsets_s', 'beat_onset_frames'])
        for tk in takes:
            for w in tk.windows:
                b = w['b']; bt = beat_times(b)
                wr.writerow([tk.name, tk.piece, tk.gr[w['sec']][0], w['i'] + 1, w['i'] + 2, f'{b[0]:.3f}', f'{b[1]:.3f}',
                             f'{b[2]:.3f}', int(round(b[0] * fps)), int(round(b[2] * fps)), f'{b[1] - b[0]:.3f}',
                             f'{b[2] - b[1]:.3f}', w['two'], int(w['rep1']), int(w['mirror']), int(w['rep2_next']),
                             int(w['rep2_prev']), w['freq'], w['nwin'], w['off'], '; '.join(w['flags']),
                             ' '.join(f'{x:.3f}' for x in bt[:-1]), ' '.join(str(int(round(x * fps))) for x in bt[:-1])])
    return path

# ================================================================ export of the chosen window
def export_window(take, cycle, dest, fps, log):
    """Write the chosen window (cycles `cycle` and `cycle`+1, 1-based) as Fig. 1 input: meta.json,
    position.csv (or the --signal file), plus velocity.csv if the take folder has it, footfalls.csv
    (clipped), still_times.csv (the 8 beat onsets for stills and sticks).
    Stills, sticks.json, drum_audio.npz and drum_onsets.csv are NOT written here."""
    ws = [w for w in take.windows if w['i'] + 1 == cycle]
    if not ws: raise SystemExit(f'{take.name}: no candidate window starts at cycle {cycle}')
    w = ws[0]; b = w['b']; os.makedirs(dest, exist_ok=True)
    lo = b[0] - 0.12 * (b[1] - b[0]); hi = b[2] + 0.05 * (b[2] - b[1])
    other = 'velocity' if take.signal == 'position' else 'position'
    sigs = [(take.fn, take.V, take.cols)]
    op = os.path.join(take.dir, f'{other}.csv')
    if os.path.isfile(op): sigs.append((f'{other}.csv',) + read_signal(op))
    for fn, V, cols in sigs:
        t = V['time_s']; k = (t >= lo) & (t <= hi)
        with open(os.path.join(dest, fn), 'w') as f:
            f.write('time_s,' + ','.join(cols) + '\n')
            for r in np.flatnonzero(k):
                f.write(f'{t[r]:.5f},' + ','.join(f'{V[cn][r]:.6g}' for cn in cols) + '\n')
        log(f'export: {fn} ({int(k.sum())} samples)')
    with open(os.path.join(dest, 'footfalls.csv'), 'w') as f:
        f.write('time_s,foot\n')
        for tt, foot in take.ff:
            if lo <= tt <= hi: f.write(f'{tt:.4f},{foot}\n')
    bt = beat_times(b)
    with open(os.path.join(dest, 'still_times.csv'), 'w') as f:
        f.write('still,beat,time_s,timecode,frame\n')
        for n in range(4 * NC):
            tc, fr = fmt_tc(bt[n], fps); f.write(f'beat_{n + 1}.png,{n % 4 + 1},{bt[n]:.4f},{tc},{fr}\n')
    meta_p = os.path.join(dest, 'meta.json')
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    meta.update({'take': take.name, 'piece': take.piece, 'cycles': [cycle, cycle + 1],
                 'cycle_bounds_s': [float(x) for x in b], 'margin_cycles': MARGIN_CYCLES,
                 'frames_at': f'beat onsets: phase k/4, k = 0..7 (time from the cycle boundaries); see still_times.csv ({fps:g} fps)',
                 'steps': w['two'], 'selected_with': 'make_fig01i_candidates.py v2', 'fig01i_signal': take.signal})
    json.dump(meta, open(meta_p, 'w'), indent=1)
    log(f'exported {take.name} cycles {cycle}-{cycle + 1} ({b[0]:.3f}-{b[2]:.3f} s) to {os.path.abspath(dest)}')

# ================================================================ main
def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description='Fig. 1i candidates (v2): two-cycle windows of the group-dance section')
    ap.add_argument('--data', default=os.path.join(here, '..', 'cand_data'))
    ap.add_argument('--out', default=os.path.join(here, '..', 'output_candidates'))
    ap.add_argument('--takes', nargs='+', default=TAKES_DEFAULT)
    ap.add_argument('--labels', nargs='+', default=['gr'], help="section labels to use (default 'gr'; e.g. gr grf)")
    ap.add_argument('--signal', choices=('position', 'velocity'), default='position',
                    help="vertical 'position' (default, as Fig. 1i v4.2; each joint minus its window mean) or 'velocity'")
    ap.add_argument('--fps', type=float, default=25.0, help='video frame rate for frame numbers (default 25)')
    ap.add_argument('--beat-tol', type=float, default=1 / 24,
                    help='half-width of a beat bin for the step pattern, cycles (default 1/24 = half a pulse)')
    ap.add_argument('--no-png', action='store_true', help='contact-sheet PDF and index only')
    ap.add_argument('--export', nargs=2, metavar=('TAKE', 'CYCLE'),
                    help='write the window starting at CYCLE (1-based) of TAKE as Fig. 1 input')
    ap.add_argument('--fig01-out', default=None, help='destination of --export (default <out>/fig01_selected)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    lines = [f'make_fig01i_candidates.py, {datetime.datetime.now():%Y-%m-%d %H:%M}', f'data: {os.path.abspath(a.data)}',
             f'signal {a.signal}, labels {a.labels}, fps {a.fps:g}, beat_tol {a.beat_tol:.4f} cycles']
    log = lambda s: (lines.append(s), print(s))
    labels = {l.lower() for l in a.labels}
    need = ('cycles.csv', 'sections.csv', f'{a.signal}.csv', 'footfalls.csv')
    def missing(name):
        miss = [f for f in need if not os.path.isfile(os.path.join(a.data, name, f))]
        if miss: log(f'ERROR {name}: missing in {os.path.join(a.data, name)}: {", ".join(miss)}; take skipped')
        return miss
    if a.export:
        if missing(a.export[0]): sys.exit(1)
        tk = Take(a.data, a.export[0], labels, a.beat_tol, log, a.signal)
        export_window(tk, int(a.export[1]), a.fig01_out or os.path.join(a.out, 'fig01_selected'), a.fps, log)
        return
    takes = []
    for name in a.takes:
        if missing(name): continue
        tk = Take(a.data, name, labels, a.beat_tol, log, a.signal)
        if not tk.windows:
            log(f'ERROR {name}: no two-cycle window inside sections {sorted(labels)}; take skipped'); continue
        takes.append(tk)
        p = contact_sheet(tk, a.out, a.fps, not a.no_png)
        log(f'{name}: {len(tk.cyc)} cycles in cycles.csv, {len(tk.windows)} windows in '
            f'{", ".join(f"{l} {s:.2f}-{e:.2f} s" for l, s, e in tk.gr)} -> {os.path.basename(p)}')
        if tk.demo: log(f'NOTE {name}: DEMO.txt found, pages marked as synthetic demo data')
    log('index: ' + os.path.basename(write_index(takes, a.out, a.fps)))
    open(os.path.join(a.out, 'fig01i_candidates_log.txt'), 'w').write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    main()
