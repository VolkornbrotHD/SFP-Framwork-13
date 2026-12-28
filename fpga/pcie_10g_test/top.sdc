create_clock -name clk -period 10 [get_ports {clk}]
create_clock -name xclk -period 6.4 [get_nets {xclk}]
set_clock_groups -asynchronous -group [get_clocks {clk}] -group [get_clocks {xclk}]
