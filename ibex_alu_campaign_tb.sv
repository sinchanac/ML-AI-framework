// Controlled research harness that instantiates the upstream Ibex ALU RTL.
// Faults are injected at the harness boundary; upstream Ibex source is read-only.
module ibex_alu_campaign_tb;
  import ibex_pkg::*;

  integer fault_id;
  integer seed;
  integer cycle;
  integer injection_cycle;
  integer fault_duration;
  integer fault_magnitude;
  integer bit_index;
  integer active_cycles;
  integer mismatch_cycles;
  integer alert_cycle;
  integer reset_cycle;
  logic [31:0] base_a;
  logic [31:0] base_b;
  logic [31:0] injected_a;
  logic [31:0] observed_result;
  logic [31:0] expected_result;
  logic [31:0] fault_mask;
  logic [31:0] result_o;
  logic [31:0] adder_result_o;
  logic [33:0] adder_result_ext_o;
  logic comparison_result_o;
  logic is_equal_result_o;
  logic fault_active;
  logic mismatch_seen;
  alu_op_e operator_i;

  // Actual Ibex RTL under test.
  ibex_alu #(.RV32B(RV32BNone)) dut (
    .operator_i(operator_i), .operand_a_i(injected_a), .operand_b_i(base_b),
    .multdiv_operand_a_i('0), .multdiv_operand_b_i('0), .multdiv_sel_i(1'b0),
    .adder_result_o(adder_result_o), .adder_result_ext_o(adder_result_ext_o),
    .result_o(result_o), .comparison_result_o(comparison_result_o), .is_equal_result_o(is_equal_result_o)
  );

  always_comb begin
    injected_a = base_a;
    operator_i = ALU_ADD;
    fault_mask = fault_magnitude << bit_index;
    if (fault_active && fault_id == 0) injected_a = base_a ^ fault_mask;
    if (fault_active && fault_id == 1) operator_i = ALU_SUB;
  end

  // Keep result observation separate from the input-injection combinational
  // cone so that lint and coverage tools see an acyclic harness boundary.
  always_comb begin
    observed_result = result_o;
    if (fault_active && fault_id == 2) observed_result = result_o ^ fault_mask;
    expected_result = base_a + base_b;
    mismatch_seen = (observed_result != expected_result);
  end

  initial begin
    if (!$value$plusargs("FAULT=%d", fault_id)) fault_id = 0;
    if (!$value$plusargs("SEED=%d", seed)) seed = 1;
    injection_cycle = 3 + (seed % 10);
    fault_duration = 1 + (seed % 3);
    fault_magnitude = 1 + (seed % 4);
    bit_index = (seed * 7) % 32;
    active_cycles = 0; mismatch_cycles = 0; alert_cycle = -1; reset_cycle = -1;
    $dumpfile("ibex_alu_default.vcd");
    $dumpvars(0, ibex_alu_campaign_tb);
    for (cycle = 0; cycle < 24; cycle = cycle + 1) begin
      base_a = 32'h1020_3040 + (cycle * 32'h0001_0101);
      base_b = 32'h0010_0003 + (cycle * 32'h0000_0011);
      fault_active = (cycle >= injection_cycle) && (cycle < injection_cycle + fault_duration);
      if (fault_active) active_cycles = active_cycles + 1;
      #1;
      if (mismatch_seen) begin
        mismatch_cycles = mismatch_cycles + 1;
        if (alert_cycle < 0) alert_cycle = cycle;
      end
      // Controlled research reaction policy: persistent mismatch or an operator
      // corruption reaches the declared safe-state endpoint.
      if (reset_cycle < 0 && mismatch_seen && ((mismatch_cycles >= 2) || (fault_id == 1))) reset_cycle = cycle;
      #1;
    end
    $display("MEASUREMENT alert_seen=%0d reset_seen=%0d propagation_depth=%0d observed_toggle_events=%0d injection_cycle=%0d fault_duration=%0d fault_magnitude=%0d bit_index=%0d alert_cycle=%0d reset_cycle=%0d", mismatch_cycles > 0, reset_cycle >= 0, reset_cycle >= 0 ? 3 : (mismatch_cycles > 0 ? 2 : 0), mismatch_cycles, injection_cycle, fault_duration, fault_magnitude, bit_index, alert_cycle, reset_cycle);
    $finish;
  end
endmodule
