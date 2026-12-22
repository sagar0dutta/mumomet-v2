# MuMoMet figures: specification v5.2 (code-free)

For Sagar, from Rainer. v5 of 17 December 2026, updated to v5.1 on 18 December 2026 after your V2 figures (changes listed in 0.5), and to v5.2 on 20 December 2026 for the binning (binning rules v2; changes listed in 0.6).

This document describes what each figure must show and how it must look, in words and numbers, so that you can build all figures in your own analysis and plotting pipeline. It replaces the earlier specifications (v3.2, v4, v4.1, v4.2) and the scattered notes in the earlier handovers. It does not assume any of my code.

Main figures: Figs 1 to 4. Extended Data (ED): ED Figs 1 to 7. Captions: Draft 55.

---

## 0. How to use this document

### 0.1 What takes precedence

1. Journal rules (section 3.1).
2. This specification.
3. The Draft 55 captions; for the binning (2.10, 4.7), the Methods and the ED Fig. 3 and 4 captions of `manuscript/binning_v2/MuMoMet-Draft-59_binning-v2.docx`, and the note `MuMoMet_binning_rules_v2.md` in the same folder. Where this document differs from a caption, this document is newer, and I will change the caption (section 8 lists these cases).
4. The mock-ups (folder `mockups/`). They show layout only. They were built from synthetic or traced data, so none of their curves are results. If a mock-up and this document disagree, this document wins. The mock-ups were not updated for v5.1; the Fig. 1 mock-up still shows the old heights of the tiers and rows and the leg means, and the Fig. 2 mock-up still shows 8 cycles per take in b. For ED Figs 3 and 4, the binning v2 mock-ups (`manuscript/binning_v2/MOCKUP_edf03_binning_v2.pdf`, `MOCKUP_edf04_binning_v2.pdf`, 20 December) replace the v6 ones.

### 0.2 Tags

- [Journal]: Nature Human Behaviour rule.
- [Agreed]: decided between us.
- [Open]: not yet decided. Each open item has a default, which you can use until it is decided. Section 7 lists them all with numbers (D…).
- [Changed, 18 Dec]: new or changed in v5.1 (list in 0.5).
- [Changed, 20 Dec]: new or changed in v5.2 (list in 0.6).

### 0.3 Units and coordinates

Positions are given as (x, y, w, h) in mm, measured from the top-left corner of the figure, as in Illustrator. Font sizes and line widths are in pt at final print size (1 pt = 0.3528 mm).

### 0.4 Terms

| Term | Meaning |
|---|---|
| Takes | The 33 curated takes of the four pieces: Suku 14, Manjanin 5, Maraka 8, Wasulunka 6 (Table 1) |
| GR | Group dance: the first, slower section, all dancers dance together |
| IN | The motion-captured dancer's own solo turns in the second section |
| AU | Audiencing: the motion-captured dancer grooves along with the other dancers' solo turns (stepping and clapping), in the second section |
| GR+IN | "Dancing": group dance and own solo turns combined |
| All modes | GR + IN + AU |
| Cycle | One metric cycle of 12 pulses, four beats. Cycle boundaries are the paper's boundaries from the drum onsets |
| Phase | Position in the cycle, 0 to 1 (beat 1 = 0, beat 2 = 0.25, beat 3 = 0.5, beat 4 = 0.75) |
| Streams | Drums (djembe 1, djembe 2, dundun), footfalls, claps, body (motion capture), song |

### 0.5 Changes in v5.1 (18 December)

- Fig. 1 (4.1): more height for 1i and 1j (rows 6.4 and 7.4 mm instead of 5.6 and 6.4 mm). The space comes from the photo tiers, the h rows (20 mm instead of 21) and two gaps. The figure stays 180 × 199 mm.
- Fig. 1i (4.1): the leg rows have no region mean. Instead, the joint used for the footfall detection is drawn like a mean (1.0 pt, full leg colour), so that each tick can be checked against its own line. Trunk and arm rows keep their means.
- Fig. 1j (4.1): each drum is scaled to a robust peak, and the few loudest strokes clip.
- Fig. 2a, b (4.2): D25 decided: b shows all cycles of each take (group dance and own solo turns), and the densities use the same cycles. Smaller dots in b: 0.4 pt for drums, 0.54 pt for footfalls. Phase wrapping made explicit: no events at negative phase, and no margins in a and b.
- Phase plots (3.8): the wrap-around margins are drawn as separate segments, never as one path across the cycle.
- ED Fig. 1 (4.5): gaps in the take lines where cycles are missing; no panel letter.
- ED Figs 3, 4 (4.7): the word "mock" no longer after each percentage; one small note per figure instead, until D47 is decided.
- ED Fig. 5 (6, 8): panel order to confirm; in your V2, a and b look swapped against the caption.

### 0.6 Changes in v5.2 (20 December)

- Binning (2.10, D47): rewritten for binning v2. The rule is set (nearest pulse at the pulse level, nearest beat at the beat level); please build it now. Nori still has to confirm it.
- ED Figs 3, 4 (4.7): the four beat bins are shaded light grey, per piece in ED Fig. 3 and averaged across each dancer's pieces in ED Fig. 4. The percentages come from the event counts in each piece's own bins. The `% mock (D47)` note goes once the numbers are real.
- Colours and drawing order (3.4, 3.6, 3.8): the beat-bin shading colour, behind the reference lines.
- Figs 2, 3 and ED Fig. 2 (4.6): no shading.
- Checks (6), D47 (7), captions (8) updated accordingly.

---

## 1. Overview: what goes into each panel

This table answers most selection questions at a glance. Sections 4.1 to 4.11 give the details.

| Panel | Content | Takes | Modes | Pooling | Weighting |
|---|---|---|---|---|---|
| Fig. 1a–g | Maps and photos | – | – | – | – |
| Fig. 1h–j | Two consecutive cycles: video stills, stick figures (h), vertical position of 17 joints (i), piezo waveforms of the three drums (j) | One take: Suku take 1 or Maraka take 2 (Ensemble 1, day 1), Rainer's choice (D32) | GR | – | – |
| Fig. 2a | Raster of drum onsets and footfalls, one row per cycle, with densities | The Fig. 1 take | GR | Densities: three drums pooled; both feet pooled | Unweighted (one take) |
| Fig. 2b | As a | All 8 Maraka takes | GR+IN | As a | Unweighted (one piece) |
| Fig. 2c | Phase distributions: drums, footfalls | All 33 | GR+IN (drums from the same time spans as the footfalls) | Three drums pooled; both feet pooled | Pieces equal |
| Fig. 2d | IOI distributions: drums, footfalls | All 33 | GR+IN | Drum IOIs within each drum, then pooled; feet pooled, simultaneous landings = one footfall | Pieces equal |
| Fig. 3a | Phase distributions, four tiers | All 33 | Tiers 1–2 (drums, dancing footfalls): GR+IN, identical to Fig. 2c. Tiers 3–4 (audiencing footfalls, audiencing claps): AU | As Fig. 2 | Pieces equal |
| Fig. 3b | IOI distributions, same four tiers | All 33 | As 3a; tiers 1–2 identical to Fig. 2d | As Fig. 2 | Pieces equal |
| Fig. 4a | Periodicity of the drum audio envelope | All 33 | All modes | Three drums pooled | Pieces equal |
| Fig. 4b | Periodicity of full-body kinematics, dancing | All 33 | GR+IN | Body regions, three spatial dimensions, position and velocity pooled | Pieces equal |
| Fig. 4c | As b, audiencing | All 33 | AU | As b | Pieces equal |
| Fig. 4d | Periodicity of song (F0 contour) | All 33 | GR (song only in group dance) | – | Pieces equal |
| ED Fig. 1 | Tempo per cycle across each take | All 33 | Whole curated take | – | Takes equal |
| ED Fig. 2 | Phase distributions with and without piece weighting | All 33 | GR+IN | As Fig. 2c | Weighted and unweighted |
| ED Fig. 3 | Phase distributions by piece (rows) and mode (columns GR, IN) | Per piece | GR; IN | As Fig. 2c | Events pooled across the takes of a piece |
| ED Fig. 4 | Phase distributions by dancer (rows) and mode (columns GR, IN) | Per dancer | GR; IN | As Fig. 2c | Pieces equal |
| ED Fig. 5 | IOIs by drum (not pooled) and piece | Per piece | GR+IN | Drums separate; feet pooled | Events pooled across the takes of a piece |
| ED Fig. 6 | Footfall IOIs: both feet pooled (steps) and per foot (strides) | All 33 | GR+IN | As stated | Pieces equal |
| ED Fig. 7 | Kinematic periodicities by measure, dimension and region | All 33 | GR+IN | Regions separate (trunk, arms, legs), sides averaged | Pieces equal |

