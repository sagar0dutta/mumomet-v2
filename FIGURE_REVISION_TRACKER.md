# Figure revision tracker

Maps specification v5 (17 Dec 2026) and Rainer’s email (18 Dec 2026) onto the current Python generators in `MatlabMyMoMet/python`. Mock-ups in the v5 package are layout references only.

Old ids are the keys in `figures/registry.py`. New ids are the manuscript’s.

Decision numbers are specification section 7. “Confirmed” means the email or the specification marks it agreed. “Provisional” means a D-number default that the email says to use until it is decided.

## Shared rules that cut across figures

| Rule | Status | Current code | Required change |
|---|---|---|---|
| Same cycle bounds everywhere | Confirmed, spec 2.1 | `cycle_start`, `cycle_end` on the mats | Reuse. Add the before/after extrapolation only for Fig. 1h–j |
| Pieces equal; events pooled inside a piece | Confirmed, spec 2.2 | `weighting.py` pools events, then peak-normalises each piece curve, then averages | Compare the peak-normalised piece average with the spec’s `1/(n_pieces × n_events)` weight before changing it. Do not switch silently |
| Drums pooled; feet pooled; simultaneous landings once | Confirmed, spec 2.3 | `ROW_INSTRUMENTS` and `pooled_foot_iois` | Reuse for the pooled rows. Keep per-drum and per-foot paths for ED Figs 5 and 6 |
| Drum onsets from the same spans as the footfalls | Confirmed for Figs 2 and 3 tiers 1–2 | GR+IN figures already filter `modes` | Fig. 4a is the exception: drums, all modes |
| IOI relative to the cycle where the interval starts | Provisional, D20 | Cross-cycle intervals mix both durations (`ioi.py`, `compute_iois`) | Open. Do not change until Nori confirms D20 |
| Phase KDE | Provisional, D19 | Gaussian, SD 0.01 for both streams | Spec placeholder is 0.012 drums and 0.016 feet. Keep 0.01 until D19 is decided, and use one setting for Fig. 2a, 2b, and 2c |
| 95% band, resample takes within pieces | Provisional, D8 | 1000 draws, seed 0, percentiles 2.5 and 97.5 | Keep. ED Fig. 1’s 10,000 is specified only for that figure |
| Periodicity peak rule and ego frame | Open, D43. Email: hold the final rerun | `earliest` on root-centred BVH clusters | Do not replace. Do not redraw final Fig. 4b, 4c, or ED Fig. 7 |
| Pulse bins | Open, D47. Email: do not build them | Not implemented | Mock percentages only, on ED Figs 3 and 4 and the ED Fig. 2 note, labelled mock |
| Body joints | Open, D42 | 7 BVH clusters, head mixed into trunk | Do not switch the periodicity representation to 17 joints |

Style (sizes, Arial, hex colours, no transparency, mm layout, icons, Excel) is all new relative to `style.py` and `export.py`. Current colours for J1, J2, and Dun already match the spec hex values. Figure sizes are in inches (`DOUBLE_COLUMN_IN` and similar), not the spec’s millimetre pages.

## Fig. 1 — 180 × 199 mm

### 1a–g Maps and photos

- Content: Africa, Mali, two celebration photos, studio, drum and microphone, discussion. Spec 4.1 and `MuMoMet_materials_from_Rainer.md`.
- Reuse: none. No photo layout exists in `mumomet`.
- Assets: present in `materials/fig01_photos/`. Crops and anchors are in that list.
- Change: new layout only.
- Decisions: D35, embed the photos (default).
- Readiness: assets present. Layout not started.

### 1h Video stills and stick figures

- Content: eight beat onsets of two consecutive GR cycles. Beat lines only. Spec 4.1 and 3.12.
- Reuse: none for the drawing. Cycle bounds and the eight times come from the same `cycle_start` / `cycle_end` as the rest of the paper.
- Assets: not in the package. Rainer sends the stills and the stick JSON after D32.
- Blocked by D32 and by those files.
- Readiness: blocked.

### 1i Vertical position by region

