# MuMoMet codebase audit

18 December 2026. Read-only. Nothing in `MatlabMyMoMet` or `djembe-corpus-analysis` was changed.

Sources used, in the precedence from Rainer’s email of 18 December 2026 and specification v5:

1. `new-figure-materials/Djembe Team - Sagar Dutta - Outlook.pdf` (Rainer, 18 Dec 2026).
2. `MuMoMet figure specification v5` package (markdown dated 17 Dec 2026) and the Fig. 1i candidates v3 package.
3. `MuMoMet Draft 54.docx` (the file in the materials folder). The specification header says “Captions: Draft 55”. That file is not in the materials folder. Where Draft 54 and v5 differ, v5 and the email win.
4. The Python figure package at `djembe_drive/MatlabMyMoMet/python` and the corpus scripts that built its `.mat` inputs, in `djembe-corpus-analysis`.

The Python package is the implementation that currently draws the publication figures. It reads cached `.mat` files. It does not recompute onsets, cycles, or motion from raw MVNX, BVH, or audio (`python/README.md`).

## 1. Where the implementation lives

| Role | Location |
|---|---|
| Figure package | `MatlabMyMoMet/python/src/mumomet/` |
| Figure settings | `MatlabMyMoMet/python/config/figures.toml` |
| Colours and line widths | `python/src/mumomet/plotting/style.py` |
| Cached study data | `MatlabMyMoMet/djembe-source/djembe-study-data-JUNE-2026/` (paths in `config.py`) |
| Fig. 3b-only file | `djembe-source/data/cluster_data_group_with_pelvis_06jun.mat` |
| Scripts that built the mats | `djembe-corpus-analysis/` (`clustering_bvh.py`, `cluster_7x3x2_bvh.py`, `C2_pitch_v3_nori.py`, `C3_drum_envelop.py`, clustering notebooks) |
| Supplementary video scripts | `djembe-corpus-analysis/utils_composite_video/`, `A8_composite_video_*.ipynb`, `build_composite_video_script.py`. None of these are in the Python figure package. |
| Disposable diagnostics, not the publication pipeline | `MatlabMyMoMet/python/scratch/ext06_by_mode_take.py`, `python/scratch/head_compare.py` |

`config.Settings.discover` resolves the data root to `MatlabMyMoMet/djembe-source` unless `MUMOMET_SOURCE_ROOT` or `MUMOMET_PROJECT_ROOT` is set (`config.py`).

## 2. Recording and dataset organization

A take is one `metadata.file_name`, for example `BKO_E1_D1_01_Suku` (`python/README.md`). A piece is `Manjanin`, `Suku`, `Maraka`, or `Wasulunka`, in that order in `processing/weighting.py` (`PIECES`).

Draft 54 Table 1, which specification v5 repeats, is the curated set: Suku 14, Maraka 8, Wasulunka 6, Manjanin 5, 33 takes. The Python package does not contain a checked-in list of those 33 names. It analyses whatever rows are in the `.mat` files. `python -m mumomet validate` reports the cycle count and recording count from those files (`README.md`). That count was not recomputed for this audit.

Dancers are inferred from the recording code, not stored as names in the loader (`io/matlab.py`, `compute_dancers`):

| Code | Sessions | Name used on the current dancer figure |
|---|---|---|
| DA1 | E1 D1, E1 D5 | Oumou Mariko |
| DA2 | E1 D2 | Nyouma Kouyate |
| DA3 | E2 D3, E2 D4 | Haby Traore |
| DA4 | E3 D5, E3 D6 | Ntenin Malle |

The names are hardcoded in `figures/extended.py` (`extended03_new`). The same map, with `dancer_1` … `dancer_4`, is in `djembe-corpus-analysis/clustering_bvh.py`.

## 3. Synchronization, cycles, and modes

The Python package does not sync audio, video, and motion. Draft 54 Methods say the motion-captured dancer slated a clapperboard before and after each take. The times in the `.mat` files are already on one analysis clock.

Cycle bounds are `cycle_start` and `cycle_end` on every row (`io/matlab.py`, `_metadata`). They are the virtual cycles built in the corpus pipeline (`data/virtual_cycles/{file}_C.csv`, documented in `djembe-corpus-analysis/docs/METHODS_RESULTS_KNOWLEDGE.md`). Python does not recompute them from drum onsets.

Phase of an onset inside its cycle is `(time - cycle_start) / (cycle_end - cycle_start)` (`processing/phase.py`, `onset_phases`). Specification 2.1’s linear interpolation between boundaries is the same formula inside a cycle. The Python phase function does not extrapolate before the first or after the last boundary. That extrapolation is required for Fig. 1h–j and is implemented in the candidates tool, not in `mumomet`.

