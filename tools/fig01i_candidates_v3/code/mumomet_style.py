"""MuMoMet figure style (matplotlib), version 4 (15 Dec 2026, Draft 51 figure scheme).

Implements MuMoMet_figure_specifications_v4.md: palette (streams, roles, body regions),
fonts, line widths, mm-based layout and the shared plot templates. Positions are in mm from
the TOP-LEFT corner of the figure, as in Illustrator.

Backward compatible with version 3.2: every name of v3.2 (C, tint, shade, MMFigure,
metric_lines, phase_rows, period_rows, raster_block, running_mean, tempo_plot, ...) still
exists and behaves as before. New in v4:
  * role colours COL (dancing orange, audiencing wine, drums blue, song teal) and the
    body-region colours REG (Fig. 1i, ED Fig. 7), ARMS, LEGS, STRUCT
  * DECISIONS: every open drawing decision as one named switch (see spec section 5)
  * band modes ('band', 'takes', 'none') applied by apply_band_mode()
  * phase_axes(): phase rows without built-in labels (Figs 2c, 3a)
  * period_axes(): one axes per row, so that period rows align with phase rows; per-row
    gaps (ED Fig. 6), labelled marker subsets (ED Fig. 7), thin take lines
  * multi-cycle metric lines and beat ticks (Fig. 1h-j, two cycles)
  * time_to_cycles(), waveform_minmax() for the real Fig. 1j and Fig. 4a audio
"""
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.transforms import blended_transform_factory

MM = 1 / 25.4  # inches per mm

# ================================================================ decisions (one place)
# Defaults follow the Draft 51 captions. Change here, never by local edits in a script.
DECISIONS = {
    'BAND_MODE': 'band',            # 'band' = lo/hi from curves.csv (CI or IQR, Nori decides);
                                    # 'takes' = thin take lines from takes_curves.csv; 'none'
    'BAND_MODE_SMALL_N': 'band',    # used instead when a row has fewer than SMALL_N takes; 'takes' =
                                    # thin take lines (see the option page of the review PDF)
    'SMALL_N': 10,
    'PHASE_SCALING_ED34': 'per_row',  # 'per_row' (caption: "scaling as in Fig. 2c") or 'shared_per_stream'
    'FIG2B_CYCLES_PER_TAKE': 8,     # cycles shown per take in the Fig. 2b raster (None = all); densities use all
    'FIG1_PHOTOS': 'embed',         # 'embed' = place assets/fig01_photos; 'frames' = empty frames for Illustrator
    'FIG1_THIN_TINT': 0.55,         # single-sensor lines in Fig. 1i: tint of the region colour (no alpha)
    'FIG1I_SIGNAL': 'position',     # v4.2 (17 Dec 2026, Rainer): Fig. 1i shows vertical 'position' (each joint
                                    # relative to its mean over the two cycles shown); 'velocity' = the v4.1 panel
    'FIG4_MARKERS_MAX': 2,          # Fig. 4 marker lines up to two cycles (caption); axis runs to 4
    'ED5_XMAX': 1.3,                # ED Fig. 5 "as Fig. 2d"; caption still lists a two-cycle marker (open)
    'ED2_DASH_COLOUR': 'shade',     # 'shade' = dark stream shade (A15) or 'black' (literal caption)
    'TEMPO_NBOOT': 10000,           # ED Fig. 1 resamples
    'NBOOT': 2000,                  # reference bootstrap in mumomet_data (production: Nori's choice)
    # v4.1 (17 Dec 2026): stream icons on one human scale (Figs 2-4)
    'ICON_HUMAN_MM': 16.0,          # body height of a standing person in the icons (mm); HREL in mumomet_parts
    'ICON_MARKER_MS': 3.4,          # signal-source markers on the icons (pt)
    'ICON_MARKER_MS_LIGHT': 3.8,    # audiencing footfalls (light wine tint on dark shoes): larger, dark outer ring
    'FIG4_SINGER_SCALE': 1.25,      # Fig. 4d: singer drawn 25% above the common scale (cut at the thighs)
}

# ================================================================ colours
def _rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
def _hex(r):
    return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in np.clip(r, 0, 1))
def tint(h, a):   # a = share of colour mixed with white (0..1)
    return _hex(1 - a * (1 - _rgb(h)))
def shade(h, f):  # f < 1 = darker
    return _hex(_rgb(h) * f)

