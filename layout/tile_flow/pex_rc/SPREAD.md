# Single-run spread of the tile SNDR (TT, 27 C, 3.3 V, 4096 samples, 0.4 V, 10 GOhm out-g path)

> **Full-size tile numbers.** This file describes the earlier full-size-OTA tile (Dec 2026). The half-size tile figures are in the top-level README and ; numbers below were not regenerated.
Same netlist (`tile_pex_pruned.spice`, wiring C, junction areas) at other coherent input bins (`run_spread.sh`):
| input | SNDR |
|---|---|
| bin 7, 1.75 kHz (repo run) | 56.39 dB |
| bin 9, 2.25 kHz | 57.34 dB |
| bin 11, 2.75 kHz | 57.47 dB |
| bin 5, 1.25 kHz | FAILED: ngspice stopped at 0.97 ms of 4.06 ms (timestep too small) |
| bin 13, 3.25 kHz | FAILED: ngspice stopped at 47 us of 4.06 ms (timestep too small) |
One netlist varies by about 1 dB across tones, so the 48.5 to 58.8 dB spread between the five TT netlist variants (pexp 56.4, pexn 58.8, rcs 51.8, rcsn 54.4, rcs0 48.5) is not an input-tone effect. Analysis choice alone (Hann/Blackman, +-2/+-3 signal bins) moves the saved bitstreams by under 1 dB.

## Time-step sensitivity (30 Nov 2026)
Tile netlist `pexp`, TT, 4096 samples, 10 GOhm path: the bitstream at a time step of T/25 is identical (0 of 4096 bits differ) to the T/50 run (56.39 dB), so the SNDR is not limited by the step size between these two.
A finer T/100 could not be run: ngspice stopped at 1.518 ms of 4.06 ms ("timestep too small") with reltol 1e-4 and again with 1e-5; reltol 1e-5 plus abstol 1e-13 stopped at 35 us. The 10 dB spread between the netlist variants is therefore not an artefact of the step size in the tested range, but a finer-step or tighter-tolerance confirmation was not possible.

## Resolution of the wire-resistance question (30 Nov)

Single runs cannot resolve it, and this repo does not claim they do.

- `tools/mc_ideal.py`: an ideal first-order loop (no circuit, same Hann/band analysis as `tb_top_sndr.py`), 300 random start states: mean 56.9 dB, SD 2.7 dB, range 52 to 66 dB. A spread of several dB between netlists is intrinsic to one run.
- The same pex netlist with real resistors (rcs, 51.8 dB) and with all 604 resistors set to 1 mOhm (rcs0, 48.5 dB) differ in the opposite sense to a resistor penalty; pexp (56.4 dB) vs rcs0 differs by 7.9 dB with no resistor difference.
- Physical bound: worst signal path RC about 0.1 to 0.18 ns against a 488 ns clock half period.

Conclusion: no measurable effect is expected, but it is a bound and not a measurement.

### Paired 200-clock run (tools/wr_delta.py, 0.4 V, 1.75 kHz, 10 GOhm out-g)
g (integrator input) with wire R is 2.5 mV above rcs0 (R shorted), constant over the run; rcs0 vs pexp differ by 0.02 mV. v(out) then drifts apart (5 to 40 mV over 28 clocks) as the loop absorbs the offset; bits diverge at clock 29 (rcs vs rcs0) and 57 (rcs0 vs pexp). Bit density 0.680 / 0.675 / 0.675. Reading: an inverter-threshold offset of 0.3 % of Vref from supply IR drop; no settling or gain signature. Limited to 200 clocks, one stimulus.
