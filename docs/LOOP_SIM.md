# 2nd-order loop, transistor level (ngspice, Sky130 01v8, 1.8 V, OSR 256, 1.024 MHz)

Files: `sim/dsm2_sc.py` (netlist), `sim/run_dsm2.py` (run + FFT), `sim/diag_metrics.py`, `sim/summarize_diag.py`, `sim/collect_diag.py`, workflow `.github/workflows/dsm2-loop.yml`, results in `results/sim2/` (`diag/SUMMARY.txt` lists every diagnostic run).

## What is in the netlist
Transistor level: both integrators' OTAs (custom 20/20 um, L 0.5 um inverter OTA with header and footer, as the 1.8 V project), the vcm replica, every transmission-gate switch, the DAC mux, the latch switch and bit buffers.
Ideal or behavioural (declared): clock phases (PULSE sources), the comparator decision (tanh of out2 - vcm), Vin and +-Vref sources (referenced to the replica vcm), capacitors (no parasitics), 10 GOhm leak resistors across each OTA.
Loop: a1 = Cs1/Ci1 = 3.5 pF / 10 pF = 0.35, a2 = 2 pF / 4 pF = 0.5, Vref +-0.4 V, input 0.2 V (-6 dBFS), tone 375 Hz (bin 3 of 8192).
**No thermal or kT/C noise** (ngspice transient has none), so these numbers are the deterministic loop, an upper bound for a noisy one. TT, 27 C, single runs.

## Result
| Case | SNDR in 2 kHz band | ENOB |
|---|---|---|
| Behavioural loop, same coefficients, no noise (`model/dsm2_behav.py`, gain 117) | about 90.7 dB | 14.8 |
| **Transistor-level, 4x switches (nfet 2 / pfet 6 um), 50 pF decoupling on vcm, N = 8192** | **84.2 dB** | **13.7** |
| Transistor-level, plain switches (2x, no vcm capacitor), N = 8192 | 53.5 dB | 8.6 |

Harmonics (N = 2048, tone 1.5 kHz, single bins, so +-5 dB or more of run-to-run variation): ideal switches -75 / -80 dBc (HD2 / HD3); real switches without a vcm capacitor -52 / -56; with 50 pF on vcm: 2x switches -77 / -75, 4x switches -82 / -79. 10 pF and 20 pF (4x): -76 / -74 and -68 / -70. In the N = 8192 run the 3rd harmonic is at -91 dBc and the largest other in-band bin at -86 dBc.

## What caused the 53.5 dB
The OTA is not the limit (ideal switches give the behavioural level). The common-mode node vcm is the output of a self-biased replica inverter, so it has an impedance of a few kohm, and it had no capacitor. Each clock, charge from the sampling capacitors (several pC, depending on the input and the previous bit) is dumped onto vcm when the top-plate switch closes, and vcm bounces; the references and the input are referenced to it, so the bounce is signal dependent. Wider switches dump the charge faster, so before the fix they made it worse (HD3 -56, -44, -38 dBc at 2x, 4x, 8x). With vcm held, wider switches help, in line with `SWITCH_FINDING.md`; that single-branch test had an ideal vcm, which is why it missed this. With the capacitor, 1x switches still give -55 / -62 (incomplete settling), so both fixes are needed.

## Not done / caveats
* ss/125 and ff/-40 corners: not run here. Use the `dsm2-loop` workflow (job `corners`).
* The capacitor size is not optimised: 10 pF was not worse than 20 pF within the run-to-run variation (N = 2048), so a few tens of pF probably suffices; 50 pF is the tested value. It is a large area (a MOS capacitor at about 8 fF/um2 would be about 6000 um2 for 50 pF). A larger vcm replica or a buffer is the alternative.
* Not simulated: noise, layout parasitics (clock-generator timing, capacitor top-plate parasitic), mismatch, the real comparator, and the 2.048 MHz clock.
* A single 8192-sample run of a chaotic loop; run-to-run spread of the first-order loop was several dB.
