# Tiny Tapeout analog pin limits (500 ohm, 5 pF, 4 mA) checked on tile.gds (29 Nov 2026; capacitances recomputed 19 Dec 2026 from the half-size `pex/tile_pex.spice`, resistance bounds re-run on the half-size tile.gds: unchanged, the pin wiring is the same)

**Capacitance** (sum of all extracted capacitances touching the pin node, `pex/tile_pex.spice`, to every other node, so it is an upper bound on the load the tile puts on the pin):
| pin | net | C |
|---|---|---|
| ua[0] | vin | 34 fF |
| ua[1] | vrp | 31 fF |
| ua[2] | vrn | 32 fF |
| ua[3] | vcm | 61 fF |
| ua[4] | clk (3.3 V clock) | 49 fF |
| ua[5] | out (probe) | 303 fF |
All far below 5 pF. Note the 303 fF on ua[5] (326 fF with the full-size OTA) is the real integrator output node (the Cs/Ci array and OTA output hang on it), so a probe or board capacitance on this pin loads the integrator: use a high-impedance buffer, or leave the pin open.

**Resistance** (`pin_resistance_bound.py`: all met3/met4 metal connected to the pin through via3, counted as squares x 0.047 ohm plus 3.4 ohm per via3, which assumes the whole net is one series chain, so it over-estimates):
ua[0] 48 ohm, ua[1] 54 ohm, ua[2] 58 ohm, ua[3] 73 ohm, ua[4] 68 ohm: all well under 500 ohm.
ua[5] cannot be bounded this way: its connected metal includes the MIM plates of the capacitor array (11,896 via3 cuts in parallel), so the sum is meaningless. The routed wire from the pin to the OTA output is a few hundred um of 0.35 um met3/met4, expected a few tens of ohm, but this was not extracted with wire R (Magic `extresist`).

**Current**: the signals are microamp-level (vin, vrp, vrn sample into capacitors; vcm is the replica output; the clock pin drives one inverter). 4 mA is not approached. The 0.35 um power wires carry the modulator supply; no IR-drop or electromigration analysis was done.
