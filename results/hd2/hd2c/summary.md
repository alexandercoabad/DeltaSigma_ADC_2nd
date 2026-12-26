### tt/125, tone bin 7, input 0.15 V, kT/C + 100 uV reference noise, seed 1 (control with real blocks: 73.7 dB strict, HD2 -74.1 dBc)

| run | input (V) | strict SNDR (dB) | HD2 at bin 14 (dBc) | SNDR without HD2 (dB) | bin 1 (dBc) | attempts (end clock, complete) |
|---|---|---|---|---|---|---|
| idealboth | | SIM_ABORTED | | | | [(1227.1, False), (259.1, False), (110.1, False), (22.1, False)] |
| idealota | | SIM_ABORTED | | | | [(860.44, False), (308.2, False), (4767.44, False), (145.2, False)] |
| idealsw | 0.15 | 73.6 | -73.8 | 86.3 | -111.8 | [(8322.0, True)] |

HD2 that disappears when one block is made ideal locates the source in that block.
