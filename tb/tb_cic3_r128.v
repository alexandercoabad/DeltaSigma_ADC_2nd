`timescale 1ns/1ps
module tb; reg clk=0, rst_n=0; reg din=0; wire [21:0] dout; wire dvalid; integer fi, fo, c, v;
cic3 #(.LOG2R(7)) dut(.clk(clk),.rst_n(rst_n),.din(din),.dout(dout),.dvalid(dvalid));
always #5 clk=~clk;
initial begin fi=$fopen("bits.txt","r"); fo=$fopen("out.txt","w"); repeat(3) @(posedge clk); rst_n<=1;
 while(!$feof(fi)) begin c=$fscanf(fi,"%d\n",v); din<=v[0]; @(posedge clk); if(dvalid) $fwrite(fo,"%0d\n",dout); end
 repeat(4) @(posedge clk); $fclose(fo); $finish; end
endmodule
