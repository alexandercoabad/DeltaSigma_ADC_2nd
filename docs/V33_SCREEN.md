# 3.3 V thick-oxide option for the cold-corner problem (28 December 2026)

Idea: the 1.8 V loop fails at ss/-40 C and 1.62 V because the self-biased inverter OTA needs Vgs(N) + Vsg(P) inside the supply (1.3 uA per OTA). With 3.3 V and the g5v0d10v5 devices there should be more headroom. This is a Sky130 test of that idea; it is not an IHP result.

## What was done (lessons rule: short screens before any matrix)
1. **Static screen** (`sim/ota_cs_dc.py ... inv` with `DEVSET=5v0`, one run per corner; OTA L 2 um, W 16/64 um): stage + 1/4 replica supply current, peak gain.

| corner | VDD (V) | current (uA) | peak gain |
|---|---|---|---|
| ss/-40 C | 2.97 | 144 | 207 |
| ss/-40 C | 3.30 | 263 | 173 |
| tt/27 C | 3.30 | 304 | 140 |
| tt/125 C | 3.30 | 291 | 111 |
| ss/125 C | 2.97 | 166 | 135 |
| ff/125 C | 3.63 | 456 | 95 |

   The 1.8 V OTA had 1.3 uA at ss/-40 C, 1.62 V. No starvation at 3.3 V. The static curve alone did not predict the cold HD3 of the 1.8 V loop (-90 dBc static against -59 dBc in the loop), so this is a necessary screen, not proof.
2. **Aliveness** of the differential loop (`run_dsm2_fd.py`, `DEVSET=5v0`, N = 512, noiseless, Vref 0.3 V, 0.15 V per side, tone bin 7): ss/-40 C at 2.97 V and tt/125 C at 3.3 V both run; outputs swing 0.99 and 0.70 of Vref (differential, integrator 2: 0.67 and 0.70), no latch mid-levels, no feedback mismatches. SNDR of a 512-clock run is not meaningful.
3. **Supply current of the loop** (mean, noiseless, N = 512): 634 uA at ss/-40 C 2.97 V, 1285 uA at tt/125 C 3.3 V (about 4.2 mW; the 1.8 V differential loop took 1.08 mA, 1.9 mW, at tt/125 C). OTA_SCALE 0.5 is the default of `amp_core.py`; a smaller OTA was not tried.

## Code change
`sim/common/amp_core.py`: `mos()` now clamps the channel length to the minimum of the device set (`LMIN`, 0.5 um for thick oxide; no change for 01v8 where LMIN = 0.15 um), because the comparator/latch cells use 0.15 and 0.3 um. Nothing else was changed: capacitors, Vref, switch sizes (tg_scale 16 gives 8/24 um), CMFB (cmfb_w 20, 1 MOhm) are those of the 1.8 V loop, so the only changes are devices and supply.

## Not yet known
The N = 8192 results: workflow `dsm2-v33` (10 jobs: ss/-40 C 2.97 V at both tone bins and 0.15/0.25 V, and tt/27, tt/125, ss/125, ff/125, tt/-40, ff/-40 at 0.25 V, bin 5). Read the output SNDR against 74 dB and compare with the 1.8 V table (tt/125 87.2, ss/125 87.9, ff/125 84.8, ss/-40 54.0 dB). Not modelled: level shifters between the 3.3 V analog and the 1.2/1.8 V digital side, kT/C and reference noise only (no device noise), single seed, no layout. Whether the shuttle provides a 3.3 V analog supply is unchecked.
