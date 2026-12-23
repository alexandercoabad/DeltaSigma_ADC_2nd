`timescale 1ns/1ps
// Reads one bit per line (0/1) from stim.txt, runs the CIC3, writes every valid output word and code to out_word.txt / out_code.txt.
module tb_cic3;
    parameter NBITS = 65536;
    parameter LOG2R = 8;             // R = 256
    parameter OUTW = 12;
    reg clk = 0, rst_n = 0, din = 0;
    wire [3*LOG2R:0] w; wire v;
    wire [OUTW-1:0] code; wire cv;
    reg [0:0] mem [0:NBITS-1];
    integer i, fo, fc;
    cic3 #(.LOG2R(LOG2R)) dut (.clk(clk), .rst_n(rst_n), .din(din), .dout(w), .dvalid(v));
    cic3_adc_out #(.LOG2R(LOG2R), .OUTW(OUTW)) dut2 (.clk(clk), .rst_n(rst_n), .din(din), .code(code), .code_valid(cv));
    always #488 clk = ~clk;   // 1.024 MHz (period 976 ns); the later 2.048 MHz test is #244
    initial begin
        $readmemb("stim.txt", mem);
        fo = $fopen("out_word.txt", "w"); fc = $fopen("out_code.txt", "w");
        repeat (3) @(posedge clk); #1 rst_n = 1;
        for (i = 0; i < NBITS; i = i + 1) begin
            din = mem[i];
            @(posedge clk); #1;
            if (v)  $fdisplay(fo, "%0d", w);
            if (cv) $fdisplay(fc, "%0d", code);
        end
        repeat (2) @(posedge clk);
        $fclose(fo); $fclose(fc); $finish;
    end
endmodule
