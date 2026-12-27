// Pruned, time-shared CIC3 decimator with the output code of cic3_adc_out (drop-in: same ports).
// Differences from cic3.v + cic3_adc_out.v (same transfer function, same LOG2R, same OUTW):
//  1. ONE comb subtractor, used three times in the three clocks after the decimation tick (the combs run at fclk/R, so there is time). The three comb delay registers form a ring that rotates once per step.
//  2. Hogenauer pruning: integrator 3 keeps W-P3 bits and drops P3 low bits of its input; the combs work on WC = W-PC bits (PC low bits dropped at the comb input). Defaults P3 = 1, PC = 4 are for LOG2R = 8, OUTW = 16
//     (tools/hogenauer.py computes them for other settings). P3 = PC = 0 gives full-width registers and a bit-exact copy of cic3_adc_out (test/tb_cic3p.v, tools/cmp_cic3p.py).
//  3. The 25-bit dout register and the 16-bit code register of the old pair are gone: the comb result register x holds the word until the next tick, and the serializer loads code while code_valid is high.
// Start-up: code_valid also pulses once (code 0) at cnt == 3 right after reset, before the first decimation tick; the receiver ignores the first 3 words anyway, as for cic3_adc_out.
// Timing: code_valid is high during the clock with cnt == 3 (4 clocks after the tick that ends the decimation period); in cic3_adc_out it is high one clock after the tick. The code values are the same
// (P3 = PC = 0) or within the pruning error (see docs/CIC3_PRUNED.md).
module cic3p_adc_out #(
    parameter LOG2R = 8,
    parameter OUTW  = 16,
    parameter P3    = 1,                          // low bits dropped at the input of integrator 3
    parameter PC    = 4                           // low bits dropped at the input of the first comb (PC >= P3)
) (
    input  wire              clk,
    input  wire              rst_n,
    input  wire              din,
    output wire [OUTW-1:0]   code,
    output wire              code_valid
);
    localparam W  = 3*LOG2R + 1;                  // full Hogenauer width
    localparam W3 = W - P3;                       // integrator 3
    localparam WC = W - PC;                       // combs
    reg [W-1:0]       i1, i2;
    reg [W3-1:0]      i3;
    reg [WC-1:0]      x, cd0, cd1, cd2;           // comb running value and the ring of delays (c1_d, c2_d, c3_d)
    reg [LOG2R-1:0]   cnt;
    wire              tick  = (cnt == {LOG2R{1'b1}});
    wire              step  = (cnt == 0) | (cnt == 1) | (cnt == 2);
    wire [W-1:0]      i1_n  = i1 + {{(W-1){1'b0}}, din};
    wire [W-1:0]      i2_n  = i2 + i1_n;                      // non-delaying cascade, as in cic3.v
    wire [W3-1:0]     i3_n  = i3 + i2_n[W-1:P3];
    wire [WC-1:0]     xin   = i3_n[W3-1:W3-WC];
    wire [WC-1:0]     diff  = x - cd0;
    always @(posedge clk) begin
        if (!rst_n) begin
            i1 <= 0; i2 <= 0; i3 <= 0; x <= 0; cd0 <= 0; cd1 <= 0; cd2 <= 0; cnt <= 0;
        end else begin
            i1 <= i1_n; i2 <= i2_n; i3 <= i3_n;
            cnt <= cnt + 1'b1;
            if (tick) x <= xin;
            else if (step) begin
                x <= diff; cd0 <= cd1; cd1 <= cd2; cd2 <= x;
            end
        end
    end
    assign code_valid = (cnt == 3);
    localparam SH = 3*LOG2R - OUTW - PC;                       // x holds the word >> PC; the code is the word >> (3*LOG2R - OUTW)
    wire [WC-1:0] sh = x >> SH;                                // 0 .. 2^OUTW
    assign code = (sh > {{(WC-OUTW){1'b0}}, {OUTW{1'b1}}}) ? {OUTW{1'b1}} : sh[OUTW-1:0];
endmodule