Dance mode on the study mats is the string `group`, `individual`, or `audience` (`README.md`). Specification names are GR, IN, and AU. Audiencing is excluded from the current group+solo figures by the `modes` lists in `figures.toml`.

Song is the exception. `cluster_data_Nori_pitch_smode_cycles_02jul_pitch_env_phase101.mat` labels every row `singing` and has no group, solo, or audiencing label (`README.md`, `figures/context.py`, `voice_periods`).

## 4. Cached inputs the figures actually read

`config.py` `required_inputs` checks five files before any figure is drawn. Fig. 3b opens a sixth file that is not in that list.

| File | What is read | Built from | Used by current figures |
|---|---|---|---|
| `cluster_data_Nori_bvh_all_dmodes_hand_feet_pelvis_with_onsets_05jun.mat` | One row per cycle. Metadata, `L_foot_zPos`, `R_foot_zPos`, `pelvis_zPos`, `left_foot_onsets`, `right_foot_onsets`, `Dun`, `J1`, `J2` | BVH pipeline (filename contains `bvh`) | Phase and IOI figures |
| `cluster_data_bvh_all_body_parts_06jun.mat` | `hand_clap_onsets` plus cycle metadata. About 5 GB. Row alignment with the trajectory file is checked | BVH | Fig. 7a, Fig. 7b. Still required for every `generate` call |
| `cluster_7x3x2_bvh_07jun.mat` | Array `data`, shape cycles × 7 × 3 × 2 × 101 | `cluster_7x3x2_bvh.py` from root-centred BVH CSVs | Fig. 6 body, Fig. 7c body, current Extended Data Fig. 6 |
| `cluster_drum_envelope_08jun.mat` | `envelopes`, six drum labels | `C3_drum_envelop.py` | Fig. 6 and Fig. 7c drum panels |
| `cluster_data_Nori_pitch_smode_cycles_02jul_pitch_env_phase101.mat` | Pitch and envelope, one row per cycle, mode label `singing` | `C2_pitch_v3_nori.py` | Fig. 6 song panel |
| `data/cluster_data_group_with_pelvis_06jun.mat` | `L_traj`, `R_traj`, `pelvis_traj` for one group section | `clustering_old.ipynb` from the MVNX pickle `motion_data["position"]["SEGMENT_PELVIS"]` and the foot z-position logs. Save name `cluster_data_{dance_mode}_with_pelvis_{today}.mat` | Current Fig. 3b only |

`load_presentation_data` (`io/matlab.py`) refuses to continue if the trajectory file and the clap file disagree on `(file_name, dmode_name, dmode_seg_idx, cycle_idx)` or on cycle bounds.

## 5. Body representation (D42)

Three different representations are in use. They must not be collapsed into one.

### 5.1 Periodicity: 7 BVH clusters, not 17 joints and not 14 sensors

`cluster_7x3x2_bvh.py` averages BVH joints, then resamples each cycle to 101 phase points (0 to 1, step 0.01):

| Index | Name in `periodicity.py` | Members |
|---|---|---|
| 0 | CoMass | `center_of_mass`, not an average of the joints |
| 1 | R Leg | RightHip, RightKnee, RightAnkle, RightToe |
| 2 | L Leg | LeftHip, LeftKnee, LeftAnkle, LeftToe |
| 3 | R Arm | RightShoulder, RightElbow, RightWrist |
| 4 | L Arm | LeftShoulder, LeftElbow, LeftWrist |
| 5 | Trunk | Hips, Chest3 |
| 6 | Head | Head |

`body_periodicity` (`processing/periodicity.py`) then:

- z-scores each of the 7 clusters on its own over the dance-mode segment (`matlab_zscore`, sample standard deviation);
- replaces both legs by their mean, both arms by their mean;
- replaces trunk and head by `(2 × trunk + head) / 3`;
- keeps only clusters 1, 3, and 5 (right leg, right arm, trunk) for the curves. After the averaging, “right” holds the two-sided mean.

Axes in that array, from `clustering_bvh.py`: X lateral (index 0), Y vertical (index 1), Z anterior (index 2). Channels: position then velocity. Position is in centimetres on that export. The CSV is `bvh_to_csv_centered/{file}_T_worldpos_rc_both_frame_smooth0.4.csv`. The header of `clustering_bvh.py` says the frame is root-centred and frontal-aligned: Hips X and Hips Z are 0 at t = 0; Hips Y is not centred (about 89 cm). That is one alignment at the start of the file, not a heading that updates with the pelvis.