- Content: five rows, vertical position, each joint minus its own mean over the two cycles, region scaling, footfall ticks. Spec 4.1. Email: position, not velocity.
- Reuse: cycle bounds, GR filter, and footfall times from the Nori BVH mat. The candidates v3 script (`make_fig01i_candidates.py`) already draws this panel, including the trunk mean `(2 × mean(Hips, T8) + Head) / 3`.
- Do not reuse: `cluster_7x3x2_bvh_07jun.mat`. That file has already averaged the joints. Fig. 1i needs the separate joints. Do not reuse current `fig03b` (MVNX pelvis and feet, one different recording, velocity-style normalisation in that figure).
- Source for the joints: `djembe-corpus-analysis/bvh_to_csv_centered/{take}_T_worldpos_rc_both_frame_smooth0.4.csv`. Vertical is Y, not Z (`clustering_bvh.py`). Chest3 is the joint the cluster code treats as T8.
- Footfalls: `left_foot_onsets` and `right_foot_onsets` in the Nori mat. A both-feet landing is a tick on both leg rows (spec 4.1).
- Decisions: D32 (take and cycles), D42 (17 or 14 dots on the later stick figures; the candidate plots follow the 17-joint columns the v3 script expects).
- Readiness: the candidate generation is the first implementation task. Final Fig. 1i waits for D32. Vertical position does not wait for D43.

### 1j Drum waveforms

- Content: piezo min/max envelope of djembe 1, djembe 2, and dundun, plus onset ticks, over the same two cycles.
- Reuse: onset times `J1`, `J2`, `Dun`.
- Missing: the waveform. `fig03a` is blocked for this reason. The envelope mat stores 10 ms RMS envelopes resampled to the phase grid, not the piezo waveform.
- Readiness: blocked on the audio files (`C3_drum_envelop.py` points at `Data/DD_MultiM_Proc/AudioVideo_proc`).

## Fig. 2 — 180 × 110 mm

### 2a Raster, one take, GR

- Content: the Fig. 1 take, group dance only, drums in three colour blocks, both feet in one row, densities from all cycles of that section. Unweighted. Same KDE as Fig. 2c.
- Reuse: `fig03c` (`fig03._raster`) is the same kind of plot.
- Change: recording comes from D32, not `BKO_E1_D2_04_Maraka`. Layout, dot sizes, and colours follow spec 4.2. Drum blocks are djembe 1, djembe 2, dundun (`J1`, `J2`, `Dun`).
- Readiness: logic reusable. Selection blocked by D32. Plotting is new.

### 2b Raster, eight Maraka takes, GR+IN

- Content: all 8 Maraka takes. Email: not GR only. Show 8 cycles per take (D25 default); densities use all cycles.
- Reuse: `fig03d` stacks Maraka, but `figures.toml` `[fig03d]` does not restrict the mode, and the current figure is the old all-mode stack.
- Change: filter to `group` and `individual`. Cap the drawn cycles at 8. Keep every cycle in the density.
- Readiness: selection is confirmed (all Maraka, GR+IN). Plotting is new. D25 is a provisional default.

### 2c Phase, 33 takes, GR+IN, pieces equal

- Content: drums pooled, feet pooled, drums from the GR+IN spans.
- Reuse: `fig04a` and `weighted_phase_bands`. This is the numerical source for Fig. 3 tiers 1–2.
- Change: bandwidth only if D19 moves off 0.01. Layout, wrap-around margins (−1/12 to 13/12), faded copies, and no y numbers (D3 default) are new. Report n for the caption.
- Readiness: analysis reusable under the current estimator. Style is new.

### 2d IOI, 33 takes, GR+IN, pieces equal

- Content: old Fig. 5 with the three drums pooled into one row. Feet already pooled.
- Reuse: `fig05` drum rows and `pooled_foot_iois`. Pool J1, J2, and Dun after within-drum intervals (spec 2.3). The current `fig05` draws them separately, which is what ED Fig. 5 still needs.
- Change: one drum row. Axis 0–1.3, markers up to 1 cycle. Report the share of the density past 1.3 (D40).
- Readiness: pooling is a small change to an existing IOI. Cross-cycle definition stays as implemented until D20.

## Fig. 3 — 180 × 100 mm

Two panels, four tiers, no letters on the tiers. Email correction: tiers 1–2 are GR+IN and must match Fig. 2c and 2d. Tiers 3–4 are AU. Draft 54’s Fig. 3 caption still says drums “all modes”; the email and spec 4.3 replace that sentence.

