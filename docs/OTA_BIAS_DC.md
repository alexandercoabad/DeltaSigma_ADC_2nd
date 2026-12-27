# OTA quiescent current across corners, and why widening the header and footer does nothing (27 Dec 2026)

Static operating point of the vcm replica in ngspice (`sim/ota_replica_dc.py`). The replica is a quarter of the OTA core with the same stack (header, PMOS, NMOS, footer; PMOS and NMOS gates tied to the drain node = vcm), so 4 x the replica current is the quiescent current of one OTA (the loop draws that in each of its four OTAs plus the CMFB inverters, replica and latch). This is a DC operating point only: no gain, linearity or settling. Entries: current of one OTA and vcm.

| variant | ss/-40 C/1.62 V | ss/125 C/1.62 V | tt/125 C/1.8 V | tt/27 C/1.8 V | ff/-40 C/1.98 V | ff/125 C/1.98 V |
|---|---|---|---|---|---|---|
| base WP 80 / WN 80, header 60 / footer 20 | 1.3 uA, 0.55 V | 47.3 uA, 0.60 V | 147.4 uA, 0.67 V | 64.5 uA, 0.64 V | 131.1 uA, 0.70 V | 326.2 uA, 0.74 V |
| header 240 / footer 80 | 1.3 uA, 0.55 V | 51.8 uA, 0.59 V | 172.0 uA, 0.66 V | 70.5 uA, 0.64 V | 146.4 uA, 0.70 V | 399.5 uA, 0.73 V |
| WP 240 | 2.4 uA, 0.57 V | 80.0 uA, 0.64 V | 240.4 uA, 0.73 V | 110.1 uA, 0.68 V | 220.0 uA, 0.74 V | 513.5 uA, 0.82 V |
| WP 240 WN 160, header 240 | 3.4 uA, 0.55 V | 127.8 uA, 0.61 V | 411.6 uA, 0.68 V | 174.3 uA, 0.65 V | 358.5 uA, 0.71 V | 927.9 uA, 0.76 V |
| L 0.5 | 2.4 uA, 0.58 V | 98.1 uA, 0.64 V | 273.0 uA, 0.71 V | 123.0 uA, 0.68 V | 226.5 uA, 0.72 V | 563.6 uA, 0.79 V |
| P-lvt 20 / N 80 | 49.4 uA, 0.69 V | 126.2 uA, 0.68 V | 246.1 uA, 0.73 V | 202.5 uA, 0.73 V | 369.7 uA, 0.78 V | 412.1 uA, 0.78 V |
| P-lvt 80 / N 80 | 108.7 uA, 0.73 V | 268.7 uA, 0.78 V | 524.2 uA, 0.87 V | 446.2 uA, 0.83 V | 814.2 uA, 0.89 V | 863.0 uA, 0.95 V |
| P-lvt 10 / N-lvt 10 | 29.2 uA, 0.68 V | 60.1 uA, 0.72 V | 112.4 uA, 0.79 V | 97.5 uA, 0.77 V | 176.0 uA, 0.83 V | 183.0 uA, 0.87 V |
| P-lvt 20 / N-lvt 20 | 57.2 uA, 0.67 V | 115.7 uA, 0.71 V | 211.3 uA, 0.79 V | 184.5 uA, 0.76 V | 330.2 uA, 0.82 V | 337.5 uA, 0.86 V |
| P-lvt 40 / N-lvt 40 | 105.5 uA, 0.66 V | 204.7 uA, 0.71 V | 376.1 uA, 0.80 V | 335.3 uA, 0.76 V | 604.9 uA, 0.82 V | 599.3 uA, 0.88 V |

Reading (static only):
- Header/footer 240/80 against 60/20 does not change the current at ss/-40 (1.3 uA either way), and adds 17 % at tt/125. The same in the loop (dsm2-spur2): Idd 11, 11, 11 uA at ss/-40 and HD3 -58.7, -58.6, -58.7 dBc; tt/125 898 against 809 uA. The header and footer are not what limits the current.
- At ss/-40 and 1.62 V the stack is limited by the core devices. vcm sits at 0.55 V, so the NMOS has Vgs 0.55 V and the PMOS about 1.07 V; the PMOS threshold is high when cold and slow, and WN = WP here, so the PMOS is the weak device (my reading, from the operating point; not shown by a device-level analysis). Widening the core only helps slowly (WP 240: 2.4 uA; WP 240 / WN 160: 3.4 uA; L 0.5: 2.4 uA) because the current is in weak inversion.
- Low-threshold core devices (sky130_fd_pr__pfet_01v8_lvt / nfet_01v8_lvt; OTA_PLVT / OTA_NLVT in sim/common/amp_core.py) lift the cold current by 20 to 80 times and shrink the corner spread from about 250x (1.3 uA at ss/-40, 326 uA at ff/125) to about 4 to 6x. P-lvt 10 / N-lvt 10 gives 29 uA at ss/-40 and 112 uA at tt/125, which is below the 147 uA of today's OTA at tt/125.
- Not shown: the loop. Gain, the output swing (vcm moves from 0.55-0.67 V to 0.66-0.8 V), noise and leakage of LVT devices, mismatch. `dsm2-lvt` runs the loop.
