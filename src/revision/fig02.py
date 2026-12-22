"""Fig. 2. One page: one take, eight Maraka takes, then the corpus phase and IOI rows."""

from __future__ import annotations

import numpy as np

from revision.paths import OUTPUTS
from revision.plotkit import (
    DANCE,
    DJEMBE1,
    DJEMBE2,
    DRUMS,
    DUNDUN,
    LEFT,
    RIGHT,
    axes_mm,
    bare,
    draw_period,
    draw_phase,
    page,
    phase_lines,
    save,
)
from revision.session import Session
from revision.sourcebook import curve_sheet, write_workbook

PAGE_W = 180.0
PAGE_H = 110.0
DRUM_BLOCKS = (("J1", DJEMBE1), ("J2", DJEMBE2), ("Dun", DUNDUN))
PERIOD_MARKS = (
    (1 / 12, "1/12", "bold", 1.6),
    (1 / 6, "1/6", "regular", 4.0),
    (1 / 4, "1/4", "bold", 1.6),
    (1 / 2, "1/2", "regular", 1.6),
    (1.0, "1", "bold", 1.6),
)


def _page_text(figure, x_mm: float, y_mm: float, text: str, **kwargs) -> None:
    figure.text(x_mm / PAGE_W, 1 - y_mm / PAGE_H, text, **kwargs)


def _hide_x(axis) -> None:
    axis.set_xticklabels([])
    axis.tick_params(bottom=False, labelbottom=False)
    axis.spines["bottom"].set_visible(False)


def _spec_bottom(axis, label: str) -> None:
    axis.set_xlabel(label, fontsize=7, labelpad=1.5)
    axis.tick_params(labelsize=6, length=2, width=0.5, pad=1.5)


def _mask(metadata, modes: tuple[str, ...], **filters) -> np.ndarray:
    selected = np.zeros(len(metadata), dtype=bool)
    for mode in modes:
        selected |= metadata.mask(mode=mode, **filters)
    return selected


def _take_rows(metadata, mask: np.ndarray, take: str) -> np.ndarray:
    rows = np.flatnonzero(mask & (metadata.file_name == take))
    return rows[np.argsort(metadata.cycle_start[rows], kind="mergesort")]


def _cycle_events(session: Session, rows: np.ndarray, name: str) -> list[np.ndarray]:
    """Phase in the cycle where the onset falls, kept inside [0, 1).

    A stroke stored on the cycle end is the next cycle's beat 1 when that
    cycle follows immediately, so it is drawn once, at the start of the next row.
    """

    metadata = session.metadata
    onsets = session.context.presentation.onsets[name]
    placed = [np.empty(0, dtype=float) for _ in rows]
    pending: list[tuple[int, float, float]] = []
    cycle_times = []
    for index, row in enumerate(rows):
        times = np.asarray(onsets[row], dtype=float).reshape(-1)
        times = times[np.isfinite(times)]
        cycle_times.append(times)
        start = float(metadata.cycle_start[row])
        end = float(metadata.cycle_end[row])
        duration = end - start
        kept = []
        if duration > 0:
            for time, phase in zip(times, (times - start) / duration):
                if phase < 0:
                    if index > 0 and abs(float(metadata.cycle_end[rows[index - 1]]) - start) <= 1e-3:
                        placed[index - 1] = np.append(placed[index - 1], phase + 1.0)
                    else:
                        kept.append(0.0)
                elif phase >= 1.0 - 1e-9:
                    pending.append((index, float(time), float(phase)))
                else:
                    kept.append(float(phase))
        placed[index] = np.concatenate([placed[index], np.asarray(kept, dtype=float)])
    for index, time, phase in pending:
        follows = (
            index + 1 < rows.size
            and abs(float(metadata.cycle_end[rows[index]]) - float(metadata.cycle_start[rows[index + 1]])) <= 1e-3
        )
        already = follows and cycle_times[index + 1].size and np.any(np.abs(cycle_times[index + 1] - time) < 1e-4)
        if follows and not already:
            placed[index + 1] = np.append(placed[index + 1], max(phase - 1.0, 0.0))
        elif not follows:
            placed[index] = np.append(placed[index], 1.0)
    return placed


