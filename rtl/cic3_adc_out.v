// OUTW-bit output code from the CIC3 word: the top OUTW bits of the 3*LOG2R-bit range 0 .. R^3-1, saturated at all-ones
// when the word equals R^3 (all-ones input). OUTW = 16 by default. NOTE: a Tiny Tapeout tile has 8 digital outputs, so a
// 16-bit code needs a mux or a serializer; that is a design decision still open (see docs/DESIGN_TARGETS.md).
module cic3_adc_out #(
    parameter LOG2R = 9,
    parameter OUTW  = 16
) (
    input  wire              clk,
    input  wire              rst_n,
    input  wire              din,
    output reg  [OUTW-1:0]   code,
    output reg               code_valid
);
    localparam W = 3*LOG2R + 1;
    wire [W-1:0] w;
    wire         v;
    cic3 #(.LOG2R(LOG2R)) u_cic (.clk(clk), .rst_n(rst_n), .din(din), .dout(w), .dvalid(v));
    wire [W-1:0] sh = w >> (3*LOG2R - OUTW);          // 0 .. 2^OUTW
    always @(posedge clk) begin
        if (!rst_n) begin code <= 0; code_valid <= 1'b0; end
        else begin
            code_valid <= v;
            if (v) code <= (sh > {{(W-OUTW){1'b0}}, {OUTW{1'b1}}}) ? {OUTW{1'b1}} : sh[OUTW-1:0];
        end
    end
endmodule
