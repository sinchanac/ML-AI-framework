// Controlled research harness for the upstream Ibex load-store unit (LSU).
// The Ibex source itself remains unmodified. Faults occur only on the harness
// memory interface and are observed by an explicit safety-monitor policy.
module ibex_lsu_campaign_tb;
  import ibex_pkg::*;
  import ibex_cheriot_pkg::*;

  integer fault_id, seed, cycle, injection_cycle, fault_duration;
  integer fault_magnitude, bit_index, alert_cycle, reset_cycle;
  integer mismatch_cycles, request_wait_cycles, toggle_events;
  logic clk_i, rst_ni;
  logic data_req_o, data_gnt_i, data_rvalid_i, data_bus_err_i, data_pmp_err_i;
  logic [31:0] data_addr_o, data_wdata_o, data_rdata_i;
  logic data_we_o, data_tag_o, data_tag_i;
  logic [3:0] data_be_o;
  logic lsu_we_i, lsu_is_cap_i, lsu_cheriot_err_i, lsu_sign_ext_i, lsu_req_i;
  logic [1:0] lsu_type_i;
  logic [31:0] lsu_wdata_i, adder_result_ex_i;
  cap_t lsu_wcap_i, lsu_rcap_o;
  cap_clrperm_t lsu_lc_clrperm_i;
  logic [31:0] lsu_rdata_o;
  logic lsu_rdata_valid_o, addr_incr_req_o, lsu_req_done_o, lsu_resp_valid_o;
  logic [31:0] addr_last_o;
  logic load_err_o, load_resp_intg_err_o, store_err_o, store_resp_intg_err_o;
  logic lsu_err_is_cheriot_o, busy_o, perf_load_o, perf_store_o;
  logic fault_active, response_sent, baseline_bus_error;
  logic [31:0] clean_rdata, injected_rdata;

  // Actual upstream RTL. The harness uses RV32I and no memory ECC so that the
  // campaign isolates the standard LSU request/response behaviour.
  ibex_load_store_unit #(.BaseIsa(BaseIsaRV32I), .MemECC(1'b0)) dut (
    .clk_i, .rst_ni, .cheriot_enable_i(IbexMuBiOff),
    .data_req_o, .data_gnt_i, .data_rvalid_i, .data_bus_err_i, .data_pmp_err_i,
    .data_addr_o, .data_we_o, .data_be_o, .data_wdata_o, .data_tag_o,
    .data_rdata_i, .data_tag_i,
    .lsu_we_i, .lsu_is_cap_i, .lsu_cheriot_err_i, .lsu_type_i, .lsu_wdata_i,
    .lsu_wcap_i, .lsu_lc_clrperm_i, .lsu_sign_ext_i, .lsu_rcap_o, .lsu_rdata_o,
    .lsu_rdata_valid_o, .lsu_req_i, .adder_result_ex_i, .addr_incr_req_o,
    .addr_last_o, .lsu_req_done_o, .lsu_resp_valid_o, .load_err_o,
    .load_resp_intg_err_o, .store_err_o, .store_resp_intg_err_o,
    .lsu_err_is_cheriot_o, .busy_o, .perf_load_o, .perf_store_o
  );

  always #1 clk_i = ~clk_i;

  always_comb begin
    clean_rdata = 32'hA5A5_0000 + seed;
    injected_rdata = clean_rdata;
    if (fault_active && fault_id == 0) injected_rdata = clean_rdata ^ (fault_magnitude << bit_index);
    // The nominal response represents a detected bus error. The fault masks it
    // at the interface, exercising loss of an error indication.
    baseline_bus_error = (fault_id == 1);
    data_bus_err_i = baseline_bus_error && !(fault_active && fault_id == 1);
  end

  initial begin
    if (!$value$plusargs("FAULT=%d", fault_id)) fault_id = 0;
    if (!$value$plusargs("SEED=%d", seed)) seed = 1;
    injection_cycle = 3 + (seed % 10);
    fault_duration = 1 + (seed % 3);
    fault_magnitude = 1 + (seed % 4);
    bit_index = (seed * 7) % 32;
    clk_i = 0; rst_ni = 0; data_gnt_i = 0; data_rvalid_i = 0; data_pmp_err_i = 0;
    data_rdata_i = '0; data_tag_i = 0; lsu_we_i = 0; lsu_is_cap_i = 0;
    lsu_cheriot_err_i = 0; lsu_type_i = 2'b00; lsu_wdata_i = '0; lsu_wcap_i = '0;
    lsu_lc_clrperm_i = '0; lsu_sign_ext_i = 0; lsu_req_i = 0; adder_result_ex_i = 32'h8000_0040;
    response_sent = 0; mismatch_cycles = 0; request_wait_cycles = 0; toggle_events = 0;
    alert_cycle = -1; reset_cycle = -1;
    $dumpfile("ibex_lsu_default.vcd");
    $dumpvars(0, ibex_lsu_campaign_tb);
    repeat (2) @(posedge clk_i);
    rst_ni = 1;
    // One aligned word-load request reaches the real LSU.  The harness controls
    // grant/response timing and never changes the RTL implementation.
    lsu_req_i = 1;
    for (cycle = 0; cycle < 28; cycle = cycle + 1) begin
      fault_active = (cycle >= injection_cycle) && (cycle < injection_cycle + fault_duration);
      // The memory model deliberately delays its first transaction until the
      // scheduled fault window. This places data and error faults on a real
      // LSU response; a request-stall fault keeps the grant low for the whole
      // window before allowing the transaction to complete.
      data_gnt_i = data_req_o && ((fault_id == 2) ?
                    (cycle >= injection_cycle + fault_duration) :
                    (cycle >= injection_cycle));
      data_rvalid_i = data_gnt_i && !response_sent;
      data_rdata_i = injected_rdata;
      if (data_req_o && !data_gnt_i && fault_id == 2 && fault_active) request_wait_cycles = request_wait_cycles + 1;
      if (data_gnt_i) response_sent = 1;
      @(posedge clk_i); #0;
      if (lsu_rdata_valid_o || load_err_o || data_req_o || busy_o) toggle_events = toggle_events + 1;
      // Safety observation policy: wrong returned data, a suppressed expected
      // bus-error indication, or a prolonged request stall raises an alert.
      if ((fault_id == 0 && data_rvalid_i && injected_rdata != clean_rdata) ||
          (fault_id == 1 && data_rvalid_i && baseline_bus_error && !data_bus_err_i) ||
          (lsu_rdata_valid_o && lsu_rdata_o != clean_rdata) ||
          (fault_id == 1 && response_sent && !load_err_o) ||
          (fault_id == 2 && request_wait_cycles >= 2)) begin
        mismatch_cycles = mismatch_cycles + 1;
        if (alert_cycle < 0) alert_cycle = cycle;
      end
      if (reset_cycle < 0 && mismatch_cycles >= 2) reset_cycle = cycle;
      if (response_sent) lsu_req_i = 0;
      data_rvalid_i = 0;
    end
    $display("MEASUREMENT alert_seen=%0d reset_seen=%0d propagation_depth=%0d observed_toggle_events=%0d injection_cycle=%0d fault_duration=%0d fault_magnitude=%0d bit_index=%0d alert_cycle=%0d reset_cycle=%0d", mismatch_cycles > 0, reset_cycle >= 0, reset_cycle >= 0 ? 3 : (mismatch_cycles > 0 ? 2 : 0), toggle_events, injection_cycle, fault_duration, fault_magnitude, bit_index, alert_cycle, reset_cycle);
    $finish;
  end
endmodule