Joints present in the BVH catalogue but not in the 7 clusters include Chest, Chest2, Chest4, collars, Neck, toe ends, and wrist ends (`clustering_bvh.py`, `BVH_JOINTS`).

### 5.2 Phase and IOI anchors: three vertical series, not a body model

Footfalls and drum onsets come from the Nori BVH cycle file. The trajectories stored beside them are left-foot, right-foot, and pelvis height only. Current Fig. 3b does not use that file. It uses the MVNX group file: pelvis is `SEGMENT_PELVIS` vertical (column 2); the foot traces in that notebook are the left and right foot z-position logs. A later cell of `clustering_old.ipynb` reads `SEGMENT_LEFT_FOOT` and `SEGMENT_RIGHT_FOOT` from the same MVNX pickle.

### 5.3 What the manuscript says

Draft 54 Fig. 1i says 17 joints, including head and shoulders, and vertical velocity. Draft 54 Methods say 14 of 17 sensors, no head and no shoulders, and the paragraph is marked “Check with Sagar”. Specification 2.8 asks which of those the analysis uses, and gives 17 BVH joints as the open default (D42).

The analysis that produced the current periodicity figures uses neither list unchanged. It uses the 7-cluster BVH average above, with the head mixed into the trunk after z-scoring, and with shoulders included because they are inside the arm clusters.

## 6. Anchors, envelopes, and F0

Footfalls. `left_foot_onsets` and `right_foot_onsets` in the Nori BVH mat. For pooled-foot IOIs, `collapse_simultaneous` (`processing/ioi.py`) merges landings closer than 1/24 cycle into one event at their mean time. That is the current “both feet at once count once” rule.

Hand claps. `hand_clap_onsets` in `cluster_data_bvh_all_body_parts_06jun.mat`, loaded only for the audiencing figures.

Drum onsets. `Dun`, `J1`, `J2` in the Nori mat. Colours in `style.py`: J1 `#00446B`, J2 `#0072B2`, Dun `#73B1D5`. Those are the specification’s djembe 1, djembe 2, and dundun. `fig05` stacks them top to bottom as J1, J2, Dun, then pooled feet.

Drum envelopes. `C3_drum_envelop.py` writes six channels, `M-Dun`, `M-Jem-1`, `M-Jem-2`, `P-Dun`, `P-Jem-1`, `P-Jem-2`, each a 10 ms RMS envelope (`ENVELOPE_FRAME_MS = 10`) of `{piece}_{label}.wav`. `context.drum_periods` passes `channel_indices=(0, 1, 2)`, so only the three `M-*` channels enter the KDE. The `P-*` channels are in the file and are not used. The script does not say what M and P stand for. The waveform itself is not stored in this mat. Current `fig03a` is `status = "blocked"` because the piezo waveform source is not in the Python repository (`figures.toml`).

F0. `context.voice_periods` runs `modality_periodicity` on the channels named in `figures.toml`: `Pitch` and `Envelope`. Specification Fig. 4d is the F0 contour only.

## 7. Phase, IOI, periodicity, weighting

### Phase

`gaussian_density` (`processing/density.py`) is a Gaussian kernel. Circular distance is used for phase. Default bandwidth is `phase_bandwidth = 0.01` cycles for drums and feet alike (`figures.toml`). The phase grid used when features are prepared is separate from the KDE bandwidth (`phase.py`, `PRESENTATION_PHASE_GRID`).

### IOI

`compute_iois` places each onset at `cycle_idx + phase` and differences those locations inside a dance-mode segment (`file_name`, `dmode_name`, `dmode_seg_idx`). Inside one cycle this is the interval divided by that cycle’s duration. An interval that crosses a cycle boundary mixes the two cycles’ durations, because each end is normalised by its own cycle. Specification D20’s default is the duration of the cycle in which the interval begins. Those two definitions agree only when the two cycles have the same duration.

Intervals at or below 1/24 cycle are dropped (`ioi_minimum` in `figures.toml`, and `IOICollection.collect`). The KDE bandwidth is `ioi_bandwidth = 0.025`.

Pooled feet are computed again in `pooled_foot_iois`, which merges the feet before the difference. Per-foot intervals remain available from `compute_iois`.

### Periodicity