DRUMS, DANCE, CLAPS, SONG = '#0072B2', '#D55E00', '#882255', '#009988'
AUD = CLAPS          # audiencing role = wine
C = {
    # streams (pooled)
    'Drums': DRUMS, 'Footfalls': DANCE, 'Full body': DANCE, 'Both feet': DANCE,
    'Claps': CLAPS, 'Song': SONG,
    # drum sub-streams
    'Djembe 1': shade(DRUMS, 0.6), 'Djembe 2': DRUMS, 'Dundun': tint(DRUMS, 0.55),
    # body sub-streams
    'Pelvis': shade(DANCE, 0.6), 'Left foot': shade(DANCE, 0.6), 'Right foot': tint(DANCE, 0.55),
    'Trunk': shade(DANCE, 0.6), 'Arm': DANCE, 'Leg': tint(DANCE, 0.55),
    'Right arm': DANCE, 'Right leg': tint(DANCE, 0.55),
    # tempo (ED Fig. 1): derived from the drum onsets, so drum hue
    'Tempo': DRUMS, 'Tempo take': tint(DRUMS, 0.40),
}
# v4: hue = role (Figs 2-4)
COL = {
    'Drums': DRUMS,
    'Footfalls (dancing)': DANCE, 'Footfalls (audiencing)': tint(AUD, 0.55), 'Claps (audiencing)': AUD,
    'Body (dancing)': DANCE, 'Body (audiencing)': AUD, 'Song': SONG,
    'Footfalls': DANCE, 'Both feet': DANCE,
    'Left foot': C['Left foot'], 'Right foot': C['Right foot'],
    'Djembe 1': C['Djembe 1'], 'Djembe 2': C['Djembe 2'], 'Dundun': C['Dundun'],
}
# v4: body regions (Fig. 1h,i): hue = region, lightness = side (left dark, right light)
REG = {'Trunk': '#2E6B3A', 'L arm': '#997700', 'R arm': '#D4B84A',
       'L leg': C['Left foot'], 'R leg': C['Right foot']}            # #803800, #E8A673
ARMS, LEGS = '#B69725', DANCE        # ED Fig. 7: region hue at mid lightness (no side implied)
STRUCT = '#BBBBBB'                    # v4.1: connecting segments only (neck to shoulder, pelvis to hip); the head is trunk
REGION_NAMES = {'Trunk': 'Trunk', 'L arm': 'Left arm', 'R arm': 'Right arm', 'L leg': 'Left leg', 'R leg': 'Right leg'}

BAND_A = 0.30      # band colour = tint(line colour, 0.30), opaque (no alpha)
FADE_A = 0.40      # wrap-around margins: line colour = tint(line colour, 0.40)
TAKE_A = 0.45      # thin take lines (band mode 'takes'): tint(line colour, 0.45)
GRID_SUB = '#D9D9D9'   # subdivision lines in phase plots (light grey)
GRID_BEAT = '#666666'  # beat lines 2-4 in phase plots (dark grey); beat 1 = INK
GRID_PER = '#B3B3B3'   # metric-level lines in period plots
INK = '#000000'

def band_colour(c): return tint(c, BAND_A)

# ================================================================ type and lines (pt)
FS_LETTER, FS_TEXT, FS_SMALL = 8, 7, 6      # min 5 pt, max 7 pt except letters
LW_DATA, LW_THIN = 0.75, 0.5
LW_BEAT1, LW_BEAT, LW_SUB, LW_PER = 1.0, 0.6, 0.4, 0.4
LW_TAKE_LINE = 0.3

def use_style():
    mpl.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'Helvetica', 'Liberation Sans'],
        'font.size': FS_TEXT, 'axes.titlesize': FS_TEXT, 'axes.labelsize': FS_TEXT,
        'xtick.labelsize': FS_SMALL, 'ytick.labelsize': FS_SMALL, 'legend.fontsize': FS_SMALL,
        'axes.titleweight': 'normal', 'axes.titlepad': 2, 'axes.labelpad': 1.5,
        'axes.linewidth': LW_THIN, 'lines.linewidth': LW_DATA,
        'xtick.major.width': LW_THIN, 'ytick.major.width': LW_THIN,
        'xtick.major.size': 2, 'ytick.major.size': 2, 'xtick.major.pad': 1.5, 'ytick.major.pad': 1.5,
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.edgecolor': INK, 'text.color': INK, 'axes.labelcolor': INK,
        'xtick.color': INK, 'ytick.color': INK,
        'legend.frameon': False, 'mathtext.default': 'regular',
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',  # editable text
        'savefig.dpi': 600, 'figure.dpi': 150,
        'savefig.bbox': None, 'savefig.pad_inches': 0,                   # keep exact size
    })

