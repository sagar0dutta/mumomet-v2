"""Build the Fig. 1i candidate inputs from the existing cycle file and BVH export.

The drawing is Rainer's standalone v3 script. This module only writes the four
tables that script reads. It does not re-estimate cycles or footfalls.
"""

from __future__ import annotations

import pickle
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from revision.paths import (
    BVH_DIR,
    BVH_SUFFIX,
    CANDIDATE_ZIP,
    DANCE_MODE_DIR,
    OUTPUTS,
    TOOLS,
    ensure_mumomet_importable,
)
from revision.selection import Selection

# Candidate column, BVH joint. Chest3 is the joint cluster_7x3x2_bvh.py treats as T8.
JOINTS = (
    ("Trunk:Hips", "Hips"),
    ("Trunk:T8", "Chest3"),
    ("Trunk:Head", "Head"),
    ("L arm:LeftShoulder", "LeftShoulder"),
    ("L arm:LeftElbow", "LeftElbow"),
    ("L arm:LeftWrist", "LeftWrist"),
    ("R arm:RightShoulder", "RightShoulder"),
    ("R arm:RightElbow", "RightElbow"),
    ("R arm:RightWrist", "RightWrist"),
    ("L leg:LeftHip", "LeftHip"),
    ("L leg:LeftKnee", "LeftKnee"),
    ("L leg:LeftAnkle", "LeftAnkle"),
    ("L leg:LeftToe", "LeftToe"),
    ("R leg:RightHip", "RightHip"),
    ("R leg:RightKnee", "RightKnee"),
    ("R leg:RightAnkle", "RightAnkle"),
    ("R leg:RightToe", "RightToe"),
)

MODE_LABELS = {"group": "gr", "individual": "in", "audience": "au"}


def candidate_code_dir() -> Path:
    destination = TOOLS / "fig01i_candidates_v3"
    script = destination / "code" / "make_fig01i_candidates.py"
    if script.is_file():
        return destination / "code"
    if not CANDIDATE_ZIP.is_file():
        raise FileNotFoundError(CANDIDATE_ZIP)
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(CANDIDATE_ZIP) as archive:
        for name in archive.namelist():
            if "/code/" not in name or name.endswith("/"):
                continue
            target = destination / "code" / Path(name).name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(name))
    return destination / "code"


def _trajectory_fields():
    ensure_mumomet_importable()
    from mumomet.config import Settings
    from mumomet.io.matlab import _cell_vectors, _strip_strings, read_mat_fields

    settings = Settings.discover()
    fields = read_mat_fields(
        settings.trajectory_mat,
        (
            "file_name",
            "dmode_name",
            "cycle_idx",
            "cycle_start",
            "cycle_end",
            "piece",
            "left_foot_onsets",
            "right_foot_onsets",
        ),
    )
    return {
        "file_name": _strip_strings(fields["file_name"]),
        "dmode_name": _strip_strings(fields["dmode_name"]),
        "cycle_idx": np.asarray(fields["cycle_idx"]).reshape(-1),
        "cycle_start": np.asarray(fields["cycle_start"], dtype=float).reshape(-1),
        "cycle_end": np.asarray(fields["cycle_end"], dtype=float).reshape(-1),
        "piece": _strip_strings(fields["piece"]),
        "left": _cell_vectors(fields["left_foot_onsets"]),
        "right": _cell_vectors(fields["right_foot_onsets"]),
    }


def _write_cycles(folder: Path, fields: dict, mask: np.ndarray) -> None:
    order = np.argsort(fields["cycle_start"][mask], kind="mergesort")
    rows = np.flatnonzero(mask)[order]
    frame = pd.DataFrame(
        {
            "cycle_start_s": fields["cycle_start"][rows],
            "cycle_end_s": fields["cycle_end"][rows],
            "take": fields["file_name"][rows],
            "piece": fields["piece"][rows],
            "cycle_idx": fields["cycle_idx"][rows],
            "dmode_name": fields["dmode_name"][rows],
        }
    )
    frame.to_csv(folder / "cycles.csv", index=False)