Representative excerpts (Figs 1h–j, 2a, 4a, 4d) come from one take, the Fig. 1 take, wherever possible (section 2.9).

---

## 2. Analysis rules that the figures rely on

These rules are the analysis of record. You implement them in your pipeline. Where a rule is still open, the default is given.

### 2.1 Cycle normalisation

All event times are expressed as phase within their cycle, using the paper's cycle boundaries (from the drum onsets). The same cycle boundaries are used in every figure, including ED Fig. 1.

To map a time t to cycle units within an excerpt, interpolate linearly between the cycle boundaries: t at the start of cycle k gives k, t halfway through cycle k gives k + 0.5. Before the first or after the last boundary, extrapolate with the duration of the first or last cycle. This keeps all rows of Fig. 1h–j exactly aligned on the beat lines.

### 2.2 Equal piece weighting [Agreed]

Pieces are weighted equally; events are pooled across the takes within a piece. Event weight w = 1 / (number of pieces × number of events of that piece in the row). This applies to Figs 2c, 2d, 3, 4 and ED Figs 2 (weighted curve), 4, 6 and 7. ED Figs 3 and 5 show the pieces separately (events pooled across takes, no weighting needed). ED Fig. 1 weights takes equally. Fig. 2a and 2b are unweighted (one take, one piece).

### 2.3 Pooling [Agreed]

- "Drums" = the three drums pooled.
- "Footfalls" = both feet pooled. For IOIs, simultaneous landings of both feet (B) count as one footfall.
- Drum IOIs are computed within each drum (both hands of a drummer pooled), then the IOIs of the three drums are pooled, each interval counting once.
- Wherever drums and footfalls are compared (Figs 2a–d, Fig. 3 tiers 1–2, ED Figs 2–5), the drum onsets are taken from the same time spans as the footfalls, that is, from the mode spans of that panel (Fig. 2c caption: "taken from the same time spans as the footfalls"). Fig. 4a is the exception: drums over all modes.

### 2.4 IOIs

IOIs are expressed relative to the local cycle duration. Default for "local": the duration of the cycle in which the interval begins (D20, Nori).

### 2.5 Density estimates

Phase distributions: circular kernel density estimate (KDE) on the phase. IOIs and periodicities: linear KDE. Kernel and bandwidth are open (D19, Nori and you). The densities in the Fig. 2a, b rasters must use the same kernel and bandwidth as Fig. 2c. Placeholder used in the mock-ups: Gaussian kernel, SD 0.012 cycles for drums and 0.016 cycles for footfalls.

### 2.6 Variability bands

Default: 95% pointwise confidence interval of the weighted curve, from resampling takes with replacement within pieces (D8, Nori). Bands are drawn in Figs 2c, 2d, 3, 4 and ED Figs 1 (optional, see 4.5), 2 (weighted curve only), 3, 4, 5, 6, 7. No bands in Fig. 2a, b.

For rows with fewer than 10 takes (ED Figs 3 and 4: Manjanin 5, Wasulunka 6, Maraka 8), thin per-take lines are an alternative to the band (D34). Default: band.

### 2.7 Periodicity

For each signal, the short-range periodicity is the lag of the first autocorrelation peak after lag zero, expressed as a fraction of the local cycle duration. One estimate per signal and analysis window. The distributions are KDEs of these estimates.

Song: the F0 contour only [Agreed, 17 Dec]. The amplitude envelope of the song is not part of Fig. 4; whether it goes into Extended Data or the Supplement is decided later.

[Open, D43] The rule for motion data is being revised: an ego-centred frame (travel removed, axes relative to the body) and a stricter first-peak rule, so that the fast ripple in trunk mediolateral velocity is not picked up as the period. You and I will work out this rule together; Nori will look at it later. Please hold the final rerun of Fig. 4b, 4c and ED Fig. 7 until we have agreed it. Vertical signals need no ego-centred rotation, so Fig. 1i does not wait for this.

### 2.8 Body regions [Agreed, with one open question]

From the BVH joints of the MVN Analyze export (Xsens body model):

| Region | Joints |
|---|---|
| Trunk | Hips, T8, Head |
| Left arm, right arm | Shoulder, Elbow, Wrist |
| Left leg, right leg | Hip, Knee, Ankle, Toe |

- Trunk mean = (2 × mean(Hips, T8) + Head) / 3.
- Arm and leg means: unweighted mean over the joints of one side; where sides are pooled (Fig. 4b, c, ED Fig. 7), average the two sides.
- Fig. 4b, c pool all three regions, all three spatial dimensions, and position and velocity.

[Open, D42] The code and earlier specs used these 17 joints. The Methods (Draft 55) say that 14 of the 17 sensors were analysed (no head and shoulders). Please tell me which one your analysis uses. I will align the Methods, the Fig. 1 and ED Fig. 7 captions and this section with your answer.

### 2.9 Representative excerpts

| Excerpt | Source |
|---|---|
| Fig. 1h–j | Two consecutive group-dance cycles of the Fig. 1 take (D32) |
| Fig. 2a | The whole group-dance section of the Fig. 1 take |
| Fig. 4a | One of the two Fig. 1 cycles |
| Fig. 4b | The Fig. 1h stick figures at beats 1–4 of the first cycle, drawn monochrome (4.4) |
| Fig. 4c | Three audiencing frames from a solo section, one with a step and one with a clap (Rainer provides, D37) |
| Fig. 4d | F0 contour over two consecutive group-dance cycles with clear vocals, preferably from the Fig. 1 take (D45) |

### 2.10 Pulse bins and beat bins [Changed, 20 Dec; D47, Nori to confirm]

The full rules are in `manuscript/binning_v2/MuMoMet_binning_rules_v2.md` (binning rules v2), and the matching draft text is in `MuMoMet-Draft-59_binning-v2.docx` (Methods, "Pulse bins, beat bins and statistics"). Please build the binning now, as written there. Nori has still to confirm it (D47), so keep the boundary rule easy to change. The rules note gives phases in % of a beat (0 to 400 per cycle); divide by 400 for the cycle units used here. In short:

