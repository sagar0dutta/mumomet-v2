from __future__ import annotations

import sys
from pathlib import Path

REVISION_ROOT = Path(__file__).resolve().parents[2]
DRIVE = REVISION_ROOT.parent
MUMOMET_PYTHON = DRIVE / "MatlabMyMoMet" / "python"
MUMOMET_SRC = MUMOMET_PYTHON / "src"
CORPUS = DRIVE.parent / "djembe-corpus-analysis"
MATERIALS = DRIVE / "new-figure-materials"
SELECTION = REVISION_ROOT / "config" / "selection.toml"
OUTPUTS = REVISION_ROOT / "outputs"
TOOLS = REVISION_ROOT / "tools"
CANDIDATE_ZIP = MATERIALS / "MuMoMet Fig. 1i candidates v3.zip"
SPEC_ZIP = MATERIALS / "MuMoMet figure specification v5 package.zip"

BVH_DIR = CORPUS / "bvh_to_csv_centered"
BVH_SUFFIX = "_T_worldpos_rc_both_frame_smooth0.4.csv"
DANCE_MODE_DIR = CORPUS / "data" / "dance_modes_ts"


def ensure_mumomet_importable() -> None:
    entry = str(MUMOMET_SRC)
    if entry not in sys.path:
        sys.path.insert(0, entry)