See `PERIODICITY_AUDIT.md`. Short version: 4-cycle windows, step 1 cycle, on the phase-resampled series (the last of the 101 samples is dropped, so 100 samples per cycle). Each window is mean-centred, linearly detrended, and z-scored. The selected lag is the earliest autocorrelation peak with prominence 0.04 of the curve’s range and a positive height (`select_periods`, method `earliest`). The displayed curve is a Gaussian KDE of those lags, bandwidth 0.025. A second selector, `harmonic`, exists and is not the configured one.

### Weighting and bands

`processing/weighting.py`. Within a piece, events of the takes in that piece are summed, the piece curve is peak-normalised to 1, and the piece curves are averaged. That average is not peak-normalised again. A bootstrap draw resamples whole takes inside each piece, with replacement, and repeats the same steps. Defaults: 1000 draws, seed 0, percentiles 2.5 and 97.5 (`figures.toml`, `kde_bands`). A one-take piece has a zero-width band.

Specification 2.2 writes the point estimate as event weight `1 / (number of pieces × number of events in that piece)`. That is “pool events inside the piece, then average pieces”. The current point estimate does pool events inside the piece, but it peak-normalises each piece curve before the average. Peak-normalising changes the shape of the average relative to averaging the unscaled piece densities. The plots then scale each row to its own maximum, which hides a pure height difference but not a shape difference. This is a real difference to check. It is not a licence to change the estimator before that check is agreed.

The bootstrap unit already matches the D8 default: takes within pieces, 95% interval. Specification ED Fig. 1 asks for 10,000 resamples. The current code has no tempo figure and no 10,000-draw setting.

`extended02` still uses `drum_accumulation = "legacy_last_recording"` (`figures.toml`). The default for other figures is `all_recordings`.

## 8. Current figure generators

`figures/registry.py` `FIGURE_GENERATORS`:

| Id | Function | What it is in the old numbering |
|---|---|---|
| `fig03a` | not generated | Piezo waveforms. Blocked |
| `fig03b` | `fig03.fig03b` | One group trajectory, `BKO_E1_D2_04_Maraka`, MVNX pelvis file |
| `fig03c` | `fig03.fig03c` | Raster, same recording, group |
| `fig03d` | `fig03.fig03d` | Maraka, stacked, all modes of each take |
| `fig04a`–`fig04e` | `fig04.py` | Phase: all GR+IN; group; solo; by piece; by dancer |
| `fig05` | `fig05.py` | IOI, drums separate, feet pooled, GR+IN |
| `fig06` | `fig06.py` | Periodicity, drums + body + pitch-and-envelope, GR+IN for drums and body |
| `fig07a`–`fig07c` | `fig07.py` | Audiencing phase, IOI, and periodicity |
| `extended01` | `extended.py` | Phase, weighted solid and unweighted dashed |
| `extended02` | | Phase by piece, legacy drum accumulation |
| `extended03` | | Wasulunka group, by dancer |
| `extended03-new` | | GR+IN by dancer |
| `extended04` | | IOI by piece |
| `extended05` | | Foot IOI, both / right / left |
| `extended06` | | Body periodicity by axis, channel, and region |

`FigureContext` caches the loaded mats and the IOI and periodicity results on the instance, so one process does not recompute them per figure. Separate `generate` processes do.

There is no Excel source-data export. `plotting/export.py` writes PNG (300 dpi), PDF, and SVG, plus `manifest.json`.

## 9. Duplicated logic, hardcoded choices, temporary scripts

- Phase densities are built both in `figures/common.py` and as summed kernels in `weighting.py`. The weighting path is what the equal-piece figures use.
- Foot IOIs exist twice: per foot in `compute_iois`, and pooled in `pooled_foot_iois`.
- `select_periods` has `earliest` and `harmonic`. Only `earliest` is configured.
- The representative recording is hardcoded as `BKO_E1_D2_04_Maraka` in `figures.toml` `[fig03b]` and `[fig03c]`. Specification D32 replaces that choice and it is not decided.
- `python/scratch/` holds per-take and with/without-head periodicity plots. They call the published functions or a local copy of the symmetriser. They are not registered figures.
- The candidates v3 package (`mumomet_data.py` docstring) says its analysis helpers follow an earlier draft and have not been validated against this pipeline. Its plotting of Fig. 1i is a layout reference. Its curves in the demo PDF are synthetic.

## 10. What this audit did not do

- Did not open the `.mat` files or count the 33 takes.
- Did not re-read every MATLAB `.m` file. The Python package is documented as the redraw of those figures, and the corpus scripts above are the builders of the mats.
- Did not run the candidates tool. The inputs it expects are not yet exported from the mats. See the restructuring plan.
