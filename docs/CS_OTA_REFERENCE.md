# Common-source OTA: a real mirror reference instead of an ideal current sink (27 Dec 2026)

`docs/CS_OTA_FINDING.md` (the first build) set the stage current with a diode-connected PMOS (1/8 of the load) fed by an IDEAL current sink. This step replaces the sink with a circuit.

## What changed (sim/dsm2_fd.py, option `ref_r`)
- `ref_r` (ohm) > 0: a resistor from vdda into a diode-connected NMOS (`ref_w` 10 / `ref_l` 2 um), mirrored 1:1 by a second NMOS to pull the diode PMOS. The reference current is about (Vdd - Vgs(N)) / `ref_r`. With `ref_r` = 230 kOhm the diode branch carries about 5 uA, and the load PMOS (8x) about 40 uA.
- `ref_r` = 0 (default) keeps the ideal sink, so `dsm2-cs` results are reproducible.
- Everything else (NMOS driver, PMOS load on the mirror bias node, vcm replica at 1/4 size, CMFB stages of the same design, self-bias leak) is unchanged.

## What the current depends on
The stage current is set by the mirror ratio (PMOS 40 um : PMOS diode 5 um) and the reference current, NOT by Vgs(N) + Vsg(P) of the stage itself. The reference current still depends on the supply and on one NMOS Vgs, so it is not constant: it follows (Vdd - Vgs)/R.

## Static check (sim/ota_cs_dc.py, REF_R env var; ngspice DC; one stage, NMOS 80/1.0, PMOS 40/1.0, supply current of stage + 1/4 replica + reference branch)
| corner | ideal sink (uA) | 230 kOhm reference (uA) | peak gain (230 kOhm) |
|---|---|---|---|
| ss/-40, 1.62 V | 50.1 | 43.1 | 159 |
| ss/125, 1.62 V | 51.9 | 50.9 | 136 |
| tt/27, 1.8 V | 49.3 | 55.5 | 160 |
| tt/125, 1.8 V | 50.3 | 59.7 | 144 |
| tt/-40, 1.8 V | 48.5 | 52.1 | 166 |
| ff/125, 1.98 V | 49.4 | 69.2 | 152 |
| ff/-40, 1.98 V | 47.0 | 60.9 | 173 |
With the resistor the total current spans 43 to 69 uA (+/-23 %) over the seven corners; the ideal sink spans 47 to 52 uA. The inverter OTA spans 1.3 to 326 uA per OTA over the same corners (`docs/OTA_BIAS_DC.md`). The gains here (136 to 173) are higher than the 89 to 105 in `CS_OTA_FINDING.md` for the same nominal sizes; I did not find the reason (the first build's run conditions, e.g. OTA_L, are not recorded), so treat both tables as single DC screens, not as agreeing numbers.
The static output at dv = 0 sits 400 to 560 mV below vcm: the replica and the stage differ in Vds, and at gain 140 to 170 that is a 5 to 8 mV input offset. In the loop the leak self-bias and the CMFB act on this; the transient runs decide whether it matters.

## Transient and the N = 8192 run with the real reference (dsm2-cs2, run 27 Dec; data in results/hd2/cs2/)
Same conditions as dsm2-cs (0.25 V, bin 5, noise, cmfb_w 20, one seed), `ref_r` 230 kOhm. Output SNDR (dB), resistor reference against ideal sink: ff/-40 74.5 (71.9), tt/-40 67.3 (67.4), tt/27 67.1 (68.4), ff/125 65.6 (66.2), tt/125 64.8 (64.3), ss/125 61.9 (62.6), ss/0 53.1 (53.3), ss/-40 43.9 (40.3); ss/-40 bin 7 54.9 (51.3), 0.15 V 62.0 (67.4), 0.28 V 36.0 (34.3). Supply current 153 (ss/-40) to 251 (ff/125) uA against 180 to 201 uA. Same failures as the ideal sink: out1 and out2 below ground (-0.28 to -0.30 V) at the warm corners, swing about 2 Vref, HD3 -35 dBc at ss/-40.
So the reference is not what limits the loop: a real resistor reference reproduces the ideal-sink results within seed scatter. The only point above 74 dB is ff/-40 (74.5 dB), a single seed at the fast cold corner.
Caveat: three ss/-40 rows (`ssm40`, `ssm40_i20`, `ssm40_i80`) are identical (34.7 dB, 153 uA) because with `ref_r` set the resistor sets the current and the `ota_cs` value is ignored; the 20 uA and 80 uA jobs are not variants. The `dsm2-cs3` N = 1024 screen (ideal vs resistor, 5 corners) is in `CS_OTA_FINDING.md`.

## Not shown
Noise and area of the reference, supply rejection of the bias node (a resistor reference makes the load current follow Vdd directly), mismatch of the mirror, start-up of the reference, any SNDR or HD3 number.
