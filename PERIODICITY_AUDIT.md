# Periodicity audit

Answers to section 2 of Rainer’s note of 16 December 2026, “Periodicity analysis: travel in the horizontal signals, and a rule for the first peak”.

The publication function is `body_periodicity` and `modality_periodicity` in `MatlabMyMoMet/python/src/mumomet/processing/periodicity.py`. The configured selector is `period_selector = "earliest"` in `config/figures.toml`. This note does not replace that function. D43 and the 18 December email say to hold the final rerun of Fig. 4b, Fig. 4c, and ED Fig. 7.

The attached sketch `egocentric_periodicity.py` and `test_sim.py` are not in the docx and not in `new-figure-materials`. The description in the note is what this audit compared against.

## 1. Which columns are read?

Not the MVNX “Segment Position” / “Segment Velocity” columns.

`FigureContext.body` loads `djembe-study-data-JUNE-2026/cluster_7x3x2_bvh_07jun.mat`, field `data` (`config.py`, `context.py`). That array is built by `djembe-corpus-analysis/cluster_7x3x2_bvh.py` from the dict produced by `clustering_bvh.py`.

The CSV behind that dict is named in `clustering_bvh.py`:

`bvh_to_csv_centered/{file_name}_T_worldpos_rc_both_frame_smooth0.4.csv`

The header of that file’s reader says the coordinates are BVH root-centred and frontal-aligned:

- X, index 0, mediolateral. Hips X is 0 at t = 0.
- Y, index 1, vertical. Not centred. Hips Y is about 89 cm.
- Z, index 2, anterior. Hips Z is 0 at t = 0.

`periodicity.py` names those axes `lateral`, `vertical`, `anterior` (`BODY_AXIS_NAMES`). Channels are position then velocity. Velocity in `clustering_bvh.py` `compute_kinematics` is `np.gradient` of position against the CSV time column, not a separate MVN velocity export.

Position and velocity are averaged across the joints of a cluster, then linearly resampled to 101 phase points per cycle (`cluster_7x3x2_bvh.py`). The periodicity code drops the last sample (`values[..., :-1]`), so each cycle contributes 100 samples.

This root-centring is one subtraction at the start of the file. It is not the running pelvis-heading frame in section 3 of the note. Nothing in `periodicity.py` reads a quaternion or rotates a sample into the current heading.

## 2. Is anything detrended?

Yes, and it is applied to position and velocity the same way.

For each dance-mode segment, each cluster is z-scored over the whole segment (`matlab_zscore`: subtract the mean, divide by the sample standard deviation). After the leg, arm, and trunk/head mixing, each 4-cycle window goes through `autocorrelation_coeff`:

- subtract the window mean;
- `scipy.signal.detrend(..., type="linear")`;
- divide by the sample standard deviation of that residual;
- correlate.

There is no high-pass filter and no running mean over two cycles.

The segment z-score happens before `_symmetrize_standardized`. The trunk/head mix is `(2 × z(trunk) + z(head)) / 3`, not the z-score of an already mixed signal.

## 3. How are anteroposterior and mediolateral defined?

They are the file axes above: lateral = X, anterior = Z, vertical = Y, as named in `clustering_bvh.py` and `BODY_AXIS_NAMES`.

The code does not record which way the suit was facing at calibration, or whether that heading pointed at the drummers. The comment “frontal-aligned” describes the BVH export (Hips X and Z zero at the first sample). It does not document a per-frame heading.

## 4. How do the stick-figure videos face the dancer forward?

Not by a step the periodicity code can call.

The figure package does not draw those videos. They are built under `djembe-corpus-analysis` (`utils_composite_video/`, `A8_composite_video_*.ipynb`). A search of `utils_composite_video` for heading, quaternion, facing, and yaw did not find a rotation. The skeleton those videos plot is the same root-centred BVH, which the export comment already describes as frontal-aligned at t = 0. If the dancer turns later in the take, that single alignment does not turn with them.

There is no function in `periodicity.py` that reuses a video rotation, because that rotation is not in this path.

## 5. Autocorrelation settings