def _dots(axis, phases, y, colour: str, size: float) -> None:
    phases = np.asarray(phases, dtype=float).reshape(-1)
    if phases.size == 0:
        return
    axis.plot(
        phases,
        np.full(phases.shape, y),
        ls="None",
        marker="o",
        ms=size,
        mfc=colour,
        mec="none",
        zorder=3,
    )


def _density(phases: np.ndarray, grid: np.ndarray, bandwidth: float) -> np.ndarray:
    from mumomet.processing.density import gaussian_density

    curve = gaussian_density(phases, grid, bandwidth, circular=True, normalize_peak=True)
    if curve.size:
        curve = np.array(curve, copy=True)
        curve[-1] = curve[0]
    return curve


def _draw_density(axis, grid, curve, colour: str, *, ticks: bool) -> None:
    bare(axis)
    phase_lines(axis, 0.0, 1.0)
    axis.plot(grid, curve, color=colour, lw=0.75, zorder=2)
    axis.set_xlim(0.0, 1.0)
    axis.set_ylim(0.0, 1.1)
    axis.set_xticks([0, 0.25, 0.5, 0.75, 1], ["1", "2", "3", "4", "1"])
    if ticks:
        _spec_bottom(axis, "Beat")
    else:
        _hide_x(axis)


def _raster_axis(axis) -> None:
    bare(axis)
    phase_lines(axis, 0.0, 1.0)
    axis.set_xlim(0.0, 1.0)
    axis.set_ylim(0.0, 1.0)
    _hide_x(axis)


def _draw_take_raster(session, axes_pair, takes: list[str], mask, *, drum_size: float, foot_size: float, gap_drums: float, gap_feet: float):
    """Draw drum and foot rasters. Returns displayed phases and cycle counts."""

    metadata = session.metadata
    counts = []
    blocks = {name: [] for name, _colour in DRUM_BLOCKS}
    feet = {"left_foot": [], "right_foot": []}
    take_events = []
    for take in takes:
        rows = _take_rows(metadata, mask, take)
        counts.append(int(rows.size))
        packed = {name: _cycle_events(session, rows, name) for name, _colour in DRUM_BLOCKS}
        packed["left_foot"] = _cycle_events(session, rows, "left_foot")
        packed["right_foot"] = _cycle_events(session, rows, "right_foot")
        take_events.append((rows.size, packed))
        for name, _colour in DRUM_BLOCKS:
            blocks[name].extend(packed[name])
        feet["left_foot"].extend(packed["left_foot"])
        feet["right_foot"].extend(packed["right_foot"])

    mean_cycles = float(np.mean(counts)) if counts else 1.0
    drum_units = 3.0 * sum(counts) + gap_drums * mean_cycles * max(len(takes) - 1, 0)
    foot_units = float(sum(counts)) + gap_feet * mean_cycles * max(len(takes) - 1, 0)
    drum_axis, foot_axis = axes_pair
    _raster_axis(drum_axis)
    _raster_axis(foot_axis)

    drum_cursor = 0.0
    foot_cursor = 0.0
    for take_index, (n_cycles, packed) in enumerate(take_events):
        if take_index:
            drum_cursor += gap_drums * mean_cycles
            foot_cursor += gap_feet * mean_cycles
        for block, (name, colour) in enumerate(DRUM_BLOCKS):
            for cycle in range(n_cycles):
                y = 1.0 - (drum_cursor + block * n_cycles + cycle + 0.5) / drum_units
                _dots(drum_axis, packed[name][cycle], y, colour, drum_size)
        for cycle in range(n_cycles):
            y = 1.0 - (foot_cursor + cycle + 0.5) / foot_units
            _dots(foot_axis, packed["right_foot"][cycle], y, RIGHT, foot_size)
            _dots(foot_axis, packed["left_foot"][cycle], y, LEFT, foot_size)
        drum_cursor += 3.0 * n_cycles
        foot_cursor += float(n_cycles)

    drum_phases = np.concatenate([phase for name, _colour in DRUM_BLOCKS for phase in blocks[name]]) if counts else np.empty(0)
    foot_phases = np.concatenate(feet["left_foot"] + feet["right_foot"]) if counts else np.empty(0)
    return drum_phases, foot_phases, counts