def arial_available():
    from matplotlib import font_manager
    return any(f.name == 'Arial' for f in font_manager.fontManager.ttflist)

# ================================================================ mm layout
class MMFigure:
    """Figure of exact size W x H mm; place axes in mm from the top-left corner.
    ox, oy shift the origin (used only for review sheets with a header band)."""
    def __init__(self, W, H, ox=0, oy=0, page_W=None, page_H=None):
        self.W, self.H, self.ox, self.oy = W, H, ox, oy
        self.PW, self.PH = page_W or W, page_H or H
        self.fig = plt.figure(figsize=(self.PW * MM, self.PH * MM))
    def frac(self, x, y):           # mm (top-left) -> figure fraction
        return (self.ox + x) / self.PW, 1 - (self.oy + y) / self.PH
    def axes(self, x, y, w, h, **kw):
        x0, y1 = self.frac(x, y); x1, y0 = self.frac(x + w, y + h)
        return self.fig.add_axes([x0, y0, x1 - x0, y1 - y0], **kw)
    def text(self, x, y, s, **kw):
        fx, fy = self.frac(x, y); return self.fig.text(fx, fy, s, **kw)
    def letter(self, x, y, s):      # panel letter: top-left of the panel box
        return self.text(x, y, s, fontsize=FS_LETTER, fontweight='bold', ha='left', va='top')
    def hline(self, x0, x1, y, colour, lw, dashes=None):   # short line in mm (legend swatches)
        (fx0, fy), (fx1, _) = self.frac(x0, y), self.frac(x1, y)
        ln = plt.Line2D([fx0, fx1], [fy, fy], transform=self.fig.transFigure, color=colour,
                        lw=lw, solid_capstyle='butt', dash_capstyle='butt')
        if dashes: ln.set_dashes(dashes)
        self.fig.lines.append(ln)
    def save(self, path, png=True, ed=False):
        """Main figures: PDF, SVG, PNG (600 ppi). Extended Data (ed=True): PDF plus RGB JPEG and
        TIFF at 300 ppi (spec 1.14)."""
        self.fig.savefig(path + '.pdf')
        if not ed:
            self.fig.savefig(path + '.svg')
            if png: self.fig.savefig(path + '.png', dpi=600)
        else:
            self.fig.savefig(path + '_ED.jpg', dpi=300, pil_kwargs={'quality': 95})
            self.fig.savefig(path + '_ED.tif', dpi=300, pil_kwargs={'compression': 'tiff_lzw'})

# ================================================================ shared helpers
def _bare(ax):
    for s in ('left', 'right', 'top'): ax.spines[s].set_visible(False)
    ax.tick_params(left=False, labelleft=False)

def no_x(ax):
    ax.spines['bottom'].set_visible(False); ax.set_xticks([])

def _row_label(ax, y, s, x_mm=2.0, colour=INK, fontsize=FS_TEXT):
    """Row label in black, right-aligned just left of the plot area.
    y in data units, or None = vertical centre of the axes."""
    tr = ax.transAxes if y is None else blended_transform_factory(ax.transAxes, ax.transData)
    if y is None: y = 0.5
    w_mm = ax.get_position().width * ax.figure.get_figwidth() / MM
    ax.text(-x_mm / w_mm, y, s, transform=tr, ha='right', va='center', fontsize=fontsize, color=colour,
            linespacing=1.0)

def apply_band_mode(row, mode=None):
    """Return a copy of a row dict with only the variability display of the chosen mode:
    'band' keeps lo/hi, 'takes' keeps the take curves, 'none' keeps neither. If mode is None,
    DECISIONS['BAND_MODE'] applies, switched to BAND_MODE_SMALL_N when the row has fewer than
    SMALL_N takes (row['n_takes'])."""
    r = dict(row)
    if mode is None:
        mode = DECISIONS['BAND_MODE']
        n = r.get('n_takes')
        if n is not None and np.isfinite(n) and n < DECISIONS['SMALL_N']:
            mode = DECISIONS['BAND_MODE_SMALL_N']
    if mode == 'takes' and not r.get('takes'):
        mode = 'band'                         # no take curves delivered: fall back, logged by the caller
    if mode != 'band': r.pop('lo', None); r.pop('hi', None)
    if mode != 'takes': r.pop('takes', None)
    r['band_mode'] = mode
    return r

