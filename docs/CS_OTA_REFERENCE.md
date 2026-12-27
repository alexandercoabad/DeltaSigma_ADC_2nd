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

## Transient
See `docs/CS_OTA_FINDING.md` ('Quick transient check'): `dsm2-cs3` (N = 1024, no noise, 5 corners, ideal vs 230 kOhm) shows all loops alive, the same out1/out2 undershoot below ground at the warm corners and HD3 -31 to -35 dBc with either reference. At ss/-40 the resistor reference drew 153 uA against 192 uA with HD3 -34.8 against -32.4 dBc. The reference is not what limits this loop. `dsm2-cs2` (N = 8192) was not run.

## Not shown
Noise and area of the reference, supply rejection of the bias node (a resistor reference makes the load current follow Vdd directly), mismatch of the mirror, start-up of the reference, any SNDR or HD3 number.
