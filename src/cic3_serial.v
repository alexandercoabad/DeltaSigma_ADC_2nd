// Serializer for the CIC3 output code (a Tiny Tapeout tile has 8 digital outputs, so a 12 to 16-bit code leaves as a serial stream).
// Same clock as the decimator. On code_valid the code is loaded; the next OUTW clocks shift it out MSB first on sdo, and fs is high
// during the first (MSB) bit. A receiver samples sdo on each rising edge of clk (or after it, as the testbench does) when it sees fs.
// One word every R clocks (R = 256) and OUTW <= 16 bits, so the stream is idle (sdo = 0, fs = 0) the rest of the time.
module cic3_serial #(
    parameter OUTW = 16
) (
    input  wire            clk,
    input  wire            rst_n,
    input  wire [OUTW-1:0] code,
    input  wire            code_valid,
    output reg             sdo,
    output reg             fs
);
    reg [OUTW-1:0] sh;
    reg [4:0]      cnt;                              // bits still to send after the one on sdo (OUTW <= 31)
    always @(posedge clk) begin
        if (!rst_n) begin sdo <= 1'b0; fs <= 1'b0; sh <= 0; cnt <= 0; end
        else if (code_valid) begin
            sdo <= code[OUTW-1]; fs <= 1'b1; sh <= {code[OUTW-2:0], 1'b0}; cnt <= OUTW - 1;
        end else if (cnt != 0) begin
            sdo <= sh[OUTW-1]; fs <= 1'b0; sh <= {sh[OUTW-2:0], 1'b0}; cnt <= cnt - 1'b1;
        end else begin
            sdo <= 1'b0; fs <= 1'b0;
        end
    end
endmodule
