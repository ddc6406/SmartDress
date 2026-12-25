# DressCheck v3 electrode gauze

The throwaway half. The 35 x 35 mm board snaps on top through eight snaps; the electrodes underneath touch the fluid in the pad.

**Not built or tested. Phantom use only, never on a real wound.** The software checks cover spacing and alignment, not whether the sensors work.

## Files

- `print-and-stitch.pdf`: print at 100%, then check the 50 mm line with a ruler
- `cut-files/`: the same seven shapes as DXF and SVG
- `exploded-view.png`: how the layers stack
- `build/gauze.py`: regenerates everything from the v3 board's snap positions

## Layers, outside to skin

| # | Layer | Size (mm) | Material |
|---|---|---|---|
| 1 | Dock patch | 48 x 48 | 1 mm TPU or firm iron-on fabric, with 8 snap studs |
| 2 | Clear film | 80 x 80 | Transparent film dressing, sticky side down |
| 3 | Electrode sheet | 48 x 48 | Thin nonwoven, stitched with conductive thread |
| 4 | pH strips | two, 4 x 9 | See below |
| 5 | Absorbent pad | 50 x 50 | Gauze or foam, about 4 mm |
| 6 | Contact layer | 50 x 50 | Non-stick perforated film |
| 7 | Cover strip (over the film, beside the patch) | 24 x 14 | Same film as layer 2 |

Also: two small sealed 10k NTC thermistors with insulated leads (the board has 10k 0.1% partner resistors), thin insulated wire, conductive epoxy, and silicone sealant.

## The pH pair

- **Snap 7, sensing strip:** a carbon strip with a pH-sensitive coating. Polyaniline and iridium oxide are the usual research choices.
- **Snap 8, reference strip:** silver/silver chloride (Ag/AgCl).

Plain conductive thread cannot do either job.

**Lab plan to hand over:** `ph-lab/LAB-PLAN.md`

How to get them:
1. **Best first step:** buy flexible screen-printed carbon + Ag/AgCl electrodes, trim to 4 x 9 mm, and have the coating put on in a supervised university lab. I did not find a confirmed ready-made pH strip in this shape.
2. Do not make polyaniline at home. Its starting chemical, aniline, is toxic.

Limits to expect:
- In theory the signal is at most about 59 mV per pH unit at 25 C. Measure your own.
- A bare Ag/AgCl strip also reacts to salt level, so salt changes can look like pH changes.
- Readings drift. Calibrate every gauze in pH 4, 7 and 10 buffers, and again after a day.

## Build

1. Cut all seven pieces. Transfer the hole positions.
2. Stitch the three moisture patterns on layer 3. Different colours must never touch.
3. Fix the pH strips **under** layer 3, coated side facing the pad. At the grey end, bring the wire through the hole and join it to the coated side with conductive epoxy.
4. Seal both grey ends with silicone. Leave only the coloured 4 x 6 mm part bare.
5. Fit the snap studs to the dock patch. Join leads underneath as in the stitch guide: solid = thread, dashed = insulated wire.
6. Pass the leads through the film. The two temperature sensor holes are 2 mm because two wires share each; the rest are 1.5 mm. Use wire no thicker than 0.6 mm outside. Seal **all seven** holes with silicone.
7. Wound thermistor: run it through the slot in the pad, and set it at the centre on top of the contact layer.
8. Skin thermistor: run it to the bottom left corner, under the film's sticky border, touching skin.
9. Stack and press the film border down.
10. Press the cover strip over the two wires that run to the skin sensor, tight against the patch edge, and seal that edge with silicone. It is meant to stop them snagging.

## Test before snapping on the board

With a multimeter, gauze dry:

| Between | Expect |
|---|---|
| Any two of snaps 2, 3, 4, 7, 8 | No connection |
| Snap 1 and any of 2, 3, 4, 7, 8 | No connection |
| Snap 1 and 5 | About 10k at 25 C |
| Snap 1 and 6 | About 10k at 25 C |

Then wet the pad with saline. Snap 1 must **still** show no connection to 2, 3, 4, 7 or 8. If it does, fluid is reaching the temperature wiring, so throw that gauze away. Do not measure resistance across the pH strips once wet, because the meter's current can upset them.

## Known compromise

The skin sensor sits about 13 mm beyond the pad's corner, 48 mm from the wound centre, but under the dressing's own border. The original brief wanted it 30 to 40 mm beyond the dressing. Warmth trapped by the film may make the difference look smaller.
