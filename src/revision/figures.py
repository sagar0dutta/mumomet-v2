"""Figure assembly. Numbers come from mumomet; this module only selects and draws them."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from revision.excerpt import _analysis_envelope, _read_pcm24
from revision.fig01 import _load_window, write_fig01, write_fig01h, write_fig01i, write_fig01j
from revision.fig02 import write_fig02, write_raster_panel
from revision.paths import CORPUS, OUTPUTS, ensure_mumomet_importable
from revision.plotkit import (
    ARMS,
    BEAT,
    DANCE,
    DJEMBE1,
    DJEMBE2,
    DRUMS,
    DUNDUN,
    LEFT,
    RIGHT,
    SONG,
    SUB,
    TEMPO,
    TEMPO_TAKE,
    TRUNK,
    WINE,
    WINE_LIGHT,
    axes_mm,
    bare,
    draw_period,
    draw_phase,
    mock_beat_percent,
    page,
    shade,
    tint,
    phase_lines,
    save,
)
from revision.selection import Selection
from revision.session import Session
from revision.sourcebook import curve_sheet, write_workbook

ensure_mumomet_importable()
from mumomet.io.matlab import _strip_strings, read_mat_fields  # noqa: E402
from mumomet.processing.phase import onset_phases  # noqa: E402


def _root(name: str) -> Path:
    return OUTPUTS / name / name


def _sheet(x, y, lo, hi, note: str) -> list:
    return curve_sheet(x, y, lo, hi, note)


def edf01(session: Session) -> None:
    """Tempo from the stored cycle bounds. Takes are weighted equally."""

    settings = session.settings
    fields = read_mat_fields(
        settings.trajectory_mat,
        ("file_name", "piece", "cycle_start", "cycle_end"),
    )
    names = _strip_strings(fields["file_name"])
    pieces = _strip_strings(fields["piece"])
    start = np.asarray(fields["cycle_start"], dtype=float).reshape(-1)
    end = np.asarray(fields["cycle_end"], dtype=float).reshape(-1)
    grid = np.linspace(0, 100, 201)
    takes = []
    spikes = [["take", "cycle", "percent", "bpm", "ratio"]]
    for take in dict.fromkeys(names.tolist()):
        rows = np.flatnonzero(names == take)
        order = rows[np.argsort(start[rows], kind="mergesort")]
        duration = end[order] - start[order]
        bpm = 240.0 / duration
        span = float(end[order[-1]] - start[order[0]])
        percent = (0.5 * (start[order] + end[order]) - start[order[0]]) / span * 100
        for index in range(bpm.size):
            window = bpm[max(0, index - 4) : min(bpm.size, index + 5)]
            centre = float(np.median(window))
            ratio = float(bpm[index] / centre) if centre else np.nan
            if ratio >= 1.5 or ratio <= 0.67:
                spikes.append([take, int(index + 1), float(percent[index]), float(bpm[index]), ratio])
        # A missing or excluded cycle leaves a time gap. Do not join across it.
        breaks = np.flatnonzero(np.abs(end[order][:-1] - start[order][1:]) > 1e-3) + 1
        edges = np.concatenate([[0], breaks, [bpm.size]])
        stretches = []
        for left, right in zip(edges[:-1], edges[1:]):
            piece_bpm = bpm[left:right]
            smooth = np.empty_like(piece_bpm)
            for index in range(piece_bpm.size):
                lo = max(0, index - 2)
                hi = min(piece_bpm.size, index + 3)
                smooth[index] = np.mean(piece_bpm[lo:hi])
            stretches.append((percent[left:right], smooth))
        padded_x = np.concatenate([[0.0], percent, [100.0]])
        padded_y = np.concatenate([[bpm[0]], bpm, [bpm[-1]]])
        takes.append((str(pieces[order[0]]), np.interp(grid, padded_x, padded_y), stretches))
    mean = np.mean([item[1] for item in takes], axis=0)
    generator = np.random.default_rng(session.selection.seed)
    by_piece: dict[str, list[np.ndarray]] = {}
    for piece, curve, _stretches in takes:
        by_piece.setdefault(piece, []).append(curve)
    replicates = np.empty((session.selection.tempo_bootstrap_draws, grid.size))
    for draw in range(replicates.shape[0]):
        sampled = []
        for curves in by_piece.values():
            stack = np.vstack(curves)
            picked = generator.integers(0, stack.shape[0], size=stack.shape[0])
            sampled.append(stack[picked])
        replicates[draw] = np.mean(np.vstack(sampled), axis=0)
    low = np.percentile(replicates, 2.5, axis=0)
    high = np.percentile(replicates, 97.5, axis=0)
    figure = page(120, 75)
    axis = axes_mm(figure, 14, 3, 102, 63, 75)
    bare(axis)
    axis.spines["left"].set_visible(True)
    axis.spines["bottom"].set_visible(True)
    axis.set_yticks([100, 150, 200, 250, 300])
    axis.tick_params(labelleft=True)
    for _piece, _curve, stretches in takes:
        for percent, smooth in stretches:
            axis.plot(percent, smooth, color=TEMPO_TAKE, lw=0.3, solid_capstyle="round")
    axis.fill_between(grid, low, high, color="#B2D5E8", lw=0, zorder=1)
    axis.plot(grid, mean, color=TEMPO, lw=1.0, zorder=2)
    axis.set_xlim(0, 100)
    axis.set_ylim(80, 320)
    axis.set_xlabel("Time (% of take duration)", fontsize=7)
    axis.set_ylabel("Tempo (bpm)", fontsize=7)
    save(figure, _root("edf01"), raster="ed")
    write_workbook(
        OUTPUTS / "edf01" / "edf01_source.xlsx",
        {
            "a": _sheet(grid, mean, low, high, f"n_takes={len(takes)}. Spike rows are listed, not removed."),
            "spikes": spikes,
        },
    )
    print(f"edf01 takes={len(takes)} spikes={len(spikes) - 1}")


def _phase_pair(session: Session, modes, *, equal_pieces: bool, **filters):
    curves, bands, _mask = session.phase(modes, ("drums", "dance"), equal_pieces=equal_pieces, **filters)
    x = session.context.trajectories.phase
    return x, curves, bands


def _spec_bottom(axis, label: str) -> None:
    axis.set_xlabel(label, fontsize=7, labelpad=1.5)
    axis.tick_params(labelsize=6, length=2, width=0.5, pad=1.5)


def _hide_x(axis) -> None:
    axis.set_xticklabels([])
    axis.tick_params(bottom=False, labelbottom=False)
    axis.spines["bottom"].set_visible(False)


def _period_marks(axis, marks: tuple) -> None:
    """Fraction labels in the margin above the row. xy is the top edge of the axes."""

    for value, text, weight, lift in marks:
        axis.annotate(
            text,
            xy=(value, 1),
            xytext=(value, 1 + lift),
            xycoords=("data", "axes fraction"),
            textcoords=("data", "axes fraction"),
            ha="center",
            va="bottom",
            fontsize=6,
            fontweight=weight,
            color="black",
            arrowprops={"arrowstyle": "-|>", "color": "black", "lw": 0.5, "shrinkA": 0, "shrinkB": 0},
            annotation_clip=False,
            zorder=5,
        )


def fig02c(session: Session) -> None:
    """Fig. 4a numbers, specification type, metric lines and opaque bands."""

    from mumomet.figures.fig04 import _phase_bands

    context = session.context
    metadata = context.presentation.metadata
    mask = np.zeros(len(metadata), dtype=bool)
    for mode in ("group", "individual"):
        mask |= metadata.mask(mode=mode)
    curves, bands = _phase_bands(context, mask, equal_pieces=True)
    x = context.trajectories.phase
    figure = page(180, 60)
    for index, (name, colour, label) in enumerate((("drums", DRUMS, "Drums"), ("dance", DANCE, "Footfalls"))):
        axis = axes_mm(figure, 24, 4 + index * 24, 150, 20, 60)
        draw_phase(axis, x, curves[name], colour, bands[name][0], bands[name][1], scale=1.08)
        axis.text(-0.01, 0.5, label, transform=axis.transAxes, ha="right", va="center", fontsize=7)
        if index == 0:
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Beat")
    save(figure, _root("fig02c"), raster="main")
    print("fig02c specification style, GR+IN")


def fig02d(session: Session) -> None:
    """Fig. 5 numbers with the three drums pooled, specification period style."""

    from mumomet.processing.ioi import interval_take_groups, pooled_foot_take_groups
    from mumomet.processing.weighting import PIECES, kde_bands

    context = session.context
    grid = np.arange(0, 4.0001, 0.005)
    bandwidth = float(context.defaults["ioi_bandwidth"])
    modes = ("group", "individual")
    rows = (
        ("Drums", DRUMS, interval_take_groups(context.iois, ("Dun", "J1", "J2"), modes=modes, pieces=PIECES)),
        ("Footfalls", DANCE, pooled_foot_take_groups(context.presentation, modes, PIECES)),
    )
    figure = page(180, 64)
    marks = ((1 / 12, "1/12", "bold", 0.22), (1 / 6, "1/6", "regular", 0.38), (1 / 4, "1/4", "bold", 0.22), (1 / 2, "1/2", "regular", 0.22), (1, "1", "bold", 0.22))
    for index, (label, colour, groups) in enumerate(rows):
        density, band = kde_bands(
            groups, grid, bandwidth, equal_pieces=True, maximum=float(grid.max()),
            draws=int(context.defaults["bootstrap_draws"]),
        )
        axis = axes_mm(figure, 28, 8 + index * 24, 146, 20, 64)
        draw_period(axis, grid, density, colour, band[0], band[1], xmax=1.3)
        axis.set_xticks([0, 0.5, 1])
        axis.set_xticklabels(["0", "0.5", "1"])
        axis.text(-0.01, 0.5, label, transform=axis.transAxes, ha="right", va="center", fontsize=7)
        if index == 0:
            top = axis.get_ylim()[1]
            axis.set_ylim(-0.04, top + 0.55)
            for value, text, weight, lift in marks:
                axis.annotate(
                    text, xy=(value, top), xytext=(value, top + lift),
                    ha="center", va="bottom", fontsize=6, fontweight=weight, color="black",
                    arrowprops={"arrowstyle": "-|>", "color": "black", "lw": 0.5, "shrinkA": 0, "shrinkB": 0},
                    annotation_clip=False, zorder=5,
                )
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Inter-onset interval (cycles)")
    save(figure, _root("fig02d"), raster="main")
    print("fig02d specification style, drums pooled")


def _two_line(axis, text: str) -> None:
    axis.text(-0.015, 0.5, text, transform=axis.transAxes, ha="right", va="center", fontsize=7, linespacing=1.0)


def _phase_event_count(session: Session, mask: np.ndarray, row: str) -> int:
    """Events that enter the phase KDE for this row. Same grouping as the estimator."""

    from mumomet.processing.weighting import ROW_INSTRUMENTS

    features = session.context.trajectories
    total = 0
    for index in np.flatnonzero(mask):
        for name in ROW_INSTRUMENTS[row]:
            values = np.asarray(features.onset_phase[name][index], dtype=float).reshape(-1)
            total += int(np.count_nonzero(np.isfinite(values)))
    return total


def _ioi_count(groups) -> int:
    return int(sum(np.asarray(item).size for piece in groups for item in piece))


def _source_curve(path: Path, sheet: str):
    """Read the y column of a revision source sheet. None if the file is absent."""

    import zipfile
    from xml.etree import ElementTree as ET

    if not path.exists():
        return None
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as book:
        workbook = ET.fromstring(book.read("xl/workbook.xml"))
        names = [node.get("name") for node in workbook.findall("m:sheets/m:sheet", ns)]
        if sheet not in names:
            return None
        index = names.index(sheet) + 1
        root = ET.fromstring(book.read(f"xl/worksheets/sheet{index}.xml"))
    values = []
    started = False
    for row in root.findall("m:sheetData/m:row", ns):
        cells = row.findall("m:c", ns)
        texts = []
        for cell in cells:
            inline = cell.find("m:is/m:t", ns)
            number = cell.find("m:v", ns)
            texts.append(inline.text if inline is not None else (number.text if number is not None else ""))
        if texts[:2] == ["x", "y"]:
            started = True
            continue
        if started and len(texts) >= 2:
            values.append(float(texts[1]))
    return np.asarray(values, dtype=float) if values else None


def _write_fig03a(phase_rows, x_phase) -> None:
    """Review page for panel a only."""

    page_w, page_h = 180.0, 100.0
    figure = page(page_w, page_h)
    _page_text(figure, 0.0, 0.0, page_w, page_h, "a", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 90.0, 0.3, page_w, page_h, "Phase in the cycle", fontsize=7, ha="center", va="top")
    for index, (label, colour, curve, band, _row_name, _mask) in enumerate(phase_rows):
        top = 8.5 + index * 21.0
        axis = axes_mm(figure, 36.0, top, 136.0, 19.5, page_h)
        draw_phase(axis, x_phase, curve, colour, band[0], band[1], scale=1.08)
        _page_text(figure, 34.5, top + 9.75, page_w, page_h, label, fontsize=7, ha="right", va="center", linespacing=1.0)
        if index < 3:
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Beat")
    save(figure, _root("fig03a"), raster="main")


def _write_fig03b(ioi_rows, marks) -> None:
    """Review page for panel b only. Labels stay on this page because a is separate."""

    page_w, page_h = 180.0, 114.0
    figure = page(page_w, page_h)
    _page_text(figure, 0.0, 0.0, page_w, page_h, "b", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 90.0, 0.3, page_w, page_h, "Inter-onset intervals", fontsize=7, ha="center", va="top")
    for index, (label, colour, x, curve, band, _groups) in enumerate(ioi_rows):
        top = 12.0 + index * 23.0
        axis = axes_mm(figure, 36.0, top, 136.0, 19.5, page_h)
        draw_period(axis, x, curve, colour, band[0], band[1], xmax=2.25)
        axis.set_xticks([0, 0.5, 1, 1.5, 2])
        axis.set_xticklabels(["0", "0.5", "1", "1.5", "2"])
        _page_text(figure, 34.5, top + 9.75, page_w, page_h, label, fontsize=7, ha="right", va="center", linespacing=1.0)
        if index == 0:
            for value, text, weight, lift_mm in marks:
                axis.annotate(
                    text,
                    xy=(value, 1),
                    xytext=(0, lift_mm / 25.4 * 72),
                    xycoords=("data", "axes fraction"),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=6,
                    fontweight=weight,
                    color="black",
                    arrowprops={"arrowstyle": "-|>", "color": "black", "lw": 0.5, "shrinkA": 0, "shrinkB": 0},
                    annotation_clip=False,
                    zorder=5,
                )
        if index < 3:
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Inter-onset interval (cycles)")
    save(figure, _root("fig03b"), raster="main")


def fig03(session: Session) -> None:
    """One 180 x 100 mm page. Tiers 1-2 are the Fig. 2c and Fig. 2d estimates."""

    from mumomet.figures.fig04 import _phase_bands
    from mumomet.processing.ioi import interval_take_groups, pooled_foot_take_groups
    from mumomet.processing.weighting import PIECES

    dancing = session.selection.dancing
    audience = session.selection.audiencing
    context = session.context
    dance_mask = session.mask(dancing)
    audience_mask = session.mask(audience)
    # Same call as the combined Fig. 2c page, so tiers 1-2 stay identical.
    dance_curves, dance_bands = _phase_bands(context, dance_mask, equal_pieces=True)
    x_phase = context.trajectories.phase
    feet_curves, feet_bands, _feet_mask = session.phase(audience, ("dance",), equal_pieces=True)
    clap_curves, clap_bands, _clap_mask = session.phase(audience, ("clapping",), equal_pieces=True)
    phase_rows = (
        ("Drums", DRUMS, dance_curves["drums"], dance_bands["drums"], "drums", dance_mask),
        ("Footfalls\n(dancing)", DANCE, dance_curves["dance"], dance_bands["dance"], "dance", dance_mask),
        ("Footfalls\n(audiencing)", WINE_LIGHT, feet_curves["dance"], feet_bands["dance"], "dance", audience_mask),
        ("Claps\n(audiencing)", WINE, clap_curves["clapping"], clap_bands["clapping"], "clapping", audience_mask),
    )

    drum_groups = interval_take_groups(context.iois, ("Dun", "J1", "J2"), modes=dancing, pieces=PIECES)
    foot_groups = pooled_foot_take_groups(context.presentation, dancing, PIECES)
    audience_foot_groups = pooled_foot_take_groups(context.presentation, audience, PIECES)
    clap_groups = interval_take_groups(context.iois, ("hand_clap",), modes=audience, pieces=PIECES)
    drum_ioi = session.ioi("drums", dancing, equal_pieces=True)
    foot_ioi = session.ioi("feet", dancing, equal_pieces=True)
    audience_foot_ioi = session.ioi("feet", audience, equal_pieces=True)
    clap_ioi = session.ioi("hand_clap", audience, equal_pieces=True)
    ioi_rows = (
        ("Drums", DRUMS, drum_ioi[0], drum_ioi[1], drum_ioi[2], drum_groups),
        ("Footfalls\n(dancing)", DANCE, foot_ioi[0], foot_ioi[1], foot_ioi[2], foot_groups),
        ("Footfalls\n(audiencing)", WINE_LIGHT, audience_foot_ioi[0], audience_foot_ioi[1], audience_foot_ioi[2], audience_foot_groups),
        ("Claps\n(audiencing)", WINE, clap_ioi[0], clap_ioi[1], clap_ioi[2], clap_groups),
    )
    marks = (
        (1 / 12, "1/12", "bold", 1.6),
        (1 / 6, "1/6", "regular", 4.0),
        (1 / 4, "1/4", "bold", 1.6),
        (1 / 2, "1/2", "regular", 1.6),
        (1.0, "1", "bold", 1.6),
        (2.0, "2", "regular", 1.6),
    )

    page_w, page_h = 180.0, 100.0
    figure = page(page_w, page_h)
    _page_text(figure, 0.0, 0.0, page_w, page_h, "a", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 105.0, 0.0, page_w, page_h, "b", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 67.0, 0.3, page_w, page_h, "Phase in the cycle", fontsize=7, ha="center", va="top")
    _page_text(figure, 143.0, 0.3, page_w, page_h, "Inter-onset intervals", fontsize=7, ha="center", va="top")

    sheets = {}
    counts = [["panel", "tier", "n", "note"]]
    shares = {}
    for index, (label, colour, curve, band, row_name, mask) in enumerate(phase_rows):
        top = 8.5 + index * 21.0
        axis = axes_mm(figure, 30.0, top, 74.0, 19.5, page_h)
        draw_phase(axis, x_phase, curve, colour, band[0], band[1], scale=1.08)
        _page_text(figure, 29.0, top + 9.75, page_w, page_h, label, fontsize=7, ha="right", va="center", linespacing=1.0)
        if index < 3:
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Beat")
        n_events = _phase_event_count(session, mask, row_name)
        note = "GR+IN, pieces equal, same estimator as Fig. 2c" if index < 2 else "AU, pieces equal"
        sheets[f"a_{index + 1}"] = _sheet(x_phase, curve, band[0], band[1], f"{note}; events {n_events}")
        counts.append(["a", index + 1, n_events, note])

    for index, (label, colour, x, curve, band, groups) in enumerate(ioi_rows):
        top = 8.5 + index * 21.0
        axis = axes_mm(figure, 108.0, top, 70.0, 19.5, page_h)
        share = draw_period(axis, x, curve, colour, band[0], band[1], xmax=2.25)
        axis.set_xticks([0, 0.5, 1, 1.5, 2])
        axis.set_xticklabels(["0", "0.5", "1", "1.5", "2"])
        # Spec 4.3 places the two-line labels once, right-aligned at x 29.
        if index == 0:
            for value, text, weight, lift_mm in marks:
                axis.annotate(
                    text,
                    xy=(value, 1),
                    xytext=(0, lift_mm / 25.4 * 72),
                    xycoords=("data", "axes fraction"),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=6,
                    fontweight=weight,
                    color="black",
                    arrowprops={"arrowstyle": "-|>", "color": "black", "lw": 0.5, "shrinkA": 0, "shrinkB": 0},
                    annotation_clip=False,
                    zorder=5,
                )
        if index < 3:
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Inter-onset interval (cycles)")
        n_ioi = _ioi_count(groups)
        shares[index] = share
        note = "GR+IN, pieces equal, same estimator as Fig. 2d" if index < 2 else "AU, pieces equal"
        sheets[f"b_{index + 1}"] = _sheet(x, curve, band[0], band[1], f"{note}; IOIs {n_ioi}; share beyond 2.25 = {share:.4f}")
        counts.append(["b", index + 1, n_ioi, f"{note}; share beyond 2.25 = {share:.4f}"])

    sheets["counts"] = counts
    save(figure, OUTPUTS / "fig03" / "fig03", raster="main")
    _write_fig03a(phase_rows, x_phase)
    _write_fig03b(ioi_rows, marks)

    again, _again_bands, _mask = session.phase(dancing, ("drums", "dance"), equal_pieces=True)
    phase_gap = max(
        float(np.max(np.abs(again["drums"] - dance_curves["drums"]))),
        float(np.max(np.abs(again["dance"] - dance_curves["dance"]))),
    )
    phase_scale = max(float(np.max(np.abs(dance_curves["drums"]))), float(np.max(np.abs(dance_curves["dance"]))))
    fig02_phase = _source_curve(OUTPUTS / "fig02" / "fig02_source.xlsx", "c_drums")
    fig02_feet = _source_curve(OUTPUTS / "fig02" / "fig02_source.xlsx", "c_feet")
    fig02_drum = _source_curve(OUTPUTS / "fig02" / "fig02_source.xlsx", "d_drums")
    fig02_foot = _source_curve(OUTPUTS / "fig02" / "fig02_source.xlsx", "d_feet")
    page_phase_gap = 0.0
    page_ioi_gap = 0.0
    if fig02_phase is not None and fig02_feet is not None:
        page_phase_gap = max(
            float(np.max(np.abs(fig02_phase - dance_curves["drums"]))),
            float(np.max(np.abs(fig02_feet - dance_curves["dance"]))),
        )
    if fig02_drum is not None and fig02_foot is not None:
        page_ioi_gap = max(
            float(np.max(np.abs(fig02_drum - drum_ioi[1]))),
            float(np.max(np.abs(fig02_foot - foot_ioi[1]))),
        )
    ioi_scale = max(float(np.max(np.abs(drum_ioi[1]))), float(np.max(np.abs(foot_ioi[1]))))
    print(
        "fig03 tiers 1-2 match Fig. 2 estimators, "
        f"phase gap {phase_gap:.3e} ({(phase_gap / phase_scale) if phase_scale else 0:.3e} of max), "
        f"Fig. 2 page phase gap {page_phase_gap:.3e}, "
        f"Fig. 2 page ioi gap {page_ioi_gap:.3e} ({(page_ioi_gap / ioi_scale) if ioi_scale else 0:.3e} of max)"
    )
    print(
        "fig03 n events "
        + ", ".join(f"a{row[1]} {row[2]}" for row in counts[1:5])
        + "; IOIs "
        + ", ".join(f"b{row[1]} {row[2]}" for row in counts[5:])
    )
    print(
        "fig03 share beyond 2.25 "
        + ", ".join(f"tier {index + 1} {shares[index]:.4f}" for index in range(4))
    )
    write_workbook(OUTPUTS / "fig03" / "fig03_source.xlsx", sheets)


def _page_text(figure, x_mm: float, y_mm: float, page_w: float, page_h: float, text: str, **kwargs) -> None:
    figure.text(x_mm / page_w, 1 - y_mm / page_h, text, **kwargs)


def _page_line(figure, x0: float, x1: float, y_mm: float, page_w: float, page_h: float, colour: str, dashed: bool) -> None:
    figure.add_artist(
        plt.Line2D(
            [x0 / page_w, x1 / page_w],
            [1 - y_mm / page_h, 1 - y_mm / page_h],
            transform=figure.transFigure,
            color=colour,
            lw=0.75,
            ls=(0, (3, 1.5)) if dashed else "solid",
            solid_capstyle="butt",
        )
    )


def edf02(session: Session) -> None:
    modes = session.selection.dancing
    x, weighted, bands = _phase_pair(session, modes, equal_pieces=True)
    _x, plain, _bands = _phase_pair(session, modes, equal_pieces=False)
    figure = page(120, 55)
    sheets = {}
    row_h = (55 - 7 - 6.5 - 1) / 2
    for index, (name, colour, label) in enumerate((("drums", DRUMS, "Drums"), ("dance", DANCE, "Footfalls"))):
        top = 7 + index * (row_h + 1)
        axis = axes_mm(figure, 14, top, 106, row_h, 55)
        peak = max(np.nanmax(weighted[name]), np.nanmax(bands[name][1]), np.nanmax(plain[name]))
        draw_phase(axis, x, weighted[name], colour, bands[name][0], bands[name][1], scale=1.08, peak=peak)
        dark = "#" + "".join(f"{int(int(colour[i : i + 2], 16) * 0.6):02X}" for i in (1, 3, 5))
        grid = np.linspace(-1 / 12, 1 + 1 / 12, 400)
        dashed = np.interp(np.mod(grid, 1), x, plain[name]) / peak
        faded = tint(dark, 0.40)
        dash = (0, (3, 1.5))
        for margin_mask in (grid <= 0, grid >= 1):
            axis.plot(grid[margin_mask], dashed[margin_mask], color=faded, lw=0.75, ls=dash, zorder=3)
        inside = (grid >= 0) & (grid <= 1)
        axis.plot(grid[inside], dashed[inside], color=dark, lw=0.75, ls=dash, zorder=3)
        _page_text(figure, 12, top + row_h / 2, 120, 55, label, fontsize=7, ha="right", va="center")
        if index == 0:
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Beat")
        gap = float(np.max(np.abs(weighted[name] - plain[name])))
        sheets[name + "_weighted"] = _sheet(
            x, weighted[name], bands[name][0], bands[name][1],
            f"mock beat share {mock_beat_percent(x, weighted[name])}%; max |weighted-unweighted| {gap:.4f}",
        )
        sheets[name + "_unweighted"] = _sheet(x, plain[name], None, None, "unweighted, no band")
    for y_mm, text, dashed in ((1.5, "Equal piece weighting (as Fig. 2c)", False), (4.1, "Unweighted", True)):
        _page_line(figure, 72, 74.6, y_mm, 120, 55, DRUMS, dashed)
        _page_line(figure, 75, 77.6, y_mm, 120, 55, DANCE, dashed)
        _page_text(figure, 79.5, y_mm, 120, 55, text, fontsize=6, ha="left", va="center")
    save(figure, _root("edf02"), raster="ed")
    write_workbook(OUTPUTS / "edf02" / "edf02_source.xlsx", sheets)


def _metric_beats(axis, y0: float, y1: float) -> None:
    """Same lines as specification 3.6, on the old one-cycle axis that runs from 1 to 5."""

    for step in range(-1, 14):
        position = 1 + step / 3
        if step % 12 == 0:
            colour, width = "black", 1.0
        elif step % 3 == 0:
            colour, width = BEAT, 0.6
        else:
            colour, width = SUB, 0.4
        axis.plot([position, position], [y0, y1], color=colour, lw=width, zorder=0, solid_capstyle="butt")


def _onset_dots(axis, phases, y, colour: str, size: float) -> None:
    phases = np.asarray(phases, dtype=float).reshape(-1)
    phases = phases[np.isfinite(phases)]
    if phases.size == 0:
        return
    wrapped = np.where(phases > 0.95, phases - 1.0, phases)
    y_values = np.full(wrapped.shape, y) if np.ndim(y) == 0 else y
    axis.plot(wrapped * 4 + 1, y_values, ls="None", marker="o", ms=size, mfc=colour, mec="none", zorder=3)


def _spec_raster_axis(axis, y0: float, y1: float, *, bottom: bool) -> None:
    axis.set_facecolor("white")
    axis.set_xlim(1 - 1 / 3, 5 + 1 / 3)
    axis.set_ylim(y0, y1)
    axis.grid(False)
    for name in ("top", "right", "left"):
        axis.spines[name].set_visible(False)
    axis.set_yticks([])
    _metric_beats(axis, y0, y1)
    axis.set_xticks([1, 2, 3, 4, 5], ["1", "2", "3", "4", "1"])
    if bottom:
        _spec_bottom(axis, "Beat")
    else:
        axis.set_xticklabels([])
        axis.spines["bottom"].set_visible(False)
        axis.tick_params(bottom=False)


def fig02b(session: Session) -> None:
    """Maraka GR+IN raster and density from the same cycles."""

    write_raster_panel(session, "b")
    return

    from mumomet.figures.fig03 import _event_positions, _extended_density, _segment_bounds
    from mumomet.processing.phase import PHASE_SHIFT

    from mumomet.figures.fig03 import _event_positions, _extended_density, _segment_bounds
    from mumomet.processing.phase import PHASE_SHIFT

    context = session.context
    metadata = context.presentation.metadata
    mask = np.zeros(len(metadata), dtype=bool)
    for mode in ("group", "individual"):
        mask |= metadata.mask(mode=mode, piece="Maraka")
    rows = np.flatnonzero(mask)
    shown = []
    for recording in sorted(set(metadata.file_name[rows])):
        record_rows = rows[metadata.file_name[rows] == recording]
        record_rows = record_rows[np.argsort(metadata.cycle_start[record_rows], kind="mergesort")][:8]
        shown.extend(int(row) for row in record_rows)
    shown = np.asarray(shown, dtype=int)
    bounds = _segment_bounds(metadata, shown)
    recordings = tuple(sorted(set(metadata.file_name[shown])))
    drum_shift = 5.0
    foot_shift = 8.0
    drum_colours = {"Dun": DUNDUN, "J2": DJEMBE2, "J1": DJEMBE1}
    figure = page(180, 150)
    axes = (
        axes_mm(figure, 16, 6, 158, 68, 150),
        axes_mm(figure, 16, 78, 158, 62, 150),
    )
    for record_index, recording in enumerate(recordings):
        drum_base = 28.0 + record_index * (3.5 * drum_shift * 1.2)
        foot_base = 22.0 + record_index * (foot_shift * 1.1)
        for row in shown[metadata.file_name[shown] == recording]:
            key = (str(metadata.file_name[row]), str(metadata.dmode_name[row]), int(metadata.dmode_seg_idx[row]))
            section_start, section_end = bounds[key]
            for level, instrument in enumerate(("Dun", "J2", "J1")):
                phases, location = _event_positions(
                    context.presentation.onsets[instrument][row], metadata.cycle_start[row],
                    metadata.cycle_end[row], section_start, section_end, None,
                )
                _onset_dots(axes[0], phases, drum_base + level * drum_shift * 1.2 + drum_shift * location, drum_colours[instrument], 2.2)
            for instrument, colour, wrap in (("right_foot", RIGHT, None), ("left_foot", LEFT, PHASE_SHIFT)):
                phases, location = _event_positions(
                    context.presentation.onsets[instrument][row], metadata.cycle_start[row],
                    metadata.cycle_end[row], section_start, section_end, wrap,
                )
                _onset_dots(axes[1], phases, foot_base + foot_shift * location, colour, 2.6)
    bandwidth = float(context.defaults["phase_bandwidth"])
    drum_x, drum_density = _extended_density(context.trajectories, mask, "drums", bandwidth)
    foot_x, foot_density = _extended_density(context.trajectories, mask, "dance", bandwidth)
    axes[0].fill_between(drum_x, 0, 22 * drum_density, color=tint(DRUMS, 0.30), lw=0, zorder=1)
    axes[0].plot(drum_x, 22 * drum_density, color=DRUMS, lw=0.75, zorder=2)
    axes[1].fill_between(foot_x, 0, 16 * foot_density, color=tint(DANCE, 0.30), lw=0, zorder=1)
    axes[1].plot(foot_x, 16 * foot_density, color=DANCE, lw=0.75, zorder=2)
    _spec_raster_axis(axes[0], 0, 28 + len(recordings) * 21, bottom=False)
    _spec_raster_axis(axes[1], 0, 22 + len(recordings) * foot_shift * 1.1, bottom=True)
    axes[0].text(-0.01, 0.5, "Drums", transform=axes[0].transAxes, ha="right", va="center", fontsize=7)
    axes[1].text(-0.01, 0.5, "Footfalls", transform=axes[1].transAxes, ha="right", va="center", fontsize=7)
    save(figure, _root("fig02b"), raster="main")
    print(f"fig02b Maraka takes={len(recordings)}")


def _period_count(result) -> int:
    return int(sum(np.asarray(item.values).size for group in result.samples.values() for item in group))


def _draw_periodicity_page(figure_id: str, letter: str, title: str, colour: str, result, curve, band, note: str, *, held: bool) -> None:
    """Right-side periodicity only. The left excerpt is not drawn in this pass."""

    marks = (
        (1 / 12, "1/12", "bold", 1.6),
        (1 / 6, "1/6", "regular", 4.0),
        (1 / 4, "1/4", "bold", 1.6),
        (1 / 2, "1/2", "regular", 1.6),
        (1.0, "1", "bold", 1.6),
        (2.0, "2", "regular", 1.6),
    )
    page_w, page_h = 180.0, 52.0
    figure = page(page_w, page_h)
    _page_text(figure, 0.0, 0.0, page_w, page_h, letter, fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 90.0, 0.3, page_w, page_h, title, fontsize=6, ha="center", va="top")
    if held:
        _page_text(figure, 180.0, 0.3, page_w, page_h, "NOT FINAL", fontsize=6, ha="right", va="top")
    # Room above the row for the spec marker labels, 1.6 mm and 4.0 mm.
    axis = axes_mm(figure, 14, 12, 158, 28, page_h)
    share = draw_period(axis, result.lag_grid, curve, colour, band[0], band[1], xmax=4)
    axis.set_xticks([0, 1, 2, 3, 4])
    axis.set_xticklabels(["0", "1", "2", "3", "4"])
    for value, text, weight, lift_mm in marks:
        axis.annotate(
            text,
            xy=(value, 1),
            xytext=(0, lift_mm / 25.4 * 72),
            xycoords=("data", "axes fraction"),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=6,
            fontweight=weight,
            color="black",
            arrowprops={"arrowstyle": "-|>", "color": "black", "lw": 0.5, "shrinkA": 0, "shrinkB": 0},
            annotation_clip=False,
            zorder=5,
        )
    _spec_bottom(axis, "Period (cycles)")
    save(figure, _root(figure_id), raster="main")
    count = _period_count(result)
    write_workbook(
        OUTPUTS / figure_id / f"{figure_id}_source.xlsx",
        {letter: _sheet(result.lag_grid, curve, band[0], band[1], f"{note}; estimates {count}; share beyond 4 = {share:.4f}")},
    )
    print(f"{figure_id} {title}: estimates {count}, share beyond 4 = {share:.4f}")


MIC_LANES = (
    ("Djembe 1", "Mic-Jem-1"),
    ("Djembe 2", "Mic-Jem-2"),
    ("Dundun", "Mic-Dun"),
)


def _beat_lines_only(axis, cycles: float = 1.0) -> None:
    last = int(round(cycles * 12))
    for step in range(0, last + 1, 3):
        position = step / 12
        if step % 12 == 0:
            axis.axvline(position, color="black", lw=1.0, zorder=0)
        else:
            axis.axvline(position, color=BEAT, lw=0.6, zorder=0)


def _minmax_bins(phase: np.ndarray, values: np.ndarray, bins: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    edges = np.linspace(0.0, 1.0, bins + 1)
    centres = 0.5 * (edges[:-1] + edges[1:])
    lows = np.zeros(bins)
    highs = np.zeros(bins)
    index = np.clip(np.digitize(phase, edges) - 1, 0, bins - 1)
    for bin_index in range(bins):
        part = values[index == bin_index]
        if part.size:
            lows[bin_index] = part.min()
            highs[bin_index] = part.max()
    return centres, lows, highs


def fig04a_left(session: Session) -> None:
    """One cycle of the Fig. 1 take. Microphone waveform and the analysis envelope."""

    window = _load_window(session.selection)
    take = window["take"]
    start = float(window["start"])
    end = float(window["middle"])
    folder = OUTPUTS / "fig01i-inputs" / take
    page_w, page_h = 180.0, 52.0
    figure = page(page_w, page_h)
    _page_text(figure, 0.0, 0.0, page_w, page_h, "a", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(
        figure, 90.0, 0.3, page_w, page_h,
        "Drums, cycle 2 of the Fig. 1 take",
        fontsize=6, ha="center", va="top",
    )
    plot_x, plot_w = 28.0, 146.0
    lane_h, gap = 11.0, 1.2
    top0 = 8.0
    wave_colour = tint(DRUMS, 0.45)
    env_colour = shade(DRUMS, 0.6)
    sheets = {}
    bins = 1200
    for lane, (label, stem) in enumerate(MIC_LANES):
        wav = folder / f"{take}_{stem}.wav"
        samples, rate = _read_pcm24(wav, 0.0, 1.0e6)
        envelope = _analysis_envelope(samples, rate)
        i0 = int(start * rate)
        i1 = int(end * rate)
        shown = samples[i0:i1]
        env = envelope[i0:i1]
        time = start + np.arange(shown.size) / rate
        phase = (time - start) / (end - start)
        wave_peak = float(np.max(np.abs(shown))) or 1.0
        env_peak = float(np.max(env)) or 1.0
        centres, lows, highs = _minmax_bins(phase, shown / wave_peak, bins)
        env_phase = phase
        env_scaled = env / env_peak
        top = top0 + lane * (lane_h + gap)
        axis = axes_mm(figure, plot_x, top, plot_w, lane_h, page_h)
        bare(axis)
        axis.spines["bottom"].set_visible(lane == 2)
        _beat_lines_only(axis)
        axis.fill_between(centres, lows, highs, color=wave_colour, lw=0, zorder=1)
        axis.plot(env_phase, env_scaled, color=env_colour, lw=0.6, zorder=2)
        axis.set_xlim(0, 1)
        axis.set_ylim(-1.08, 1.08)
        if lane == 2:
            axis.set_xticks([0, 0.25, 0.5, 0.75, 1], ["1", "2", "3", "4", "1"])
        else:
            axis.set_xticks([])
        _page_text(
            figure, plot_x - 1.5, top + lane_h / 2, page_w, page_h, label,
            fontsize=7, ha="right", va="center",
        )
        sheets[label] = [
            ["note", f"{take} cycle 2 {start:.3f}-{end:.3f} s; microphone {stem}; waveform and envelope each scaled to own maximum", "", ""],
            ["phase", "waveform_low", "waveform_high", "envelope"],
        ]
        env_bins = np.zeros(bins)
        index = np.clip(np.digitize(phase, np.linspace(0.0, 1.0, bins + 1)) - 1, 0, bins - 1)
        for bin_index in range(bins):
            part = env_scaled[index == bin_index]
            env_bins[bin_index] = float(part.max()) if part.size else 0.0
        for bin_index in range(bins):
            sheets[label].append([float(centres[bin_index]), float(lows[bin_index]), float(highs[bin_index]), float(env_bins[bin_index])])
    save(figure, _root("fig04a_left"), raster="main")
    write_workbook(OUTPUTS / "fig04a_left" / "fig04a_left_source.xlsx", sheets)
    print(f"fig04a_left {take} cycle 2 {start:.3f}-{end:.3f} s, microphone waveform and analysis envelope")


def _song_cycles(session: Session) -> tuple[str, float, float, float]:
    """Dance cycles 4–5 of the Fig. 1 take, the song excerpt in the 19 Dec note."""

    take = session.selection.chosen_take
    fields = read_mat_fields(
        session.settings.trajectory_mat,
        ("file_name", "dmode_name", "cycle_idx", "cycle_start", "cycle_end"),
    )
    names = _strip_strings(fields["file_name"])
    modes = _strip_strings(fields["dmode_name"])
    rows = np.flatnonzero((names == take) & (modes == "group"))
    starts = np.asarray(fields["cycle_start"], dtype=float).reshape(-1)
    ends = np.asarray(fields["cycle_end"], dtype=float).reshape(-1)
    cycles = np.asarray(fields["cycle_idx"]).reshape(-1)
    chosen = {}
    for row in rows:
        chosen[int(cycles[row])] = (float(starts[row]), float(ends[row]))
    if 4 not in chosen or 5 not in chosen:
        raise RuntimeError(f"No group cycles 4–5 in {take}")
    start, middle = chosen[4]
    second_start, end = chosen[5]
    if abs(middle - second_start) > 1e-3:
        raise RuntimeError(f"Cycles 4 and 5 of {take} are not consecutive")
    return take, start, middle, end


def fig04d_left(session: Session) -> None:
    """F0 contour over dance cycles 4–5. No waveform and no envelope."""

    take, start, middle, end = _song_cycles(session)
    pitch_path = CORPUS / "data" / "vocal" / "vocal_pitch" / "F3-E5" / "pitch_data" / f"{take}.mat"
    fields = read_mat_fields(pitch_path, ("f0_plot", "sr"))
    f0 = np.asarray(fields["f0_plot"], dtype=float).reshape(-1)
    rate = int(np.asarray(fields["sr"]).reshape(-1)[0])
    time = np.arange(f0.size) / rate
    shown = (time >= start) & (time <= end)
    time = time[shown]
    f0 = f0[shown].copy()
    # Take note: blank the F0 after the phrase ends, about 44.95 s.
    f0[time > 44.95] = np.nan
    voiced = np.isfinite(f0) & (f0 > 0)
    f0[~voiced] = np.nan
    if not np.any(voiced):
        raise RuntimeError(f"No voiced F0 in cycles 4–5 of {take}")
    low = float(np.nanmin(f0))
    high = float(np.nanmax(f0))
    span = high - low
    cycle = np.empty(time.shape, dtype=float)
    first = time < middle
    cycle[first] = (time[first] - start) / (middle - start)
    cycle[~first] = 1.0 + (time[~first] - middle) / (end - middle)

    page_w, page_h = 180.0, 52.0
    figure = page(page_w, page_h)
    _page_text(figure, 0.0, 0.0, page_w, page_h, "d", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(
        figure, 90.0, 0.3, page_w, page_h,
        "Song, cycles 4–5 of the Fig. 1 take",
        fontsize=6, ha="center", va="top",
    )
    axis = axes_mm(figure, 18.0, 10.0, 154.0, 32.0, page_h)
    bare(axis)
    axis.spines["bottom"].set_visible(True)
    _beat_lines_only(axis, cycles=2.0)
    axis.plot(cycle, f0, color=SONG, lw=0.75, zorder=2, solid_capstyle="round")
    axis.set_xlim(0, 2)
    axis.set_ylim(low - 0.10 * span, high + 0.10 * span)
    axis.set_xticks([0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2], ["1", "2", "3", "4", "1", "2", "3", "4", "1"])
    save(figure, _root("fig04d_left"), raster="main")
    rows = [["note", f"{take} cycles 4-5 {start:.3f}-{end:.3f} s; F0 Hz; unvoiced and after 44.95 s left blank; one row per ms", "", ""]]
    rows.append(["time_s", "cycle", "f0_hz", ""])
    step = max(1, int(round(rate / 1000)))
    for t, c, value in zip(time[::step], cycle[::step], f0[::step]):
        rows.append([float(t), float(c), float(value) if np.isfinite(value) else None, ""])
    write_workbook(OUTPUTS / "fig04d_left" / "fig04d_left_source.xlsx", {"d": rows})
    print(
        f"fig04d_left {take} cycles 4-5 {start:.3f}-{end:.3f} s, "
        f"F0 {low:.1f}-{high:.1f} Hz, voiced {float(np.mean(voiced)):.3f}"
    )


def fig04_curves(session: Session, names: list[str], include_held: bool) -> None:
    """Right-side periodicity. 4b and 4c use the current peak rule and are not final."""

    if "fig04a_left" in names:
        fig04a_left(session)
    if "fig04d_left" in names:
        fig04d_left(session)
    if "fig04a_right" in names:
        result = session.drum_periods(session.selection.all_modes)
        curve, band = session.period_curve(result)
        _draw_periodicity_page(
            "fig04a_right", "a", "Drums (all three, audio envelope)", DRUMS, result, curve, band,
            "all modes, M-Dun M-Jem-1 M-Jem-2 pooled, pieces equal", held=False,
        )
    for figure_id, letter, title, modes, colour in (
        ("fig04b_right", "b", "Body, dancing (motion capture)", session.selection.dancing, DANCE),
        ("fig04c_right", "c", "Body, audiencing (motion capture)", session.selection.audiencing, WINE),
    ):
        if figure_id not in names:
            continue
        result = session.body_periods(modes)
        curve, band = session.period_curve(result)
        _draw_periodicity_page(
            figure_id, letter, title, colour, result, curve, band,
            "sides averaged, regions axes position and velocity pooled, pieces equal, NOT FINAL current peak rule",
            held=True,
        )
    if "fig04d_right" in names:
        result = session.voice_periods()
        curve, band = session.period_curve(result)
        _draw_periodicity_page(
            "fig04d_right", "d", "Song (group dance, F0)", SONG, result, curve, band,
            "Pitch only, song file already group dance, pieces equal", held=False,
        )
    for figure_id in ("fig04b_left", "fig04c_left"):
        if figure_id in names:
            print(f"{figure_id} was not written. The left excerpt is not drawn yet.")


def edf07(session: Session) -> None:
    """Kinematic periodicities. Current peak rule; held as NOT FINAL (D43)."""

    result = session.body_periods(session.selection.dancing)
    figure = page(180, 112)
    sheets = {}
    channels = (("velocity", "Velocity"), ("position", "Position"))
    axes_names = (
        ("vertical", "vertical"),
        ("anterior", "anteroposterior"),
        ("lateral", "mediolateral"),
    )
    rows = (("Trunk", "Trunk", TRUNK), ("R Arm", "Arms", ARMS), ("R Leg", "Legs", DANCE))
    letters = "abcdef"
    marks = (
        (1 / 4, "1/4", "bold", 1.6 / 12.5),
        (1 / 2, "1/2", "regular", 1.6 / 12.5),
        (1, "1", "bold", 1.6 / 12.5),
        (2, "2", "regular", 1.6 / 12.5),
    )
    for channel_index, (channel, channel_title) in enumerate(channels):
        panel_top = (0.0, 57.5)[channel_index]
        space_above = (11.0, 5.5)[channel_index]
        for column, (axis_name, axis_title) in enumerate(axes_names):
            letter_x = (0.0, 74.0, 123.0)[column]
            plot_x = (17.0, 76.0, 125.0)[column]
            plot_w = (56.0, 47.0, 47.0)[column]
            panel = channel_index * 3 + column
            _page_text(
                figure, letter_x, panel_top, 180, 112, letters[panel],
                fontsize=8, fontweight="bold", ha="left", va="top",
            )
            _page_text(
                figure, plot_x + plot_w / 2, panel_top + 0.3, 180, 112,
                f"{channel_title}, {axis_title}", fontsize=7, ha="center", va="top",
            )
            for row_index, (cluster, row_label, colour) in enumerate(rows):
                row_top = panel_top + space_above + row_index * (12.5 + 1.2)
                axis = axes_mm(figure, plot_x, row_top, plot_w, 12.5, 112)
                key = f"{axis_name}-{channel}:{cluster}"
                curve, band = session.period_curve(result, key=key)
                share = draw_period(axis, result.lag_grid, curve, colour, band[0], band[1], xmax=2.25)
                axis.set_xticks([0, 1, 2])
                axis.set_xticklabels(["0", "1", "2"])
                if column == 0:
                    _page_text(
                        figure, 15.5, row_top + 6.25, 180, 112, row_label,
                        fontsize=7, ha="right", va="center",
                    )
                if channel_index == 0 and row_index == 0:
                    _period_marks(axis, marks)
                if row_index < 2:
                    _hide_x(axis)
                elif channel_index == 1:
                    _spec_bottom(axis, "Period (cycles)")
                sheets[key] = _sheet(
                    result.lag_grid, curve, band[0], band[1],
                    f"NOT FINAL. D43. share beyond 2.25 = {share:.4f}",
                )
    figure.text(0.985, 0.012, "NOT FINAL", fontsize=6, ha="right", va="bottom")
    save(figure, _root("edf07"), raster="ed")
    write_workbook(OUTPUTS / "edf07" / "edf07_source.xlsx", sheets)


def fig01_panels(selection: Selection, names: tuple[str, ...] = ("fig01h", "fig01i", "fig01j")) -> None:
    """Fig. 1h, 1i and 1j as separate pages. Photographs a–g are not included."""

    if "fig01h" in names:
        write_fig01h()
    if "fig01i" in names:
        write_fig01i(selection)
    if "fig01j" in names:
        write_fig01j(selection)


def fig02a(session: Session) -> None:
    """Group-dance raster and circular density for the Fig. 1 take."""

    write_raster_panel(session, "a")
    return

    from mumomet.figures.fig03 import _corpus_wrapped_density, _event_positions, _segment_bounds
    from mumomet.processing.phase import PHASE_SHIFT

    from mumomet.figures.fig03 import _corpus_wrapped_density, _event_positions, _segment_bounds
    from mumomet.processing.phase import PHASE_SHIFT

    take = session.selection.chosen_take
    if not take:
        print("fig02a skipped: chosen_take is empty.")
        return
    context = session.context
    metadata = context.presentation.metadata
    mask = metadata.mask(recording=take, mode="group")
    rows = np.flatnonzero(mask)
    bounds = _segment_bounds(metadata, rows)
    drum_colours = {"Dun": DUNDUN, "J2": DJEMBE2, "J1": DJEMBE1}
    figure = page(180, 120)
    axis = axes_mm(figure, 22, 8, 150, 104, 120)
    for row in rows:
        key = (str(metadata.file_name[row]), str(metadata.dmode_name[row]), int(metadata.dmode_seg_idx[row]))
        section_start, section_end = bounds[key]
        for level, instrument in enumerate(("Dun", "J2", "J1")):
            phases, location = _event_positions(
                context.presentation.onsets[instrument][row], metadata.cycle_start[row],
                metadata.cycle_end[row], section_start, section_end, None,
            )
            _onset_dots(axis, phases, level * 6.0 + 6.0 + 5.0 * location, drum_colours[instrument], 2.4)
        for instrument, colour, wrap in (("right_foot", RIGHT, None), ("left_foot", LEFT, PHASE_SHIFT)):
            phases, location = _event_positions(
                context.presentation.onsets[instrument][row], metadata.cycle_start[row],
                metadata.cycle_end[row], section_start, section_end, wrap,
            )
            _onset_dots(axis, phases, -10.0 + 8.0 * location, colour, 3.0)
    bandwidth = float(context.defaults["phase_bandwidth"])
    drum_x, drum_density = _corpus_wrapped_density(context.trajectories, mask, ("Dun", "J2", "J1"), bandwidth)
    foot_x, foot_density = _corpus_wrapped_density(context.trajectories, mask, ("left_foot", "right_foot"), bandwidth)
    axis.fill_between(drum_x, 0, 5 * drum_density, color=tint(DRUMS, 0.30), lw=0, zorder=1)
    axis.plot(drum_x, 5 * drum_density, color=DRUMS, lw=0.75, zorder=2)
    axis.fill_between(foot_x, -16, -16 + 5 * foot_density, color=tint(DANCE, 0.30), lw=0, zorder=1)
    axis.plot(foot_x, -16 + 5 * foot_density, color=DANCE, lw=0.75, zorder=2)
    _spec_raster_axis(axis, -20, 25, bottom=True)
    save(figure, _root("fig02a"), raster="main")
    print(f"fig02a {take} GR, specification style")


def _facet_phase(session: Session, figure_id: str, rows: tuple, mode_pairs: tuple, *, equal_pieces: bool, key: str) -> None:
    figure = page(180, 190)
    sheets = {}
    mode_title = {"group": "group dance", "individual": "solo dance"}
    letters = "abcdefgh"
    for index, (value, title) in enumerate(rows):
        panel_top = 48 * index
        for column, mode in enumerate(mode_pairs):
            letter = letters[index * 2 + column]
            plot_x = 14 if column == 0 else 99.5
            _page_text(figure, 0 if column == 0 else 96.5, panel_top, 180, 190, letter, fontsize=8, fontweight="bold", ha="left", va="top")
            _page_text(
                figure, plot_x + 40.25, panel_top + 0.3, 180, 190,
                f"{title}, {mode_title[mode]}", fontsize=7, ha="center", va="top",
            )
            filters = {key: value}
            x, curves, bands = _phase_pair(session, (mode,), equal_pieces=equal_pieces, **filters)
            for row_index, (name, colour, row_label) in enumerate((("drums", DRUMS, "Drums"), ("dance", DANCE, "Footfalls"))):
                row_top = panel_top + 5 + row_index * 15.5
                axis = axes_mm(figure, plot_x, row_top, 80.5, 14, 190)
                draw_phase(axis, x, curves[name], colour, bands[name][0], bands[name][1], scale=1.30)
                share = mock_beat_percent(x, curves[name])
                axis.text(1.0, 1.0 - 0.15 / 14, f"{share}%", transform=axis.transAxes, ha="right", va="top", fontsize=6, color="black")
                if column == 0:
                    _page_text(figure, 12, row_top + 7, 180, 190, row_label, fontsize=7, ha="right", va="center")
                if row_index == 0:
                    _hide_x(axis)
                elif index == len(rows) - 1:
                    _spec_bottom(axis, "Beat")
                sheets[f"{title}_{mode}_{name}"] = _sheet(
                    x, curves[name], bands[name][0], bands[name][1], f"MOCK beat share {share}%. Bins not built. Not the D47 pulse bins."
                )
    _page_text(figure, 180, 0.3, 180, 190, "% mock (D47)", fontsize=6, color=BEAT, ha="right", va="top")
    save(figure, _root(figure_id), raster="ed")
    write_workbook(OUTPUTS / figure_id / f"{figure_id}_source.xlsx", sheets)


def edf03(session: Session) -> None:
    pieces = (("Suku", "Suku"), ("Manjanin", "Manjanin"), ("Maraka", "Maraka"), ("Wasulunka", "Wasulunka"))
    _facet_phase(session, "edf03", pieces, ("group", "individual"), equal_pieces=False, key="piece")


def edf04(session: Session) -> None:
    dancers = (
        ("DA1", "Oumou Mariko"),
        ("DA2", "Nyouma Kouyate"),
        ("DA3", "Haby Traore"),
        ("DA4", "Ntenin Malle"),
    )
    _facet_phase(session, "edf04", dancers, ("group", "individual"), equal_pieces=True, key="dancer")


def edf05(session: Session) -> None:
    figure = page(180, 124)
    sheets = {}
    pieces = ("Suku", "Manjanin", "Maraka", "Wasulunka")
    rows = (("J1", DJEMBE1), ("J2", DJEMBE2), ("Dun", DUNDUN), ("feet", DANCE))
    marks = (
        (1 / 12, "1/12", "bold", 0.35),
        (1 / 6, "1/6", "regular", 0.62),
        (1 / 4, "1/4", "bold", 0.35),
        (1 / 2, "1/2", "regular", 0.35),
        (1, "1", "bold", 0.35),
    )
    row_labels = ("Djembe 1", "Djembe 2", "Dundun", "Footfalls")
    letters = "abcd"
    for index, piece in enumerate(pieces):
        column = index % 2
        block = index // 2
        plot_x = 16 if column == 0 else 101
        plot_w = 76 if column == 0 else 77
        panel_top = block * 63
        _page_text(figure, 0 if column == 0 else 96, panel_top, 180, 124, letters[index], fontsize=8, fontweight="bold", ha="left", va="top")
        _page_text(figure, plot_x + plot_w / 2, panel_top + 0.3, 180, 124, piece, fontsize=7, ha="center", va="top")
        for row_index, (kind, colour) in enumerate(rows):
            x, curve, band = session.ioi(kind, session.selection.dancing, piece=piece, equal_pieces=False)
            row_top = panel_top + 10.5 + row_index * 11.2
            axis = axes_mm(figure, plot_x, row_top, plot_w, 10, 124)
            share = draw_period(axis, x, curve, colour, band[0], band[1], xmax=1.3)
            axis.set_xticks([0, 0.5, 1])
            axis.set_xticklabels(["0", "0.5", "1"])
            if column == 0:
                _page_text(figure, 14.5, row_top + 5, 180, 124, row_labels[row_index], fontsize=7, ha="right", va="center")
            if row_index == 0:
                _period_marks(axis, marks)
            if row_index < 3:
                _hide_x(axis)
            elif block == 1:
                _spec_bottom(axis, "Inter-onset interval (cycles)")
            sheets[f"{piece}_{kind}"] = _sheet(x, curve, band[0], band[1], f"share beyond 1.3 = {share:.4f}")
    save(figure, _root("edf05"), raster="ed")
    write_workbook(OUTPUTS / "edf05" / "edf05_source.xlsx", sheets)


def edf06(session: Session) -> None:
    figure = page(120, 66)
    sheets = {}
    marks = (
        (1 / 12, "1/12", "bold", 0.18),
        (1 / 6, "1/6", "regular", 0.38),
        (1 / 4, "1/4", "bold", 0.18),
        (1 / 2, "1/2", "regular", 0.18),
        (1, "1", "bold", 0.18),
        (2, "2", "regular", 0.18),
    )
    rows = (
        ("feet", DANCE, "both", "Both feet", 9),
        ("right_foot", RIGHT, "right", "Right foot", 28),
        ("left_foot", LEFT, "left", "Left foot", 43.5),
    )
    for index, (kind, colour, label, row_label, top) in enumerate(rows):
        x, curve, band = session.ioi(kind, session.selection.dancing, equal_pieces=True)
        axis = axes_mm(figure, 18, top, 100, 14, 66)
        share = draw_period(axis, x, curve, colour, band[0], band[1], xmax=2.25)
        axis.set_xticks([0, 0.5, 1, 1.5, 2])
        axis.set_xticklabels(["0", "0.5", "1", "1.5", "2"])
        _page_text(figure, 16.5, top + 7, 120, 66, row_label, fontsize=7, ha="right", va="center")
        if index == 0:
            _period_marks(axis, marks)
            _hide_x(axis)
        elif index == 1:
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Inter-onset interval (cycles)")
        sheets[label] = _sheet(x, curve, band[0], band[1], f"share beyond 2.25 = {share:.4f}")
    save(figure, _root("edf06"), raster="ed")
    write_workbook(OUTPUTS / "edf06" / "edf06_source.xlsx", sheets)


BUILDERS = {
    "fig02a": fig02a,
    "fig02b": fig02b,
    "fig02c": fig02c,
    "fig02d": fig02d,
    "fig03": fig03,
    "edf01": edf01,
    "edf02": edf02,
    "edf03": edf03,
    "edf04": edf04,
    "edf05": edf05,
    "edf06": edf06,
}


FIG04_SIDES = (
    "fig04a_left", "fig04a_right",
    "fig04b_left", "fig04b_right",
    "fig04c_left", "fig04c_right",
    "fig04d_left", "fig04d_right",
)


def _expand_figures(names: list[str]) -> list[str]:
    """fig04 is all eight sides. fig04a is fig04a_left and fig04a_right."""

    expanded: list[str] = []
    for name in names:
        if name == "fig04":
            expanded.extend(FIG04_SIDES)
        elif name in ("fig04a", "fig04b", "fig04c", "fig04d"):
            expanded.extend((f"{name}_left", f"{name}_right"))
        else:
            expanded.append(name)
    return expanded


def generate(names: list[str], *, include_held: bool = False) -> None:
    names = _expand_figures(names)
    selection = Selection.load()
    session = Session(selection)
    period_ids = set(FIG04_SIDES) | {"edf07"}
    wrote_fig02 = False
    for name in names:
        if name in period_ids:
            continue
        if name == "fig01":
            write_fig01(selection)
            fig01_panels(selection)
            continue
        if name in ("fig02", "fig02a", "fig02b", "fig02c", "fig02d"):
            if not wrote_fig02:
                print("generating fig02")
                write_fig02(session)
                wrote_fig02 = True
            if name in BUILDERS:
                print(f"generating {name}")
                BUILDERS[name](session)
            continue
        if name in ("fig01h", "fig01i", "fig01j"):
            fig01_panels(selection, (name,))
            continue
        if name not in BUILDERS:
            raise KeyError(name)
        print(f"generating {name}")
        BUILDERS[name](session)
    period_names = [name for name in names if name in period_ids]
    if period_names:
        if any(name in FIG04_SIDES for name in period_names):
            fig04_curves(session, names, include_held)
        if "edf07" in period_names:
            if include_held:
                edf07(session)
            else:
                print("edf07 was not written (D43).")