- Two levels, one rule [Agreed, 20 Dec]: each event goes to its nearest metric position at the level analysed. Pulse bins are the 12 bins per cycle, the fast pulse (subdivision) layer of the hypothesized metric hierarchy. Beat bins are the bins on the beats, at both levels. In code and tables, label them "pulse-level beat bins" and "beat-level beat bins".
- Per piece [Agreed]: the bins are set separately for each piece, because the subdivision is non-isochronous in Suku and Manjanin, whose off-beat pulses are anticipated (earlier than thirds of the beat). Evenly spaced bins would not fit their clusters.
- Rule A, pulse level (drum onsets; dancing footfalls): 12 nearest-pulse bins per piece, from all drum onsets of the piece, pooled over takes, drums and modes. Start at the density minima between the 12 most prominent peaks (KDE as in 2.5), then alternate bin medians and boundary midpoints until the boundaries are stable. Pulses 1, 4, 7 and 10 are the beat bins. The same bins apply to the dancing footfalls of the piece, in group and in solo dance, without a phase shift.
- Rule B, beat level (audiencing footfalls and claps; dancing footfalls as a comparison): four beat bins per piece, with boundaries midway between the medians of adjacent drum beat bins (about 1/8, 3/8, 5/8 and 7/8 of the cycle).
- Beat share: the share of events in the four beat bins (33% if evenly spread), per piece, then averaged across pieces (2.2). ED Fig. 3: per piece, events pooled across its takes. ED Fig. 4: each event in the beat bins of its own piece, share per piece, then averaged across the dancer's pieces (pieces equal).
- Bands and confidence intervals: recompute the boundaries in every resampling replicate (2.6).
- Where the bins are drawn [Agreed, 20 Dec]: only at the first layer of breakdown below Fig. 2, in ED Figs 3 and 4, as grey shading of the beat bins (4.7). No shading or boundary lines in Figs 2 and 3 or in ED Fig. 2.
- What to return: the values listed at the end of the rules note ("Mock values and what to return"), including the numerical check of the 12 bins and the two checks that show the footfall beat share to be conservative.

Until your binning runs, the percentages are mock numbers. The binning v2 mock-ups take them as the share of the plotted curve within the beat bins reconstructed from the curves (`manuscript/binning_v2/bin_borders_v2.csv`). Mark them as mock in the source-data file and in your notes to me, and replace them with the event counts as soon as you have them.

---

## 3. Global style

### 3.1 Journal rules [Journal]

- Width at most 180 mm. ED figures at most 180 × 240 mm.
- Font Arial. Panel letters 8 pt bold lower case. All other text 5–7 pt.
- Lines 0.25–1 pt (one exception: the 1.1 pt footfall ticks in Fig. 1i and the 2.2 pt colour swatches, which are marks, not lines).
- Editable text, vector graphics for plots, RGB.
- Raster content (photos, stills) at least 300 ppi at final size.
- ED figures: JPEG preferred, 300 ppi, at most 10 MB.
- One source-data Excel file per figure.

### 3.2 Figure sizes (w × h, mm)

| Figure | Size | Status |
|---|---|---|
| Fig. 1 | 180 × 199 | [Agreed] |
| Fig. 2 | 180 × 110 | [Agreed] |
| Fig. 3 | 180 × 100 | mock-up |
| Fig. 4 | 180 × 104 | mock-up |
| ED Fig. 1 | 120 × 75 | |
| ED Fig. 2 | 120 × 55 | |
| ED Figs 3, 4 | 180 × 190 | |
| ED Fig. 5 | 180 × 124 | |
| ED Fig. 6 | 120 × 66 | |
| ED Fig. 7 | 180 × 112 | |

The PDF page size equals the figure size, with no extra margin (180 mm = 510.24 pt).

### 3.3 Typography

| Element | Size | Weight |
|---|---|---|
| Panel letters | 8 pt | bold |
| Panel titles, axis labels, row labels | 7 pt | regular |
| Tick labels, period-marker labels, ED Fig. 2 key, Fig. 2 raster labels, Fig. 4 row titles, Fig. 1i y label | 6 pt | regular (marker labels 1/12, 1/4 and 1 in bold) |

- All text black. No italics. No figure titles, file names or recording codes in the figures.
- Fractions with a slash: `1/12`, `1/6`, `1/4`, `1/2`. Proper minus signs.
- Two-line row labels (Fig. 3): line spacing 1.0, right-aligned.
- Names without diacritics, as in the captions.

### 3.4 Colours

Logic [Agreed]: hue = stream, shade = sub-stream. Black and grey never encode data. No transparency (alpha) anywhere: every fill is an opaque mix with white.

Derived colours are computed from the base colours:
- tint(c, a) = 1 − a × (1 − c), per RGB channel (0–1): mixes colour c with white; a = share of the colour.
- shade(c, f) = f × c: darkens; f = 0.6 is the dark shade.
- Round to 8-bit RGB.

Base colours and sub-streams:

| Name | Definition | Hex |
|---|---|---|
| Drums | base | `#0072B2` |
| Djembe 1 | shade(Drums, 0.6) | `#00446B` |
| Djembe 2 | = Drums | `#0072B2` |
| Dundun | tint(Drums, 0.55) | `#73B1D5` |
| Dancing (footfalls, body) | base | `#D55E00` |
| Left foot | shade(Dancing, 0.6) | `#803800` |
| Right foot | tint(Dancing, 0.55) | `#E8A673` |
| Audiencing claps, audiencing body | base ("wine") | `#882255` |
| Audiencing footfalls ("light wine") | tint(wine, 0.55) | `#BE85A2` |
| Song ("teal") | base | `#009988` |
| Tempo mean (ED Fig. 1) | = Drums | `#0072B2` |
| Tempo, single takes | tint(Drums, 0.40) | `#99C7E0` |

Body regions (Fig. 1h, i): hue = region, lightness = side (dark = left, light = right).

| Region | Hex |
|---|---|
| Trunk | `#2E6B3A` |
| Left arm | `#997700` |
| Right arm | `#D4B84A` |
| Left leg | `#803800` (= Left foot) |
| Right leg | `#E8A673` (= Right foot) |
| Connecting segments (neck to shoulder, pelvis to hip joint) | `#BBBBBB` |

ED Fig. 7 regions (sides pooled): Trunk `#2E6B3A`, Arms `#B69725`, Legs `#D55E00`.

ED Fig. 6: Both feet `#D55E00`, Right foot `#E8A673`, Left foot `#803800`.

Fills and faded lines:

| Use | Colour |
|---|---|
| Band | tint(line colour, 0.30) |
| Wrap-around margins of phase plots: line | tint(line colour, 0.40) |
| Wrap-around margins: band | tint(line colour, 0.12) |
| Thin per-take lines (if used, D34) | tint(line colour, 0.45), 0.3 pt |
| Fig. 1i single-joint lines | tint(region colour, 0.55) |

Neutral colours (never data):

| Use | Hex |
|---|---|
| Text, axes, ticks, arrows, beat-1 lines | `#000000` |
| Beat lines 2–4 | `#666666` |
| Subdivision lines; row baselines in period plots | `#D9D9D9` |
| Beat-bin shading (ED Figs 3, 4) [Changed, 20 Dec] | `#EEEEEE` |
| Metric-level lines in period plots | `#B3B3B3` |
| Background | `#FFFFFF`, opaque |

### 3.5 Line widths (pt)

| Element | Width |
|---|---|
| Data curves (KDEs, means) | 0.75 |
| Beat 1 (cycle boundary) | 1.0, black |
| Beats 2–4 | 0.6, `#666666` |
| Subdivisions | 0.4, `#D9D9D9` |
| Metric-level lines in period plots | 0.4, `#B3B3B3` |
| Row baselines in period plots | 0.4, `#D9D9D9` |
| Axes, ticks, marker arrows | 0.5, black |
| Bands | no edge line |

Figure-specific widths are given in section 4.

### 3.6 Metric reference lines

Phase axes (Figs 1h–j, 2a–c, 3a, ED Figs 2–4, Fig. 4 examples): vertical lines over the full row height, behind everything (bands, curves, dots); only the beat-bin shading of ED Figs 3 and 4 lies further behind (4.7):

| Position | Line |
|---|---|
| k/12 with k = 0, 12 (beat 1) | black, 1.0 pt |
| k = 3, 6, 9 (beats 2, 3, 4) | `#666666`, 0.6 pt |
| all other k, including −1 and 13 in wrap-around margins | `#D9D9D9`, 0.4 pt |

The lines sit at the nominal isochronous positions k/12, also in Suku and Manjanin, where the drummed subdivision is non-isochronous. "Beats only" (no subdivision lines) applies behind the Fig. 1h stills and stick figures and in the Fig. 4 examples. Fig. 1i and 1j show the full set.

