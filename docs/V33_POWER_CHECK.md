# 3.3 V tile: IR drop and current density of the power nets (30 December 2026)

Question: the power wires are 0.34 um wide with no straps (`V33_TOP_ROUTED.md`); is IR drop or electromigration a problem?

## Method (`tools/netregions.py`, `tools/irdrop2.py`)
- KLayout net extraction of the submitted GDS (flat, met1 to met4 and via to via3; the decimator macro only on met4, its internal std-cell rails are not analysed). The three power nets are taken from the clusters of the template stripes (VGND 296 to 298 um, VDPWR 302 to 304, VAPWR 308 to 310). Block-internal rails are included.
- The metal is rasterised at 0.085 um and solved as a resistor network (sheet resistance met1/met2 0.125, met3/met4 0.047 ohm/sq; via 4.5, via2 and via3 3.41 ohm per cut; typical values, not the extracted corner). The stripe ends (y < 8 and y > 218 um) are the ideal supply; stripe resistance itself is not modelled.
- Current sources at the power pins of each block (`layout/top/pins.csv`), **my assumption from the simulated totals, not a measurement**: worst case ff/125 C, 3.63 V, about 2.0 mA analog (`docs/V33_SCREEN.md`: 634 uA at ss/-40 2.97 V to 2014 uA at ff/125): OTA 0.40 mA x4, replica 0.10, CMFB 0.05 x4, comparator 0.05, level shifters 0.01 each; decimator 0.30 mA at 1.8 V (not simulated; a guess). A second run scales everything by 0.32 (about the ss/-40 current, 0.63 mA).

## Result
| | worst case (2.0 mA) | ss/-40 (0.63 mA) |
|---|---|---|
| VAPWR drop at OTA xo1p / xo2p / xo1n / xo2n | 64 / 60 / 46 / 34 mV | 20 / 19 / 14 / 11 mV |
| VAPWR drop at comparator, replica, CMFB | 39, 40, 28 to 41 mV | 12 to 13 mV |
| VGND rise at xo1p / xo2p / xo1n / xo2n | 37 / 34 / 25 / 20 mV | 12 / 11 / 8 / 6 mV |
| VDPWR drop at decimator pins / level shifters | 10 / 4 to 6 mV | 3 / 1 to 2 mV |
| worst OTA, supply plus ground | about 100 mV | about 32 mV (1.1 % of 2.97 V) |

IR drop is not a problem: the loop works down to 2.7 V in simulation, and the loss is largest only at the fast, hot corner where the supply is 3.63 V. Feeding the stripes from the bottom end only gives the same numbers (the trunks start near the bottom).

Electromigration: the DC current density in the trunk wires is high. 0.34 um wires carry about 1.5 mA (VAPWR) and 1.3 mA (VGND) at the worst case, 4.6 and 3.8 mA/um of width (met3 and met4); at the ss/-40 current the density is 1.5 mA/um or less. The hot spots are the trunks that leave the stripes: VAPWR met4 y = 37 um, x 233 to 277 (43 um); met4 y = 4 um, x 279 to 308 (29 um); met3 x = 277 um, y 4 to 41 (37 um). VGND met4 y = 40.5 um, x 229 to 296 (67 um); met3 x = 229 um, y 41 to 52 (11 um). Everything else stays below 3 mA/um. VDPWR is below 2 mA/um.
I could not retrieve the SkyWater DC electromigration limits, so I do not state a pass or fail: check these numbers against the limits in the SkyWater design rules for met3 and met4 at your junction temperature. If they are exceeded, widening the five trunk segments listed above (to about 1.2 um or two parallel wires) is local, but it changes the GDS and needs a new precheck and LVS.

## Limits
Currents are estimates, not extracted. Pixel size 0.085 um is coarse for 0.14 um features inside blocks. Peak current density near vias and pin landings is a crowding artefact of the model and is not used. li1 and local interconnect are not modelled. Decimator internals and the 1.8 V standard-cell rails are not analysed. Dynamic (switching) currents are not modelled; the comparator and level shifters draw short pulses.
