"""Fig. 1 at 180 × 199 mm. The video row of h stays a placeholder until the stills arrive."""

from __future__ import annotations

import pickle
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

from revision.candidates import JOINTS
from revision.excerpt import _read_pcm24
from revision.paths import BVH_DIR, BVH_SUFFIX, DANCE_MODE_DIR, DRIVE, OUTPUTS, REVISION_ROOT, ensure_mumomet_importable
from revision.plotkit import (
    DJEMBE1,
    DJEMBE2,
    DUNDUN,
    LEFT,
    RIGHT,
    axes_mm,
    bare,
    page,
    phase_lines,
    save,
    tint,
)
from revision.selection import Selection
from revision.sourcebook import write_workbook

ensure_mumomet_importable()
from mumomet.config import Settings  # noqa: E402
from mumomet.io.matlab import _cell_vectors, _strip_strings, read_mat_fields  # noqa: E402

PAGE_W = 180.0
PAGE_H = 199.0
PLOT_X = 21.0
PLOT_W = 157.0
X0 = -0.03
PHOTOS = OUTPUTS / "_assets" / "fig01_photos"
AUDIO = DRIVE / "Data" / "DD_MultiM_Proc" / "AudioVideo_proc"
STICKS = REVISION_ROOT / "materials" / "Fig. 1h stick figures  final set (SVG, PDF, PNG, JSON)"

REGIONS = (
    ("Trunk", "Trunk", "#2E6B3A", ("Hips", "Chest3", "Head"), None),
    ("Left arm", "L arm", "#997700", ("LeftShoulder", "LeftElbow", "LeftWrist"), None),
    ("Right arm", "R arm", "#D4B84A", ("RightShoulder", "RightElbow", "RightWrist"), None),
    ("Left leg", "L leg", LEFT, ("LeftHip", "LeftKnee", "LeftAnkle", "LeftToe"), "LeftAnkle"),
    ("Right leg", "R leg", RIGHT, ("RightHip", "RightKnee", "RightAnkle", "RightToe"), "RightAnkle"),
)
JOINT_OF = {label.split(":")[1]: joint for label, joint in JOINTS}
JOINT_OF["Chest3"] = "Chest3"
JOINT_OF["Hips"] = "Hips"
JOINT_OF["Head"] = "Head"
for _label, joint in JOINTS:
    JOINT_OF[joint] = joint

PIEZO = (
    ("Djembe 1", "P-Jem-1", "J1", DJEMBE1),
    ("Djembe 2", "P-Jem-2", "J2", DJEMBE2),
    ("Dundun", "P-Dun", "Dun", DUNDUN),
)


def _page_text(figure, x_mm: float, y_mm: float, text: str, page_h: float = PAGE_H, **kwargs) -> None:
    figure.text(x_mm / PAGE_W, 1 - y_mm / page_h, text, **kwargs)


def _cycle_x(cycle: float) -> float:
    return PLOT_X + (cycle - X0) / (2 - X0) * PLOT_W


def _to_cycles(times: np.ndarray, start: float, middle: float, end: float) -> np.ndarray:
    first = middle - start
    second = end - middle
    out = np.empty(np.shape(times), dtype=float)
    before = times < middle
    out[before] = (times[before] - start) / first
    out[~before] = 1.0 + (times[~before] - middle) / second
    return out


def _cover(image: np.ndarray, frame_w: float, frame_h: float, anchor_y: float) -> np.ndarray:
    height, width = image.shape[:2]
    frame_aspect = frame_w / frame_h
    image_aspect = width / height
    if image_aspect > frame_aspect:
        new_w = height * frame_aspect
        left = 0.5 * (width - new_w)
        return image[:, int(round(left)) : int(round(left + new_w))]
    new_h = width / frame_aspect
    top = anchor_y * (height - new_h)
    return image[int(round(top)) : int(round(top + new_h)), :]


def _photo(figure, path: Path, x: float, y: float, w: float, h: float, letter: str, *, crop: bool, anchor_y: float) -> None:
    axis = axes_mm(figure, x, y, w, h, PAGE_H)
    image = np.asarray(Image.open(path).convert("RGB"))
    if crop:
        image = _cover(image, w, h, anchor_y)
    axis.imshow(image, aspect="auto", interpolation="lanczos")
    axis.set_axis_off()
    _page_text(
        figure,
        x + 0.6,
        y + 0.6,
        letter,
        fontsize=8,
        fontweight="bold",
        ha="left",
        va="top",
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.9},
    )