def _write_sections(folder: Path, take: str) -> None:
    rows = ["label,start_s,end_s"]
    for mode, label in MODE_LABELS.items():
        path = DANCE_MODE_DIR / f"{take}_{mode}.pkl"
        if not path.is_file():
            continue
        with path.open("rb") as handle:
            segments = pickle.load(handle)
        for start, end in segments:
            rows.append(f"{label},{float(start):.6f},{float(end):.6f}")
    if len(rows) == 1:
        raise FileNotFoundError(f"No dance-mode pickle for {take}")
    (folder / "sections.csv").write_text("\n".join(rows) + "\n")


def _write_footfalls(folder: Path, fields: dict, mask: np.ndarray) -> None:
    times = []
    feet = []
    for row in np.flatnonzero(mask):
        for time in np.asarray(fields["left"][row], dtype=float).reshape(-1):
            if np.isfinite(time):
                times.append(float(time))
                feet.append("L")
        for time in np.asarray(fields["right"][row], dtype=float).reshape(-1):
            if np.isfinite(time):
                times.append(float(time))
                feet.append("R")
    order = np.argsort(times, kind="mergesort")
    frame = pd.DataFrame({"time_s": np.asarray(times)[order], "foot": np.asarray(feet)[order]})
    frame.to_csv(folder / "footfalls.csv", index=False)


def _write_position(folder: Path, take: str, section_rows: list[tuple[float, float]]) -> None:
    path = BVH_DIR / f"{take}{BVH_SUFFIX}"
    if not path.is_file():
        raise FileNotFoundError(path)
    columns = ["Time"] + [f"{joint}.Y" for _label, joint in JOINTS]
    frame = pd.read_csv(path, usecols=columns)
    start = min(item[0] for item in section_rows) - 2.0
    end = max(item[1] for item in section_rows) + 2.0
    frame = frame[(frame["Time"] >= start) & (frame["Time"] <= end)]
    hips = frame["Hips.Y"].median()
    scale = 0.01 if hips > 10 else 1.0
    out = pd.DataFrame({"time_s": frame["Time"].to_numpy(dtype=float)})
    for label, joint in JOINTS:
        out[label] = frame[f"{joint}.Y"].to_numpy(dtype=float) * scale
    out.to_csv(folder / "position.csv", index=False)
    # Same central difference as clustering_bvh.compute_kinematics, on the vertical column only.
    velocity = pd.DataFrame({"time_s": out["time_s"].to_numpy(dtype=float)})
    times = velocity["time_s"].to_numpy(dtype=float)
    for column in out.columns:
        if column == "time_s":
            continue
        velocity[column] = np.gradient(out[column].to_numpy(dtype=float), times)
    velocity.to_csv(folder / "velocity.csv", index=False)


def export_inputs(selection: Selection, data_root: Path) -> None:
    fields = _trajectory_fields()
    for take in selection.takes:
        mask = fields["file_name"] == take
        if not np.any(mask):
            raise FileNotFoundError(f"{take} is not in the trajectory mat")
        folder = data_root / take
        folder.mkdir(parents=True, exist_ok=True)
        _write_cycles(folder, fields, mask)
        _write_sections(folder, take)
        _write_footfalls(folder, fields, mask)
        sections = pd.read_csv(folder / "sections.csv")
        group = sections[sections["label"] == "gr"]
        spans = list(zip(group["start_s"], group["end_s"]))
        _write_position(folder, take, spans)
        print(f"wrote {folder}")


def run_candidates(selection: Selection | None = None, signal: str = "position") -> Path:
    selection = selection or Selection.load()
    data_root = OUTPUTS / "fig01i-inputs"
    out = OUTPUTS / ("fig01i-candidates" if signal == "position" else "fig01i-velocity")
    export_inputs(selection, data_root)
    code = candidate_code_dir()
    out.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable,
        str(code / "make_fig01i_candidates.py"),
        "--data",
        str(data_root),
        "--out",
        str(out),
        "--takes",
        *selection.takes,
        "--signal",
        signal,
        "--fps",
        "25",
        "--no-png",
    ]
    subprocess.run(command, cwd=code, check=True)
    return out
