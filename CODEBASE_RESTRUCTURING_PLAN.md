# Restructuring plan

The existing package stays where it is: `djembe_drive/MatlabMyMoMet/python`. Results already written under `python/outputs/` and `python/outputs-weighted/` stay there.

The revision goes in a new directory, not a rewrite of that package:

`djembe_drive/mumomet-revision/`

This folder now holds the audit. Code, when approved, is added beside these reports. It imports or copies the existing functions. It does not grow a second definition of phase, IOI, periodicity, or weighting.

No branch has been created. Say if you want a git branch inside `MatlabMyMoMet` as well. The working copy for the new figures should still be this separate directory, because the data root is on the mounted drive and the old outputs must remain reproducible.

## What is reused unchanged

These functions are the analysis of record until a decision says otherwise:

- Cycle phase: `processing/phase.py` `onset_phases`.
- Piece list, take bootstrap, and peak-normalised piece curves: `processing/weighting.py`.
- Pooled-foot IOIs and the 1/24-cycle double-tap merge: `processing/ioi.py` `pooled_foot_iois`, `collapse_simultaneous`.
- Periodicity: `processing/periodicity.py` `body_periodicity`, `modality_periodicity`, `select_periods` with `earliest`.
- Loaders: `io/matlab.py` `load_presentation_data`, `load_array_dataset`.
- Body clusters and the head mix inside `body_periodicity`.
- Drum-envelope series and the pitch series as stored.
- Dancer map in `compute_dancers`.

`FigureContext` already caches one load per process. The new runner should keep that pattern: load the mats once, compute phase, IOI, and periodicity once, and let every panel read those objects.

## What is a configuration change, not a new estimator

- Fig. 1 / Fig. 2a recording and the two cycle indices. One setting, read by Fig. 1h–j, Fig. 2a, Fig. 4a’s example, and Fig. 4d’s example. Default empty until D32.
- Mode filters already supported by `_subset_modes`: GR+IN is `("group", "individual")`; AU is `("audience",)`; all modes is all three.
- Fig. 4d channel list: Pitch only. The current toml lists Pitch and Envelope for `fig06`.
- Fig. 4a mode list: add `audience` to the drum call.
- Fig. 2d: pool the three drum IOI collections that `fig05` already computes separately.
- Fig. 3 tiers 1–2: pass the Fig. 2c and Fig. 2d arrays through. Do not call the KDE again.

## What is new code, and only as a consumer of the old results

- A millimetre layout and the spec 3.4 palette, in the new directory. `style.py` stays the record of the old figures.
- Icon, photo, and stick drawing.
- Excel source data: one workbook per figure, one sheet per panel, columns for x, y, band low, band high, and the n values.
- ED Fig. 1 tempo from `cycle_end - cycle_start`.
- The mock beat-bin percentage: fraction of the plotted density within ±1/24 of each beat, rounded to an integer, stored with the label `mock`. No pulse-border estimator.
- Fig. 1i candidate export, described below.

## What is not in this stage

- Ego-centred rotation, a new peak rule, or a rerun of Fig. 4b, Fig. 4c, and ED Fig. 7 (D43).
- Pulse-bin borders (D47).
- Replacing the 7-cluster body file with 17 joints inside the periodicity (D42).
- Editing MATLAB, the corpus notebooks, or the `.mat` files.
- Regenerating `python/outputs` or `python/outputs-weighted`.

## Proposed layout, after approval

```
mumomet-revision/
  CODEBASE_AUDIT.md
  FIGURE_REVISION_TRACKER.md
  CODEBASE_RESTRUCTURING_PLAN.md
  OPEN_DECISIONS.md
  PERIODICITY_AUDIT.md
  config/
    selection.toml          # Fig. 1 take, cycle pair, and the D-number defaults
  src/
    reuse.py                # imports mumomet; no second copy of the estimators
    candidates.py           # Fig. 1i windows for the two takes
    figures/                # one module per new figure, plotting only
  outputs/                  # new figures only
```

`selection.toml` is the only place that names the Fig. 1 take and the two cycles. Until Rainer chooses, it lists both candidate takes and no chosen window.

The new code adds `MatlabMyMoMet/python/src` to `PYTHONPATH` and imports `mumomet`. It does not fork `periodicity.py` or `weighting.py`.

## Fig. 1i candidates, first implementation task

Do this before the other figures. It does not wait for D43. It uses real data and writes disposable PDFs.

Inputs, for `BKO_E1_D1_01_Suku` and `BKO_E1_D1_02_Maraka`:

| Need | Source |
|---|---|
| Cycle bounds, in order | Nori BVH mat, rows of that `file_name`, field `cycle_start` / `cycle_end` |
| GR spans | rows with `dmode_name == "group"` on that take. The candidates script’s label `gr` is this mode |
| Vertical position of the joints | `bvh_to_csv_centered/{take}_T_worldpos_rc_both_frame_smooth0.4.csv`, column Y. Map Chest3 to the candidate column `Trunk:T8`. Other names follow `make_candidates_demo_data.py`: `Trunk:Hips`, `Trunk:Head`, `L arm:LeftShoulder`, and the same pattern for elbow, wrist, hip, knee, ankle, toe |
| Footfalls | `left_foot_onsets`, `right_foot_onsets` on the GR cycles of that take |
| Frame numbers | `round(time_s × 25)`, as `make_fig01i_candidates.py` `fmt_tc`. These are analysis-clock times. They are the right input only if that clock is the Vegas clock after the clapper. That match is not checked in the Python package and has to be confirmed on these two takes before the CSV is sent |

The candidate script subtracts each joint’s mean over the two-cycle window, scales by the region’s maximum absolute value, and draws footfall ticks. Call it, or reproduce those steps, on the tables above. Do not copy `mumomet_data.py` into the pipeline. Its docstring says those helpers were not checked against this code.

Outputs:

- `{take}_fig01i_candidates.pdf`
- `fig01i_candidates_index.csv` with the eight beat times and frame numbers
- no use of `DEMO_synthetic_fig01i_candidates_index.csv` as a result

Windows: cycles 1–2, 2–3, … inside the GR section, step one cycle. Flag CHECK when the window leaves the annotated section or the two durations differ by more than 15%, as spec section 5.

Keep the chosen take and the chosen first cycle as the two fields in `selection.toml`.

## Later stages, after the candidates and after your approval

1. Shared computed objects: phase samples, IOI samples, periodicity samples, with the current functions.
2. Fig. 2c and Fig. 2d, then Fig. 3 by reusing those arrays, including the 1% identity check.
3. Fig. 2a and Fig. 2b once D32 and the 8-cycle display default are in the config.
4. ED Figs 2, 5, and 6 from the same objects. ED Figs 3 and 4 with mock percentages labelled as mock.
5. ED Fig. 1 from the cycle durations.
6. Fig. 1a–g from the packaged photos. Fig. 1h and Fig. 1j when the stills and the waveforms exist. Fig. 1i for the chosen window.
7. Fig. 4a–d and ED Fig. 7 only after D43 is agreed. Until then, do not present a new KDE as the final figure. The Fig. 4b stand-in sticks can be drawn as a layout test.

## Checks that belong with the first coded figures

- Fig. 3 tiers 1–2 against Fig. 2c and Fig. 2d, maximum difference below 1% of the maximum.
- One bandwidth setting shared by Fig. 2a, Fig. 2b, and Fig. 2c.
- The Fig. 1 take, once chosen, used for Fig. 2a and for the Fig. 4a example.
- Mock percentages stored as mock.
- No write into `MatlabMyMoMet/python/outputs` or `outputs-weighted`.