Period axes (IOIs and periodicities): vertical lines at 1/12, 1/6, 1/4, 1/2, 1 and 2 cycles, `#B3B3B3`, 0.4 pt, drawn only up to the figure's marker limit (table below). Above the top row, each line has a small black arrow (0.5 pt, filled head) pointing down to the top edge of the row, with its label above it: 6 pt, centred, 1.6 mm above the row top; `1/6` is lifted to 4.0 mm so that it does not collide with `1/12` and `1/4`. Bold labels: `1/12`, `1/4`, `1`.

| Figure | x range (cycles) | x ticks | Markers up to | Labels |
|---|---|---|---|---|
| Fig. 2d | 0–1.3 | 0, 0.5, 1 | 1 | all |
| Fig. 3b | 0–2.25 | 0, 0.5, 1, 1.5, 2 | 2 | all |
| Fig. 4 | 0–4 | 0, 1, 2, 3, 4 | 2 | all |
| ED Fig. 5 | 0–1.3 (D33) | 0, 0.5, 1 | 1 | all |
| ED Fig. 6 | 0–2.25 | 0, 0.5, 1, 1.5, 2 | 2 | all |
| ED Fig. 7 | 0–2.25 | 0, 1, 2 | 2 | top row of panels only, and only 1/4, 1/2, 1, 2 (all lines drawn) |

### 3.7 Axes and ticks

- No top or right spines. No gridlines.
- No y axis (no spine, ticks or numbers) anywhere except ED Fig. 1 (D3).
- In stacked rows, only the bottom row has an x axis (spine, ticks, tick labels, axis label).
- In grids (ED Figs 3, 4, 5, 7), every panel keeps its own x ticks, but only the bottom row of panels carries the axis label.
- Ticks outward, 2 pt long, 0.5 pt wide, label pad 1.5 pt. Axis-label pad 1.5 pt.
- Phase axes: ticks at 0, 0.25, 0.5, 0.75, 1 labelled `1 2 3 4 1`; label `Beat`. Over two cycles (Fig. 1): `1 2 3 4 1 2 3 4 1`.
- Axis label strings: `Beat`; `Inter-onset interval (cycles)`; `Period (cycles)`; ED Fig. 1 `Time (% of take duration)` and `Tempo (bpm)`.

### 3.8 Phase plots (Figs 2c, 3a, ED Figs 2–4)

- x range −1/12 to 13/12: the cycle plus wrap-around margins of one subdivision on each side, drawn faded (colours in 3.4).
- The curve is closed at phase 1 (value at 1 = value at 0), so there is no gap at the cycle boundary.
- Draw the two faded margins as separate segments, each on its own (left margin −1/12 to 0, right margin 1 to 13/12), or put a NaN break between them. This holds for every line and band drawn in the margins, including the ED Fig. 2 dashed line. One path from the left margin to the right margin runs straight across the cycle; this caused the artefact in your V2 of ED Figs 2–4, Fig. 2c and Fig. 3a [Changed, 18 Dec].
- Each row is scaled to its own maximum: y from 0 to 1.08 × the maximum of curve and band. Exceptions: ED Fig. 2 (both curves of a row share one scale) and ED Figs 3, 4 (1.30 × the maximum, to leave room for the percentages, 4.7).
- Drawing order, back to front: beat-bin shading (ED Figs 3, 4 only, 4.7), reference lines, band, curve [Changed, 20 Dec].

### 3.9 Period plots (Figs 2d, 3b, 4, ED Figs 5–7)

- One plot area per row, all rows with the same x scale.
- Each row is scaled to the maximum of its curve within the plotted x range; the band gets the same factor. y range from −0.04 to max(1.15, 1.04 × band top).
- A baseline at 0 in every row (`#D9D9D9`, 0.4 pt).
- Report the share of the density beyond the x range per row. Above 0.5%, it needs a caption note (D40).

### 3.10 Panel letters and titles

- Letters: lower case, 8 pt bold, black, top-left of the panel box. Grids: row-wise (a, b in the first row; c, d in the second).
- Panel titles only where they name a condition; 7 pt, centred over the plot area, 0.3 mm below the box top.
- No legends, except the ED Fig. 2 key. Colours are explained in the captions.

### 3.11 Stream icons (Figs 2, 3, 4)

Instead of text-only stream labels, each stream has one fixed icon with a coloured dot on its signal source. The same stream always has the same icon, size and marker.

One human scale [Agreed]: a standing person is 16 mm high. Each icon is drawn at 16 mm × HREL, where HREL = icon height / standing body height of the person shown:

| Icon (file) | Shows | HREL | Height (mm) | Signal-source markers |
|---|---|---|---|---|
| `drummer.png` | seated drummer | 0.80 | 12.8 | Drums: one dot on the drum head at (0.70, 0.50) |
| `dancer.png` | dancer in the Xsens suit, right knee lifted | 0.95 | 15.2 | Dancing footfalls: dots on both feet at (0.569, 0.959) and (0.199, 0.872) |
| `audiencing.png` | standing, hands raised to clap, faces right | 1.00 | 16.0 | Audiencing footfalls: feet at (0.81, 0.948) and (0.20, 0.955). Audiencing claps: hands at (0.95, 0.212) and (0.37, 0.225) |
| `singer.png` | singer with microphone stand, cut at the thighs | 0.68 | 10.9 (Fig. 4d: × 1.25 = 13.6) | none |

- Marker positions are fractions of the icon's opaque bounding box (crop the transparent margin first): x from the left, y from the top.
- Markers: filled circles in the stream colour, 3.4 pt diameter, white edge 0.7 pt. Audiencing footfalls (light wine on dark shoes): 3.8 pt with an extra dark ring, shade(wine, 0.75) = `#661A40`, 0.6 pt, 1.2 pt wider than the dot.
- Body rows in Fig. 4 (b, c) and the song row (d) have no markers.
- Icons are centred vertically on their row (or row block) and horizontally in a 15 mm slot at x 0 (Fig. 4: 13 mm slot).

### 3.12 Stick figures

Two styles:
- Fig. 1h, "regions": segments in the region colours, connecting segments (neck to shoulder joint, pelvis to hip joint) grey `#BBBBBB`; neck and head in the trunk colour. Segment width 0.75 pt, round caps and joins. Dots on the analysed joints, 2.0 pt, region colour, white edge 0.45 pt; head dot 2.4 pt in the trunk colour. Draw dots on 17 or 14 joints according to D42.
- Fig. 4b, c, "mono": all segments in one colour (dancing orange `#D55E00` for b, wine `#882255` for c), 0.7 pt; no joint dots; head as a filled 2.0 pt dot in the same colour.
- All frames of one panel share one scale: the frame with the largest vertical extent spans the row height minus 0.8 mm (Fig. 1h) or minus 0.6 mm (Fig. 4b, c); the lowest joint of each frame sits on the bottom edge of the row.

### 3.13 Export

| Output | Files |
|---|---|
| Main figures | PDF (vector, embedded TrueType Arial, editable text), SVG (text as text), PNG 600 ppi |
| ED figures | PDF, plus JPEG (RGB, 300 ppi, quality about 95) and TIFF (300 ppi, LZW) |
| Every figure | Source-data Excel: one sheet per panel, with the plotted curves (x, y as plotted, band low and high) and the n values |

Fig. 1 photos: embed at least 300 ppi at final size (the mock-up uses 600 ppi). If the PDF gets too large, leave empty frames and I will place the photos in Illustrator (D35).

---

## 4. Figure by figure

### 4.1 Fig. 1 (180 × 199 mm): djembe performance, its recording, and the data

