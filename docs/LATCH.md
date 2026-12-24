# Transistor-level comparator (`real_latch=1` in `sim/dsm2_sc.py`)

Replaces the behavioural comparator (tanh of out2 - vcm, hold switch) so the loop no longer depends on how the model resolves a close decision.
* **Circuit:** StrongARM dynamic latch (tail nfet 4/0.15 on clock `pl`, input pair 4/0.3, cross-coupled 2/0.15 pairs, four reset pfets, 5 fF loads), a NAND SR latch that holds the decision until the next evaluation (it replaces the hold capacitor), then the existing two inverters (`qb`, `q`). Evaluates 0.10 to 0.20 T. `lp` falls when out2 > vcm, which gives `q = 1`.
* **Options:** `real_latch=1`, `lat_vos=<V>` (offset in series with the out2 input).
* **Includes** the kickback of the input gates onto out2. **Does not include** device mismatch (so no random offset) or noise; use `lat_vos` for offset.
* **Checked here (tt/27, 60 clocks, 1.024 MHz):** the first 22 decisions are identical to the behavioural loop (gain 30000) and all 12 decisions I compared against sign(out2 - vcm) agree, with out2 within 0.1 mV between the two models; after about 22 clocks the bit streams differ, as expected for a chaotic loop (the latch's kickback changes out2 by tens of microvolts). No SNDR has been measured with it yet.
* **To run:** workflow `dsm2-latch` (N = 8192; tt/27, ss/125, ff/-40; ss/125 with +20 mV, -20 mV and +50 mV offset). Acceptance: SNDR within a few dB of the behavioural comparator at each corner, `n_feedback_mismatch` = 0, and the offset cases not worse by more than a few dB (a 1-bit quantizer after two integrators should tolerate tens of mV).

## Result (Actions run `dsm2-latch`, 24 Dec, N = 8192, 4x switches, 50 pF on vcm, deterministic, no noise)

| case | SNDR 2 kHz | ENOB | bit != feedback / mid-level | out1 / out2 swing (Vref) |
|---|---|---|---|---|
| tt / 27 C | 85.0 dB | 13.82 | 0 / 0 | 1.23 / 0.93 |
| ss / 125 C | 80.0 dB | 13.00 | 0 / 0 | 1.20 / 0.95 |
| ff / -40 C | 83.1 dB | 13.51 | 0 / 0 | 1.31 / 0.97 |
| ss / 125 C, offset -20 mV | 78.7 dB | 12.77 | 0 / 0 | 1.19 / 0.95 |
| ss / 125 C, offset +20 mV | 79.7 dB | 12.95 | 0 / 0 | 1.21 / 0.96 |
| ss / 125 C, offset +50 mV | 80.0 dB | 12.99 | 0 / 0 | 1.19 / 0.94 |

* With a regenerative latch the loop gives 80 to 85 dB over the three corners, no mismatched or mid-level samples. The ss/125 collapse seen with the behavioural comparator is gone for good.
* Offset: -20 mV costs 1.3 dB, +20 mV 0.3 dB, +50 mV none (the one-bit quantizer after two integrators is not sensitive to its offset). This is a systematic offset; random mismatch and noise are not simulated.
* ss/125 is still 5 dB below tt (80.0 against 85.0 dB). Cause not located; the OTA gain (98 against 116) and a slightly higher HD2 are candidates, neither tested.
* The output swing is larger than with the behavioural comparator (out1 1.20 to 1.31 Vref against 1.02 to 1.08): not explained yet. At ff the first stage reaches 0.52 V from vcm; the OTA gain at the edge of that range was 54 (ss/125) to 73 (tt) in `sim/ota_gain.py`.
* N+D to bin 64 is 63.6 to 66.7 dB against 67.7 to 68.5 with the behavioural comparator, and the 16-32 bin floor is about 3 dB higher (-61 to -64 against -65): the latch's kickback adds a little broadband error.
* These are noiseless, so they are ceilings: kT/C and OTA noise will lower them. The design target of about 90 dB is not reached by this loop at any corner.
