# DressCheck v3 case: print, build and check

43 x 43 x 17.3 mm. **Not built or tested yet.** All strengths are computer estimates.

**Practice phantom only. Never use it on a person, and never plug in USB while the gauze is on anyone.**

![Case](case.png)

## Do these three things first

1. **Have someone qualified in battery electronics check the design.**
2. **Do the drop test** (below) with a dummy cell before a real cell goes in.
3. **Keep every loose coin cell, spares too, locked away from children.** If one is swallowed, go to hospital now.

## Print

Open the 3MF files in Bambu Studio. They already carry the walls and infill. All parts are PETG at 0.2 mm layers, with no supports.

| File | Parts | Plastic |
|---|---|---|
| `1-case-base-CLEAR-petg.3mf` | Base | **Clear** PETG, so the status lights show through |
| `2-lid-door-tray-button-petg.3mf` | Lid, battery door, cell tray, button | Any color of PETG |

Dry the PETG first and print the door slowly. A poorly bonded door could break at about a third of the strength of a good one. If the warnings on the door or lid cannot be read, print them again. `stl/` has single parts, but STL files do not carry the settings.

## Buy

| Item | Number |
|---|---|
| LIR2450 rechargeable cell, and a charger made for LIR2450 cells | 1 each |
| M2 x 8 countersunk screws (door) | 2 |
| M2 nuts, 1.6 mm thick (door) | 2 |
| M2 x 10 pan head screws (case) | 4 |
| M2 x 2 heat-set inserts, 3.2 mm hole (door) | 2 |
| M2 x 3 heat-set inserts, 3.2 mm hole (case) | 4 |
| Phosphor bronze strip, spring temper, 0.2 x 3 mm | about 60 mm |
| Foam disc, 14 mm across, 1 mm thick, sticky on one side | 1 |
| Polyimide (Kapton) tape, threadlocker | 1 each |

**Never put in a CR2450.** It fits, but it is not rechargeable and could burst in the charger.

## Build, with no cell fitted

1. **Inserts.** Melt the two short ones into the lid under the door screws, and the four longer ones into the lid from below. None may stick up out of its hole.
2. **Tape the board.** Put two layers of polyimide tape over **Q6**, the small chip beside the + pad. One of its pins connects straight to the battery's minus side, ahead of the protection chip. Put two layers over the processor's metal lid too.
3. **Bend the strips** to match the 3D model. Fit each one over its two pegs under the tray, then melt the pegs over.
4. **Tape the + strip** all the way round, edges and underside too. Leave bare only the contact bump and the foot that touches the + pad.
5. **Put it together.** Board into the base, then the tray, button and lid. Do up the four screws from below. Check that the tip of the + strip is behind the lid's lip.
6. **Door screws.** Push each screw through the door and add its nut. Set the nut's lower face **6.0 mm below the top of the screw head**, measured with calipers. Fix it with a tiny drop of threadlocker, keep that off the plastic, and let it cure. Tug each screw to check that it stays on.
7. **Foam disc** in the middle of the door's inside face.

## Meter checks before the first cell

Set the meter to beep mode. Do these with the battery door open, touching the bare contact bumps.

- [ ] **+ strip to - strip: does not beep, even while you gently push the + strip with a plastic stick**
- [ ] + strip to the USB socket's metal shell: does not beep
- [ ] - strip to the USB socket's metal shell: does not beep

Then check that both strips really press on their pads. Loosen the lid and look for a bright contact mark on each pad.

If anything is wrong, do not fit a cell.

## Drop test

Fit a dummy cell: a 24.5 mm wide, 5 mm thick stack weighing about 5 to 6 g, such as one coin with card discs. Do up both door screws. Drop the case ten times from 1 m onto a hard floor, on a different side each time. Reject the case if the door opens, has any play, or shows a crack at the hook.

## Every time you change the cell

- **Do up both door screws.** One is not enough. Check that the door has no play.
- Put the + side up.
- Take the cell out if the case gets warm, wet, dropped or cracked.
- Keep fluid off the snaps. It could creep through the holes to the board.

## Estimated strength

| Test | Load | Result | Target |
|---|---|---|---|
| Door, 1 m drop | 135 N | 2.1 times | 2 |
| Lid, 1 m drop | 135 N | 2.5 times | 2 |
| Pull the case off its snaps | 36 N | 4.0 times | 3 |

The first two figures are for a good print. A poor print would break under that drop load (at about 0.7 and 0.8 of it), which is why the drop test matters. The tests leave out the screws, glue, inserts and melted pegs.

The orange button means "new dressing fitted". It has no printed label, because beside the warning it read as "PHANTOM ONLY NEW".

## Risks that remain

- The four case screws also open the way to the cell, and they come right out.
- The + strip is bent by hand, so its position depends on careful work.
- There is no fuse in the USB input.
- The checks on this design can miss things.