Tier 1 (a–d), y 0, h 37 [Changed, 18 Dec; was 38]. Widths 23.7, 30.5, 59.5 mm and the rest of the row (59.4), gaps 2.3 mm.
- a map of Africa, b map of Mali (both not cropped, at their own aspect ratio; they keep their own colours: Mali red, Guinea orange, as in the caption).
- c, d celebration photos (cropped to fill, centred: about 7% of the height instead of 3%, and 3% of the width as before).

Tier 2 (e–g), y 40, h 44 [Changed, 18 Dec; was y 41, h 46]. Widths unchanged: 63.8, 51.2 mm and the rest (60.4), gaps 2.3 mm.
- e studio set-up (crop 8%, keep the top, so the dancer's head stays in), f drum with microphone and piezo (crop 8%, anchored 0.25 from the top), g discussion (crop 8%, centred).
- With the lower frames at the same widths, each photo loses about 4% more of its height: e from the bottom only, f with the same anchor, g centred. Please check that the head in e and the drum's microphone and piezo in f stay in.

Photos fill their frames. The letter sits on a small white tab at the top-left of each photo: letter 0.6 mm from the top and left edge, on a white box with 0.9 pt padding, no edge. Aspect ratios (w/h) of the frames without crop: a 0.640, b 0.823, c and d 1.546, e 1.387, f 1.113, g 1.313. I provide the photos (Materials list).

Tier 3 (h–j): two consecutive cycles of the Fig. 1 take, eight beats, all three parts on one common time axis.
- Plot area x 21 to 178 mm (157 mm wide). The x axis runs from −0.03 cycles (a small left margin, so that the first beat line is not on the edge) to 2 cycles. Time to cycle units as in 2.1.

h, top y 87 [Changed, 18 Dec; was 91.5]:
- Video row: y 87, h 20. Eight stills, one per beat onset, each 20 mm high (width from its aspect ratio), its left edge 0.4 mm right of the beat line. Row label `Video`, right-aligned 1.5 mm left of the plot area.
- Stick row: y 108.5, h 20. Eight stick figures (style "regions", 3.12), at the same eight instants, left edge 1.2 mm right of the beat line. Row label `Motion` / `capture` (two lines).
- Behind both rows: beat lines only, over y 87 to 128.5.
- Stills and stick figures: I select and edit them (including the region colours of the stick figures) and provide them once the take and cycles are chosen (Materials list). The instants are the beat onsets, at phase k/4 (k = 0…7) of the two cycles.

i, top y 131 [Changed, 18 Dec; was 138]: vertical position by body region [Agreed, 17 Dec].
- Five rows, each 6.4 mm (was 5.6), gap 0.7 mm: `Trunk`, `Left arm`, `Right arm`, `Left leg`, `Right leg`.
- Signal: vertical position (z, up) of each joint, minus that joint's own mean over the two cycles shown (without the left margin).
- Thin lines: single joints, tint(region colour, 0.55), 0.4 pt. Thick line: region mean (trunk mean as in 2.8), region colour, 1.0 pt, in the trunk and arm rows (leg rows: next item).
- Leg rows [Changed, 18 Dec]: no region mean. Instead, the line of the joint that the footfall detection uses is the thick line: 1.0 pt, in the full leg colour (`#803800`, `#E8A673`). The other three leg joints stay thin lines as above. So each row still has one thick line, and each tick can be checked against its own line. The leg mean reaches its low point about 250 to 300 ms after the tick (hip and knee keep sinking after the foot lands), so it made the footfalls look late. The leg mean is still used in Fig. 4b, c and ED Fig. 7; 1i does not show that signal anyway (vertical position only, one region). Please tell me which joint it is, for the caption.
- Scaling: per region, divide all lines of the region by the largest absolute value among its joints in the window. Row y range −1.18 to 1.05 in these units. Zero line `#D9D9D9`, 0.4 pt. Full metric lines.
- Footfall ticks on the leg rows: vertical ticks from −1.18 to −0.62 (the bottom quarter of the row), 1.1 pt, butt caps. Left foot in the left-leg colour `#803800`, right foot in shade(right-leg colour, 0.85) = `#C58D62`, so that the light ticks stay visible. Landings on both feet (B) get a tick on both rows.
- Row labels 7 pt, right-aligned 5 mm left of the plot area, each with a colour swatch: a 2.2 pt line from x 17 to 19.8 mm, in the region colour.
- y label `Vertical position`, 6 pt, rotated 90°, centred at x 2.5 mm on the five rows.
- Please report the peak-to-peak range of each region mean (in cm) for the caption.

j, top y 168.5 [Changed, 18 Dec; was 171.5]: drum audio.
- Three rows, 7.4 mm (was 6.4), gap 0.5 mm: `Djembe 1`, `Djembe 2`, `Dundun` (labels 7 pt, right-aligned 1.5 mm left of the plot area).
- Piezo waveform drawn as its min/max envelope per x bin (about 1600 bins over the plot width), filled, no edge, in the drum colour. y range −1.5 to 1.02.
- Scaling [Changed, 18 Dec]: divide each drum's waveform by a robust peak, not by its single largest value. Robust peak: the 95th percentile of the per-stroke peaks of that drum over the whole group-dance section of the take. Per-stroke peak: the largest absolute value from a detected onset of the drum to its next onset, but at most 100 ms. Clip the scaled waveform at ±1, so that the few loudest strokes do not set the scale.
- Please report, per drum, how many strokes in the two cycles shown are clipped (for the caption).
- Onset ticks below the waveform, from −1.48 to −1.12, 0.6 pt, drum colour.
- Full metric lines. Bottom row: beat ticks `1 2 3 4 1 2 3 4 1`, label `Beat`. The bottom row ends at y 191.7, as in v5, so everything below it stays as it is.

Take and cycles: D32 (section 5). Mode: GR.

### 4.2 Fig. 2 (180 × 110 mm): drum onsets and dance footfalls, from one take to the corpus

Icons (3.11), in the icon column at x 0: in the top half, the drummer beside the drum raster and density rows of a, the dancer (feet markers) beside the footfall rows of a; in the bottom half, the drummer beside the c, d `Drums` row and the dancer beside the `Footfalls` row. b has no icons.

a, one take (the Fig. 1 take, GR), and b, all 8 Maraka takes (GR+IN):
- Raster width 60 mm = exactly one cycle of panel c, so that a shares c's beat positions. a: x 36 to 96. b: x 114.5 to 174.5.
- Rows within a and b (y, h): drum raster 5, 17; drum density 22.8, 5.5; footfall raster 30.3, 8.5; footfall density 39.6, 5.5.
- Raster: one row per cycle, first cycle at the top, time running downwards. Drum raster: three blocks per take, djembe 1, djembe 2, dundun, each with one row per cycle, in the sub-stream colours. Footfall raster: one row per cycle, both feet in the same row, left foot dark, right foot light.
- Dots: filled, no edge. Diameter for drums a 0.75 pt, b 0.4 pt [Changed, 18 Dec]; footfall dots 1.35 × larger (a 1.0 pt, b 0.54 pt).
- b: one tier per take, in recording order (take-major: each take has its own djembe 1, djembe 2 and dundun blocks). Gap between takes: half a block for drums, 0.3 of a block for feet. Show all cycles of each take, group dance and own solo turns; the densities use the same cycles, so that dots and curves match (D25) [Changed, 18 Dec]. The row height is the same for all cycles, so each take's blocks are as high as its number of cycles; the gaps between takes are relative to the mean block. With all cycles (roughly 90 per take, please report the real counts), a row is much thinner than a dot, so the dots overlap and the raster reads as a texture: where the strokes and footfalls fall, take by take. How often they fall there is shown by the density rows. A test at final size with your V2 dots, resampled to 90 cycles per take, showed solid stripes at 0.65 pt; with smaller dots some gradation is left. Hence 0.4 pt in b.
- Phase [Changed, 18 Dec]: each event belongs to the cycle in which it falls (between two cycle boundaries), so its phase is in [0, 1). An early beat-1 stroke just before a boundary therefore sits at the right end of the row of the cycle before (for example at 0.98), not at a negative phase. Raster and density rows run from phase 0 to 1, without wrap-around margins (as in the mock-up), so that the row labels have their place left of the raster.
- Density rows: circular KDE of all events shown in the panel's raster (three drums pooled; both feet pooled), unweighted, same kernel as Fig. 2c (2.5), closed at phase 1 (3.8). One line per row, 0.75 pt, stream colour, no fill; y from 0 to 1.1 × maximum. Footfall density row carries the beat ticks `1 2 3 4 1`.
- Full metric lines in all raster and density rows.
- Labels 6 pt, right-aligned 1.5 mm left of raster a: `Drums`, `Density`, `Footfalls`, `Density`.
- Letters: a at (0, 0), b at (102, 0). Titles at y 0.3, centred over each raster: a `One take (Maraka, take of Fig. 1)` (change "Maraka" to "Suku" if D32 picks Suku), b `Eight takes (Maraka)`.

c, phase distributions (all 33, GR+IN), and d, IOIs (all 33, GR+IN):
- Rows `Drums` and `Footfalls`: y 64 and 83.5, height 18, gap 1.5. Labels 7 pt, right-aligned at x 29.5.
- c: phase plot (3.8) at x 31, width 70. Band.
- d: period plot (3.9) at x 109, width 70, x range 0–1.3, ticks 0, 0.5, 1, markers up to 1. Band.
- Letters c at (0, 55.5), d at (102, 55.5). Titles at y 55.8: `Phase in the cycle (all 33 takes)`, `Inter-onset intervals (all 33 takes)`.
- n for the caption: cycles, drum onsets and footfalls for a, b (all cycles of the eight takes), c; IOIs per row for d.

d is the old Fig. 5, with one change: the three drums are now pooled in one row (separately in ED Fig. 5).

### 4.3 Fig. 3 (180 × 100 mm): synthesis of dancing and audiencing

Two panels: a phase, b IOIs. Each has four tiers (rows); the tiers have no letters of their own.

| Tier | Label (two lines, 7 pt, right-aligned at x 29) | Colour | Icon and marker | Mode |
|---|---|---|---|---|
| 1 | `Drums` | `#0072B2` | drummer, drum head | GR+IN, identical to Fig. 2c, d |
| 2 | `Footfalls` / `(dancing)` | `#D55E00` | dancer, feet | GR+IN, identical to Fig. 2c, d |
| 3 | `Footfalls` / `(audiencing)` | `#BE85A2` | audiencing, feet (larger, ringed) | AU |
| 4 | `Claps` / `(audiencing)` | `#882255` | audiencing, hands | AU |

- Rows: first at y 8.5, height 19.5, gap 1.5.
- a: phase plot (3.8) at x 30, width 74. Letter at (0, 0); title `Phase in the cycle`.
- b: period plot (3.9) at x 108, width 70, x range 0–2.25, ticks 0–2 in steps of 0.5, markers up to 2. Letter at (105, 0); title `Inter-onset intervals`.
- Bands, weighting as Fig. 2c, d.
- Check: tiers 1–2 must match Fig. 2c, d (maximum difference below 1% of the maximum).
- n for the caption: events per tier (a), IOIs per tier (b).

### 4.4 Fig. 4 (180 × 104 mm): periodicities of continuous signals

Four rows, a–d. Row i starts at y 8 + i × 23, height 20.5.

| Row | Title (6 pt, at x 4, 0.2 mm above the row top) | Colour | Icon | Signal | Mode |
|---|---|---|---|---|---|
| a | `Drums (all three, audio envelope)` | `#0072B2` | drummer | audio amplitude envelope, three drums pooled | all modes |
| b | `Body, dancing (motion capture)` | `#D55E00` | dancer, no marker | kinematics, pooled (2.8) | GR+IN |
| c | `Body, audiencing (motion capture)` | `#882255` | audiencing, no marker | kinematics, pooled as b | AU |
| d | `Song (group dance, F0)` | `#009988` | singer × 1.25 | F0 contour | GR |

Letters at (0, row top − 0.6). Icon slot: x 0, width 13, from row top + 3.2 to row bottom.

Periodicities (right): one period plot (3.9) for all four rows at x 66, width 112, x range 0–4 cycles, ticks 0–4, markers up to 2 cycles, label `Period (cycles)`. Each row scaled to its maximum. Bands.

Examples (left): box x 15, width 46, from row top + 3.6 to row bottom (16.9 mm). Beat lines only.
- a: one cycle of the Fig. 1 take (one of the two Fig. 1 cycles). Three lanes (djembe 1, djembe 2, dundun, top to bottom), equal heights, gap 0.4 mm. Each lane: waveform as min/max envelope in tint(Drums, 0.45) (light), and the amplitude envelope as a line in shade(Drums, 0.6) (dark), 0.6 pt. Waveform and envelope each scaled to their own maximum per lane. Use the envelope of the analysis (the mock-up uses a 10 ms RMS envelope as placeholder).
- b: four stick figures, style "mono" in dancing orange, in four equal slots across the box [Agreed: monochrome, not the region colours of Fig. 1h]. Default source, as in the caption: the Fig. 1h stick figures at beats 1–4 of the first cycle, redrawn mono. Until those exist, the four E2 D3 14 Maraka figures in `materials/fig04b_sticks/` stand in (D44).
- c: three audiencing frames, one with a step and one with a clap, style "mono" in wine. I provide them (D37).
- d: F0 contour over two cycles of song from a group-dance section, preferably the Fig. 1 take, with clear vocals (D45). Full box height, teal, 0.75 pt, y range from minimum − 10% to maximum + 10% of the F0 range, gaps where unvoiced. No envelope, no waveform [Agreed, 17 Dec].

n for the caption: periodicity estimates per row.

### 4.5 ED Fig. 1 (120 × 75 mm): tempo across the curated takes

Plot area: x 14 to 116, y 3 to 66 (left 14, top 3, bottom 9, right 4 mm). This is the only figure with a y axis. Single panel, so no panel letter [Changed, 18 Dec].

1. Per take: tempo of every complete cycle within the curated span, T = 240 / cycle duration (bpm), plotted at the cycle midpoint as % of the curated take's duration.
2. Spike check first: list cycles whose tempo is ≥ 1.5 × or ≤ 0.67 × the running median over 9 cycles (take, cycle, %, bpm, ratio). Do not remove them; fix the cycle boundaries and rerun.
3. Thin lines: each take, centred running mean over 5 cycles (the window shrinks at the edges), `#99C7E0`, 0.3 pt, round joins. Where cycles of a take are missing or excluded, leave a gap in its line; do not bridge it with a straight segment [Changed, 18 Dec].
4. Mean: unsmoothed values interpolated onto a 0–100% grid in steps of 0.5% (201 points), each take weighted equally; beyond the first and last cycle midpoints, hold the value constant. `#0072B2`, 1.0 pt.
5. Band (optional, the bracketed caption sentence): 95% pointwise interval of the mean, resampling takes within pieces, 10,000 resamples, tint(Drums, 0.30), behind all lines.
6. Axes: x 0–100, ticks every 20, label `Time (% of take duration)`; y 80–320 bpm, ticks 100–300 every 50, label `Tempo (bpm)`. Widen y if values fall outside, and tell me.
7. Check n = 33.

### 4.6 ED Fig. 2 (120 × 55 mm): with and without equal piece weighting

- Phase plot (3.8). Plot area from x 14 to 120, top at y 7 (room for the key), bottom padding 6.5 mm, rows gap 1.0. Rows `Drums`, `Footfalls` (labels 7 pt, right-aligned 2 mm left of the plot area). GR+IN, all 33.
- Weighted curve: solid, stream colour, 0.75 pt, with band. Unweighted: dashed (3 pt dash, 1.5 pt gap), 0.75 pt, in shade(stream colour, 0.6) (D36), no band. Both curves of a row on the same scale.
- Key, 6 pt: at y 1.5 `Equal piece weighting (as Fig. 2c)` and at y 4.1 `Unweighted`; each entry with two short line swatches, blue from x 72 to 74.6 and orange from x 75 to 77.6 (solid or dashed as the entry), text from x 79.5.
- Report the largest weighted − unweighted difference per row, and the beat-bin shares (rule A, 2.10) for the caption.
- No beat-bin shading, as in Fig. 2c (2.10).

### 4.7 ED Figs 3 and 4 (180 × 190 mm): by piece or dancer, and mode

- Grid of 4 rows × 2 columns. Left column GR, right column IN. Letters row-wise: a, b (row 1); c, d; e, f; g, h.
- Rows: ED Fig. 3: Suku, Manjanin, Maraka, Wasulunka. ED Fig. 4: Oumou Mariko, Nyouma Kouyate, Haby Traore, Tenin Malle.
- Panel i (0–3): left box (0, 48 i, 94.5, 45) with a 14 mm label column; right box (96.5, 48 i, 83.5, 45) with a 3 mm label column. Both plot areas 80.5 mm wide. Phase plot (3.8) in each, rows `Drums` and `Footfalls`; row labels only in the left column.
- Titles: `{piece or dancer}, group dance` and `{piece or dancer}, solo dance`.
- `Beat` axis label only on the bottom row of panels.
- Scaling: each row to its own maximum (as Fig. 2c, D16). Bands (D17), or take lines for small n (D34).
- ED Fig. 3: events pooled across the takes of each piece. ED Fig. 4: all four pieces pooled, pieces weighted equally; Nyouma Kouyate has no Manjanin take.
- Beat-bin shading [Changed, 20 Dec]: light grey `#EEEEEE`, opaque, over the full height of both rows of each panel, from the lower to the upper boundary of each of the four beat bins (rule A, 2.10). Behind everything, including the reference lines (3.8). The beat-1 bin straddles the cycle boundary: shade it at both ends, into the wrap-around margins. No boundary lines. ED Fig. 3: the bins of the piece, the same in its group and solo panels. ED Fig. 4: each boundary averaged across the pieces the dancer danced, pieces weighted equally (Nyouma Kouyate: Suku, Maraka and Wasulunka; the other three dancers: all four pieces, so their shading is identical); each piece's bins lie within 3% of a beat of the averaged ones. Reconstructed values in the rules note.
- Beat-bin percentages [Agreed, 17 Dec; Changed, 20 Dec]: each row shows its beat share (2.10; chance = 33%) as a whole number with a percent sign, e.g. `74%`. 6 pt, black, right-aligned at the right edge of the plot area, 0.15 mm below the row top. To make room, these rows are scaled from 0 to 1.30 × the maximum (instead of 1.08), so the text sits above the highest peak. ED Fig. 3: events of the piece pooled across its takes. ED Fig. 4: each event counted in the beat bins of its own piece, the share computed per piece and then averaged across the dancer's pieces (pieces equal); so the ED Fig. 4 numbers do not use the averaged bins that are shaded. Print the number only, without the word "mock". While the numbers are mock (2.10), each of the two figures carries one note, `% mock (D47)`, 6 pt, `#666666`, right-aligned at x 180, on the line of the top-row titles (y 0.3), and the source-data file marks them as mock. Drop the note once the numbers come from your event counts. Same numbers in the source-data file, plus one sheet with the bin boundaries per piece (ED Fig. 3) or the averaged ones per dancer (ED Fig. 4).
- Captions (Draft 59, binning v2): ED Fig. 3, "Grey shading: the four beat bins of each piece (Methods); percentages: share of events in them (33% if evenly spread)." ED Fig. 4, "Grey shading: the four beat bins, averaged across the dancer's pieces (per piece in Extended Data Fig. 3); percentages: share of events in the four beat bins of their own piece (33% if evenly spread; Methods)."
- n per panel and row (takes, cycles, events) for the caption.

### 4.8 ED Fig. 5 (180 × 124 mm): IOIs by drum and piece

- 2 × 2 panels: a Suku, b Manjanin (top); c Maraka, d Wasulunka (bottom). Panel title = piece name.
- Plot areas: left x 16, width 76; right x 101, width 77. Panel tops y 0 and 63.
- Rows (height 10 mm; space above the rows 10.5, 1.2, 1.2, 1.2 mm): `Djembe 1`, `Djembe 2`, `Dundun`, `Footfalls`. Curves in the sub-stream colours (footfalls orange); labels black, only in the left column.
- Period plot (3.9), x range 0–1.3 (as Fig. 2d, D33), ticks 0, 0.5, 1, markers up to 1. GR+IN. Events pooled across the takes of each piece.

### 4.9 ED Fig. 6 (120 × 66 mm): footfall IOIs, pooled and per foot

- Period plot (3.9) at x 18, width 100. Rows of 14 mm: `Both feet` (`#D55E00`), `Right foot` (`#E8A673`), `Left foot` (`#803800`). Space above the rows: 9 mm (marker labels), 5 mm (separates steps from strides), 1.5 mm. Row labels on.
- x range 0–2.25, ticks 0–2 by 0.5, markers up to 2. GR+IN, all 33, pieces equal.
- Both feet: pooled, simultaneous landings as one (steps). Per foot: intervals between landings of the same foot (strides).
- n for the caption: pooled, right, left.

### 4.10 ED Fig. 7 (180 × 112 mm): kinematic periodicities

- 2 × 3 panels: top row a–c velocity, bottom row d–f position; columns vertical, anteroposterior, mediolateral. Titles `Velocity, vertical` … `Position, mediolateral`.
- Plot areas x 17, 76, 125; widths 56, 47, 47. Panel tops y 0 and 57.5. Letters at x 0, 74, 123.
- Rows of 12.5 mm: `Trunk` (`#2E6B3A`), `Arms` (`#B69725`), `Legs` (`#D55E00`). Space above the rows: 11 mm (top panels) or 5.5 mm (bottom panels), then 1.2, 1.2. Row labels only in the left column.
- Period plot (3.9), x range 0–2.25, ticks 0, 1, 2, markers up to 2; marker labels only in the top panels and only 1/4, 1/2, 1, 2. `Period (cycles)` only under the bottom panels.
- GR+IN, all 33, pieces equal, sides averaged (2.8). Waits for D43.

---

## 5. Choosing the Fig. 1 take and cycles

Candidates: BKO_E1_D1_01_Suku and BKO_E1_D1_02_Maraka. Both step R.L. in group dance.

What I need, for each take: one plot per two-cycle window of the group-dance section, windows advancing by one cycle (cycles 1–2, 2–3, 3–4 …), each drawn as Fig. 1i (4.1, panel i) at final width. Above each plot, three header lines:
1. Take, cycle numbers, window number in the section. Mark "CHECK" if the window extends beyond the annotated section or the two cycle durations differ by more than 15%.
2. Start time of each cycle and end of the window, as m:ss.mmm and as video frame at 25 fps (the Vegas time base), and the two cycle durations.
3. The step pattern of the two cycles in our notation (R, L, B, . for no footfall; one symbol per beat), counting a footfall for a beat if it lies within half a pulse (1/24 cycle) of it. Then: whether the pattern repeats every cycle, and in how many windows of the section the same pattern occurs.

Plus one index table (CSV) with one row per window: take, cycles, start, middle and end time and frame, cycle durations, step pattern, flags, and the times and frames of the eight beat onsets (the instants for the stills).

The separate candidates package (v3) does all of this and runs on its own, without integrating anything into your pipeline. The index CSV in it, `DEMO_synthetic_fig01i_candidates_index.csv`, is synthetic demo data; the real list comes from running it on the real data. If you prefer, make equivalent plots in your pipeline.

Then I choose take and first cycle (for example "BKO_E1_D1_02_Maraka, cycle 7"), select and edit the stills and stick figures for those two cycles, and send them to you.

The step pattern here is a selection aid only. The analysis of record counts footfalls in the drum-derived pulse bins.

---

## 6. Consistency checks before you send figures

- Page size equals the figure size; Arial installed for the final export, embedded; text selectable.
- Text 5–7 pt, letters 8 pt bold; lines within 0.25–1 pt (exceptions in 3.1).
- Colours only from section 3.4; no transparency; reference lines behind the data.
- The same stream has the same colour, icon and marker in every figure.
- The same cycle boundaries in all figures, including ED Fig. 1.
- Fig. 2a take = Fig. 1 take; Fig. 4a example = one cycle of the Fig. 1 take.
- Fig. 3 tiers 1–2 identical to Fig. 2c, d.
- Phase plots: no straight line or band across the cycle from the wrap-around margins (3.8).
- Fig. 2a, b: no events at negative phase; b shows all cycles of each take; densities from the cycles shown, closed at phase 1; dots in b 0.4 pt (footfalls 0.54 pt).
- Fig. 1: photo crops checked (head in e, microphone and piezo in f); clipped strokes in 1j reported; 1i leg rows without mean, the detection joint as the thick line.
- Period plots: density beyond the x range reported per row.
- ED Fig. 5: piece names on, panel order a Suku, b Manjanin, c Maraka, d Wasulunka (a quick check: 14, 5, 8 and 6 takes).
- ED Fig. 1: n = 33, no tempo spikes left, gaps where cycles are missing.
- ED Figs 3, 4: beat bins shaded `#EEEEEE` behind the reference lines, in both rows, the beat-1 bin at both ends, no boundary lines; ED Fig. 3 per piece, ED Fig. 4 averaged across the dancer's pieces. Percentages without the word "mock", from the event counts in each piece's own bins; the `% mock (D47)` note and the mock mark in the source data only while the numbers are mock (2.10, 4.7). No shading in Figs 2, 3 or ED Fig. 2.
- n values for all caption placeholders (#) reported.
- ED figures: JPEG 300 ppi, RGB, at most 10 MB.
- Compare each figure with its mock-up (`mockups/`): boxes, labels and markers in the same places; no clipped labels at the edges.
- Source-data Excel for every figure.

---

## 7. Open decisions

| # | Question | Default until decided | Who |
|---|---|---|---|
| D32 | Fig. 1 take (Suku take 1 or Maraka take 2) and the two cycles | – (section 5) | Rainer, from the candidate plots |
| D42 | 17 BVH joints or 14 of 17 sensors in the analyses and Fig. 1h, i | 17 joints | Sagar |
| D43 | Revised periodicity rule for motion (ego-centred frame, stricter first peak) | hold the final rerun of Fig. 4b, c and ED Fig. 7 | Rainer, Sagar (Nori later) |
| D44 | Fig. 4b example source (style is agreed: mono): the Fig. 1h stick figures at beats 1–4, as the caption says, or the E2 D3 14 figures | the Fig. 1h figures once they exist; E2 D3 14 as stand-in | Rainer |
| D45 | Fig. 4d song excerpt: take and two cycles | the Fig. 1 take if its vocals are clear | Rainer |
| D47 | Pulse and beat binning (2.10): binning rules v2, set by Rainer on 20 Dec (rule A, nearest pulse; rule B, nearest beat; shading in ED Figs 3, 4) | build rules v2 now; mock values until your event counts are in | Nori (confirm), Sagar (build) |
| D8 | Resampling unit and band type | takes within pieces; 95% CI | Nori |
| D19 | KDE kernel and bandwidth (Fig. 2a, b densities the same) | Gaussian, SD 0.012 (drums) / 0.016 (feet) cycles | Nori, Sagar |
| D20 | Local cycle duration for IOIs and periods | the cycle in which the interval begins | Nori |
| D25 | Fig. 2b cycles shown per take | Decided, 18 Dec: all cycles of each take (GR+IN); densities from the same cycles; dots 0.4 pt (footfalls 0.54 pt) | Rainer |
| D16 | ED Figs 3, 4 scaling | each row to its own maximum | Rainer |
| D17 | Bands in ED Figs 3, 4 | yes | Rainer |
| D34 | Small-n rows: band or thin take lines | band | Rainer, Nori |
| D33 | ED Fig. 5 x range | 0–1.3, as Fig. 2d (caption to drop "two cycles") | Rainer |
| D36 | ED Fig. 2 dash colour | dark stream shade (caption to say so) | Rainer |
| D37 | Fig. 4c example frames | Rainer provides | Rainer |
| D40 | Footfall IOIs beyond 1.3 cycles in Fig. 2d | not shown; caption note if more than 0.5% | Sagar |
| D35 | Fig. 1 photos embedded or placed in Illustrator | embedded | Rainer |
| D3 | Phase plots without y numbers | yes | Rainer |
| D28 | Mark density 1 in phase plots | no | Rainer |

---

## 8. Captions: what is done and what waits

Done in Draft 55 (tracked changes):
- Fig. 1i: vertical position, each joint relative to its mean over the two cycles, and the R.L. sentence.
- Fig. 2a: group dance; Fig. 2b: group dance and own solo turns combined.
- Fig. 3: drum row "taken from the same time spans as the footfalls while dancing" (was "all modes"), so that the first two rows repeat Fig. 2c, d.
- Fig. 4d: F0 contour only, also in Results and Methods.
- ED Figs 3, 4: "33% if evenly spread" for the percentages.

Waits for a decision:
- Fig. 1i and ED Fig. 7: joint names and numbers, and "single sensors" versus "single joints" (D42). The two captions also differ on the trunk now (Fig. 1i with head, ED Fig. 7 without).
- Fig. 1h–j and Fig. 2a: the take name (D32).
- Fig. 4b: example source (D44).
- ED Fig. 2: "Dashed black lines" (D36).
- ED Fig. 5: drop "and two cycles" if the axis stays at 1.3 (D33).

Done in Draft 56 (tracked changes, 19 Dec):
- Fig. 1i: "Thin lines, single sensors; thick lines, region means (trunk and arms) and the [toe] sensor from which footfalls are detected (legs, ticks)."
- Fig. 1j: "each scaled to the 95th percentile of its stroke peaks, so that the [#] loudest strokes are clipped".
- Fig. 2b: "for all cycles of the eight Maraka takes" (D25).
- ED Fig. 1: "[Gaps mark missing or excluded cycles.]"

Done in Draft 59, binning v2 (tracked changes, 20 Dec; `manuscript/binning_v2/`):
- Methods, "Pulse bins, beat bins and statistics": rules A and B, the numerical check, the two conservative checks, and the shading in ED Figs 3 and 4.
- Results: audiencing in beat-level beat bins.
- ED Fig. 3: "Grey shading: the four beat bins of each piece (Methods); percentages: share of events in them (33% if evenly spread)."
- ED Fig. 4: "Grey shading: the four beat bins, averaged across the dancer's pieces (per piece in Extended Data Fig. 3); percentages: share of events in the four beat bins of their own piece (33% if evenly spread; Methods)."
- All binned values are mock (yellow) until you compute them (list in the rules note).

To change after v5.1:
- Fig. 2b: n for all cycles of the eight takes (D25).
- Fig. 1i: the joint name for "[toe]"; Fig. 1j: the number of clipped strokes for "[#]".
- ED Fig. 5: probably nothing. In your V2, the top-left dundun peaks mainly at the beat and the top-right one has two equal peaks, the reverse of the caption (a Suku, both; b Manjanin, mainly at the beat). If a and b are swapped in the plot, the caption stays as it is; if not, I revise a and b.