# ================================================================ metric reference lines
def metric_style(k):
    """Colour and width of the vertical line at subdivision k (12 per cycle):
    beat 1 (cycle onset) black 1.0 pt, beats 2-4 dark grey 0.6 pt, other
    subdivisions light grey 0.4 pt. Used by every phase-type axis."""
    if k % 12 == 0: return INK, LW_BEAT1
    if k % 3 == 0: return GRID_BEAT, LW_BEAT
    return GRID_SUB, LW_SUB

def metric_lines(ax, t0=0.0, dur=1.0, lo=None, hi=None, beats_only=False, zorder=0):
    """Draw the metric reference lines on ax at t0 + dur * k / 12. Works for any number of
    cycles (Fig. 1h-j: lo=0, hi=2). lo, hi limit the drawn range (default: x-limits)."""
    if lo is None or hi is None: lo, hi = ax.get_xlim()
    kmin = int(np.floor((lo - t0) / dur * 12)) - 1; kmax = int(np.ceil((hi - t0) / dur * 12)) + 1
    eps = 1e-9 * dur
    for k in range(kmin, kmax + 1):
        g = t0 + dur * k / 12
        if not (lo - eps <= g <= hi + eps): continue
        if beats_only and k % 3: continue
        c, lw = metric_style(k); ax.axvline(g, color=c, lw=lw, zorder=zorder)

def beat_ticks(ax, ncycles=1, label='Beat'):
    """Beat numbers 1 2 3 4 ... 1 under a phase axis spanning ncycles cycles."""
    ax.spines['bottom'].set_visible(True); ax.tick_params(bottom=True, labelbottom=True)
    ax.set_xticks(np.arange(0, ncycles + 1e-9, 0.25))
    ax.set_xticklabels(['1', '2', '3', '4'] * ncycles + ['1'])
    if label: ax.set_xlabel(label)

def time_to_cycles(t, bounds):
    """Map times (s) to cycle units with piecewise-linear interpolation between cycle
    boundaries (bounds, s, increasing; cycle 0 starts at bounds[0]). Times outside are
    extrapolated with the duration of the first or last cycle."""
    t = np.asarray(t, float); b = np.asarray(bounds, float); k = np.arange(len(b), dtype=float)
    out = np.interp(t, b, k)
    lo = t < b[0]; hi = t > b[-1]
    out[lo] = (t[lo] - b[0]) / (b[1] - b[0])
    out[hi] = k[-1] + (t[hi] - b[-1]) / (b[-1] - b[-2])
    return out

