// CIC3 decimator + serializer in one module (28 Dec, for the 1x1 tile). Same arithmetic as cic3p_adc_out (one shared comb subtractor, Hogenauer pruning P3, PC) but
// the 16-bit code is not copied into a shift register: the comb result register x holds the finished word from cnt = 3 until the next tick (cnt = 255), so the serializer reads it
// directly through a 16:1 multiplexer addressed by the decimation counter. This removes the 16 shift-register flops, their load multiplexers, the 5-bit bit counter and the code_valid logic.
// Output protocol (same as cic3_serial): SDO = the 16-bit code MSB first, one bit per clock; FS high during the MSB; SDO = 0 and FS = 0 otherwise; one word every R = 256 clocks.
// Timing: the word is sent at counter values 16 to 31 (the old pair at 4 to 20); SDO and FS are registered. Only LOG2R = 8 and OUTW = 16 are supported (the window is cnt[7:4] == 1).
// RST_DP = 1 resets the datapath registers (as before). RST_DP = 0 leaves integrators and combs unreset: the arithmetic is modular and the combs cancel any initial integrator state (the first
// three words after power-up are start-up words anyway), but a gate-level simulation then shows X in the words until X is flushed, which it never is for an accumulator. Default 1.
module cic3q_ser #(
    parameter LOG2R  = 8,
    parameter OUTW   = 16,
    parameter P3     = 1,
    parameter PC     = 4,
    parameter RST_DP = 1
) (
    input  wire clk,
    input  wire rst_n,
    input  wire din,
    output reg  sdo,
    output reg  fs
);
    localparam W  = 3*LOG2R + 1;
    localparam W3 = W - P3;
    localparam WC = W - PC;
    localparam SH = 3*LOG2R - OUTW - PC;
    reg [W-1:0]       i1, i2;
    reg [W3-1:0]      i3;
    reg [WC-1:0]      x, cd0, cd1, cd2;
    reg [LOG2R-1:0]   cnt;
    wire              tick  = (cnt == {LOG2R{1'b1}});
    wire              step  = (cnt == 0) | (cnt == 1) | (cnt == 2);
    wire [W-1:0]      i1_n  = i1 + {{(W-1){1'b0}}, din};
    wire [W-1:0]      i2_n  = i2 + i1_n;
    wire [W3-1:0]     i3_n  = i3 + i2_n[W-1:P3];
    wire [WC-1:0]     xin   = i3_n[W3-1:W3-WC];
    wire [WC-1:0]     diff  = x - cd0;
    generate if (RST_DP) begin : g_rst
        always @(posedge clk) begin
            if (!rst_n) begin i1 <= 0; i2 <= 0; i3 <= 0; x <= 0; cd0 <= 0; cd1 <= 0; cd2 <= 0; end
            else begin
                i1 <= i1_n; i2 <= i2_n; i3 <= i3_n;
                if (tick) x <= xin;
                else if (step) begin x <= diff; cd0 <= cd1; cd1 <= cd2; cd2 <= x; end
            end
        end
    end else begin : g_norst
        always @(posedge clk) begin
            i1 <= i1_n; i2 <= i2_n; i3 <= i3_n;
            if (tick) x <= xin;
            else if (step) begin x <= diff; cd0 <= cd1; cd1 <= cd2; cd2 <= x; end
        end
    end endgenerate
    always @(posedge clk) begin
        if (!rst_n) cnt <= 0; else cnt <= cnt + 1'b1;
    end
    // serializer: x >> SH is the 17-bit value 0 .. 2^16; 2^16 saturates to 65535 (same as cic3p_adc_out)
    wire [OUTW-1:0] code = x[SH +: OUTW];
    wire            sat  = |x[WC-1:SH+OUTW];
    wire            win  = (cnt[LOG2R-1:4] == 1);
    wire [3:0]      idx  = ~cnt[3:0];
    wire            bitv = code[idx] | sat;
    always @(posedge clk) begin
        if (!rst_n) begin sdo <= 1'b0; fs <= 1'b0; end
        else begin sdo <= win & bitv; fs <= (cnt == 16); end
    end
endmodule
