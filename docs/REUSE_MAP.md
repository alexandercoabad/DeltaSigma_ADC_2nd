# What was copied from DeltaSigma_ADC_1v8 and what has to change

Copied at the state of 23 Dec 2026. Scripts and schematics only: no GDS, no `.mag`, no images, no results, so every cell must be rebuilt and re-verified here.

| Here | From (1v8 repo) | Status |
|---|---|---|
| `layout/tg_mf`, `comp18`, `mim`, `ota`, `vcm`, `clkgen_sc` | `layout/<same>` | Generators, schematics and check scripts. Unchanged. `mim` needs new capacitor sizes (Cs 4 pF, Ci1 about 11 pF, second integrator TBD); `clkgen_sc` needs timing for 4 MHz; `ota` is the gain-117 OTA, swing and settling to be measured. |
| `tile_tools/` | `layout/tile1x2/*.py *.sh *.tcl` | Tile assembly, routing, LEF, schematic generator, check script (DRC, KLayout deck, flat LVS, fault injection). Hard-coded to the 1x2 tile and the 1v8 names; needs a new `topdef.py`. |
| `tile_tools/pex/` | `layout/tile1x2/pex/*` | Extraction, extracted-loop simulation, `capsearch.py`, hardened-clock netlist (`hardened_clk.py`), `pex_tests.py` including the speech and INL tests. All first-order specific netlist wiring; needs the 2nd-order loop. |
| `ci_templates/` | `.github/workflows/gds.yaml, ci.yml, pex-1x2.yml, pex-tests.yml` | Kept out of `.github/workflows` so they do not fail before there is a tile. Move them in once `info.yaml` is real. |
| `sim/analyze.py` | `dsm1/sim/analyze.py` | SNDR from a bit stream, with the band-edge fix. |
| `tools/setup_open_pdks.sh` | `tools/` | Installs Magic, the PDK and the checkers. |
| `rtl/cic3.v`, `cic3_adc_out.v`, `tb/tb_cic3.v`, `model/cic_model.py`, `model/run_check3.py` | new, derived from `rtl/cic2.v` and `model/cic_model.py` | RTL is bit-exact with the model (`make cic3`). Not synthesised. |
| `model/dsm2_*`, `model/sweeps/*` | user's sketches plus my extensions | `make behav`, `make settle`. |

## Lessons from the 1.8 V project to carry over
- Simulate with the real clock-generator cells in the loop from the start: the netlist of the clock generator changed the extracted SNDR by up to 19 dB at some tones.
- Single runs of a chaotic loop spread by several dB: use repeats with a changed amplitude, not one run per case.
- Keep each GitHub Actions job under the 345 minute limit: an extracted 4096-point case took about 2 h in the 1.8 V project.
