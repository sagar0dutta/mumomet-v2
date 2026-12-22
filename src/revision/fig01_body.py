"""Fig. 1i from the body mat the old pipeline already loads.

Source is cluster_7x3x2_bvh_07jun.mat: cycles x 7 clusters x 3 axes x
position/velocity x 101 phase samples. Vertical position is axis 1, channel 0,
in centimetres. Each cluster curve is drawn minus its own mean over the two
cycles. Footfall ticks come from the trajectory mat's left and right foot onsets.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

from revision.paths import OUTPUTS, ensure_mumomet_importable
from revision.plotkit import LEFT, RIGHT, axes_mm, bare, page, phase_lines, save, tint
from revision.selection import Selection

ensure_mumomet_importable()
from mumomet.config import Settings  # noqa: E402
from mumomet.io.matlab import _cell_vectors, _strip_strings, load_array_dataset, read_mat_fields  # noqa: E402

VERTICAL = 1
POSITION = 0
# Cluster order in cluster_7x3x2_bvh.py: COM, RL, LL, RH, LH, body, Head.
TRUNK_BODY = 5
TRUNK_HEAD = 6
ROWS = (
    ("Trunk", "#2E6B3A", "trunk"),
    ("L arm", "#997700", 4),
    ("R arm", "#D4B84A", 3),
    ("L leg", LEFT, 2),
    ("R leg", RIGHT, 1),
)


def _load():
    settings = Settings.discover()
    data, metadata, _fields = load_array_dataset(settings.body_mat, data_field="data")
    trajectory = read_mat_fields(
        settings.trajectory_mat,
        ("file_name", "cycle_start", "left_foot_onsets", "right_foot_onsets"),
    )
    names = _strip_strings(trajectory["file_name"])
    starts = np.asarray(trajectory["cycle_start"], dtype=float).reshape(-1)
    left = _cell_vectors(trajectory["left_foot_onsets"])
    right = _cell_vectors(trajectory["right_foot_onsets"])
    onsets: dict[tuple[str, float], tuple[np.ndarray, np.ndarray]] = {}
    for index, name in enumerate(names):
        onsets[(str(name), round(float(starts[index]), 3))] = (
            np.asarray(left[index], dtype=float).reshape(-1),
            np.asarray(right[index], dtype=float).reshape(-1),
        )
    return data, metadata, onsets, settings.body_mat.name


def _group_pairs(metadata, take: str) -> list[tuple[int, int]]:
    rows = np.flatnonzero((metadata.file_name == take) & (metadata.dmode_name == "group"))
    rows = rows[np.argsort(metadata.cycle_start[rows], kind="mergesort")]
    pairs = []
    for first, second in zip(rows[:-1], rows[1:]):
        same_segment = metadata.dmode_seg_idx[first] == metadata.dmode_seg_idx[second]
        touches = abs(float(metadata.cycle_end[first]) - float(metadata.cycle_start[second])) < 1e-3
        if same_segment and touches:
            pairs.append((int(first), int(second)))
    return pairs


def _curve(data, row: int, cluster: int) -> np.ndarray:
    return np.asarray(data[row, cluster, VERTICAL, POSITION], dtype=float)


def _two_cycles(data, first: int, second: int, cluster: int) -> tuple[np.ndarray, np.ndarray]:
    grid = np.linspace(0, 1, data.shape[-1])
    y1 = _curve(data, first, cluster)
    y2 = _curve(data, second, cluster)
    phase = np.concatenate([grid[:-1], grid + 1])
    values = np.concatenate([y1[:-1], y2])
    # Spec 4.1: each curve relative to its own mean over the two cycles.
    values = values - np.nanmean(values)
    return phase, values


def _draw_window(figure, data, metadata, onsets, first: int, second: int, page_h: float = 52):
    start = float(metadata.cycle_start[first])
    middle = float(metadata.cycle_start[second])
    end = float(metadata.cycle_end[second])
    take = str(metadata.file_name[first])
    figure.text(
        0.02,
        0.98,
        f"{take}  group cycles {int(metadata.cycle_idx[first])}–{int(metadata.cycle_idx[second])}"
        f"  {start:.3f}–{end:.3f} s  vertical position",
        fontsize=6,
        ha="left",
        va="top",
    )
    y_top = 8.0
    spans = {}
    for label, colour, cluster in ROWS:
        axis = axes_mm(figure, 21, y_top, 157, 5.6, page_h)
        bare(axis)
        axis.spines["bottom"].set_visible(False)
        axis.set_xticks([])
        phase_lines(axis, 0, 2)
        axis.axhline(0, color="#D9D9D9", lw=0.4, zorder=0)
        if cluster == "trunk":
            phase, body = _two_cycles(data, first, second, TRUNK_BODY)
            _phase, head = _two_cycles(data, first, second, TRUNK_HEAD)
            mix = (2 * body + head) / 3
            stack = np.vstack([body, head, mix])
            scale = np.nanmax(np.abs(stack))
            scale = scale if np.isfinite(scale) and scale > 0 else 1.0
            axis.plot(phase, body / scale, color=tint(colour, 0.55), lw=0.4, zorder=1)
            axis.plot(phase, head / scale, color=tint(colour, 0.55), lw=0.4, zorder=1)
            axis.plot(phase, mix / scale, color=colour, lw=1.0, zorder=2)
            spans[label] = float(np.nanmax(mix) - np.nanmin(mix))
        else:
            phase, values = _two_cycles(data, first, second, cluster)
            scale = np.nanmax(np.abs(values))
            scale = scale if np.isfinite(scale) and scale > 0 else 1.0
            axis.plot(phase, values / scale, color=colour, lw=1.0, zorder=2)
            spans[label] = float(np.nanmax(values) - np.nanmin(values))
        axis.set_xlim(-0.03, 2)
        axis.set_ylim(-1.18, 1.05)
        if label.endswith("leg"):
            side = 0 if label.startswith("L") else 1
            tick = colour if side == 0 else "#C58D62"
            for row in (first, second):
                key = (take, round(float(metadata.cycle_start[row]), 3))
                hits = onsets.get(key, (np.array([]), np.array([])))[side]
                origin = float(metadata.cycle_start[row])
                duration = float(metadata.cycle_end[row] - metadata.cycle_start[row])
                shift = 0 if row == first else 1
                for hit in hits:
                    if not np.isfinite(hit) or duration <= 0:
                        continue
                    position = shift + (float(hit) - origin) / duration
                    if -0.03 <= position <= 2:
                        axis.plot([position, position], [-1.18, -0.62], color=tick, lw=1.1, solid_capstyle="butt", zorder=3)
        y_top += 5.6 + 0.7
    return start, middle, end, spans


def write_fig01i(selection: Selection) -> Path:
    data, metadata, onsets, mat_name = _load()
    root = OUTPUTS / "fig01i"
    root.mkdir(parents=True, exist_ok=True)
    index_rows = []
    chosen = None
    for take in selection.takes:
        pairs = _group_pairs(metadata, take)
        pdf_path = root / f"{take}_group_vertical_position.pdf"
        with PdfPages(pdf_path) as pdf:
            for number, (first, second) in enumerate(pairs, start=1):
                figure = page(180, 52)
                start, _middle, end, spans = _draw_window(figure, data, metadata, onsets, first, second)
                figure.text(0.98, 0.98, f"{number} of {len(pairs)}", fontsize=6, ha="right", va="top")
                pdf.savefig(figure)
                plt.close(figure)
                index_rows.append(
                    {
                        "take": take,
                        "window": number,
                        "cycle_idx_1": int(metadata.cycle_idx[first]),
                        "cycle_idx_2": int(metadata.cycle_idx[second]),
                        "start_s": start,
                        "end_s": end,
                        "segment": int(metadata.dmode_seg_idx[first]),
                        "source": mat_name,
                        "signal": "vertical position, mean removed",
                        **{f"ptp_cm_{name}": spans[name] for name, _colour, _cluster in ROWS},
                    }
                )
                if (
                    take == selection.chosen_take
                    and int(metadata.cycle_idx[first]) == selection.chosen_first_cycle
                ):
                    chosen = (first, second)
        print(f"fig01i {take}: {len(pairs)} group windows from {mat_name}")
    pd.DataFrame(index_rows).to_csv(root / "fig01i_windows.csv", index=False)
    if chosen is None:
        raise RuntimeError(
            f"No group pair in {mat_name} starts at cycle {selection.chosen_first_cycle} of {selection.chosen_take}"
        )
    figure = page(180, 52)
    _draw_window(figure, data, metadata, onsets, chosen[0], chosen[1])
    for old in root.glob("*_group_vertical_velocity.pdf"):
        old.unlink()
    save(figure, root / "fig01i", raster="main")
    print(f"fig01i page is {selection.chosen_take} cycle {selection.chosen_first_cycle} from {mat_name}")
    return root