def _draw_photos(figure) -> None:
    frames = (
        ("a", "a_map_africa.png", 0.0, 0.0, 23.7, 37.0, False, 0.5),
        ("b", "b_map_mali.png", 26.0, 0.0, 30.5, 37.0, False, 0.5),
        ("c", "c_celebration_behind.jpg", 58.8, 0.0, 59.5, 37.0, True, 0.5),
        ("d", "d_celebration_side.jpg", 120.6, 0.0, 59.4, 37.0, True, 0.5),
        ("e", "e_studio_setup.jpg", 0.0, 40.0, 63.8, 44.0, True, 0.0),
        ("f", "f_drum_mic.jpg", 66.1, 40.0, 51.2, 44.0, True, 0.25),
        ("g", "g_discussion.jpg", 119.6, 40.0, 60.4, 44.0, True, 0.5),
    )
    for letter, name, x, y, w, h, crop, anchor in frames:
        _photo(figure, PHOTOS / name, x, y, w, h, letter, crop=crop, anchor_y=anchor)


def _beat_lines(figure, y0: float, y1: float, page_h: float = PAGE_H) -> None:
    for step in range(9):
        cycle = step / 4
        x = _cycle_x(cycle)
        beat = step % 4 == 0
        figure.add_artist(
            plt.Line2D(
                [x / PAGE_W, x / PAGE_W],
                [1 - y1 / page_h, 1 - y0 / page_h],
                transform=figure.transFigure,
                color="black" if beat else "#666666",
                lw=1.0 if beat else 0.6,
                solid_capstyle="butt",
            )
        )


def draw_h(figure, page_h: float = PAGE_H, video_top: float = 87.0, stick_top: float = 108.5) -> None:
    """Stick figures on the lower row. The video row stays a placeholder."""

    _page_text(figure, 0.0, video_top, "h", page_h=page_h, fontsize=8, fontweight="bold", ha="left", va="top")
    _beat_lines(figure, video_top, stick_top + 20.0, page_h)
    _page_text(figure, 19.5, video_top + 10.0, "Video", page_h=page_h, fontsize=7, ha="right", va="center")
    _page_text(figure, 19.5, stick_top + 8.0, "Motion", page_h=page_h, fontsize=7, ha="right", va="center")
    _page_text(figure, 19.5, stick_top + 12.0, "capture", page_h=page_h, fontsize=7, ha="right", va="center")
    _page_text(figure, 22.0, video_top + 10.0, "Stills to come", page_h=page_h, fontsize=6, ha="left", va="center")
    for beat in range(8):
        image = Image.open(STICKS / f"Fig1h_stick_{beat + 1}.png").convert("RGBA")
        width = 20.0 * image.size[0] / image.size[1]
        left = _cycle_x(beat / 4) + 0.4
        axis = axes_mm(figure, left, stick_top, width, 20.0, page_h)
        axis.imshow(image, aspect="auto", interpolation="lanczos")
        axis.set_axis_off()
        axis.patch.set_visible(False)


