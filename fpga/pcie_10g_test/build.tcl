# IP=<generated serdes folder> MAC=<synthesised 10G MAC netlist> CSR=<repaired settings> PN=GW5AT-LV15MG132C2/I1 gw_sh build.tcl
set_device -device_version B $::env(PN)
set S $::env(IP)
foreach f [list $S/serdes.v $S/pcie_controller/pcie_controller.v $S/ten_giga_serial_ethernet/ten_giga_serial_ethernet.v $S/upar_arbiter/upar_arbiter.v $::env(MAC) nic_paths.v top.v top.cst top.sdc] {add_file $f}
set_option -top_module top
set_option -verilog_std sysv2017
set_option -output_base_name nic
set_option -use_sspi_as_gpio 1
set_option -place_option 1
set_option -route_option 1
set_csr $::env(CSR)
run all
