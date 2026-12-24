# Transistor-level comparator (`real_latch=1` in `sim/dsm2_sc.py`)

Replaces the behavioural comparator (tanh of out2 - vcm, hold switch) so the loop no longer depends on how the model resolves a close decision.
* **Circuit:** StrongARM dynamic latch (tail nfet 4/0.15 on clock `pl`, input pair 4/0.3, cross-coupled 2/0.15 pairs, four reset pfets, 5 fF loads), a NAND SR latch that holds the decision until the next evaluation (it replaces the hold capacitor), then the existing two inverters (`qb`, `q`). Evaluates 0.10 to 0.20 T. `lp` falls when out2 > vcm, which gives `q = 1`.
* **Options:** `real_latch=1`, `lat_vos=<V>` (offset in series with the out2 input).
* **Includes** the kickback of the input gates onto out2. **Does not include** device mismatch (so no random offset) or noise; use `lat_vos` for offset.
* **Checked here (tt/27, 60 clocks, 1.024 MHz):** the first 22 decisions are identical to the behavioural loop (gain 30000) and all 12 decisions I compared against sign(out2 - vcm) agree, with out2 within 0.1 mV between the two models; after about 22 clocks the bit streams differ, as expected for a chaotic loop (the latch's kickback changes out2 by tens of microvolts). No SNDR has been measured with it yet.
* **To run:** workflow `dsm2-latch` (N = 8192; tt/27, ss/125, ff/-40; ss/125 with +20 mV, -20 mV and +50 mV offset). Acceptance: SNDR within a few dB of the behavioural comparator at each corner, `n_feedback_mismatch` = 0, and the offset cases not worse by more than a few dB (a 1-bit quantizer after two integrators should tolerate tens of mV).