def _load_window(selection: Selection):
    settings = Settings.discover()
    fields = read_mat_fields(
        settings.trajectory_mat,
        (
            "file_name",
            "dmode_name",
            "cycle_idx",
            "cycle_start",
            "cycle_end",
            "left_foot_onsets",
            "right_foot_onsets",
            "J1",
            "J2",
            "Dun",
        ),
    )
    names = _strip_strings(fields["file_name"])
    modes = _strip_strings(fields["dmode_name"])
    take = selection.chosen_take
    rows = np.flatnonzero((names == take) & (modes == "group"))
    rows = rows[np.argsort(np.asarray(fields["cycle_start"], dtype=float)[rows], kind="mergesort")]
    starts = np.asarray(fields["cycle_start"], dtype=float).reshape(-1)
    ends = np.asarray(fields["cycle_end"], dtype=float).reshape(-1)
    cycles = np.asarray(fields["cycle_idx"]).reshape(-1)
    chosen = None
    for first, second in zip(rows[:-1], rows[1:]):
        if int(cycles[first]) == selection.chosen_first_cycle and int(cycles[second]) == selection.chosen_first_cycle + 1:
            if abs(float(ends[first]) - float(starts[second])) < 1e-3:
                chosen = (int(first), int(second))
                break
    if chosen is None:
        raise RuntimeError(f"No group window at cycle {selection.chosen_first_cycle} of {take}")
    left = _cell_vectors(fields["left_foot_onsets"])
    right = _cell_vectors(fields["right_foot_onsets"])
    drums = {name: _cell_vectors(fields[name]) for name in ("J1", "J2", "Dun")}
    take_rows = np.flatnonzero(names == take)
    return {
        "take": take,
        "start": float(starts[chosen[0]]),
        "middle": float(starts[chosen[1]]),
        "end": float(ends[chosen[1]]),
        "cycle_1": int(cycles[chosen[0]]),
        "cycle_2": int(cycles[chosen[1]]),
        "left": left,
        "right": right,
        "drums": drums,
        "take_rows": take_rows,
        "group_rows": rows,
        "starts": starts,
        "ends": ends,
    }


def _events(vectors, rows, start: float, end: float) -> np.ndarray:
    times = []
    for row in rows:
        for time in np.asarray(vectors[row], dtype=float).reshape(-1):
            if np.isfinite(time) and start <= float(time) <= end:
                times.append(float(time))
    if not times:
        return np.array([], dtype=float)
    ordered = np.unique(np.round(np.asarray(times, dtype=float), 4))
    return ordered


def _group_span(take: str) -> tuple[float, float]:
    path = DANCE_MODE_DIR / f"{take}_group.pkl"
    with path.open("rb") as handle:
        segments = pickle.load(handle)
    start = min(float(item[0]) for item in segments)
    end = max(float(item[1]) for item in segments)
    return start, end


def _joint_table(take: str) -> pd.DataFrame:
    path = BVH_DIR / f"{take}{BVH_SUFFIX}"
    columns = ["Time"] + [f"{joint}.Y" for joint in sorted(set(JOINT_OF.values()))]
    frame = pd.read_csv(path, usecols=columns)
    return frame


def draw_i(figure, selection: Selection, window: dict, page_h: float = PAGE_H, top: float = 131.0) -> dict[str, float]:
    """Vertical position of the 17 joints. Leg rows use the ankle, the detection joint."""

    _page_text(figure, 0.0, top, "i", page_h=page_h, fontsize=8, fontweight="bold", ha="left", va="top")
    table = _joint_table(window["take"])
    times = table["Time"].to_numpy(dtype=float)
    start, middle, end = window["start"], window["middle"], window["end"]
    margin = 0.03 * (middle - start)
    shown = (times >= start - margin) & (times <= end)
    cycle = _to_cycles(times[shown], start, middle, end)
    in_window = (times[shown] >= start) & (times[shown] <= end)
    spans = {}
    y_top = top
    for label, _short, colour, joints, thick_joint in REGIONS:
        axis = axes_mm(figure, PLOT_X, y_top, PLOT_W, 6.4, page_h)
        bare(axis)
        axis.spines["bottom"].set_visible(False)
        axis.set_xticks([])
        phase_lines(axis, X0, 2)
        axis.axhline(0, color="#D9D9D9", lw=0.4, zorder=0)
        series = {}
        for joint in joints:
            values = table[f"{joint}.Y"].to_numpy(dtype=float)[shown]
            values = values - np.nanmean(values[in_window])
            series[joint] = values
        if thick_joint is None:
            if label == "Trunk":
                mean = (2 * (series["Hips"] + series["Chest3"]) / 2 + series["Head"]) / 3
            else:
                mean = np.nanmean(np.vstack([series[joint] for joint in joints]), axis=0)
            thick = mean
        else:
            mean = np.nanmean(np.vstack([series[joint] for joint in joints]), axis=0)
            thick = series[thick_joint]
        stack = np.vstack([series[joint] for joint in joints])
        scale = np.nanmax(np.abs(stack[:, in_window]))
        scale = scale if np.isfinite(scale) and scale > 0 else 1.0
        for joint in joints:
            if joint == thick_joint:
                continue
            axis.plot(cycle, series[joint] / scale, color=tint(colour, 0.55), lw=0.4, zorder=1)
        axis.plot(cycle, thick / scale, color=colour, lw=1.0, zorder=2)
        spans[label] = float(np.nanmax(mean[in_window]) - np.nanmin(mean[in_window]))
        axis.set_xlim(X0, 2)
        axis.set_ylim(-1.18, 1.05)
        if label.endswith("leg"):
            side = window["left"] if label.startswith("Left") else window["right"]
            tick = colour if label.startswith("Left") else "#C58D62"
            hits = _events(side, window["take_rows"], start - margin, end)
            for hit in _to_cycles(hits, start, middle, end):
                if X0 <= hit <= 2:
                    axis.plot([hit, hit], [-1.18, -0.62], color=tick, lw=1.1, solid_capstyle="butt", zorder=3)
        _page_text(figure, 16.0, y_top + 3.2, label, page_h=page_h, fontsize=7, ha="right", va="center")
        figure.add_artist(
            plt.Line2D(
                [17.0 / PAGE_W, 19.8 / PAGE_W],
                [1 - (y_top + 3.2) / page_h, 1 - (y_top + 3.2) / page_h],
                transform=figure.transFigure,
                color=colour,
                lw=2.2,
                solid_capstyle="butt",
            )
        )
        y_top += 6.4 + 0.7
    _page_text(
        figure,
        2.5,
        top + 17.4,
        "Vertical position",
        page_h=page_h,
        fontsize=6,
        ha="center",
        va="center",
        rotation=90,
    )
    return spans