def waveform_minmax(ax, x, y, colour, nbins=1500, zorder=1):
    """Draw an audio waveform as its min/max envelope per bin (vector, small files).
    x: sample positions in plot units (cycles), y: samples."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    edges = np.linspace(x.min(), x.max(), nbins + 1)
    idx = np.clip(np.searchsorted(edges, x, side='right') - 1, 0, nbins - 1)
    mx = np.full(nbins, -np.inf); mn = np.full(nbins, np.inf)
    np.maximum.at(mx, idx, y); np.minimum.at(mn, idx, y)
    ok = np.isfinite(mx); xc = (edges[:-1] + edges[1:]) / 2
    return ax.fill_between(xc[ok], mn[ok], mx[ok], color=colour, lw=0, zorder=zorder)

# ================================================================ phase plot templates
def _draw_phase(ax, ph_, yy, col, lo=None, hi=None, ls='-', margin=1/12, lw=LW_DATA, z=2, faded=True):
    ph_ = np.asarray(ph_, float); order = np.argsort(ph_); ph_, yy = ph_[order], np.asarray(yy)[order]
    if lo is not None: lo, hi = np.asarray(lo)[order], np.asarray(hi)[order]
    # close the curve at phase 1 (copy of phase 0), so that there is no gap at the cycle boundary
    if ph_[0] == 0 and ph_[-1] < 1:
        ph_ = np.append(ph_, 1.0); yy = np.append(yy, yy[0])
        if lo is not None: lo, hi = np.append(lo, lo[0]), np.append(hi, hi[0])
    for shift, main in ((-1, False), (0, True), (1, False)):
        xx = ph_ + shift; m = (xx >= -margin - 1e-9) & (xx <= 1 + margin + 1e-9)
        if not m.any(): continue
        lc = col if main else tint(col, FADE_A)
        if lo is not None:
            bc = band_colour(col) if main else tint(col, BAND_A * FADE_A)
            ax.fill_between(xx[m], lo[m], hi[m], color=bc, lw=0, zorder=1)
        ax.plot(xx[m], yy[m], color=lc, lw=lw, ls=ls, zorder=z, dashes=(3, 1.5) if ls == '--' else (None, None))

def phase_rows(mmf, x, y, w, h, rows, title=None, margin=1/12, xlabel=True,
               rowlabels=True, label_w=14, top=4, bottom=6.5, gap=1.0):
    """Phase plot (v3.2 template; ED Figs 2-4). Panel box (x, y, w, h) in mm.
    rows: list of dicts with keys label, colour, phase (0..1), y, [lo, hi], [ylim], [takes],
          [extra]: list of dicts(phase, y, colour, ls) for overlaid curves (ED Fig. 2).
    Wrap-around margins of `margin` cycles are drawn faded on both sides."""
    px, py, pw, ph = x + label_w, y + top, w - label_w, h - top - bottom
    n = len(rows); rh = (ph - gap * (n - 1)) / n
    axs = []
    for i, r in enumerate(rows):
        ax = mmf.axes(px, py + i * (rh + gap), pw, rh); _bare(ax); axs.append(ax)
        ax.set_xlim(-margin, 1 + margin)
        top_v = [np.nanmax(r.get('hi', r['y']))] + [np.nanmax(t[1]) for t in r.get('takes', []) or []]
        ylim = r.get('ylim', (0, 1.08 * max(top_v)))
        ax.set_ylim(*ylim)
        metric_lines(ax, lo=-margin, hi=1 + margin)
        for tp, ty in r.get('takes', []) or []:
            _draw_phase(ax, tp, ty, tint(r['colour'], TAKE_A), margin=margin, lw=LW_TAKE_LINE, z=1.5)
        _draw_phase(ax, r['phase'], r['y'], r['colour'], r.get('lo'), r.get('hi'), margin=margin)
        for e in r.get('extra', []):
            _draw_phase(ax, e['phase'], e['y'], e['colour'], ls=e.get('ls', '--'), margin=margin)
        if rowlabels: _row_label(ax, None, r['label'])
        ax.set_xticks([0, .25, .5, .75, 1])
        last = i == n - 1
        ax.spines['bottom'].set_visible(last)
        ax.tick_params(bottom=last, labelbottom=last)
        if last:
            ax.set_xticklabels(['1', '2', '3', '4', '1'])
            if xlabel: ax.set_xlabel('Beat')
    if title: mmf.text(px + pw / 2, y + 0.3, title, ha='center', va='top', fontsize=FS_TEXT)
    return axs

def phase_axes(mmf, x, y, w, rh, gap, rows, margin=1/12, xlabel='Beat'):
    """Phase rows placed by row height (Figs 2c, 3a): plot area starts at (x, y); no row
    labels (the figure script places icons and labels). Each row scaled to its maximum."""
    n = len(rows); h = n * rh + (n - 1) * gap
    return phase_rows(mmf, x, y, w, h, rows, margin=margin, xlabel=bool(xlabel), rowlabels=False,
                      label_w=0, top=0, bottom=0, gap=gap)

# ================================================================ period plot templates
MARKERS = [(1/12, '1/12', True), (1/6, '1/6', False), (1/4, '1/4', True),
           (1/2, '1/2', False), (1, '1', True), (2, '2', False)]   # bold = subdivision, beat, cycle

def period_axes(mmf, x, y, w, rows, rh, gaps=1.5, xmax=2.25, ticks=(0, 0.5, 1, 1.5, 2),
                xlabel='Inter-onset interval (cycles)', markers_max=None, labelled=None,
                marker_labels=True, rowlabels=False, lab_x=1.5, lab_y=0.22, stagger=('1/6',)):
    """Period plot, v4 template (Figs 2d, 3b, 4; ED Figs 5-7): one axes per row, all on the
    same x scale, each row scaled to the maximum of its curve within the plotted x range.
    gaps: float (between rows) or list (space ABOVE each row, first entry = top padding).
    markers_max: last marker drawn (default: xmax). labelled: subset of marker labels to print
    (all lines kept); marker_labels=False prints none. rows: dicts label, colour, x, y,
    [lo, hi], [takes]. Returns the list of axes."""
    if np.isscalar(gaps): gaps = [0.0] + [float(gaps)] * (len(rows) - 1)
    mmax = xmax if markers_max is None else markers_max
    mk = [(v, l, b) for v, l, b in MARKERS if v <= mmax + 1e-9]
    axs = []; yy = y
    for i, r in enumerate(rows):
        yy += gaps[i]
        ax = mmf.axes(x, yy, w, rh); _bare(ax); axs.append(ax); yy += rh
        ax.set_xlim(0, xmax)
        for v, lab, bold in mk: ax.axvline(v, color=GRID_PER, lw=LW_PER, zorder=0)
        xr = np.asarray(r['x']); inr = xr <= xmax
        sc = 1 / np.nanmax(np.asarray(r['y'])[inr])
        r['scale'] = sc
        for tx, ty in r.get('takes', []) or []:
            ax.plot(tx, np.asarray(ty) * sc, color=tint(r['colour'], TAKE_A), lw=LW_TAKE_LINE, zorder=1.5)
        if r.get('lo') is not None:
            ax.fill_between(xr, np.asarray(r['lo']) * sc, np.asarray(r['hi']) * sc,
                            color=band_colour(r['colour']), lw=0, zorder=1)
        ax.plot(xr, np.asarray(r['y']) * sc, color=r['colour'], lw=LW_DATA, zorder=2)
        ax.axhline(0, color=GRID_SUB, lw=LW_SUB, zorder=0)
        top_v = 1.0
        if r.get('hi') is not None: top_v = max(top_v, np.nanmax(np.asarray(r['hi'])[inr]) * sc)
        for tx, ty in r.get('takes', []) or []:
            top_v = max(top_v, np.nanmax(np.asarray(ty)[np.asarray(tx) <= xmax]) * sc)
        ax.set_ylim(-0.04, max(1.15, 1.04 * top_v)); ax.minorticks_off()
        last = i == len(rows) - 1
        ax.spines['bottom'].set_visible(last); ax.tick_params(bottom=last, labelbottom=last, which='both')
        if last:
            tk = [t for t in ticks if t <= xmax + 1e-9]
            ax.set_xticks(tk); ax.set_xticklabels(['%g' % t for t in tk])
            if xlabel: ax.set_xlabel(xlabel)
        if rowlabels: _row_label(ax, lab_y * ax.get_ylim()[1], r['label'], x_mm=lab_x)
    if marker_labels:
        ax0 = axs[0]; rh0 = rh
        for v, lab, bold in mk:
            if labelled and lab not in labelled: continue
            lift = 1.6 + (2.4 if lab in stagger else 0)
            ax0.annotate(lab, xy=(v, 1.0), xycoords=('data', 'axes fraction'), xytext=(v, 1.0 + lift / rh0),
                         textcoords=('data', 'axes fraction'), ha='center', va='bottom', fontsize=FS_SMALL,
                         fontweight='bold' if bold else 'normal', annotation_clip=False,
                         arrowprops=dict(arrowstyle='-|>', lw=LW_THIN, color=INK, mutation_scale=4,
                                         shrinkA=0.5, shrinkB=0))
    return axs

def period_rows(mmf, x, y, w, h, rows, xmax=2.25, xlabel='Interval (cycles)',
                rowlabels=True, marker_labels=True, label_w=14, top=7, bottom=6.5,
                spacing=1.15, ticks=(0, 0.5, 1, 1.5, 2), labelled=None, right=2):
    """v3.2 ridgeline template (one shared axes). Kept for backward compatibility; the v4
    figures use period_axes()."""
    px, py, pw, ph = x + label_w, y + top, w - label_w - right, h - top - bottom
    ax = mmf.axes(px, py, pw, ph); _bare(ax)
    bases, b = [], 0.0
    for r in reversed(rows):
        bases.insert(0, b); b += spacing + r.get('gap_above', 0)
    ytop = bases[0] + 1.12
    ax.set_xlim(0, xmax); ax.set_ylim(-0.05, ytop)
    for v, lab, bold in MARKERS:
        if v <= xmax: ax.axvline(v, color=GRID_PER, lw=LW_PER, zorder=0)
    for i, r in enumerate(rows):
        base = bases[i]
        s = 1 / np.nanmax(r['y'])
        if 'lo' in r:
            ax.fill_between(r['x'], base + np.asarray(r['lo']) * s, base + np.asarray(r['hi']) * s,
                            color=band_colour(r['colour']), lw=0, zorder=1)
        ax.plot(r['x'], base + np.asarray(r['y']) * s, color=r['colour'], lw=LW_DATA, zorder=2)
        ax.plot([0, xmax], [base, base], color=GRID_SUB, lw=LW_SUB, zorder=0)
        if rowlabels: _row_label(ax, base + 0.35, r['label'])
    ax.set_xticks([t for t in ticks if t <= xmax])
    ax.set_xticklabels([('%g' % t) for t in ticks if t <= xmax])
    if xlabel: ax.set_xlabel(xlabel)
    if marker_labels:
        fig_h_mm = ph / (ax.get_ylim()[1] - ax.get_ylim()[0])
        stagger = {'1/6': 1}
        for v, lab, bold in MARKERS:
            if v > xmax or (labelled is not None and lab not in labelled): continue
            lift = 2.0 + 2.6 * stagger.get(lab, 0)
            ax.annotate(lab, xy=(v, ytop), xycoords='data', xytext=(v, ytop + lift / fig_h_mm), textcoords='data',
                        ha='center', va='bottom', fontsize=FS_SMALL, fontweight='bold' if bold else 'normal',
                        annotation_clip=False, arrowprops=dict(arrowstyle='-|>', lw=LW_THIN, color=INK,
                                                               mutation_scale=4, shrinkA=0.5, shrinkB=0))
    return ax

# ================================================================ raster (Fig. 2a, b)
def raster_block(ax, phases_per_cycle, colour, y0, dy, ms=1.2):
    """One block of a dot raster: one row per cycle, top to bottom in time order, drawn as
    one marker layer (one PDF object per block)."""
    xs = [np.asarray(p, float) for p in phases_per_cycle]
    ys = [np.full(len(p), y0 - j * dy) for j, p in enumerate(xs)]
    if not xs: return
    ax.plot(np.concatenate(xs), np.concatenate(ys), 'o', ls='none', ms=ms, mew=0, color=colour, zorder=2)

# ================================================================ tempo plot (ED Fig. 1)
LW_TAKE, LW_MEAN = 0.3, 1.0   # thin per-take lines, thick mean line (pt)

def running_mean(v, k=5):
    """Centred running mean over k cycles (k odd). The window shrinks at the
    edges (no padding, no wrap-around); NaN values are ignored."""
    v = np.asarray(v, float); h = k // 2; out = np.full(len(v), np.nan)
    for i in range(len(v)):
        w = v[max(0, i - h): i + h + 1]
        if np.isfinite(w).any(): out[i] = np.nanmean(w)
    return out

def tempo_plot(mmf, x, y, w, h, takes, grid=None, mean=None, band=None,
               ylim=(80, 320), yticks=(100, 150, 200, 250, 300),
               left=14, top=3, bottom=9, right=4):
    """Tempo plot (ED Fig. 1). takes: list of (rel_time_pct, tempo_smoothed) per take;
    grid, mean: 0-100 % grid and the mean across takes (from unsmoothed values);
    band: (lo, hi) on the grid, drawn behind the take lines, or None."""
    px, py, pw, ph = x + left, y + top, w - left - right, h - top - bottom
    ax = mmf.axes(px, py, pw, ph)
    if band is not None:
        ax.fill_between(grid, band[0], band[1], color=band_colour(C['Tempo']), lw=0, zorder=1)
    for t, v in takes:
        ax.plot(t, v, color=C['Tempo take'], lw=LW_TAKE, zorder=2, solid_joinstyle='round')
    if mean is not None:
        ax.plot(grid, mean, color=C['Tempo'], lw=LW_MEAN, zorder=3, solid_capstyle='butt')
    ax.set_xlim(0, 100); ax.set_ylim(*ylim)
    ax.set_xticks([0, 20, 40, 60, 80, 100]); ax.set_yticks(list(yticks))
    ax.set_xlabel('Time (% of take duration)'); ax.set_ylabel('Tempo (bpm)')
    return ax