| Question | What the code does |
|---|---|
| Whole segment or windows? | Windows. `_window_periods` steps one cycle at a time and cuts 4 cycles (`samples_per_cycle * 4`). The segment is one `(file_name, dmode_name, dmode_seg_idx)` from `Metadata.segment_keys`. A segment with fewer than 4 cycles is skipped |
| Normalisation | `scipy.signal.correlate` in `full` mode, divided by the dot product of the window with itself, so lag 0 starts at 1. If any later value is larger, the whole curve, including lag 0, is divided by that maximum. The curve used for peak picking is therefore scaled to a maximum of 1, and lag 0 can be below 1. This is not the “1 at lag zero, and leave it there” normalisation in section 4 of the note |
| Biased or unbiased | The divisor is the energy of the whole window, not `N − lag`. It is the biased form |
| Maximum lag | The lag grid is the length of the 4-cycle window, so lags run from 0 to 4 cycles. `plot_period_curve` displays 0 to 4. Specification ED Fig. 7 displays 0 to 2.25; that limit is not what the autocorrelation computes |
| Seconds or phase? | Phase. The series was resampled to a 0–1 grid before it was concatenated. A lag of 0.25 is a quarter of a cycle on that grid, not 0.25 seconds and not “seconds divided by the local cycle” |
| Pelvis and T8 | Averaged first. Cluster index 5 is the mean of Hips and Chest3 (`cluster_7x3x2_bvh.py`, key `body`). They are not autocorrelated separately. Head is a separate cluster, then mixed in after the z-score. The plotted trunk label is that mixture. Centre of mass is cluster 0 and is not one of the plotted indices `(1, 3, 5)` |
| No peak | `select_periods` leaves `NaN`. `_finalize` drops non-finite values, so that window is absent from the KDE. Nothing counts how many windows were dropped |

Prominence for `earliest` is `0.04 * peak-to-peak` of the window’s autocorrelation. Peaks must have lag greater than 0 and height greater than 0. The selected period is the smallest such lag (`np.min(peak_lags)`). There is no relative-height test against the tallest peak. The `harmonic` selector in the same function is not the one `figures.toml` selects.

The KDE of those selected lags uses `period_bandwidth = 0.025`.

## 6. Why can mediolateral position still show a peak if a cycle contains a large displacement?

Two operations remove a slow ramp before the peak is chosen.

The horizontal axes are zeroed only at t = 0, so a path around the circle remains in the file after that instant. Inside each 4-cycle window, `autocorrelation_coeff` subtracts a straight line (`signal.detrend`). A steady walk across four cycles is largely that line. What remains, and what can produce a peak at 1/2, 1, or 2 cycles, is the variation around the line. The same detrend runs on velocity.

Group-dance rows are not dropped. `extended06` calls `body_periods_for` with `modes = ["group", "individual"]` (`figures.toml`). Both sets of windows enter the KDE if they have at least four cycles.

This does not measure how many metres of travel are in the file. It says why a short-lag peak can exist after the preprocessing the figure uses. The running two-cycle mean and the pelvis-heading rotation in section 3 of the note are not in this path.

## 7. What the note asks for next, and what is not done

Not done, and not to be done until you and Nori agree the rule:

- A table of every autocorrelation peak, with lag, height, and prominence, for take × mode × cluster × axis × position/velocity.
- The same table after the proposed ego-centric transform.
- The sanity checks in section 3 (AP velocity mean before the last subtraction; ML position range after it; heading resultant length).
- Counts of windows left with no qualifying peak.
- The sensitivity grid: prominence 0.05, 0.1, 0.2 and relative height 0.3, 0.5, 0.7.
- A before/after ED Fig. 7, and the horizontal panels of Fig. 4 if those panels pool the axes.
- The optional 6–7 Hz spectrum, the footfall-triggered trunk average, and pelvis versus T8 separately. The publication trunk cannot answer the last of these, because Hips and Chest3 are averaged before the autocorrelation.

The ~150 ms ripple is a finding about trunk mediolateral velocity under the current `earliest` rule. Changing the rule, or removing travel with a new transform, waits on D43.
