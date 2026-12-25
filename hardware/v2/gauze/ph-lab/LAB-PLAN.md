# pH strips for the DressCheck v3 gauze: lab plan

**For the lab supervisor.** We need small batches of a two-strip pH sensor for a student prototype. It will be used on a wound phantom only, never on a person. Please choose the exact coating method, and approve it before we start.

## What we need

Make 6 pairs, so there are spares to compare.

| | Sensing strip (snap 7) | Reference strip (snap 8) |
|---|---|---|
| Size | 4 x 9 mm, about 0.2 mm thick, flexible | Same |
| Base | Screen-printed carbon on plastic film | Screen-printed silver/silver chloride |
| Active area | 4 x 6 mm | 4 x 6 mm |
| Other 3 mm | Bare for the wire joint, then sealed with silicone | Same |

## Coating choices for the sensing strip

| Option | Good | Watch for |
|---|---|---|
| **A. Ready-made polyaniline dispersion** (our suggestion) | Drop or brush on. No aniline handling | Must be the conductive, acid-doped form, or be doped afterwards. Check that it sticks when wet |
| B. Polyaniline grown on the strip | Common in research papers | Uses aniline, which is toxic. Trained staff only |
| C. Iridium oxide, electrodeposited | Usually stable | Costly, and needs a potentiostat |

## How the board reads it

- It measures the voltage between the strips and draws almost no current.
- The reference strip is held at about 1.65 V, so the pair must float. Do not ground either strip while the board is connected.
- Signals within about 1 V either way fit easily.

## Tests, in this order

Use a pH meter in **mV mode**. An ordinary multimeter can load the sensor and read wrong.

**Put the same amount of salt in every buffer** (9 g/L sodium chloride). Then measure each one's true pH with a calibrated glass electrode, because salt shifts it slightly. Otherwise a chloride change will look like a pH change.

| # | Test | Our target |
|---|---|---|
| 1 | Soak in salted pH 7 buffer until steady | Changes less than 1 mV in 5 min |
| 2 | Slope: pH 4, 7, 10, then back 10, 7, 4 | 45 to 60 mV per pH, same direction each time |
| 3 | Going up against coming back | Within 6 mV at the same pH |
| 4 | Pair to pair, same buffer | Record it. This shows if each gauze needs its own calibration |
| 5 | Salt: same pH, salt at 4.5, 9 and 18 g/L | Record it. See below |
| 6 | Drift: 24 h in salted pH 7 buffer | Under 12 mV |
| 7 | Bend 20 times round a 50 mm pipe, repeat test 2 | Slope within 10% |
| 8 | Repeat test 2 inside a wet gauze pad | Same slope, slower response |

These targets are our own choices for a prototype, not a medical standard. 6 mV is roughly 0.1 pH.

**About test 5:** in theory, a bare silver/silver chloride strip moves about 18 mV each time the salt doubles, which looks like about 0.3 pH. If that is too much, coat the reference with a salt-loaded membrane, such as polyvinyl butyral with sodium chloride, and repeat.

## Record results

Fill in `results.csv`, then run:

```
python3 analyse.py results.csv
```

It works out each pair's slope, offset, up/down gap and pass or fail for tests 2 and 3.

## Safety

- Follow the lab's rules, safety data sheets and waste rules. The supervisor has the final say.
- Coated strips are for the phantom only. None of this has been checked for skin contact.