def _stroke_peaks(samples: np.ndarray, rate: int, origin: float, onsets: np.ndarray) -> np.ndarray:
    peaks = []
    for index, onset in enumerate(onsets):
        stop = onset + 0.100
        if index + 1 < len(onsets):
            stop = min(stop, float(onsets[index + 1]))
        i0 = max(0, int(round((onset - origin) * rate)))
        i1 = min(samples.size, int(round((stop - origin) * rate)))
        if i1 > i0:
            peaks.append(float(np.max(np.abs(samples[i0:i1]))))
    return np.asarray(peaks, dtype=float)


def draw_j(figure, window: dict, page_h: float = PAGE_H, top: float = 168.5) -> dict[str, int]:
    _page_text(figure, 0.0, top, "j", page_h=page_h, fontsize=8, fontweight="bold", ha="left", va="top")
    start, middle, end = window["start"], window["middle"], window["end"]
    margin = 0.03 * (middle - start)
    group_start, group_end = _group_span(window["take"])
    folder = AUDIO / window["take"].rsplit("_", 2)[0]
    clipped = {}
    y_top = top
    bins = 1600
    edges = np.linspace(X0, 2, bins + 1)
    centres = 0.5 * (edges[:-1] + edges[1:])
    for row_index, (label, stem, onset_key, colour) in enumerate(PIEZO):
        axis = axes_mm(figure, PLOT_X, y_top, PLOT_W, 7.4, page_h)
        bare(axis)
        axis.spines["bottom"].set_visible(row_index == 2)
        axis.set_xticks([])
        phase_lines(axis, X0, 2)
        wav = folder / f"{window['take']}_{stem}.wav"
        section, rate = _read_pcm24(wav, group_start, group_end)
        onsets = _events(window["drums"][onset_key], window["group_rows"], group_start, group_end)
        peaks = _stroke_peaks(section, rate, group_start, onsets)
        robust = float(np.percentile(peaks, 95)) if peaks.size else 1.0
        robust = robust if robust > 0 else 1.0
        shown, _rate = _read_pcm24(wav, start - margin, end)
        audio_time = (start - margin) + np.arange(shown.size) / rate
        audio_cycle = _to_cycles(audio_time, start, middle, end)
        scaled = np.clip(shown / robust, -1.0, 1.0)
        lows = np.zeros(bins)
        highs = np.zeros(bins)
        for index in range(bins):
            part = scaled[(audio_cycle >= edges[index]) & (audio_cycle < edges[index + 1])]
            if part.size:
                lows[index] = part.min()
                highs[index] = part.max()
        axis.fill_between(centres, lows, highs, color=colour, lw=0, zorder=1)
        shown_onsets = onsets[(onsets >= start) & (onsets <= end)]
        shown_peaks = _stroke_peaks(section, rate, group_start, shown_onsets)
        clipped[label] = int(np.sum(shown_peaks > robust))
        for hit in _to_cycles(shown_onsets, start, middle, end):
            axis.plot([hit, hit], [-1.48, -1.12], color=colour, lw=0.6, solid_capstyle="butt", zorder=3)
        axis.set_xlim(X0, 2)
        axis.set_ylim(-1.5, 1.02)
        _page_text(figure, 19.5, y_top + 3.7, label, page_h=page_h, fontsize=7, ha="right", va="center")
        if row_index < 2:
            axis.tick_params(bottom=False, labelbottom=False)
            axis.spines["bottom"].set_visible(False)
        else:
            axis.set_xticks([0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2])
            axis.set_xticklabels(["1", "2", "3", "4", "1", "2", "3", "4", "1"])
            axis.set_xlabel("Beat", fontsize=7, labelpad=8)
            axis.tick_params(labelsize=6, length=2, width=0.5, pad=1.5)
            for tick in axis.get_xticklabels():
                tick.set_clip_on(False)
        y_top += 7.4 + 0.5
    return clipped


