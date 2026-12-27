# The 2.6 kHz spur at ss/-40 is HD3 of the tone, and the header/footer width does not remove it (27 Dec 2026)

Data: dsm2-spur (7 of 12 jobs), dsm2-spur2 (7 of 7), dsm2-fd5 (10 of 13). I re-read the summaries and recomputed the decimated output SNDR with sim/cic3_eval.py; the numbers below are from those tables.

## It is HD3, not an idle tone
- Input 3 mV: no spur at 2625 Hz (largest bin 3625 Hz, -88 dB re an ideal half-scale tone).
- Tone moved from 875 to 1375 Hz: no spur at 2625 Hz.
- At 0.25 V (83 % of full scale) the spur at 2625 Hz is -46.3 dBc re the tone and the decimated output SNDR is 64.7 dB although the in-band SNDR reads 89.9 dB. HD3 grows 13 dB for an amplitude step that a cube law would give 9 dB.
- It falls with temperature and current: -70.9 dBc at ss/0 (28 uA), -65.4 at ss/-20 (17 uA), about -59 at ss/-40 (11 uA, earlier runs), and the largest bin at ss/-40 and 1.8 V (69 uA) is -85.5 dBc at 3250 Hz, below any HD3. tt/125 at 0.27 V (90 % of full scale): -79.5 dBc, output SNDR 86.4 dB.
- (The -44.6, -69, -64 and -84 dBc quoted from a different window in the message of 27 Dec differ from these table values by 1 to 2 dB.)
- The output SNDR at ss/-40 is the same for all seeds and resistors of dsm2-fd5: 76.5, 76.8 and 77.1 dB (in-band strict 84.7 to 89.5 dB). The in-band SNDR does not see HD3 of a tone above about 670 Hz, because 3 x f lands above 2 kHz; the decimator folds it back.

## Widening the header and footer does nothing (dsm2-spur2, N = 4096, tone bin 3 = 750 Hz, HD3 at 2250 Hz)
| run | Idd (uA) | HD3 (dBc re tone) | output SNDR (dB) |
|---|---|---|---|
| ss/-40, 60/20, 0.15 V | 11 | -58.7 | 70.7 |
| ss/-40, 120/40, 0.15 V | 11 | -58.6 | 70.3 |
| ss/-40, 240/80, 0.15 V | 11 | -58.7 | 70.8 |
| ss/-40, 60/20, 0.25 V | 10 | -46.3 | 58.2 |
| ss/-40, 120/40, 0.25 V | 10 | -46.3 | 58.2 |
| tt/125, 120/40, 0.15 V | 898 | -83.3 (largest bin) | 86.8 |
| tt/-40, 60/20, 0.25 V | 119 | -79.8 (largest bin) | 90.2 |

Note: the in-band strict SNDR of these N = 4096 runs (64.6 dB and so on) is a window-leakage artefact: HD3 at bin 9 sits next to the band edge (8 bins) and the Hann window spreads it into bin 8. Use the output SNDR. The output SNDR here (70.7 dB) is not comparable with the 76.9 dB of the 875 Hz runs: the tone and HD3 frequencies differ, so the decimator folds HD3 to a different place. tt/-40 at 0.25 V and tt/125 at 0.27 V are fine, so the failure is confined to the cold slow corner (ss/0 to ss/-40) in these data; ss/125, ff and 1.98 V were not run at large amplitude.

## What limits the current (docs/OTA_BIAS_DC.md)
The OTA's quiescent current is 1.3 uA at ss/-40 (1.62 V) with 60/20 or 240/80 headers, and 326 uA at ff/125. The PMOS core device, not the header, limits it. Low-threshold core devices raise the cold current 20 to 80 times and cut the corner spread from 250x to 4 to 6x in the static check. `dsm2-lvt` tests that in the loop (22 jobs).

## dsm2-fd5 (10 of 13 jobs)
- Sense resistor: 1 MOhm is as good as 5 MOhm at every corner within the seed scatter (strict SNDR: ss/-40 89.5 against 87.1 and 86.6 at 5 MOhm; tt/-40 85.3 against 81.0, 83.3, 85.8; ss/125 83.4 against 84.8; tt/125 86.3 against 86.8 and 84.2). 2 MOhm is not better than 1 MOhm (84.7 at ss/-40, 83.7 at tt/-40). The static screen predicted a gain loss at 1 to 2 MOhm; the loop shows none. 1 MOhm is about 500 squares instead of 2500.
- Seed scatter at tt/-40 at 5 MOhm: 81.0, 83.3, 85.8 dB (range 4.8 dB). The 81.0 dB of dsm2-fd4 was the low end of a seed spread, not a weak corner.
- OTA width +2 % at 1 MOhm: 85.0 dB.
- No files again from fd5_rs5e5, fd5_mmcs3, fd5_mmcs3_rs1e6 (with fd4_w20_rs5e5 and fd4_mmcs3 before): five failures, all with the same two settings (500 kOhm sense resistor; Cs of the n side 3 % larger). dsm2-fd5b reruns the three with the memory fix and a log.
- Why the long runs died (dsm2-cic at N = 16384, dsm2-spur jobs): ngspice kept every node of the circuit in memory; resources.log of dsm2-spur2 showed 9.8 of 15.7 GB used at N = 4096, and I measured about 2 MB per clock locally. sim/run_dsm2_fd.py now has a `save` line (nine vectors); the bit stream is identical and the peak at 392 clocks went from 927 to 175 MB.
