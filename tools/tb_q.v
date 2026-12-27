`timescale 1ns/1ps
module tb_q;
  reg clk=0, rst_n=0, din=0; always #5 clk=~clk;
  wire sdo_n, fs_n, sdo_o, fs_o; wire [15:0] code; wire cv;
  cic3q_ser #(.RST_DP(`RSTDP)) dq (.clk(clk),.rst_n(rst_n),.din(din),.sdo(sdo_n),.fs(fs_n));
  cic3p_adc_out #(.LOG2R(8),.OUTW(16),.P3(1),.PC(4)) d0 (.clk(clk),.rst_n(rst_n),.din(din),.code(code),.code_valid(cv));
  cic3_serial #(.OUTW(16)) s0 (.clk(clk),.rst_n(rst_n),.code(code),.code_valid(cv),.sdo(sdo_o),.fs(fs_o));
  // receivers
  reg [15:0] wn, wo; integer kn=0, ko=0, nn=0, no=0; reg [15:0] A[0:4095]; reg [15:0] B[0:4095];
  integer fd, i, r, nbits, errs=0, mode;
  reg [31:0] seed=32'h1234567;
  always @(posedge clk) begin #1;
    if (fs_n) begin wn=sdo_n; kn=1; end else if (kn>0 && kn<16) begin wn={wn[14:0],sdo_n}; kn=kn+1; end else if (kn==0 && sdo_n) errs=errs+1000;
    if (kn==16) begin A[nn]=wn; nn=nn+1; kn=0; end
    if (fs_o) begin wo=sdo_o; ko=1; end else if (ko>0 && ko<16) begin wo={wo[14:0],sdo_o}; ko=ko+1; end
    if (ko==16) begin B[no]=wo; no=no+1; ko=0; end
  end
  initial begin
    if (!$value$plusargs("file=%s", fname)) fname="";
    #52 rst_n=1;
    // stream 1: file of bits (one per line), if given
    if (fname != "") begin fd=$fopen(fname,"r"); while (!$feof(fd)) begin r=$fscanf(fd,"%d\n",i); din=i[0]; @(posedge clk); #2; end end
    // stream 2: random p=0.5, 0.9, all ones, all zeros, alternating
    for (i=0;i<256*12;i=i+1) begin seed=seed*1664525+1013904223; din=seed[20]; @(posedge clk); #2; end
    for (i=0;i<256*12;i=i+1) begin seed=seed*1664525+1013904223; din=(seed[20:18]!=0); @(posedge clk); #2; end
    for (i=0;i<256*8;i=i+1) begin din=1; @(posedge clk); #2; end
    for (i=0;i<256*8;i=i+1) begin din=0; @(posedge clk); #2; end
    for (i=0;i<256*8;i=i+1) begin din=i[0]; @(posedge clk); #2; end
    #100;
    // the old pair has 3 start-up words and a start-up pulse; compare from the first word where both exist
    for (i=0;i<nn && i<no;i=i+1) if (A[i]!==B[i]) begin errs=errs+1; if (errs<6) $display("diff at %0d: new %0d old %0d", i, A[i], B[i]); end
    $display("words new %0d old %0d errors %0d  first new %0d %0d %0d old %0d %0d %0d", nn, no, errs, A[3],A[4],A[5],B[3],B[4],B[5]);
    $finish;
  end
  reg [1023:0] fname;
endmodule
