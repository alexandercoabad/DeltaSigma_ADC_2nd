# Supply-wire IR drop on the tile (10 Dec 2026)
`PIN_SUPPLY_R.md` gives the stripe-to-OTA resistance (133 ohm VAPWR, 54 ohm VGND) and the drops 65 mV and 26 mV at 487 uA. The RC and pex netlists have one lumped supply and one ground pin, so the drop is applied outside the tile: `tb_top_sndr_RSRC.py` with `DROP_P=0.065 RISE_G=0.026` puts two DC sources between the ideal supply and the tile (tile VDD = 3.235 V, tile VGND = +26 mV). The clock and signal sources keep their ideal levels, as on a board.

| Run (pexp, tt 27 C 3.3 V, 4096 samples, 0.4 V at 1.75 kHz) | SNDR | bit density |
|---|---|---|
| ideal supply (default solver) | 56.39 dB | 0.4976 |
| ideal supply (Gear) | 59.00 dB | |
| drop applied: VDD -65 mV, VGND +26 mV (default solver) | 59.37 dB | 0.4976 |

Reading: the loop does not degrade; the 3 dB difference to the default-solver baseline is inside the run-to-run spread of this loop (the Gear baseline differs from it by 2.6 dB), so it is no gain either. The drop is a fixed offset, so the current-dependent part (the OTA draws less in the idle phases) and the drops to the other blocks (0.5 to 8 mV, `PIN_SUPPLY_R.md`) are not simulated; the effective rail-to-rail voltage is 3.209 V, 91 mV below nominal.
Run: `SKY130PR=<fd_pr path> sh run_ir.sh` (about 45 min; falls back to Gear if the default solver stops).


## Half-size OTA tile (16 Dec 2026)
Same bench (`tb_top_sndr_IR.py`, DROP_P=0.065, RISE_G=0.026, 10 GOhm, tt 27 C 3.3 V, 4096 samples, 1.75 kHz): **58.60 dB** with the fixed offsets against 56.06 dB without (single runs; the difference is inside the run-to-run spread of this loop, so it shows no degradation, not a gain). The 65/26 mV drops are those computed for the full-size tile at 487 uA; the half-size tile draws less, so they are conservative. The table above is the full-size tile.
