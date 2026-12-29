/*
 * Copyright (c) 2026 Alexander Co Abad
 * SPDX-License-Identifier: Apache-2.0
 *
 * Behavioural stub for the Tiny Tapeout flow: the real design is the hand-made layout in gds/ and lef/
 * (3.3 V second-order switched-capacitor delta-sigma modulator + CIC3 decimator macro, R = 256).
 */

`default_nettype none

module tt_um_alexandercoabad_dsm2_adc (
    input  wire       VGND,
    input  wire       VDPWR,    // 1.8 V power supply (decimator, clock generator, level-shifter low side)
    input  wire       VAPWR,    // 3.3 V power supply (modulator, level-shifter high side)
    input  wire [7:0] ui_in,    // ui_in[1] = clock-generator input (same 1.024 MHz clock as clk)
    output wire [7:0] uo_out,   // uo_out[0] = SDO, uo_out[1] = FS
    input  wire [7:0] uio_in,   // IOs: Input path (unused)
    output wire [7:0] uio_out,  // IOs: Output path (unused)
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    inout  wire [7:0] ua,       // Analog pins, ua[3:0] used
    input  wire       ena,      // always 1 when the design is powered
    input  wire       clk,      // 1.024 MHz decimator clock
    input  wire       rst_n     // reset_n - low to reset the decimator
);

endmodule