def write_raster_panel(session: Session, panel: str) -> None:
    """Review page for Fig. 2a or Fig. 2b, using the same cycles as the density."""

    take = session.selection.chosen_take
    if not take:
        print(f"fig02{panel} skipped: chosen_take is empty.")
        return
    metadata = session.metadata
    grid = np.asarray(session.context.trajectories.phase, dtype=float)
    bandwidth = float(session.selection.phase_bandwidth)
    if panel == "a":
        takes = [take]
        mask = _mask(metadata, ("group",), recording=take)
        drum_size, foot_size, gap_drums, gap_feet = 0.75, 1.0, 0.0, 0.0
        title = "One take (Maraka, take of Fig. 1)"
    else:
        mask = _mask(metadata, session.selection.dancing, piece="Maraka")
        takes = sorted(set(metadata.file_name[mask].tolist()))
        drum_size, foot_size, gap_drums, gap_feet = 0.4, 0.54, 0.5, 0.3
        title = "Eight takes (Maraka)"

    page_h = 78.0
    figure = page(180.0, page_h)
    figure.text(0.5, 1 - 3.0 / page_h, title, fontsize=7, ha="center", va="top")
    drum_raster = axes_mm(figure, 28.0, 8.0, 140.0, 22.0, page_h)
    drum_density = axes_mm(figure, 28.0, 31.0, 140.0, 8.0, page_h)
    foot_raster = axes_mm(figure, 28.0, 41.0, 140.0, 16.0, page_h)
    foot_density = axes_mm(figure, 28.0, 58.0, 140.0, 8.0, page_h)
    drum_phases, foot_phases, counts = _draw_take_raster(
        session,
        (drum_raster, foot_raster),
        takes,
        mask,
        drum_size=drum_size,
        foot_size=foot_size,
        gap_drums=gap_drums,
        gap_feet=gap_feet,
    )
    _draw_density(drum_density, grid, _density(drum_phases, grid, bandwidth), DRUMS, ticks=False)
    _draw_density(foot_density, grid, _density(foot_phases, grid, bandwidth), DANCE, ticks=True)
    for y_mm, text in ((19.0, "Drums"), (35.0, "Density"), (49.0, "Footfalls"), (62.0, "Density")):
        figure.text(26.5 / 180.0, 1 - y_mm / page_h, text, fontsize=6, ha="right", va="center")
    save(figure, OUTPUTS / f"fig02{panel}" / f"fig02{panel}", raster="main")
    print(
        f"fig02{panel} cycles {counts} drums {drum_phases.size} feet {foot_phases.size}"
    )


