"""Separate Fig. 1h, Fig. 1i and Fig. 1j pages.

Photographs a–g are not drawn here. Panel h is two rows reserved for the stills
and stick figures Rainer supplies. Panel i is vertical velocity of the five
regions, the same derivative and scaling as the candidate script. Panel j is
the piezo min/max waveform.
"""

from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np
import pandas as pd

from revision.candidates import JOINTS
from revision.paths import CORPUS, OUTPUTS
from revision.plotkit import DJEMBE1, DJEMBE2, DUNDUN, LEFT, RIGHT, axes_mm, bare, phase_lines, tint
from revision.selection import Selection

REGIONS = (
    ("Trunk", "#2E6B3A", ("Hips", "T8", "Head")),
    ("L arm", "#997700", ("LeftShoulder", "LeftElbow", "LeftWrist")),
    ("R arm", "#D4B84A", ("RightShoulder", "RightElbow", "RightWrist")),
    ("L leg", LEFT, ("LeftHip", "LeftKnee", "LeftAnkle", "LeftToe")),
    ("R leg", RIGHT, ("RightHip", "RightKnee", "RightAnkle", "RightToe")),
)
PIEZO = (
    ("Djembe 1", "P-Jem-1", DJEMBE1),
    ("Djembe 2", "P-Jem-2", DJEMBE2),
    ("Dundun", "P-Dun", DUNDUN),
)


def window_bounds(selection: Selection) -> tuple[str, float, float, float]:
    take = selection.chosen_take
    folder = OUTPUTS / "fig01i-inputs" / take
    cycles = pd.read_csv(folder / "cycles.csv")
    index = selection.chosen_first_cycle - 1
    if index < 0 or index + 1 >= len(cycles):
        raise IndexError(f"No two-cycle window at cycle {selection.chosen_first_cycle} of {take}")
    first = cycles.iloc[index]
    second = cycles.iloc[index + 1]
    return take, float(first.cycle_start_s), float(second.cycle_start_s), float(second.cycle_end_s)


def _to_cycles(times: np.ndarray, bounds: tuple[float, float, float]) -> np.ndarray:
    start, middle, end = bounds
    first = middle - start
    second = end - middle
    out = np.empty(times.shape, dtype=float)
    before = times < middle
    out[before] = (times[before] - start) / first
    out[~before] = 1.0 + (times[~before] - middle) / second
    return out


def _read_pcm24(path: Path, start_s: float, end_s: float) -> tuple[np.ndarray, int]:
    with wave.open(str(path)) as handle:
        rate = handle.getframerate()
        width = handle.getsampwidth()
        start = max(0, int(start_s * rate))
        count = max(1, int((end_s - start_s) * rate))
        handle.setpos(start)
        raw = handle.readframes(count)
    if width != 3:
        raise ValueError(f"{path.name} is {width * 8}-bit, the Suku piezo files are 24-bit")
    usable = len(raw) - (len(raw) % 3)
    bytes_ = np.frombuffer(raw[:usable], dtype=np.uint8).reshape(-1, 3).astype(np.int32)
    samples = bytes_[:, 0] | (bytes_[:, 1] << 8) | (bytes_[:, 2] << 16)
    samples = np.where(samples >= 2**23, samples - 2**24, samples).astype(np.float64)
    return samples / 2**23, rate


def _analysis_envelope(samples: np.ndarray, rate: int) -> np.ndarray:
    if str(CORPUS) not in sys.path:
        sys.path.insert(0, str(CORPUS))
    from C3_drum_envelop import extract_envelope

    _time, _raw, smooth = extract_envelope(samples, rate)
    return smooth


def draw_stills(figure, page_h: float = 58) -> None:
    """Fig. 1h: video stills on the first row, stick figures on the second."""

    for top, label in ((6, "Video stills"), (30, "Stick figures")):
        axis = axes_mm(figure, 21, top, 157, 21, page_h)
        bare(axis)
        axis.set_xlim(-0.03, 2)
        axis.set_ylim(0, 1)
        axis.set_xticks([])
        for beat in range(9):
            axis.axvline(beat / 4, color="black" if beat % 4 == 0 else "#666666", lw=1.0 if beat % 4 == 0 else 0.6)
        axis.text(0.01, 0.5, f"{label} — supplied separately", fontsize=6, va="center")


