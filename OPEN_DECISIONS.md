# Open decisions

Defaults are the ones in specification v5 section 7. Rainer’s email of 18 December 2026 says to work with those defaults. Items he asked not to build yet are marked “do not implement”.

## Do not implement yet

| ID | Question | What to do now |
|---|---|---|
| D43 | Ego-centred motion and a stricter first autocorrelation peak | Hold the final Fig. 4b, Fig. 4c, and ED Fig. 7. The 16 Dec note’s thresholds (prominence 0.1, relative height 0.5) are candidates, not the method. `egocentric_periodicity.py` and `test_sim.py` are not in the materials folder |
| D47 | How the 12 pulse-bin borders are set inside each piece | Do not build the binning. ED Figs 3 and 4 percentages are the mock area rule in spec 2.10, labelled mock. Suku and Manjanin mock bins are known to be wrong for those pieces |
| D42 | 17 BVH joints or 14 sensors | Report the 7-cluster BVH average the periodicity actually uses (`CODEBASE_AUDIT.md` section 5). Do not switch the estimator to 17 joints because that is the written default |

## Provisional defaults to use when a figure is drawn

| ID | Default | Current code | Note |
|---|---|---|---|
| D8 | Resample takes within pieces; 95% interval | 1000 draws, seed 0, percentiles 2.5 and 97.5 in `weighting.py` | ED Fig. 1 specifies 10,000 for its own band |
| D19 | Gaussian, SD 0.012 cycles (drums) and 0.016 (feet) | `phase_bandwidth = 0.01` for both | Leave 0.01 until Nori and you decide. Fig. 2a, 2b, and 2c must share whatever value is used. Period and IOI bandwidth in the code is 0.025; the spec does not give a replacement number |
| D20 | IOI and period divided by the cycle in which the interval begins | IOI differences use `cycle_idx + phase`, so a cross-cycle gap mixes two durations. Period lags are on phase-resampled samples, 100 per cycle | Leave the code until Nori confirms |
| D25 | Fig. 2b draws the first 8 cycles of each Maraka take; the density uses all cycles | `fig03d` draws the cycles it has and does not cap at 8 | Use 8 when Fig. 2b is drawn |
| D16 | ED Figs 3 and 4: each row scaled to its own maximum | Current phase panels already scale per row | Use it |
| D17 | Bands on ED Figs 3 and 4 | Bands exist on the equal-piece figures | Use them |
| D34 | Small pieces (Manjanin 5, Wasulunka 6, Maraka 8): still a band, not thin take lines | No thin-take layer | Use the band |
| D33 | ED Fig. 5 axis 0–1.3 | `fig05` grid runs to 4 | Clip the new ED Fig. 5 |
| D36 | ED Fig. 2 dashed line in the dark stream shade | `extended01` purpose string says a dashed black line | Use the dark shade in the new figure. Draft 54 still says “Dashed black lines” |
| D3 | No y numbers on phase plots | Current figures vary | Follow the spec |
| D28 | Do not mark density 1 | Not marked | Leave unmarked |
| D40 | Fig. 2d does not show footfall IOIs past 1.3 cycles; a caption note if more than 0.5% of the density is past the axis | Not computed | Compute the share when Fig. 2d is drawn |
| D35 | Embed Fig. 1 photos | Assets are in the package | Embed |

## Waiting on Rainer

| ID | Waiting for | Blocks |
|---|---|---|
| D32 | Choice of `BKO_E1_D1_01_Suku` or `BKO_E1_D1_02_Maraka`, and the first of the two cycles. He needs the real candidate plots. The synthetic index is not that list. Videos may still change the choice; he asked for the switch to be one setting | Final Fig. 1h–j, Fig. 2a, the Fig. 4a example, and the preferred Fig. 4d excerpt |
| D44 | Fig. 4b sticks: Fig. 1h beats 1–4 once they exist. Until then, `sticks_E2D3_14.json` | Only the example, not the KDE |
| D45 | Which two GR cycles have clear vocals | Fig. 4d example. The KDE also needs a GR label the song mat does not have |
| D37 | Three audiencing frames, one step and one clap | Fig. 4c example |

## Missing files

| Item | Why it matters |
|---|---|
| Draft 55 | Spec section 8 describes caption edits that are not all in Draft 54. Draft 54 Fig. 1i still says vertical velocity and 17 joints. Draft 54 Fig. 3 still says drums across all modes, and also says the first two rows repeat Fig. 2. Draft 54 Fig. 4d still includes the envelope. The email and spec v5 override those sentences |
| Piezo waveforms | Fig. 1j and the Fig. 4a example. `fig03a` is already marked blocked. `C3_drum_envelop.py` reads wavs under `Data/DD_MultiM_Proc/AudioVideo_proc` and stores envelopes only |
| 17-joint series inside the study mats | Fig. 1i cannot be drawn from `cluster_7x3x2_bvh_07jun.mat`. The joints are in `djembe-corpus-analysis/bvh_to_csv_centered/` |
| `egocentric_periodicity.py`, `test_sim.py` | Cited in the 16 Dec note. Not in the docx and not in `new-figure-materials` |
| Fig. 1h stills and sticks, Fig. 4c frames | Listed as “to come” in `MuMoMet_materials_from_Rainer.md` |
| Confirmation that analysis time equals Vegas time on the two candidate takes | Frame numbers at 25 fps are only as good as that clock |

## Questions for Rainer and Nori

1. D42. The periodicity figures were not built from 17 joints or from 14 sensors. They use seven BVH clusters (centre of mass, both legs, both arms, Hips+Chest3, head). Legs are averaged, arms are averaged, and the plotted trunk is `(2 × trunk + head) / 3` after each cluster is z-scored. Should the Methods and the Fig. 1 captions describe that, or a different set you want for the revision?
2. D19. Phase bandwidth in the current figures is 0.01 cycle for drums and feet. The spec placeholder is 0.012 and 0.016. Which pair should the revision use?
3. D20. Cross-cycle IOIs are not divided only by the cycle in which they start. Is the current definition the one to keep?
4. Weighting. The current piece curve is peak-normalised before the four pieces are averaged. Spec 2.2’s weight formula does not include that peak step. The plots rescale each row afterwards, so the difference is in shape, not in a label. Which one is the estimate of record?
5. Drum envelopes. The mat has `M-Dun`, `M-Jem-1`, `M-Jem-2`, `P-Dun`, `P-Jem-1`, `P-Jem-2`. The current KDE uses the first three only. The script does not define M and P. Which three, or which six, does Fig. 4a pool?
6. Song. Closed: the pitch file is already the group-dance song, so Fig. 4d uses it as stored and keeps the Pitch channel only.
7. D43, for later. Answers to the 16 Dec questions are in `PERIODICITY_AUDIT.md`. The peak table, the ego-centric sanity checks, and the before/after ED Fig. 7 wait until you ask for that work.