def write_fig02(session: Session) -> None:
    from mumomet.figures.fig04 import _phase_bands
    from mumomet.processing.ioi import interval_take_groups, pooled_foot_take_groups
    from mumomet.processing.weighting import PIECES, kde_bands

    take = session.selection.chosen_take
    if not take:
        print("fig02 skipped: chosen_take is empty.")
        return

    metadata = session.metadata
    grid = np.asarray(session.context.trajectories.phase, dtype=float)
    bandwidth = float(session.selection.phase_bandwidth)
    figure = page(PAGE_W, PAGE_H)

    _page_text(figure, 0.0, 0.0, "a", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 102.0, 0.0, "b", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 66.0, 0.3, "One take (Maraka, take of Fig. 1)", fontsize=7, ha="center", va="top")
    _page_text(figure, 144.5, 0.3, "Eight takes (Maraka)", fontsize=7, ha="center", va="top")

    group = _mask(metadata, ("group",), recording=take)
    dancing_maraka = _mask(metadata, session.selection.dancing, piece="Maraka")
    maraka_takes = sorted(set(metadata.file_name[dancing_maraka].tolist()))

    panels = {}
    for key, x0, takes, mask, drum_size, foot_size, gap_drums, gap_feet in (
        ("a", 36.0, [take], group, 0.75, 1.0, 0.0, 0.0),
        ("b", 114.5, maraka_takes, dancing_maraka, 0.4, 0.54, 0.5, 0.3),
    ):
        drum_raster = axes_mm(figure, x0, 5.0, 60.0, 17.0, PAGE_H)
        drum_density = axes_mm(figure, x0, 22.8, 60.0, 5.5, PAGE_H)
        foot_raster = axes_mm(figure, x0, 30.3, 60.0, 8.5, PAGE_H)
        foot_density = axes_mm(figure, x0, 39.6, 60.0, 5.5, PAGE_H)
        drum_phases, foot_phases, counts = _draw_take_raster(
            session,
            (drum_raster, foot_raster),
            takes,
            mask,
            drum_size=drum_size,
            foot_size=foot_size,
            gap_drums=gap_drums,
            gap_feet=gap_feet,
        )
        drum_curve = _density(drum_phases, grid, bandwidth)
        foot_curve = _density(foot_phases, grid, bandwidth)
        _draw_density(drum_density, grid, drum_curve, DRUMS, ticks=False)
        _draw_density(foot_density, grid, foot_curve, DANCE, ticks=True)
        panels[key] = {
            "counts": counts,
            "takes": takes,
            "drum_phases": drum_phases,
            "foot_phases": foot_phases,
            "drum_curve": drum_curve,
            "foot_curve": foot_curve,
        }

    for y_mm, text in ((13.5, "Drums"), (25.55, "Density"), (34.55, "Footfalls"), (42.35, "Density")):
        _page_text(figure, 34.5, y_mm, text, fontsize=6, ha="right", va="center")

    # c and d: all 33 takes, GR+IN, pieces equal. Same estimators as Fig. 3 tiers 1–2.
    dancing = _mask(metadata, session.selection.dancing)
    curves, bands = _phase_bands(session.context, dancing, equal_pieces=True)
    phase_x = session.context.trajectories.phase
    _page_text(figure, 0.0, 55.5, "c", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 102.0, 55.5, "d", fontsize=8, fontweight="bold", ha="left", va="top")
    _page_text(figure, 66.0, 55.8, "Phase in the cycle (all 33 takes)", fontsize=7, ha="center", va="top")
    _page_text(figure, 144.0, 55.8, "Inter-onset intervals (all 33 takes)", fontsize=7, ha="center", va="top")

    phase_rows = (("drums", DRUMS, "Drums"), ("dance", DANCE, "Footfalls"))
    for index, (name, colour, label) in enumerate(phase_rows):
        top = 64.0 + index * 19.5
        axis = axes_mm(figure, 31.0, top, 70.0, 18.0, PAGE_H)
        draw_phase(axis, phase_x, curves[name], colour, bands[name][0], bands[name][1], scale=1.08)
        _page_text(figure, 29.5, top + 9.0, label, fontsize=7, ha="right", va="center")
        if index == 0:
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Beat")

    ioi_grid = np.arange(0, 4.0001, 0.005)
    ioi_bandwidth = float(session.selection.ioi_bandwidth)
    ioi_groups = (
        ("Drums", DRUMS, interval_take_groups(session.context.iois, ("Dun", "J1", "J2"), modes=session.selection.dancing, pieces=PIECES)),
        ("Footfalls", DANCE, pooled_foot_take_groups(session.context.presentation, session.selection.dancing, PIECES)),
    )
    ioi_curves = []
    shares = {}
    for index, (label, colour, groups) in enumerate(ioi_groups):
        density, band = kde_bands(
            groups,
            ioi_grid,
            ioi_bandwidth,
            equal_pieces=True,
            maximum=float(ioi_grid.max()),
            draws=int(session.selection.bootstrap_draws),
            seed=int(session.selection.seed),
        )
        top = 64.0 + index * 19.5
        axis = axes_mm(figure, 109.0, top, 70.0, 18.0, PAGE_H)
        share = draw_period(axis, ioi_grid, density, colour, band[0], band[1], xmax=1.3)
        axis.set_xticks([0, 0.5, 1])
        axis.set_xticklabels(["0", "0.5", "1"])
        _page_text(figure, 107.5, top + 9.0, label, fontsize=7, ha="right", va="center")
        if index == 0:
            for value, text, weight, lift_mm in PERIOD_MARKS:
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
            _hide_x(axis)
        else:
            _spec_bottom(axis, "Inter-onset interval (cycles)")
        ioi_curves.append((label, density, band, groups))
        shares[label] = share

    save(figure, OUTPUTS / "fig02" / "fig02", raster="main")

    def _n_ioi(groups) -> int:
        return int(sum(np.asarray(item).size for piece in groups for item in piece))

    sheets = {
        "a_drums": curve_sheet(grid, panels["a"]["drum_curve"], note=_raster_note(panels["a"], "group")),
        "a_feet": curve_sheet(grid, panels["a"]["foot_curve"], note=_raster_note(panels["a"], "group")),
        "b_drums": curve_sheet(grid, panels["b"]["drum_curve"], note=_raster_note(panels["b"], "GR+IN")),
        "b_feet": curve_sheet(grid, panels["b"]["foot_curve"], note=_raster_note(panels["b"], "GR+IN")),
        "c_drums": curve_sheet(phase_x, curves["drums"], bands["drums"][0], bands["drums"][1], "all 33, GR+IN, pieces equal"),
        "c_feet": curve_sheet(phase_x, curves["dance"], bands["dance"][0], bands["dance"][1], "all 33, GR+IN, pieces equal"),
        "d_drums": curve_sheet(
            ioi_grid, ioi_curves[0][1], ioi_curves[0][2][0], ioi_curves[0][2][1],
            f"IOIs {_n_ioi(ioi_curves[0][3])}; share beyond 1.3 = {shares['Drums']:.4f}",
        ),
        "d_feet": curve_sheet(
            ioi_grid, ioi_curves[1][1], ioi_curves[1][2][0], ioi_curves[1][2][1],
            f"IOIs {_n_ioi(ioi_curves[1][3])}; share beyond 1.3 = {shares['Footfalls']:.4f}",
        ),
        "counts": _count_sheet(panels, shares, ioi_curves),
    }
    write_workbook(OUTPUTS / "fig02" / "fig02_source.xlsx", sheets)
    print(
        "fig02 "
        f"a {take} cycles {panels['a']['counts'][0]} "
        f"drums {panels['a']['drum_phases'].size} feet {panels['a']['foot_phases'].size}; "
        f"b takes {len(maraka_takes)} cycles {panels['b']['counts']} "
        f"drums {panels['b']['drum_phases'].size} feet {panels['b']['foot_phases'].size}; "
        f"d share beyond 1.3 drums {shares['Drums']:.4f} feet {shares['Footfalls']:.4f}"
    )


