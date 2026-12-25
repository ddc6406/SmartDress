# DressCheck version 2 hardware

> The files here are named **v3** because it was our third board draft. The project calls it version 2: version 1 is the breadboard pod in the main README.

One rigid square, 59% less area than the draft before it. All sensing happens in the gauze, which snaps onto eight contacts underneath. Powered by an LIR2450 rechargeable coin cell.

**Not built or tested.** It passes the software checks only. Phantom use only, not for a real wound. The matching gauze design is in `gauze/`, and the case is in `case/`. This board's firmware does not exist yet.

## Files

- `dresscheck-v3.kicad_pro`: open this in KiCad
- `dresscheck-v3-schematic.pdf`: circuit, grouped by function
- `dresscheck-v3-board-3d.step`: for the case design
- `pictures/`, `factory/` (gerbers, parts list, placement)
- `build/check.py`: re-runs the board checks

## Snaps

Position in mm from the board centre, seen from the TOP, y downwards. For 7 mm snaps.

| Snap | Signal | x | y | Gauze side |
|---|---|---|---|---|
| 1 | Ground | -13.5 | 13.5 | Shared return for both thermistors. Keep insulated from fluid |
| 2 | Moisture pulse | 13.5 | -8 | Conductive thread |
| 3 | Centre moisture | 13.5 | 1.5 | Conductive thread |
| 4 | Edge moisture | 13.75 | 13.5 | Conductive thread |
| 5 | Wound temperature | -1.5 | 2.1 | Sealed 10k thermistor |
| 6 | Skin temperature | -3.5 | 13.5 | Sealed 10k thermistor |
| 7 | pH sensing electrode | -13.5 | -8 | pH-sensitive coated electrode |
| 8 | pH reference electrode | -13.5 | 1.5 | Ag/AgCl electrode |

## Rules for the firmware

1. **Charging:** **R3 is left off the board, so the charger cannot run.** Charge LIR2450 cells in a separate charger made for them. Fit R3 (20k) only once this rule is written, tested and checked by someone qualified. GPIO20 turns the charger on. Reading the cell once is not enough, because someone can swap the cell while USB keeps the board running. Turn the charger off every few seconds, read the resting cell again, and only carry on at 3.45 V or more and between about 10 and 40 C. Stop at any sudden jump or missing cell. A fresh non-rechargeable CR2450 reads about 3.0 to 3.3 V, and must never be charged. The thermistor TH1 is on the board, not on the cell, so it may miss a hot cell.
2. **Low battery:** shut down at 3.5 V, so a good cell stays above the charging limit. A cell below it needs an external Li-ion coin charger.
3. **pH:** set GPIO0, 1, 10 and 21 to inputs with no pulls and wait before reading pH. Otherwise the moisture circuit disturbs it. Read ADC channel 2 minus channel 3.
4. **Moisture:** pulse GPIO10 against GPIO21 for 0.2 ms or less, read within 0.1 ms of each edge, then swap direction. C24, C25 and C26 (1 uF) sit in series with snaps 2, 3 and 4 and block steady current, so a slow or steady signal reads as nothing.
5. **Radio:** use low Bluetooth power. The module peaks near 170 mA at 0 dBm, which is hard on a coin cell.

Pins: 0 centre moisture, 1 edge moisture, 2 red light, 3 cell temperature, 4 battery level, 5 motor, 6 SDA, 7 SCL, 8 green light, 9 button (hold at power-up to load code), 10 moisture pulse, 20 charger on, 21 moisture return. Lights are on when the pin is low.

## Before ordering

- 4-layer board, 0.15 mm tracks, 0.5/0.25 mm vias.
- Do the saline test first. R10 and R11 (4.7k) are a guess until then.
- Buy the snaps and check them against the 6.5 mm pads and 1.6 mm holes.
- Have someone who knows battery electronics review the charger and protection.
- Check that the assembly house leaves R3 off. It is missing from the parts list and placement file on purpose.

## Case

Print files, shopping list, build steps, meter checks and the drop test are in `case/README.md`. Do the meter checks before the first cell goes in.