### 3a Phase

| Tier | Mode | Reuse |
|---|---|---|
| Drums | GR+IN | Exact curve and band from Fig. 2c. Check: max absolute difference below 1% of the maximum (spec 4.3) |
| Footfalls, dancing | GR+IN | Exact curve and band from Fig. 2c |
| Footfalls, audiencing | AU | `fig07a` dance row, but that figure’s drum row is audience-only and must not be copied into tier 1 |
| Claps, audiencing | AU | `fig07a` clapping row, `hand_clap_onsets` |

### 3b IOI

Same split. Tiers 1–2 copy Fig. 2d. Tiers 3–4 come from the audiencing IOIs in `fig07b`. Axis 0–2.25, markers up to 2.

- Readiness: tier logic is a reassembly of `fig04a`, `fig05`, and `fig07a`/`fig07b`. The identity check is mandatory. Style, icons, and two-line labels are new.

## Fig. 4 — 180 × 104 mm

### 4a Drum-envelope periodicity, all modes

- Content: three drums pooled, GR+IN+AU. Example: one of the two Fig. 1 cycles, waveform plus the analysis envelope.
- Reuse: `modality_periodicity` and `cluster_drum_envelope_08jun.mat`.
- Change: `context.drum_periods_for` is called with `("group", "individual")` from `fig06`. Fig. 4a needs all three modes. Current call uses channels 0–2 (`M-*`) only. Whether `P-*` belongs in the pool is not stated in `C3_drum_envelop.py`. The example waveform is the same missing audio as Fig. 1j.
- D43: the email and the note say the new peak rule should eventually apply to drum audio too, and the final rerun of 4b and 4c waits. Fig. 4a is not in the “hold” list in D43. The note still says not to rerun figures until the rule is agreed with Nori. Treat 4a’s final KDE as held with the others. The example waveform does not depend on the peak rule.
- Readiness: mode list is a one-argument change. Final curve held for D43. Example blocked on audio and on D32.

### 4b Body periodicity, GR+IN, all regions, axes, and both channels pooled

- Content: one KDE. Example: four monochrome stick figures, beats 1–4 of the first Fig. 1 cycle.
- Reuse: `body_periodicity` with modes `group` and `individual`. `fig06` already pools every series in `PeriodicityResult` through `pooled_density` (`common.plot_period_curve`).
- Change: none to the estimator until D43. Example uses `materials/fig04b_sticks/sticks_E2D3_14.json` until D44’s Fig. 1h sticks exist. Draw style “mono”, orange, no joint dots (spec 3.12).
- Readiness: curve exists. Final export held (D43). Stand-in sticks are in the package.

### 4c Body periodicity, AU, same pooling

- Reuse: `fig07c` body panel (`body_periods_for(("audience",))`).
- Example frames: not in the package (D37).
- Readiness: curve exists. Final export held (D43). Example blocked.

### 4d Song F0, GR only

- Content: F0 contour only, for the KDE and for the example. Email: no waveform and no envelope. Two GR cycles with clear vocals, preferably the Fig. 1 take (D45).
- Reuse: the pitch channel of the song mat, via `modality_periodicity` with `channel_indices` limited to Pitch.
- The pitch file is already the group-dance song, so the KDE uses that series and the Pitch channel only. The example still needs a voiced stretch chosen by ear (D45).
- Readiness: blocked on a GR tag for the sung cycles, and on D45. Do not invent the tag from filenames.

## ED Fig. 1 — tempo, 120 × 75 mm

- Content: spec 4.5. `T = 240 / cycle duration` at the cycle midpoint, as percent of the curated take. Thin line: centred 5-cycle mean. Thick line: unsmoothed values on a 0.5% grid, takes equal. Optional band: 10,000 resamples of takes within pieces.
- Reuse: `cycle_start` and `cycle_end` only. No current figure computes tempo. Corpus folder `djembe-corpus-analysis/tempo_over_time/` is a separate scratch area and was not taken as the implementation.
- Spike check (ratio to a 9-cycle running median) is new and must list cycles, not delete them.
- Readiness: not started. Inputs exist. Band draw count differs from the 1000 used elsewhere; use 10,000 only here, as written.

## ED Fig. 2 — weighting comparison, 120 × 55 mm