def _raster_note(panel: dict, mode: str) -> str:
    takes = ", ".join(f"{name} {count}" for name, count in zip(panel["takes"], panel["counts"]))
    return (
        f"{mode}; cycles {sum(panel['counts'])}; drum onsets {panel['drum_phases'].size}; "
        f"footfalls {panel['foot_phases'].size}; {takes}"
    )


def _count_sheet(panels, shares, ioi_curves) -> list[list[object]]:
    rows = [["panel", "item", "value"]]
    for key in ("a", "b"):
        rows.append([key, "cycles", sum(panels[key]["counts"])])
        rows.append([key, "drum_onsets", int(panels[key]["drum_phases"].size)])
        rows.append([key, "footfalls", int(panels[key]["foot_phases"].size)])
        for name, count in zip(panels[key]["takes"], panels[key]["counts"]):
            rows.append([key, name, count])
    rows.append(["d", "drum_iois", int(sum(np.asarray(item).size for piece in ioi_curves[0][3] for item in piece))])
    rows.append(["d", "foot_iois", int(sum(np.asarray(item).size for piece in ioi_curves[1][3] for item in piece))])
    rows.append(["d", "drum_share_beyond_1.3", shares["Drums"]])
    rows.append(["d", "foot_share_beyond_1.3", shares["Footfalls"]])
    return rows
