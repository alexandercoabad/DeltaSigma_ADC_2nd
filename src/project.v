/*
 * Copyright (c) 2026
 * SPDX-License-Identifier: Apache-2.0
 *
 * CIC3 decimator for a 1-bit delta-sigma bitstream (R = 256 by default, 25-bit word, 16-bit output code sent serially; R = 512 with LOG2R = 9)
 * together with the standard-cell clock generator of the 1.8 V modulator (clkgen_sc.v).
 * ui_in[0]    : bitstream input (1 = high), sampled on every rising clock edge
 * ui_in[1]    : clock input of the clock generator (connect it to the same clock as clk; a separate pin so that clock-tree synthesis does not see the generator)
 * uo_out[0]   : SDO, the 16-bit code, MSB first, one bit per clock, once every R clocks (idle = 0)
 * uo_out[1]   : FS, frame sync: high during the first (MSB) bit
 * uo_out[7:2] : 0
 * uio_out[2]  : p1a   (early sampling phase)      uio_out[3]: p1ab (its complement)
 * uio_out[4]  : p1    (late sampling phase)       uio_out[5]: p1b  (its complement)
 * uio_out[6]  : p2    (transfer phase)            uio_out[7]: p2b  (its complement)
 * uio_oe[7]   : cc    (comparator clock; there is no free output pin left, so it leaves on the uio_oe[7] pin)
 * uio[1:0]    : unused inputs (output enable 0)
 * The pads of uio[7:2] are not meant to be used on a chip: these pins are wired inside the tile, not to pads.
 */

`default_nettype none

module tt_um_cic3_decimator (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  localparam LOG2R = 8;   // decimation ratio R = 2**LOG2R: 8 -> R = 256 (OSR 256, intended), 9 -> R = 512 (OSR 512); see docs/CIC3_NOTES.md
  localparam OUTW  = 16;

  wire [OUTW-1:0] code;
  wire        code_valid, sdo, fs;
  wire        p1a, p1ab, p1, p1b, p2, p2b, cc;

  // 28 Dec: pruned decimator with one shared comb subtractor (docs/CIC3_PRUNED.md); same ports as cic3_adc_out (rtl/cic3_adc_out.v, rtl/cic3.v are kept for reference and tests)
  cic3p_adc_out #(.LOG2R(LOG2R), .OUTW(OUTW), .P3(1), .PC(4)) u_dec (
      .clk       (clk),
      .rst_n     (rst_n),
      .din       (ui_in[0]),
      .code      (code),
      .code_valid(code_valid)
  );

  cic3_serial #(.OUTW(OUTW)) u_ser (
      .clk       (clk),
      .rst_n     (rst_n),
      .code      (code),
      .code_valid(code_valid),
      .sdo       (sdo),
      .fs        (fs)
  );

  clkgen_sc u_clkgen (
      .clk (ui_in[1]),   // NOT the clk pin: CTS would build clock trees through the generator; see docs/info.md
      .p1a (p1a),
      .p1ab(p1ab),
      .p1  (p1),
      .p1b (p1b),
      .p2  (p2),
      .p2b (p2b),
      .cc  (cc)
  );

  assign uo_out  = {6'b000000, fs, sdo};
  assign uio_out = {p2b, p2, p1b, p1, p1ab, p1a, 2'b00};
  assign uio_oe  = {cc, 7'b0000000};   // uio_oe[7] carries cc (see above); no other uio pin is an output

  // List all unused signals to prevent warnings
  wire _unused = &{ena, ui_in[7:2], uio_in, 1'b0};

endmodule
