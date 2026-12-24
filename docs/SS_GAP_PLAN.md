# ss/125 gap: what is excluded and what to run (24 Dec)

**Excluded by measurement (`sim/ota_gain.py`, the loop's own inverter OTA, replica-biased, no load):**

| corner | OTA DC gain at out = vcm | gain at out - vcm = -0.4 / 0 / +0.4 V | Iq |
|---|---|---|---|
| tt / 27 C | 116 | 73 / 116 / 119 | 45 uA |
| ss / 125 C | 98 | 54 / 98 / 94 | 86 uA |
| ff / -40 C | 121 | 84 / n.a. / 124 | 21 uA |
| ss / 27 C | 126 | | 31 uA |
| tt / 125 C | 89 | | 112 uA |

* The OTA's DC gain at ss/125 is 98, not about 20, so a finite-gain loss does not explain 66 dB (the behavioural model gives 89.8 dB at gain 60). The corner that is lowest is **tt/125** (89), not ss/125, and the SNDR of that corner is not known: the temperature may matter more than the process.
* The gain at the edge of the output swing (out1 swings about +-0.41 V = 1.03 Vref) drops to 54 at ss/125 (73 at tt). That is a mild large-signal nonlinearity, probably not 18 dB.

**Still open** (workflow `dsm2-ss-gap`, N = 8192, comparator gain 30000 so no metastable samples):
settling (half clock), switch Ron (ideal switches), second OTA size, sampling-phase timing, output swing (smaller Vref). See the header of the workflow for the reading of each case.
Also worth a run: **tt/125 and ss/27** (same workflow, change corner/temp): they separate temperature from process, which the table above says matters (Iq doubles from 27 C to 125 C).
