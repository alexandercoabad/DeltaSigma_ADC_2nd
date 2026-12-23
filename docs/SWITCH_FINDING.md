# Sampling switches: the harmonic problem and the 4x width change

**Observed (user run, 2nd-order loop):** with ideal switches HD2 -75 / HD3 -80 dBc (behavioural level); with the real transmission gates -52 / -56 dBc. The OTA is therefore not the limit.

**Stand-in test (`model/switch/swtb.py`, not the loop netlist):** one switched-capacitor branch, Cs 4 pF, Ci 8 pF, ideal high-gain amplifier, 1.024 MHz, single-ended, input 0.4 V around 0.9 V, sky130 tt 27 C. TG = nfet W / pfet 3W, L 0.15 um.

| switch width | HD2 | HD3 |
|---|---|---|
| base (nfet 0.5 / pfet 1.5 um) | -69.5 dBc | -48.7 dBc |
| 4x (nfet 2 / pfet 6 um) | -82.5 dBc | -88.3 dBc |
| all switches ideal (test floor) | -105 | -108 |

* Cause in this test: **incomplete, signal-dependent settling.** The two switches in series with Cs give about 20 kohm at the base size, tau about 90 ns, only about 4.5 tau in the transfer window: about 1 % of the charge is left behind (step 0.195 V instead of 0.200 V), and it depends on the input level through Ron(Vin).
* Charge injection was not the limit: bottom-plate (early) clocking made no difference (HD3 -47.1 vs -46.9 dBc), and making any single switch 4x wider helps only a little, so all four need the width.
* **Change:** nfet 2.0 / pfet 6.0, L 0.15 for the four switches of the Cs branch (schematic `layout/tg_mf/tg_1v8_x4_sch.spice`). Cost: more clock-driver load and area (the 1.8 V base TG is about 134 um2 in the single-finger 3.3 V drawing, so a 4x 1.8 V cell is small next to the capacitors).

**Not done / not verified**
* The slow-hot (ss, 125 C) and fast-cold corners did not finish here (ngspice ran over 400 s). Run the `switch-corners` workflow (manual): widths 1, 2, 4, 8 at tt/27, ss/125, ff/-40. Choose the width from the ss/125 row.
* The stand-in is not the loop: absolute dBc will differ; the width needs to be re-checked in the extracted loop (`pex-tests`).
* The layout of the 2/6 um TG is not drawn; the clock-generator drive of the larger gates is not re-timed.
* This repository holds no 2nd-order loop netlist yet.