def write_fig01(selection: Selection) -> None:
    window = _load_window(selection)
    figure = page(PAGE_W, PAGE_H)
    _draw_photos(figure)
    draw_h(figure)
    spans = draw_i(figure, selection, window)
    clipped = draw_j(figure, window)
    save(figure, OUTPUTS / "fig01" / "fig01", raster="main")
    notes = [
        ["item", "value"],
        ["take", window["take"]],
        ["cycles", f"{window['cycle_1']}–{window['cycle_2']}"],
        ["start_s", window["start"]],
        ["end_s", window["end"]],
        ["leg_thick_joint", "LeftAnkle, RightAnkle"],
        ["h", "stick figures placed; stills placeholder"],
    ]
    for label, value in spans.items():
        notes.append([f"ptp_cm_{label}", value])
    for label, value in clipped.items():
        notes.append([f"clipped_{label}", value])
    write_workbook(OUTPUTS / "fig01" / "fig01_source.xlsx", {"fig01": notes})
    print(
        f"fig01 {window['take']} cycles {window['cycle_1']}–{window['cycle_2']} "
        f"{window['start']:.3f}–{window['end']:.3f} s"
    )
    print("fig01i peak-to-peak cm", {key: round(value, 2) for key, value in spans.items()})
    print("fig01j clipped strokes", clipped)


def write_fig01h() -> None:
    figure = page(180, 48)
    draw_h(figure, page_h=48, video_top=4.0, stick_top=25.5)
    save(figure, OUTPUTS / "fig01h" / "fig01h", raster="main")
    print("fig01h sticks placed, stills placeholder")


def write_fig01i(selection: Selection) -> dict[str, float]:
    window = _load_window(selection)
    figure = page(180, 42)
    spans = draw_i(figure, selection, window, page_h=42, top=4.0)
    save(figure, OUTPUTS / "fig01i" / "fig01i", raster="main")
    notes = [["region", "ptp_cm"]] + [[label, value] for label, value in spans.items()]
    notes.append(["leg_thick_joint", "LeftAnkle, RightAnkle"])
    write_workbook(OUTPUTS / "fig01i" / "fig01i_source.xlsx", {"fig01i": notes})
    print("fig01i", {key: round(value, 2) for key, value in spans.items()})
    return spans


def write_fig01j(selection: Selection) -> dict[str, int]:
    window = _load_window(selection)
    figure = page(180, 36)
    clipped = draw_j(figure, window, page_h=36, top=4.0)
    save(figure, OUTPUTS / "fig01j" / "fig01j", raster="main")
    notes = [["drum", "clipped_strokes"]] + [[label, value] for label, value in clipped.items()]
    write_workbook(OUTPUTS / "fig01j" / "fig01j_source.xlsx", {"fig01j": notes})
    print("fig01j", clipped)
    return clipped
