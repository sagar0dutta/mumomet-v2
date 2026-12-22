# Fig. 1h stick figures (BKO_E1_D2_04_Maraka, group-dance cycles 2–3, Nyouma Kouyate)

For Sagar, from Rainer. 20 December 2026. Eight stick figures, one per beat onset, at the same instants as the stills in `../fig01h_stills/common_height/`. Style "regions" (specification 3.12), with smaller dots.

## Files

| File | What it is |
|---|---|
| `Fig1h_stick_1.svg` … `_8.svg`, `.pdf` | Vector drawings, 20 mm high, ready to place |
| `Fig1h_stick_1.png` … `_8.png` | Same, transparent PNG at twice the stills' pixel grid (709 ppi, 558 px high) |
| `Fig1h_sticks_E1D2_04.json` | Joint positions, same format as materials 1.3 (see below) |
| `Fig1h_sticks_row_check_600dpi.png`, `.pdf` | Stills row above the stick row at print size (19 mm per beat), with the two floor lines in red |

## What was done

- Joint positions were read from the eight MVN stick-figure renders (`Stick-fig_1.jpg` … `_8.jpg`). Only the legs were changed (variant ii): the hip joints sit 3 cm further out on each side, and each leg turns 2° outward at the hip, so the ankle moves another 3 cm out and the knee about half of that. The feet move rigidly with the ankle; nothing moves vertically. This stands in for the MVN re-render with corrected hip width after 10 January 2027.
- 17 dots: trunk 3 (Hips, T8, head), each arm 3 (shoulder, elbow, wrist), each leg 4 (hip, knee, ankle, toe).
- Colours as in specification 3.4: trunk `#2E6B3A`, left arm `#997700`, right arm `#D4B84A`, left leg `#803800`, right leg `#E8A673`, neck-to-shoulder and pelvis-to-hip segments `#BBBBBB`. The trunk line runs through the drawn spine joints (L5, L3, T12) without dots.
- Head dot: at the top of the head segment, as in the mock-up. The BVH Head joint (base of the skull) is about 1 mm lower at print size; both are in the JSON.
- Neck point: only the start of the grey shoulder segments. In the renders it is hidden in the cluster of overlapping markers at the upper trunk, so it is set 30% of the way from T8 to the Head joint. T8 itself is read from the drawing.
- Sizes: segments 0.75 pt, round caps and joins. Joint dots 1.5 pt with a 0.3 pt white edge (1.8 pt outer); head dot 2.0 pt with a 0.3 pt white edge (2.3 pt outer). These are smaller than the 2.0 pt dots of specification 3.12.

## View

The MVN renders are ego-centred. Each pose is seen from the dancer's front, with travel and turns removed: the hip and shoulder widths are the same in all eight frames. So the dancer's right side (light colours) is always on the viewer's left. The stills show her in the room instead, and in stills 6–8 she has turned away from the camera. The caption says this (below).

## Geometry, the same as the stills

- Canvas: 279 px = 20 mm high at 354.33 ppi, the stills' grid. Widths: 119–165 px (8.5–11.8 mm).
- One scale for all eight frames. The lowest ink (the toe dot's edge) sits 4 px above the bottom edge, as the stills' feet do. The tallest frame (beat 1, raised hand) has 6 px headroom, and there is 3 px margin left and right.
- Placement: as the stills, with the top at the row top (y 108.5) and the left edge 0.4 mm right of the beat line. Both rows then have the same floor line within their rows, and the dancer and the stick figure are about the same height (row check). In stills 6–8 she looks up to 1.7 mm taller, probably because she is nearer the camera.
- This replaces two rules in the specification for Fig. 1h: 4.1 (left edge 1.2 mm right of the beat line) and 3.12 (tallest frame = row height − 0.8 mm, lowest joint on the bottom edge).

## JSON

A list of eight frames, as in materials 1.3: `xy` in canvas pixels (W × H, y pointing down), `labels` as index chains (`head` neck → Head → head top, `trunk` neck → T8 → T12 → L3 → L5 → Hips, `hips`, `R_arm`, `L_arm`, `R_leg`, `L_leg`), `viewer_left_is_right: true`. Added: `names` (one per point), `dots` (the 17 dot positions), `head_dot`, `floor_y` (y of the lowest joint centre, the same in all frames), `beat`, `cycle`, `beat_in_cycle`, `ppi`.

Fig. 4b does not use these: it keeps the E2 D3 14 Maraka figures (D44, decided 20 Dec 2026).

## Caption text for h (Draft 59, with the tracked insertions; hip sentence dropped 20 Dec 2026)

h, Video stills (top) and motion-capture stick figures (bottom) at the eight beat onsets. The motion-captured dancer here is Nyouma Kouyate. The video shows her movement in space, including travel and turns (in stills 6–8 she has turned away from the camera). The stick figures are ego-centred: travel and turns are removed, so that each figure stands on the same floor line and faces the viewer (her right side on the viewer's left), and they show posture only.

No mention of the widened hips is needed once the MVN re-render with the corrected hip width replaces these figures. Only if these stand-in figures go into print, add to Methods: "In the Fig. 1h stick figures, the legs are drawn slightly wider apart than recorded (hip joints 3 cm and ankles 6 cm further out on each side), because the body model places the feet too close together in this take; all analyses use the recorded positions."
