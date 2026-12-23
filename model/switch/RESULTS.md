# Switch test: one SC sampling branch (Cs 4 pF, Ci 8 pF, ideal high-gain amp), 1.024 MHz, single-ended, sky130 tt 27 C
Switch = nfet W/0.15 + pfet 3W/0.15 transmission gate. "sc" = width multiple of the 0.5/1.5 base (sc 4 = 2/6 um).
Input 0.4 V amplitude around 0.9 V. HD in dBc of the per-cycle charge transfer.

| case | HD2 | HD3 | note |
|---|---|---|---|
| all switches ideal (1 kohm) | -105 | -108 | test floor (T = 244 ns run: -128/-123) |
| sc 1, tone 1 kHz (N=1024) | -69.5 | -48.7 | |
| sc 4, tone 1 kHz (N=1024) | -82.5 | -88.3 | |
| sc 1, tone 4 kHz (N=256) | -73.8 | -48.6 | step 0.195 V vs 0.200 ideal |
| only SW1 x4 / SW2 x4 / SW3 x4 / SW4 x4 | -79.8/-74.7/-70.6/-77.8 | -53.7/-54.5/-52.9/-52.9 | no single switch is the cause |
| sc 1, early bottom-plate off vs on (T=976 ns) | -59.1 vs -59.2 | -47.1 vs -46.9 | tone 40 kHz; early clock changes nothing |

Waveforms at sc 1: tau about 90 ns in phase 2 (Ron of SW3+SW4 about 20 kohm in series with Cs); 4.5 tau in the phase window, about 1 % unsettled and signal dependent.
NOT done: ss/125 C and ff/-40 C corners (ngspice did not finish in 400 s here); run swtb.py in Actions.
This is a stand-in branch, not the 2nd-order loop netlist: the absolute dBc will differ from the loop's.
