// Test build: PCIe Gen3 x2 (lanes 0,1) + 10GBASE-R (lane 3) + 10G MAC, for size and timing only. The PCIe packets are not interpreted.
module top(input clk,input perst_n,output status);
wire xclk;
wire  pcie_tl_rx_sop_o;
wire  pcie_tl_rx_eop_o;
wire [255:0] pcie_tl_rx_data_o;
wire [7:0] pcie_tl_rx_valid_o;
wire [5:0] pcie_tl_rx_bardec_o;
wire [7:0] pcie_tl_rx_err_o;
wire  pcie_tl_tx_wait_o;
wire [4:0] pcie_ltssm_o;
wire [31:0] pcie_tl_tx_creditsp_o;
wire [31:0] pcie_tl_tx_creditsnp_o;
wire [31:0] pcie_tl_tx_creditscpl_o;
wire [12:0] pcie_tl_cfg_busdev_o;
wire  pcie_linkup_o;
wire  pcie_tl_drp_clk_o;
wire [31:0] pcie_tl_drp_rddata_o;
wire  pcie_tl_drp_resp_o;
wire  pcie_tl_drp_rd_valid_o;
wire  pcie_tl_drp_ready_o;
wire [7:0] xgmii_rxc_o;
wire [63:0] xgmii_rxd_o;
wire  block_lock_o;
wire  hi_ber_o;
wire  pcie_tl_rx_wait_i;
wire  pcie_tl_rx_masknp_i;
wire  pcie_tl_tx_sop_i;
wire  pcie_tl_tx_eop_i;
wire [255:0] pcie_tl_tx_data_i;
wire [7:0] pcie_tl_tx_valid_i;
wire [23:0] pcie_tl_drp_addr_i;
wire [31:0] pcie_tl_drp_wrdata_i;
wire [7:0] pcie_tl_drp_strb_i;
wire  pcie_tl_drp_wr_i;
wire  pcie_tl_drp_rd_i;
wire [7:0] xgmii_txc_i;
wire [63:0] xgmii_txd_i;
reg [3:0] rs=0,xs=0;always @(posedge clk or negedge perst_n) if(!perst_n) rs<=0;else rs<={rs[2:0],1'b1};
always @(posedge xclk or negedge perst_n) if(!perst_n) xs<=0;else xs<={xs[2:0],1'b1};
wire rst=~rs[3],xrst=~xs[3];
SerDes_Top u_serdes(.PCIE_Controller_Top_pcie_tl_rx_sop_o(pcie_tl_rx_sop_o),
 .PCIE_Controller_Top_pcie_tl_rx_eop_o(pcie_tl_rx_eop_o),
 .PCIE_Controller_Top_pcie_tl_rx_data_o(pcie_tl_rx_data_o),
 .PCIE_Controller_Top_pcie_tl_rx_valid_o(pcie_tl_rx_valid_o),
 .PCIE_Controller_Top_pcie_tl_rx_bardec_o(pcie_tl_rx_bardec_o),
 .PCIE_Controller_Top_pcie_tl_rx_err_o(pcie_tl_rx_err_o),
 .PCIE_Controller_Top_pcie_tl_tx_wait_o(pcie_tl_tx_wait_o),
 .PCIE_Controller_Top_pcie_ltssm_o(pcie_ltssm_o),
 .PCIE_Controller_Top_pcie_tl_tx_creditsp_o(pcie_tl_tx_creditsp_o),
 .PCIE_Controller_Top_pcie_tl_tx_creditsnp_o(pcie_tl_tx_creditsnp_o),
 .PCIE_Controller_Top_pcie_tl_tx_creditscpl_o(pcie_tl_tx_creditscpl_o),
 .PCIE_Controller_Top_pcie_tl_cfg_busdev_o(pcie_tl_cfg_busdev_o),
 .PCIE_Controller_Top_pcie_linkup_o(pcie_linkup_o),
 .PCIE_Controller_Top_pcie_tl_drp_clk_o(pcie_tl_drp_clk_o),
 .PCIE_Controller_Top_pcie_tl_drp_rddata_o(pcie_tl_drp_rddata_o),
 .PCIE_Controller_Top_pcie_tl_drp_resp_o(pcie_tl_drp_resp_o),
 .PCIE_Controller_Top_pcie_tl_drp_rd_valid_o(pcie_tl_drp_rd_valid_o),
 .PCIE_Controller_Top_pcie_tl_drp_ready_o(pcie_tl_drp_ready_o),
 .Ten_Giga_Serial_Ethernet_Top_xgmii_rxc_o(xgmii_rxc_o),
 .Ten_Giga_Serial_Ethernet_Top_xgmii_rxd_o(xgmii_rxd_o),
 .Ten_Giga_Serial_Ethernet_Top_ref_clk_o(xclk),
 .Ten_Giga_Serial_Ethernet_Top_block_lock_o(block_lock_o),
 .Ten_Giga_Serial_Ethernet_Top_hi_ber_o(hi_ber_o),
 .PCIE_Controller_Top_pcie_rstn_i(perst_n),
 .PCIE_Controller_Top_pcie_tl_clk_i(clk),
 .PCIE_Controller_Top_pcie_tl_rx_wait_i(pcie_tl_rx_wait_i),
 .PCIE_Controller_Top_pcie_tl_rx_masknp_i(pcie_tl_rx_masknp_i),
 .PCIE_Controller_Top_pcie_tl_tx_sop_i(pcie_tl_tx_sop_i),
 .PCIE_Controller_Top_pcie_tl_tx_eop_i(pcie_tl_tx_eop_i),
 .PCIE_Controller_Top_pcie_tl_tx_data_i(pcie_tl_tx_data_i),
 .PCIE_Controller_Top_pcie_tl_tx_valid_i(pcie_tl_tx_valid_i),
 .PCIE_Controller_Top_pcie_tl_drp_addr_i(pcie_tl_drp_addr_i),
 .PCIE_Controller_Top_pcie_tl_drp_wrdata_i(pcie_tl_drp_wrdata_i),
 .PCIE_Controller_Top_pcie_tl_drp_strb_i(pcie_tl_drp_strb_i),
 .PCIE_Controller_Top_pcie_tl_drp_wr_i(pcie_tl_drp_wr_i),
 .PCIE_Controller_Top_pcie_tl_drp_rd_i(pcie_tl_drp_rd_i),
 .Ten_Giga_Serial_Ethernet_Top_xgmii_rx_clk_i(xclk),
 .Ten_Giga_Serial_Ethernet_Top_xgmii_tx_clk_i(xclk),
 .Ten_Giga_Serial_Ethernet_Top_xgmii_txc_i(xgmii_txc_i),
 .Ten_Giga_Serial_Ethernet_Top_xgmii_txd_i(xgmii_txd_i));
wire hr,hv,hl,cr,cv,cl,ce;wire [255:0] hd,cd;wire [31:0] hk,ck;wire ucs,urw;wire [63:0] uadr;wire [31:0] uwd;reg urv;reg [31:0] urd;
// stand-in for the DMA: PCIe packets go straight to the 10G side and back, full width, one register stage
reg v0,l0,s1_,e1_;reg [255:0] d0,d1;reg [7:0] b0,b1;reg inpk;reg hvr,hlr;reg [255:0] hdr;reg [7:0] hbr;
assign pcie_tl_rx_wait_i=hvr&&!hr;assign pcie_tl_rx_masknp_i=1'b0;
always @(posedge clk) if(rst) hvr<=0;else if(!hvr||hr) hvr<=|pcie_tl_rx_valid_o;
always @(posedge clk) if(!hvr||hr) begin hdr<=pcie_tl_rx_data_o;hbr<=pcie_tl_rx_valid_o;hlr<=pcie_tl_rx_eop_o;end
genvar i;generate for(i=0;i<8;i=i+1) begin:g assign hk[4*i+3:4*i]={4{hbr[i]}};assign pcie_tl_tx_valid_i[i]=b1[i]&&s1_;end endgenerate
assign hv=hvr;assign hl=hlr;assign hd=hdr;
reg sp;assign cr=!s1_||!pcie_tl_tx_wait_o;
always @(posedge clk) if(rst) begin s1_<=0;sp<=1;end else if(cr) begin s1_<=cv;if(cv) sp<=cl;end
reg so;always @(posedge clk) if(cr) begin d1<=cd;e1_<=cl;so<=sp;b1<={|ck[31:28],|ck[27:24],|ck[23:20],|ck[19:16],|ck[15:12],|ck[11:8],|ck[7:4],|ck[3:0]};end
assign pcie_tl_tx_sop_i=so&&s1_;assign pcie_tl_tx_eop_i=e1_&&s1_;assign pcie_tl_tx_data_i=d1;
// register port of the transceivers, driven by the PCIe side bus number so nothing is optimised away
reg dq;always @(posedge clk) dq<=pcie_linkup_o;
assign pcie_tl_drp_addr_i={11'd0,pcie_tl_cfg_busdev_o};assign pcie_tl_drp_wrdata_i=32'd0;assign pcie_tl_drp_strb_i=8'hff;assign pcie_tl_drp_wr_i=1'b0;assign pcie_tl_drp_rd_i=pcie_linkup_o&&!dq;
assign ucs=1'b1;assign urw=1'b0;assign uadr={60'd0,pcie_ltssm_o[1:0],2'd0};assign uwd=0;
wire tv,tl,tr;wire [63:0] td,rd;wire [7:0] tk,rk;wire rv,rl,re,lf,rf,drop;
tx_path u_tx(clk,rst,xclk,xrst,hv,hl,hd,hk,hr,tv,tl,td,tk,tr);
rx_path u_rx(xclk,xrst,clk,rst,rv,rl,re,rd,rk,cv,cl,ce,cd,ck,cr,drop);
wire rsv,tsv;wire [19:0] rst_v;wire [18:0] tst_v;
Ten_Giga_Ethernet_MAC_Top u_mac(.rx_rstn_i(xs[3]),.tx_rstn_i(xs[3]),.xgmii_rx_clk_i(xclk),.xgtx_clk_i(xclk),.xgmii_rxc_i(xgmii_rxc_o),.xgmii_rxd_i(xgmii_rxd_o),.xgmii_txc_o(xgmii_txc_i),.xgmii_txd_o(xgmii_txd_i),
 .rx_jumbo_ena_i(1'b0),.tx_fault_ena_i(1'b1),.tx_ifg_delay_ena_i(1'b0),.tx_ifg_delay_i(8'd0),.rx_mac_clk_o(),.rx_mac_valid_o(rv),.rx_mac_data_o(rd),.rx_mac_byte_o(rk),.rx_mac_last_o(rl),.rx_mac_error_o(re),.rx_statistics_valid_o(rsv),.rx_statistics_vector_o(rst_v),
 .tx_mac_clk_o(),.tx_mac_valid_i(tv),.tx_mac_data_i(td),.tx_mac_byte_i(tk),.tx_mac_last_i(tl),.tx_mac_error_i(1'b0),.tx_mac_ready_o(tr),.tx_statistics_valid_o(tsv),.tx_statistics_vector_o(tst_v),.local_fault_o(lf),.remote_fault_o(rf));
// frame counters and status, read through the BAR
reg [31:0] nrx,ntx;reg txg,rxg;(* ASYNC_REG="true" *) reg [2:0] a,b;(* ASYNC_REG="true" *) reg [4:0] s0,s1;
always @(posedge xclk) if(xrst) begin txg<=0;rxg<=0;end else begin txg<=txg^tsv;rxg<=rxg^rsv;end
always @(posedge clk) begin a<={a[1:0],txg};b<={b[1:0],rxg};s0<={drop,lf,rf,block_lock_o,hi_ber_o};s1<=s0;
 if(rst) begin nrx<=0;ntx<=0;urv<=0;end else begin ntx<=ntx+(a[2]^a[1]);nrx<=nrx+(b[2]^b[1]);urv<=ucs&&!urw;end
 case(uadr[3:2]) 0:urd<={27'd0,s1};1:urd<=ntx;2:urd<=nrx;default:urd<=32'h10610001;endcase end
assign status=pcie_linkup_o&s1[1]&(^urd);
endmodule
