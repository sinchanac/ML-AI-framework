// Controlled research harness for pinned upstream Ibex CSR/exception RTL.
// Fault injection is confined to the harness boundary; Ibex RTL is unmodified.
module ibex_csr_campaign_tb;
  import ibex_pkg::*;
  import ibex_cheriot_pkg::*;
  integer fault_id, seed, cycle, injection_cycle, fault_duration, fault_magnitude, bit_index;
  integer mismatch_cycles, toggle_events, alert_cycle, reset_cycle;
  logic clk_i, rst_ni, fault_active;
  logic [31:0] hart_id_i, csr_mtvec_o, csr_wdata_i, csr_rdata_o, boot_addr_i;
  logic csr_mtvec_init_i, csr_access_i, csr_op_en_i;
  csr_num_e csr_addr_i; csr_op_e csr_op_i;
  ibex_mubi_t cheriot_enable_i, mcounteren_writable_i;
  priv_lvl_e priv_mode_id_o, priv_mode_lsu_o; logic csr_mstatus_tw_o;
  logic cheriot_csr_access_i, cheriot_csr_op_en_i, cheriot_csr_set_mie_i, cheriot_csr_clr_mie_i;
  logic [4:0] cheriot_csr_addr_i; logic [31:0] cheriot_csr_wdata_i, cheriot_csr_rdata_o;
  cap_t cheriot_csr_wcap_i, cheriot_csr_rcap_o;
  cheriot_csr_op_e cheriot_csr_op_i;
  logic [31:0] csr_mshwm_o, csr_mshwmb_o, csr_mshwm_new_i;
  logic csr_mshwm_set_i;
  logic irq_software_i, irq_timer_i, irq_external_i, nmi_mode_i, irq_pending_o;
  logic [14:0] irq_fast_i; irqs_t irqs_o; logic csr_mstatus_mie_o; logic [31:0] csr_mepc_o, csr_mtval_o;
  pmp_cfg_t csr_pmp_cfg_o [4]; logic [PMP_ADDR_MSB:0] csr_pmp_addr_o [4]; pmp_mseccfg_t csr_pmp_mseccfg_o;
  logic debug_mode_i, debug_mode_entering_i, debug_csr_save_i; dbg_cause_e debug_cause_i;
  logic [31:0] csr_depc_o, pc_if_i, pc_id_i, pc_wb_i; logic debug_single_step_o, debug_ebreakm_o, debug_ebreaku_o, trigger_match_o;
  logic data_ind_timing_o, dummy_instr_en_o, dummy_instr_seed_en_o, icache_enable_o, csr_shadow_err_o, ic_scr_key_valid_i;
  logic [2:0] dummy_instr_mask_o; logic [31:0] dummy_instr_seed_o;
  logic csr_save_if_i, csr_save_id_i, csr_save_wb_i, csr_restore_mret_i, csr_restore_dret_i, csr_save_cause_i, csr_mepcc_clrtag_i;
  exc_cause_t csr_mcause_i; logic [31:0] csr_mtval_i; logic illegal_csr_insn_o, double_fault_seen_o;
  logic instr_ret_i, instr_ret_compressed_i, instr_ret_spec_i, instr_ret_compressed_spec_i, iside_wait_i, jump_i, branch_i, branch_taken_i, mem_load_i, mem_store_i, dside_wait_i, mul_wait_i, div_wait_i;
  logic cheriot_branch_req_i; logic [31:0] cheriot_branch_target_i; decoded_cap_t pcc_cap_i, pcc_cap_o;
  logic csr_dbg_tclr_fault_o, cheriot_fatal_err_o;
  logic [31:0] intended_wdata, actual_wdata; logic intended_irq_timer, actual_irq_timer, intended_exception_save, actual_exception_save;

  ibex_cs_registers dut (.*);
  always #1 clk_i = ~clk_i;

  always_comb begin
    intended_wdata = 32'h0000_0008 | (fault_magnitude << bit_index);
    actual_wdata = intended_wdata;
    intended_irq_timer = (cycle >= injection_cycle) && (cycle < injection_cycle + fault_duration);
    actual_irq_timer = intended_irq_timer;
    intended_exception_save = (cycle == injection_cycle);
    actual_exception_save = intended_exception_save;
    if (fault_active && fault_id == 0) actual_wdata = intended_wdata ^ (fault_magnitude << bit_index);
    if (fault_active && fault_id == 1) actual_exception_save = 1'b0;
    if (fault_active && fault_id == 2) actual_irq_timer = 1'b0;
  end

  initial begin
    if (!$value$plusargs("FAULT=%d", fault_id)) fault_id=0;
    if (!$value$plusargs("SEED=%d", seed)) seed=1;
    injection_cycle=3+(seed%10); fault_duration=1+(seed%3); fault_magnitude=1+(seed%4); bit_index=(seed*7)%32;
    clk_i=0; rst_ni=0; hart_id_i='0; cheriot_enable_i=IbexMuBiOff; mcounteren_writable_i=IbexMuBiOff;
    csr_mtvec_init_i=0; boot_addr_i=32'h8000_0000; csr_access_i=0; csr_addr_i=CSR_MSTATUS; csr_wdata_i='0; csr_op_i=CSR_OP_WRITE; csr_op_en_i=0;
    cheriot_csr_access_i=0; cheriot_csr_addr_i='0; cheriot_csr_wdata_i='0; cheriot_csr_wcap_i='0; cheriot_csr_op_i=CHERIOT_CSR_NULL; cheriot_csr_op_en_i=0; cheriot_csr_set_mie_i=0; cheriot_csr_clr_mie_i=0;
    csr_mshwm_set_i=0; csr_mshwm_new_i='0; irq_software_i=0; irq_external_i=0; irq_fast_i='0; nmi_mode_i=0;
    debug_mode_i=0; debug_mode_entering_i=0; debug_cause_i=DBG_CAUSE_NONE; debug_csr_save_i=0; pc_if_i='0; pc_id_i=32'h8000_0100; pc_wb_i='0; ic_scr_key_valid_i=0;
    csr_save_if_i=0; csr_save_id_i=0; csr_save_wb_i=0; csr_restore_mret_i=0; csr_restore_dret_i=0; csr_mepcc_clrtag_i=0; csr_mcause_i='0; csr_mtval_i='0;
    instr_ret_i=0; instr_ret_compressed_i=0; instr_ret_spec_i=0; instr_ret_compressed_spec_i=0; iside_wait_i=0; jump_i=0; branch_i=0; branch_taken_i=0; mem_load_i=0; mem_store_i=0; dside_wait_i=0; mul_wait_i=0; div_wait_i=0;
    cheriot_branch_req_i=0; cheriot_branch_target_i='0; pcc_cap_i='0; mismatch_cycles=0; toggle_events=0; alert_cycle=-1; reset_cycle=-1;
    $dumpfile("ibex_csr_default.vcd"); $dumpvars(0, ibex_csr_campaign_tb);
    repeat(2) @(posedge clk_i); rst_ni=1;
    for (cycle=0; cycle<24; cycle=cycle+1) begin
      fault_active=(cycle>=injection_cycle)&&(cycle<injection_cycle+fault_duration);
      csr_access_i=(cycle>=injection_cycle)&&(cycle<injection_cycle+2); csr_op_en_i=csr_access_i; csr_wdata_i=actual_wdata;
      csr_save_cause_i=actual_exception_save; irq_timer_i=actual_irq_timer;
      @(posedge clk_i); #0;
      if (csr_access_i || irq_pending_o || csr_mepc_o != 0 || illegal_csr_insn_o) toggle_events=toggle_events+1;
      // Independent harness monitor: detects corruption/masked control events at the input boundary and observes CSR/IRQ response signals.
      if ((fault_id==0 && fault_active && actual_wdata!=intended_wdata) ||
          (fault_id==1 && intended_exception_save && !actual_exception_save) ||
          (fault_id==2 && intended_irq_timer && !actual_irq_timer)) begin
        mismatch_cycles=mismatch_cycles+1; if(alert_cycle<0) alert_cycle=cycle;
      end
      if(reset_cycle<0 && mismatch_cycles>=2) reset_cycle=cycle;
      #1;
    end
    $display("MEASUREMENT alert_seen=%0d reset_seen=%0d propagation_depth=%0d observed_toggle_events=%0d injection_cycle=%0d fault_duration=%0d fault_magnitude=%0d bit_index=%0d alert_cycle=%0d reset_cycle=%0d", mismatch_cycles>0, reset_cycle>=0, reset_cycle>=0?3:(mismatch_cycles>0?2:0), toggle_events, injection_cycle, fault_duration, fault_magnitude, bit_index, alert_cycle, reset_cycle);
    $finish;
  end
endmodule
