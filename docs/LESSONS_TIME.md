# Where the time went, and a screening rule (27 Dec 2026)

Written after asking why the 12-bit project took so long to settle on a configuration. Based on the project record, not a new measurement.

## Causes
1. **Analysis mistakes taken for circuit limits.** The 'bin-1 spur' was the mean removed before the Hann window; the 'lost loop' and 'lock-up' were ngspice early stops padded with the last value; SNDR definitions differed between tables and moving the tone between bins changed the numbers (`BIN1_FINDING.md`, `RERUN_FINDING.md`, `SS40_FINDING.md`). Each sent us into OTA and switch changes that could not fix it.
2. **Slow turnaround.** A transistor-level run takes 15 to 60 minutes locally; N = 8192 runs take hours on GitHub. Jobs were lost (fd4 3, fd5 3, fd6 15 of 24, spur 5 of 12, cic all); the noisy 512-clock local runs of 27 Dec produced nothing in 50 minutes. The author runs the workflows and returns zips, so each wrong guess cost hours.
3. **Good results at one corner.** tt/27 looked excellent (97 dB noiseless). The hard cases (ss/-40 at 1.62 V, the hot second harmonic) appeared only when corners and amplitude were swept. A 12-bit target at a slow, cold corner with a self-biased inverter OTA is the hard part of this design.
4. **Pivots and untested steps.** First order 10-bit, then second order 12-bit, layout, a differential loop, a common-source OTA, push-pull. The common-source stage went to a 14-job N = 8192 workflow before any cheap aliveness check, and a static DC check did not predict its failure (`CS_OTA_FINDING.md`). The cause of the 52.7 dB differential result was named before it was shown.
5. **No fast predictor.** The behavioural loop with the static curve gave HD3 -90 dBc at ss/-40, the transistor loop -59 dBc: topology ideas needed full simulation.

## Rule from now on
- Fix the SNDR definition, the tone bin and N before any circuit change; run the completeness check on every record.
- A new idea gets a short, noiseless run at the worst corner (ss/-40, 1.62 V) and one warm corner first; the full N = 8192 matrix only if that is alive and not at a rail.
- One change per run, with the expected result written down beforehand.
- Compare against the same table every time (inverter loop: tt/125 87.2, ss/125 87.9, ff/125 84.8, ss/-40 54.0 dB output at 0.25 V, bin 5).

Applied to the push-pull OTA (`PP_OTA.md`): screen first, then `dsm2-pp`.

## 28 December: solver stops

- A run that stops at random clocks on every retry setting is not random: repeat it once unchanged and compare the stop clocks. Identical clocks mean the netlist, not the machine, and more seeds or tolerances will not fix it.
- Try a tiny node capacitance (ngspice `.options cshunt=1e-15`) before loosening tolerances or switching to the trapezoidal integrator; check on a run that finishes without it that the result moves by less than 1 to 2 dB.
- Check the integrator swing in every run: loose and trapezoidal runs that gave 72.6 to 80.9 dB had a swing of 2.2 to 2.5 Vref against about 0.9 in the good runs.
- Write the signal level as a fraction of Vref (0.25 V per side = 0.83), not as 'half scale'.
