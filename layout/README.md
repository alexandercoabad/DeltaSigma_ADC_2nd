# Layout of the analog blocks at working point D (Sky130 1.8 V, 01v8 devices)

Sizes are those of the simulated circuit at point D (`sim/common/amp_core.py`, `sim/dsm2_sc.py`: OTA core 80/80 um L 0.5, header 60, footer 20, vcm replica 1/4, 16x transmission gates, StrongARM latch, 50 pF on vcm).
Each folder is a copy of the repo's per-cell generator with the parameters changed (the repo's `design/params.py` is not in this repository, so the sizes are written in each `build.sh`). Every folder has a `check.sh` that prints a PASS/FAIL line.
Run: `PATH=$HOME/openeda/magicinst/bin:$PATH PDK_ROOT=$HOME/openeda/pdk/share/pdk bash <folder>/check.sh` (tg16: `check_x16.sh`).

| Cell | Devices | Size (um) | Magic DRC | KLayout deck | Netgen LVS | Fault injections (must fail LVS) |
|---|---|---|---|---|---|---|
| `ota80` OTA core | mp, mn 80/0.5 (16 x 5), header 60, footer 20 | 26.3 x 40.6 = 1068 um2 | 0 | 0 | match | en/enb swapped, wrong width: both detected |
| `vcm80` vcm replica | 20/20, header 15, footer 5 | 16.8 x 40.7 = 685 um2 | 0 | 0 | match | 4 of 4 detected; DC self-bias equals the extracted 80 um OTA to 0.0 mV (TT/SS/FF) |
| `tg16` switch x16 | nfet 8/0.15 (2 fingers), pfet 24/0.15 (4 fingers) | 6.96 x 8.19 = 57 um2 | 0 | 0 | match | 4 of 4 detected (gates swapped, pfet w, nfet w, one S/D strip unwired) |
| `latch` | StrongARM + NAND SR latch + 2 inverters, 28 devices | 55.6 x 23.7 = 1317 um2 | 0 (flat) | 0 | match | 4 of 4 detected |
| `mim50` vcm capacitor | 50 unit MIM (cap_mim_m3_1 22.2 x 22.2), 5 x 10 | 128.4 x 273.5 = 35107 um2 | 0 | 0 | match | 4 of 4 detected; extracted 50.0 pF |

## Limits (read before quoting)
- Schematic-versus-layout and rule checks only. No parasitic extraction, no post-layout simulation, no matching or noise work.
- The DAC multiplexer (two x16 transmission gates, `dp` and `dn`) has no cell of its own: it is two instances of `tg16`; it is not assembled or wired here. The Cs/Ci capacitors and the clock generator come from the earlier cells (`layout/mim`, `layout/clkgen_sc`) and were not redrawn for point D. There is no tile assembly.
- Changes to the repo's generators: `tg_mf/make_tg_mf.tcl` now takes the finger pitch from L (L + 0.29 um), uses narrower metal-1 pads, via rows 0.5 um from the centre and a li patch inside the guard-ring li (the 5 V version failed DRC at L = 0.15). `vcm/gen_vcm.py` straps keep 1.25 um instead of 0.75 um from the ring-tie column. The latch device order in `comp_sch.spice` is a seeded shuffle (seed 1): the router left one M2 spacing error with the original order.
- The 50 pF capacitor as MIM is 35,000 um2, about the area of a whole 1x2 tile; a MOS capacitor would be about 6,000 um2 but is not linear and gives about 15 % less at vcm 0.7 V (measured in the 1.8 V first-order repo). That choice is open.
- Netgen merges parallel fingers and units, so LVS checks total W/L and count, not the finger split.
