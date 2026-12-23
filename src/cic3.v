// 3rd-order CIC decimator for a 1-bit delta-sigma bitstream (generalises ../1v8 rtl/cic2.v).
// Hogenauer register width: Bmax = Bin + N*log2(R) = 1 + 3*8 = 25 bits (R = 256, N = 3).
// din: 1-bit modulator output, 1 = high. Integrators and combs use modular two's-complement arithmetic,
// so integrator overflow is harmless as long as the final word fits W bits.
// dout = sum of the last 3R-2 input bits weighted by the CIC3 impulse response, range 0 .. R^3 (2^24 for an all-ones input at R = 256).
module cic3 #(
    parameter LOG2R = 8,                 // R = 2**LOG2R (8 -> R = 256)
    parameter W     = 3*LOG2R + 1        // register width (25 for R = 256)
) (
    input  wire         clk,
    input  wire         rst_n,           // active-low synchronous reset
    input  wire         din,
    output reg  [W-1:0] dout,
    output reg          dvalid           // one-clock pulse when dout is updated (fclk/R)
);
    reg [W-1:0]      i1, i2, i3;         // integrators (run at fclk)
    reg [W-1:0]      c1_d, c2_d, c3_d;   // comb delays (run at fclk/R)
    reg [LOG2R-1:0]  cnt;
    wire             tick = (cnt == {LOG2R{1'b1}});
    wire [W-1:0]     i1_n = i1 + {{(W-1){1'b0}}, din};
    wire [W-1:0]     i2_n = i2 + i1_n;   // non-delaying cascade, as in cic2.v
    wire [W-1:0]     i3_n = i3 + i2_n;
    wire [W-1:0]     c1   = i3_n - c1_d;
    wire [W-1:0]     c2   = c1   - c2_d;
    wire [W-1:0]     c3   = c2   - c3_d;

    always @(posedge clk) begin
        if (!rst_n) begin
            i1 <= 0; i2 <= 0; i3 <= 0; c1_d <= 0; c2_d <= 0; c3_d <= 0; cnt <= 0; dout <= 0; dvalid <= 1'b0;
        end else begin
            i1  <= i1_n;
            i2  <= i2_n;
            i3  <= i3_n;
            cnt <= cnt + 1'b1;
            dvalid <= tick;
            if (tick) begin
                c1_d <= i3_n;
                c2_d <= c1;
                c3_d <= c2;
                dout <= c3;
            end
        end
    end
endmodule
