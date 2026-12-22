"""Page geometry from specification v5 section 3. Curves are passed in."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

MM = 1.0 / 25.4

DRUMS = "#0072B2"
DJEMBE1 = "#00446B"
DJEMBE2 = "#0072B2"
DUNDUN = "#73B1D5"
DANCE = "#D55E00"
LEFT = "#803800"
RIGHT = "#E8A673"
WINE = "#882255"
WINE_LIGHT = "#BE85A2"
SONG = "#009988"
TEMPO = "#0072B2"
TEMPO_TAKE = "#99C7E0"
TRUNK = "#2E6B3A"
ARMS = "#B69725"
BEAT = "#666666"
SUB = "#D9D9D9"
METRIC = "#B3B3B3"


def tint(hex_colour: str, amount: float) -> str:
    channels = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    mixed = [1 - amount * (1 - channel) for channel in channels]
    return "#" + "".join(f"{int(round(channel * 255)):02X}" for channel in mixed)


def shade(hex_colour: str, amount: float) -> str:
    channels = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    mixed = [amount * channel for channel in channels]
    return "#" + "".join(f"{int(round(channel * 255)):02X}" for channel in mixed)


def use_spec_font() -> None:
    from matplotlib import font_manager

    names = {item.name for item in font_manager.fontManager.ttflist}
    chosen = next((name for name in ("Arial", "Nimbus Sans", "DejaVu Sans") if name in names), "sans-serif")
    plt.rcParams.update(
        {
            "font.family": chosen,
            "text.color": "black",
            "axes.labelcolor": "black",
            "xtick.color": "black",
            "ytick.color": "black",
            "axes.linewidth": 0.5,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )
    if chosen != "Arial":
        print(f"Arial is not installed. Figures use {chosen} until it is.")


def page(width_mm: float, height_mm: float) -> Figure:
    use_spec_font()
    figure = plt.figure(figsize=(width_mm * MM, height_mm * MM), dpi=100)
    figure.patch.set_facecolor("white")
    return figure


def axes_mm(figure: Figure, x: float, y: float, width: float, height: float, page_h: float) -> Axes:
    figure_w, figure_h = figure.get_size_inches()
    return figure.add_axes(
        [
            (x * MM) / figure_w,
            ((page_h - y - height) * MM) / figure_h,
            (width * MM) / figure_w,
            (height * MM) / figure_h,
        ]
    )


def bare(axis: Axes) -> None:
    axis.set_facecolor("white")
    for name in ("top", "right"):
        axis.spines[name].set_visible(False)
    axis.tick_params(length=2, width=0.5, labelsize=6, pad=1.5)
    axis.spines["left"].set_visible(False)
    axis.set_yticks([])


def phase_lines(axis: Axes, start: float, stop: float) -> None:
    left = int(np.floor(start * 12)) - 1
    right = int(np.ceil(stop * 12)) + 1
    for step in range(left, right + 1):
        position = step / 12
        if position < start - 1e-9 or position > stop + 1e-9:
            continue
        if step % 12 == 0:
            axis.axvline(position, color="black", lw=1.0, zorder=0)
        elif step % 3 == 0:
            axis.axvline(position, color=BEAT, lw=0.6, zorder=0)
        else:
            axis.axvline(position, color=SUB, lw=0.4, zorder=0)


def draw_phase(axis: Axes, x, y, colour: str, lo=None, hi=None, scale: float = 1.08, peak: float | None = None) -> None:
    bare(axis)
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    margin = 1 / 12
    grid = np.linspace(-margin, 1 + margin, 400)
    folded = np.mod(grid, 1.0)
    wrapped = np.interp(folded, x, y)
    low = high = None
    if lo is not None:
        low = np.interp(folded, x, lo)
        high = np.interp(folded, x, hi)
    if peak is None:
        peak = np.nanmax(wrapped)
        if high is not None:
            peak = max(peak, np.nanmax(high))
    peak = peak if peak > 0 else 1.0
    wrapped = wrapped / peak
    axis.set_xlim(-margin, 1 + margin)
    axis.set_ylim(0, scale)
    phase_lines(axis, -margin, 1 + margin)
    inside = (grid >= 0) & (grid <= 1)
    # Left and right margins are separate segments. One path across both runs a line through the cycle.
    margins = (grid <= 0, grid >= 1)
    if low is not None:
        low = low / peak
        high = high / peak
        for margin_mask in margins:
            axis.fill_between(grid[margin_mask], low[margin_mask], high[margin_mask], color=tint(colour, 0.12), lw=0, zorder=1)
        axis.fill_between(grid[inside], low[inside], high[inside], color=tint(colour, 0.30), lw=0, zorder=1)
        for margin_mask in margins:
            axis.plot(grid[margin_mask], wrapped[margin_mask], color=tint(colour, 0.40), lw=0.75, zorder=2)
    axis.plot(grid[inside], wrapped[inside], color=colour, lw=0.75, zorder=2)
    axis.set_xticks([0, 0.25, 0.5, 0.75, 1], ["1", "2", "3", "4", "1"])


def draw_period(axis: Axes, x, y, colour: str, lo=None, hi=None, xmax: float = 1.3) -> float:
    bare(axis)
    axis.spines["bottom"].set_visible(True)
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    shown = (x >= 0) & (x <= xmax)
    curve = np.array(y, copy=True)
    if lo is not None:
        low = np.asarray(lo, dtype=float)
        high = np.asarray(hi, dtype=float)
    else:
        low = high = None
    peak = np.nanmax(curve[shown]) if np.any(shown) else 1.0
    if high is not None and np.any(shown):
        peak = max(peak, np.nanmax(high[shown]))
    peak = peak if peak > 0 else 1.0
    curve = curve / peak
    axis.axhline(0, color=SUB, lw=0.4, zorder=0)
    for value in (1 / 12, 1 / 6, 1 / 4, 1 / 2, 1, 2):
        if value <= xmax:
            axis.axvline(value, color=METRIC, lw=0.4, zorder=0)
    if low is not None:
        axis.fill_between(x[shown], low[shown] / peak, high[shown] / peak, color=tint(colour, 0.30), lw=0, zorder=1)
    axis.plot(x[shown], curve[shown], color=colour, lw=0.75, zorder=2)
    top = 1.15
    if low is not None and np.any(shown):
        top = max(top, 1.04 * np.nanmax(high[shown] / peak))
    axis.set_xlim(0, xmax)
    axis.set_ylim(-0.04, top)
    total = np.trapz(np.clip(y, 0, None), x)
    beyond = np.trapz(np.clip(y[x > xmax], 0, None), x[x > xmax]) if np.any(x > xmax) else 0.0
    return float(beyond / total) if total > 0 else 0.0


def mock_beat_percent(x, y) -> int:
    """Spec 2.10 mock: share of the plotted density within ±1/24 of the four beats."""

    phase = np.asarray(x, dtype=float)
    density = np.asarray(y, dtype=float)
    inside = (phase >= 0) & (phase <= 1)
    folded = np.mod(phase, 1.0)
    distance = np.min(
        [np.minimum(np.abs(folded - beat), 1 - np.abs(folded - beat)) for beat in (0, 0.25, 0.5, 0.75)],
        axis=0,
    )
    near = inside & (distance <= 1 / 24)
    total = np.trapz(density[inside], phase[inside])
    if total <= 0:
        return 0
    # Zero the gaps. trapz on the near points alone would connect separate beats.
    share = np.trapz(np.where(near, density, 0.0)[inside], phase[inside]) / total
    return int(round(100 * share))


def save(figure: Figure, path, *, raster: str | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path.with_suffix(".pdf"), dpi=300)
    figure.savefig(path.with_suffix(".svg"))
    if raster == "main":
        figure.savefig(path.with_suffix(".png"), dpi=600)
    elif raster == "ed":
        figure.savefig(path.with_suffix(".jpg"), dpi=300, pil_kwargs={"quality": 95})
        figure.savefig(path.with_suffix(".tif"), dpi=300)
    plt.close(figure)
