// Data paths between a 256-bit packet stream (PCIe DMA, 100 MHz) and a 64-bit 10G MAC (156.25 MHz).
// Test design for size and timing, not yet a finished network card.
`default_nettype none
module async_fifo #(parameter W=133,A=5)(input wire wclk,wrst,wv,input wire [W-1:0] wd,output wire wr,input wire rclk,rrst,output reg rv,output reg [W-1:0] rd,input wire rr);
  reg [W-1:0] m[0:(1<<A)-1] /* synthesis syn_ramstyle="distributed_ram" */;
  reg [A:0] wb=0,wg=0,rb=0,rg=0;(* ASYNC_REG="true" *) reg [A:0] w1=0,w2=0,r1=0,r2=0;
  wire [A:0] wn=wb+1'b1,rn=rb+1'b1;
  assign wr=wg!={~r2[A:A-1],r2[A-2:0]};
  wire empty=rg==w2,pop=!empty&&(!rv||rr);
  always @(posedge wclk) if(wv&&wr) m[wb[A-1:0]]<=wd;
  always @(posedge wclk or posedge wrst) if(wrst) begin wb<=0;wg<=0;r1<=0;r2<=0;end else begin r1<=rg;r2<=r1;if(wv&&wr) begin wb<=wn;wg<=wn^(wn>>1);end end
  always @(posedge rclk or posedge rrst) if(rrst) begin rb<=0;rg<=0;w1<=0;w2<=0;rv<=0;end else begin w1<=wg;w2<=w1;if(pop) begin rb<=rn;rg<=rn^(rn>>1);end if(pop) rv<=1;else if(rr) rv<=0;end
  always @(posedge rclk) if(pop) rd<=m[rb[A-1:0]];
endmodule

// 256 -> 128 bit, one word every second clock
module down2(input wire clk,rst,input wire iv,il,input wire [255:0] id,input wire [31:0] ik,output wire ir,output reg ov,ol,output reg [127:0] od,output reg [15:0] ok,input wire or_);
  reg hv,hl;reg [127:0] hd;reg [15:0] hk;wire go=!ov||or_;
  assign ir=go&&!hv;
  always @(posedge clk) if(rst) begin ov<=0;hv<=0;end else if(go) begin
    if(hv) begin ov<=1;hv<=0;end else begin ov<=iv;hv<=iv&&(|ik[31:16]);end end
  always @(posedge clk) if(go) begin
    if(hv) begin od<=hd;ok<=hk;ol<=hl;end else begin od<=id[127:0];ok<=ik[15:0];ol<=il&&!(|ik[31:16]);hd<=id[255:128];hk<=ik[31:16];hl<=il;end end
endmodule

module tx_path(input wire clk,rst,xclk,xrst,input wire iv,il,input wire [255:0] id,input wire [31:0] ik,output wire ir,
  output wire tv,tl,output wire [63:0] td,output wire [7:0] tk,input wire tr);
  wire v,l,r;wire [127:0] d;wire [15:0] k;
  down2 u_d(clk,rst,iv,il,id,ik,ir,v,l,d,k,r);
  wire fv,fr;wire [144:0] f;
  async_fifo #(145,4) u_f(clk,rst,v,{l,k,d},r,xclk,xrst,fv,f,fr);
  // 128 -> 64 bit into a frame buffer: a frame starts only when it is complete, so the MAC never runs dry
  reg h;wire two=|f[143:136];wire push,full;
  wire [72:0] w=h?{f[144],f[143:136],f[127:64]}:{f[144]&&!two,f[135:128],f[63:0]};
  assign push=fv&&!full;assign fr=!full&&(h||!two);
  always @(posedge xclk) if(xrst) h<=0;else if(push) h<=!h&&two;
  reg [71:0] m[0:511] /* synthesis syn_ramstyle="block_ram" */;reg [8:0] wp,rp;reg [7:0] nf;reg [7:0] kl;
  // last flag travels in a small side memory; keep is 0xff except on the last word
  reg lm[0:511] /* synthesis syn_ramstyle="distributed_ram" */;
  assign full=(wp+9'd2)==rp||(wp+9'd1)==rp;
  reg [71:0] q;reg ql,qv;wire last_in=push&&w[72];wire pop=(nf!=0)&&(!qv||tr);
  reg inframe;wire last_out=pop&&lm[rp];
  always @(posedge xclk) if(push) begin m[wp]<=w[71:0];lm[wp]<=w[72];end
  always @(posedge xclk) if(pop) begin q<=m[rp];ql<=lm[rp];end
  always @(posedge xclk) if(xrst) begin wp<=0;rp<=0;nf<=0;qv<=0;end else begin if(push) wp<=wp+1'b1;if(pop) rp<=rp+1'b1;nf<=nf+last_in-last_out;if(pop) qv<=1;else if(tr) qv<=0;end
  assign tv=qv;assign tl=ql;assign td=q[63:0];assign tk=q[71:64];
endmodule

module rx_path(input wire xclk,xrst,clk,rst,input wire rv,rl,re,input wire [63:0] rd,input wire [7:0] rk,output reg ov,ol,oe,output reg [255:0] od,output reg [31:0] ok,input wire or_,output reg drop);
  // 64 -> 128 bit
  reg h;reg [63:0] hd;reg [7:0] hk;reg v,l,e;reg [127:0] d;reg [15:0] k;wire r;
  always @(posedge xclk) if(xrst) begin h<=0;v<=0;drop<=0;end else begin v<=rv&&(h||rl);if(rv) h<=!h&&!rl;if(v&&!r) drop<=1;end
  always @(posedge xclk) if(rv) begin l<=rl;e<=re;if(h) begin d<={rd,hd};k<={rk,hk};end else begin d<={64'd0,rd};k<={8'd0,rk};end hd<=rd;hk<=rk;end
  wire fv;wire fr;wire [145:0] f;
  async_fifo #(146,5) u_f(xclk,xrst,v,{e,l,k,d},r,clk,rst,fv,f,fr);
  // 128 -> 256 bit
  reg g;wire go=!ov||or_;assign fr=go;
  always @(posedge clk) if(rst) begin g<=0;ov<=0;end else if(go) begin ov<=fv&&(g||f[144]);if(fv) g<=!g&&!f[144];end
  always @(posedge clk) if(go&&fv) begin ol<=f[144];oe<=f[145];if(g) begin od[255:128]<=f[127:0];ok[31:16]<=f[143:128];end else begin od<={128'd0,f[127:0]};ok<={16'd0,f[143:128]};end end
endmodule
`default_nettype wire
