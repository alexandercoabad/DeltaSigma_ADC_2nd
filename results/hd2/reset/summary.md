### Start-up of the L1_W80 OTA at ss/-40 and ss/125 (1.62 V), tone bin 3, 0.15 V, N = 4096

| run | reset clocks | initial state | verdict | strict SNDR (dB) | mean Idd (uA) | out1 / out2 low-rail fraction | longest same-bit run | attempts |
|---|---|---|---|---|---|---|---|---|
| ss125_rst0_ic0 | 0 | 0 V | alive | 80.1 | 110 | 0.00 / 0.00 | 6 | [(4226.0, True)] |
| ss125_rst0_icmid | 0 | 0.8 V | alive | 78.0 | 110 | 0.00 / 0.00 | 7 | [(4226.0, True)] |
| ss125_rst0_icnom | 0 | nominal OP | alive | 79.5 | 110 | 0.00 / 0.00 | 6 | [(4226.0, True)] |
| ss125_rst0_ictop | 0 | 1.62 V | alive | 81.3 | 110 | 0.00 / 0.00 | 7 | [(4226.0, True)] |
| ss125_rst8_ic0 | 8 | 0 V | alive | 79.1 | 110 | 0.00 / 0.00 | 6 | [(4226.0, True)] |
| ss125_rst8_icmid | 8 | 0.8 V | alive | 78.5 | 110 | 0.00 / 0.00 | 7 | [(4226.0, True)] |
| ss125_rst8_icnom | 8 | nominal OP | alive | 81.1 | 110 | 0.00 / 0.00 | 7 | [(4226.0, True)] |
| ss125_rst8_ictop | 8 | 1.62 V | alive | 79.9 | 110 | 0.00 / 0.00 | 7 | [(4226.0, True)] |
| ss40_rst0_ic0 | 0 | 0 V | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| ss40_rst0_icmid | 0 | 0.8 V | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| ss40_rst0_icnom | 0 | nominal OP | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| ss40_rst0_ictop | 0 | 1.62 V | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| ss40_rst8_ic0 | 8 | 0 V | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| ss40_rst8_icmid | 8 | 0.8 V | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| ss40_rst8_icnom | 8 | nominal OP | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| ss40_rst8_ictop | 8 | 1.62 V | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |

A reset is justified if every rst 8 row is alive at both corners and its SNDR is close to the best rst 0 alive row. rst 0 rows show which start states trap the loop.