def draw_velocity(figure, selection: Selection, page_h: float = 48) -> dict[str, list]:
    """Fig. 1i: five regions, vertical velocity, no per-joint mean removal."""

    take, start, middle, end = window_bounds(selection)
    bounds = (start, middle, end)
    folder = OUTPUTS / "fig01i-inputs" / take
    table = pd.read_csv(folder / "velocity.csv")
    times = table["time_s"].to_numpy(dtype=float)
    margin = 0.03 * (middle - start)
    shown = (times >= start - margin) & (times <= end + 0.05)
    cycle = _to_cycles(times[shown], bounds)
    figure.text(
        0.02, 0.98,
        f"{take}  cycles {selection.chosen_first_cycle}–{selection.chosen_first_cycle + 1}  vertical velocity",
        fontsize=6, ha="left", va="top",
    )
    sheets: dict[str, list] = {}
    columns = {label.split(":")[1]: label for label, _joint in JOINTS}
    y_top = 6.0
    for region, colour, joints in REGIONS:
        axis = axes_mm(figure, 21, y_top, 157, 5.6, page_h)
        bare(axis)
        axis.spines["bottom"].set_visible(False)
        axis.set_xticks([])
        phase_lines(axis, -0.03, 2)
        axis.axhline(0, color="#D9D9D9", lw=0.4, zorder=0)
        series = []
        names = []
        for joint in joints:
            series.append(table.loc[shown, columns[joint]].to_numpy(dtype=float))
            names.append(joint)
        stack = np.vstack(series)
        scale = np.nanmax(np.abs(stack))
        scale = scale if scale > 0 else 1.0
        stack = stack / scale
        if region == "Trunk":
            mean = (2 * (stack[names.index("Hips")] + stack[names.index("T8")]) / 2 + stack[names.index("Head")]) / 3
        else:
            mean = np.nanmean(stack, axis=0)
        for row in stack:
            axis.plot(cycle, row, color=tint(colour, 0.55), lw=0.4, zorder=1)
        axis.plot(cycle, mean, color=colour, lw=1.0, zorder=2)
        axis.set_xlim(-0.03, 2)
        axis.set_ylim(-1.18, 1.05)
        if region.endswith("leg"):
            side = "L" if region.startswith("L") else "R"
            feet = pd.read_csv(folder / "footfalls.csv")
            hits = feet[(feet.time_s >= start) & (feet.time_s <= end) & (feet.foot == side)]
            tick = colour if side == "L" else "#C58D62"
            for hit in _to_cycles(hits.time_s.to_numpy(dtype=float), bounds):
                axis.plot([hit, hit], [-1.18, -0.62], color=tick, lw=1.1, solid_capstyle="butt", zorder=3)
        sheets[region] = [["cycle", "region_mean"]] + [
            [float(x), float(y)] for x, y in zip(cycle[::20], mean[::20])
        ]
        y_top += 5.6 + 0.7
    return sheets


def draw_piezo(figure, selection: Selection, page_h: float = 36) -> dict[str, list]:
    """Fig. 1j: piezo min/max waveform for the same two cycles."""

    take, start, middle, end = window_bounds(selection)
    bounds = (start, middle, end)
    folder = OUTPUTS / "fig01i-inputs" / take
    margin = 0.03 * (middle - start)
    sheets: dict[str, list] = {}
    y_top = 4.0
    for label, stem, colour in PIEZO:
        axis = axes_mm(figure, 21, y_top, 157, 6.4, page_h)
        bare(axis)
        axis.spines["bottom"].set_visible(False)
        axis.set_xticks([])
        phase_lines(axis, -0.03, 2)
        samples, rate = _read_pcm24(folder / f"{take}_{stem}.wav", start - margin, end)
        audio_time = (start - margin) + np.arange(samples.size) / rate
        audio_cycle = _to_cycles(audio_time, bounds)
        bins = 1600
        edges = np.linspace(-0.03, 2, bins + 1)
        lows = np.zeros(bins)
        highs = np.zeros(bins)
        centres = 0.5 * (edges[:-1] + edges[1:])
        for index in range(bins):
            part = samples[(audio_cycle >= edges[index]) & (audio_cycle < edges[index + 1])]
            if part.size:
                lows[index] = part.min()
                highs[index] = part.max()
        peak = max(np.max(np.abs(lows)), np.max(np.abs(highs)), 1e-12)
        axis.fill_between(centres, lows / peak, highs / peak, color=colour, lw=0, zorder=1)
        envelope = _analysis_envelope(samples, rate)
        env_bins = np.zeros(bins)
        for index in range(bins):
            part = envelope[(audio_cycle >= edges[index]) & (audio_cycle < edges[index + 1])]
            if part.size:
                env_bins[index] = part.mean()
        env_peak = np.max(env_bins) if np.max(env_bins) > 0 else 1.0
        axis.set_xlim(-0.03, 2)
        axis.set_ylim(-1.5, 1.02)
        sheets[label] = [["cycle", "waveform_low", "waveform_high", "envelope"]] + [
            [float(centres[i]), float(lows[i] / peak), float(highs[i] / peak), float(env_bins[i] / env_peak)]
            for i in range(0, bins, 8)
        ]
        y_top += 6.4 + 0.5
    return sheets
