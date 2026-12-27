# Low-threshold core devices do not fix the cold corner: the loop is worse everywhere (dsm2-lvt, 27 Dec 2026)

22 jobs, N = 8192, tone bin 5 (625 Hz, so HD2 at 1250 Hz and HD3 at 1875 Hz are inside the band), 0.25 V per side (83 % of full scale; 0.15 V for two ss/-40 runs), cm_rs 1 MOhm, kT/C + reference noise, one seed. Variants: base = WP 80 / WN 80 normal threshold; A = P-lvt 10 / N-lvt 10; B = P-lvt 20 / N-lvt 20; C = P-lvt 20 / N 80 (normal NMOS). In every row below the in-band strict SNDR equals -HD3 (dBc): the SNDR is set by the third harmonic.

| corner (0.25 V) | base: SNDR / output SNDR / Idd | A | B | C |
|---|---|---|---|---|
| tt/125 | 80.2 / 87.2 / 808 uA | 60.4 / 69.6 / 602 | 61.1 / 70.3 / 1110 | 67.0 / 76.1 / 1323 |
| tt/-40 | 86.1 / 87.6 / 118 | 61.4 / 70.6 / 487 | 78.7 / 85.7 / 870 | 83.9 / 89.1 / 916 |
| ss/125 | 82.9 / 87.9 / 273 | 52.8 / 61.4 / 335 | 64.5 / 73.6 / 602 | 69.7 / 78.5 / 698 |
| ff/125 | 76.8 / 84.8 / 1743 | 59.6 / 68.8 / 958 | 59.1 / 68.3 / 1779 | 64.9 / 73.9 / 2207 |
| ss/-40 | 44.8 / 54.0 / 10 | 28.0 / 37.2 / 227 | 30.9 / 40.1 / 456 | 25.2 / 34.4 / 387 |
| ss/-40 at 0.15 V | (not run) | 58.3 / 67.4 / 246 | 57.3 / 66.5 / 484 | (not run) |

(strict in-band SNDR / decimated 16-bit output SNDR, dB.) The LVT variants raise the cold current by 20 to 45 times as the static check predicted, and every one of them is worse than base at every corner, including the ones where base is fine. At ss/-40 and 0.25 V base itself fails (44.8 dB; 54.0 at the output), and so does every LVT variant, with 230 to 460 uA.

## Why (partly shown)
- The DC gain of the core is much lower with LVT devices (`sim/ota_gain_dc.py`, one OTA, gain at out = vcm): at tt/125 base 186, A 56, B 58, C 88; at ss/-40 base 222, A 87, B 87, C 137. A low-gain loop gives finite-gain harmonic distortion; this fits the tt/125 and ss/125 rows (HD3 -80 dBc for base, -60 to -67 for the LVT variants). I checked only the quiescent current before proposing LVT, not the gain; that was the gap.
- It does not explain ss/-40: A, B and C have gains of 87 to 137 and 230 to 460 uA there, but HD3 is -25 to -31 dBc, far worse than their own tt/125 rows. The LVT variants raise vcm from 0.55 V to 0.67 V and the integrator outputs reach 1.17 to 1.26 V (out1) and 1.12 to 1.26 V (out2). My earlier cold-switch study (docs/COLD_SWITCH.md) found a hole in the transmission-gate resistance near mid-supply (127 kOhm at 1.0 V at ss/-40, 4x width). A higher vcm and larger swing move the signals into that hole. This is a hypothesis; nothing here shows it directly.
- Base at ss/-40 at 0.25 V (44.8 dB) is probably a different failure (the 10 uA starves the OTA: settling or slew), consistent with HD3 improving when the current rises (ss/0 28 uA -70 dBc; 1.8 V 69 uA -85 dBc at 0.15 V).

## Where this leaves the ss/-40 corner
Not fixed. What is established: header/footer width does nothing (dsm2-spur2); low-threshold core devices as used here do not work (this run). What is not yet tried: a current-referenced bias (header and footer set as current sources from a mirror instead of tied to the rails, so that the quiescent current is set, not the threshold), a smaller amplitude, or accepting ss/-40 as a corner where the target is met only at about half scale (0.15 V per side gave 84 to 89 dB in band but 76.5 to 77 dB at the output because of HD3 at 2.6 kHz).

## Why a current-referenced header would not work either (27 Dec, DC operating point)
A header pfet whose gate comes from a mirror (an ideal 10 uA reference) in the vcm replica stack, ss/-40, 1.62 V: the mirror gate sits at 0.43 V (header fully on), the header goes to zero Vds (source 1.618 V of 1.62 V) and the stack carries well below 1 uA (vcm 0.548 V, the same as without the mirror). The stack is series header - PMOS - NMOS - footer with both core gates at vcm, so it needs Vgs(NMOS) + Vsg(PMOS) of the carried current inside VDD; at ss/-40 that sum is about equal to 1.62 V already near 1 uA. A current source in the header cannot add headroom. The static current of one OTA against the supply (sim/ota_replica_dc.py):

| VDD | 1.62 | 1.66 | 1.70 | 1.74 | 1.80 | 1.98 |
|---|---|---|---|---|---|---|
| ss/-40 | 1.3 | 2.2 | 3.6 | 5.8 | 11.5 | 61.5 |
| ss/-20 | 2.7 | 4.3 | 6.7 | 10.3 | 18.9 | 79.8 |
| ss/0 | 5.0 | 7.6 | 11.4 | 16.7 | 28.4 | 98.7 |
| tt/-40 | 2.4 | 4.0 | 6.5 | 10.4 | 20.1 | 91.8 |

(uA per OTA.) The current changes 9 times between 1.62 and 1.8 V at ss/-40. `dsm2-vmin` runs the loop at ss/-40 for 1.62 to 1.8 V to find the supply where the cold corner works.