- Content: GR+IN phase, drums and feet. Solid weighted with band. Dashed unweighted, no band. Same y scale for both curves in a row.
- Reuse: `extended01`. Its purpose string says the dashed line is black. Spec D36 default is the dark stream shade (`shade(colour, 0.6)`), and the caption will be changed.
- Beat-bin shares in the caption are mock until D47 (spec 2.10).
- Readiness: curves reusable. Dash colour and mock percentages are the changes.

## ED Fig. 3 — by piece and mode, 180 × 190 mm

- Grid: Suku, Manjanin, Maraka, Wasulunka × GR and IN. Events pooled across the takes of that piece. No equal-piece weight inside a panel.
- Reuse: `fig04d` / `extended02` are GR+IN combined, and `extended02` uses the legacy drum accumulation. Neither is this grid.
- Bands: D17 and D34 defaults say draw the band even when the piece has 5, 6, or 8 takes.
- Percentages: mock, from the area of the plotted density within ±1/24 cycle of the four beats (spec 2.10). Label them mock in the source file.
- Readiness: same phase function, new facets. Percentages are a labelled mock, not the pulse-bin method.

## ED Fig. 4 — by dancer and mode, 180 × 190 mm

- Rows: Oumou Mariko, Nyouma Kouyate, Haby Traore, Ntenin Malle. Columns GR and IN. Pieces equal. Nyouma has no Manjanin (`figures.toml` `[extended03-new]`).
- Reuse: `extended03_new` is GR+IN in one column. `extended03` is Wasulunka group only.
- Percentages: mock, then later the per-piece share averaged across that dancer’s pieces (spec 4.7). Not implemented.
- Readiness: dancer map exists. Column split and mock percentages are new.

## ED Fig. 5 — IOI by drum and piece, 180 × 124 mm

- Four pieces. Rows: djembe 1, djembe 2, dundun, footfalls. GR+IN. Events pooled across the takes of the piece. Axis 0–1.3 (D33 default).
- Reuse: `extended04` and `fig05`. `extended04`’s purpose string says MATLAB still differences each foot separately; the Python pooled-foot path is the one that matches the spec.
- Readiness: closest existing figure. Axis limit and layout change. D33 is provisional.

## ED Fig. 6 — foot IOI, steps and strides, 120 × 66 mm

- Rows: both feet `#D55E00`, right `#E8A673`, left `#803800`. GR+IN, pieces equal. Both-feet row uses the simultaneous-landing rule. Per-foot rows are strides.
- Reuse: `extended05`, which is this stack (drums already removed).
- Readiness: analysis reusable. Style moves to the spec colours and the 0–2.25 axis. Current `style.py` marker colours need a check against these hex values before the new stylesheet is written.

## ED Fig. 7 — kinematic periodicity, 180 × 112 mm

- 2 × 3: velocity above position; columns vertical, anteroposterior, mediolateral. Rows trunk, arms, legs. GR+IN, pieces equal, sides averaged.
- Reuse: `extended06`. Same modes, same three axes, velocity above position. Cluster names in the current figure are “R Leg” and “R Arm” after the two-sided average, and “Trunk” after the head mix.
- Change: none until D43. Spec row colours: trunk `#2E6B3A`, arms `#B69725`, legs `#D55E00`. Axis 0–2.25. Marker labels only on the top row and only at 1/4, 1/2, 1, and 2.
- Readiness: curve exists. Final export held.

## External assets

| Asset | Status |
|---|---|
| Fig. 1a–g photos and maps | In the v5 package |
| Stream icons | In the v5 package |
| Fig. 4b stand-in sticks | `materials/fig04b_sticks/sticks_E2D3_14.json` |
| Fig. 1h stills and sticks | After D32 |
| Fig. 4c audiencing frames | D37, not in the package |
| Piezo waveforms for Fig. 1j and Fig. 4a | Not in the Python inputs |
| 17-joint vertical position | Not in the study mats. In the root-centred BVH CSVs |
| `egocentric_periodicity.py`, `test_sim.py` | Named in the 16 Dec note. Not inside the docx and not in the materials folder |

## Caption counts

Every final figure needs the n values the captions mark with `#`: cycles, onsets, footfalls, IOIs, or periodicity estimates, per row. The current generators do not write those counts. The new export should write them next to the curves.
