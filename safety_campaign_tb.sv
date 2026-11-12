// Controlled research benchmark for the RTL-CAD dissertation pipeline.
// It is not copied OpenTitan RTL and does not claim OpenTitan functional behaviour.
// It provides deterministic timer, memory-integrity and alert-escalation experiments
// that can be executed with open-source Verilator on macOS.

module safety_campaign_tb;
  logic clk = 1'b0;
  logic rst_ni = 1'b0;
  integer target = 0;  // 0: timer, 1: memory integrity, 2: alert escalation
  integer fault = 0;
  integer seed = 1;
  integer injection_cycle;
  integer fault_duration;
  integer fault_magnitude;
  integer bit_index;
  integer cycle = 0;
  integer timer_count = 0;
  logic integrity_error = 1'b0;
  logic alert_seen = 1'b0;
  logic reset_seen = 1'b0;
  integer propagation_depth = 0;
  integer observed_toggle_events = 0;
  integer alert_cycle = -1;
  integer reset_cycle = -1;
  string vcd_path;

  always #5 clk = ~clk;

  initial begin
    void'($value$plusargs("TARGET=%d", target));
    void'($value$plusargs("FAULT=%d", fault));
    void'($value$plusargs("SEED=%d", seed));
    // The seed is a reproducibility identifier.  These deterministic profile
    // parameters make each campaign seed a physically interpretable fault
    // instance rather than a duplicate copy of the same simulation.
    injection_cycle = 3 + (seed % 10);
    fault_duration = 1 + (seed % 3);
    fault_magnitude = 1 + (seed % 4);
    bit_index = (seed * 7) % 32;
    if ($value$plusargs("VCD=%s", vcd_path)) begin
      $dumpfile(vcd_path);
      $dumpvars(0, safety_campaign_tb);
    end
    repeat (2) @(posedge clk);
    rst_ni = 1'b1;
    repeat (32) @(posedge clk);
    $display("MEASUREMENT alert_seen=%0d reset_seen=%0d propagation_depth=%0d observed_toggle_events=%0d injection_cycle=%0d fault_duration=%0d fault_magnitude=%0d bit_index=%0d alert_cycle=%0d reset_cycle=%0d", alert_seen, reset_seen, propagation_depth, observed_toggle_events, injection_cycle, fault_duration, fault_magnitude, bit_index, alert_cycle, reset_cycle);
    $finish;
  end

  always @(posedge clk) begin
    if (!rst_ni) begin
      cycle <= 0;
      timer_count <= 0;
      integrity_error <= 0;
      alert_seen <= 0;
      reset_seen <= 0;
      propagation_depth <= 0;
      observed_toggle_events <= 0;
      alert_cycle <= -1;
      reset_cycle <= -1;
    end else begin
      cycle <= cycle + 1;
      observed_toggle_events <= observed_toggle_events + 1;
      case (target)
        0: begin
          // AON-timer-style threshold and watchdog-reset path.
          // A counter-stuck fault is temporary, with duration controlled by
          // the profile. Threshold offset changes the alert threshold.
          if (fault == 2 && cycle >= injection_cycle && cycle < injection_cycle + fault_duration)
            timer_count <= timer_count;
          else
            timer_count <= timer_count + 1;
          if ((fault == 1 && timer_count >= 6 + fault_magnitude) ||
              (fault != 1 && timer_count >= 8)) begin
            alert_seen <= 1;
            propagation_depth <= 2;
            if (alert_cycle < 0) alert_cycle <= cycle;
          end
          if (alert_seen && timer_count >= 10 + (fault_magnitude % 2)) begin
            reset_seen <= 1;
            if (reset_cycle < 0) reset_cycle <= cycle;
          end
        end
        1: begin
          // SRAM-integrity-style corruption detection and recovery path.
          if (fault == 0 && cycle == injection_cycle) integrity_error <= 1;
          if (fault == 1 && cycle >= injection_cycle) integrity_error <= 1;
          if (integrity_error && fault != 2) begin
            alert_seen <= 1;
            propagation_depth <= (fault_magnitude >= 3 || fault == 1) ? 3 : 1;
            if (alert_cycle < 0) alert_cycle <= cycle;
          end
          // A multi-bit-style profile requires recovery; a correctable
          // single-bit profile remains observable but does not reset.
          if (alert_seen && (fault_magnitude >= 3 || fault == 1) && cycle >= injection_cycle + 6) begin
            reset_seen <= 1;
            if (reset_cycle < 0) reset_cycle <= cycle;
          end
          if (fault == 2 && cycle == injection_cycle) begin
            reset_seen <= 1;
            propagation_depth <= 2;
            if (reset_cycle < 0) reset_cycle <= cycle;
          end
        end
        2: begin
          // Alert-handler-style escalation behaviour.
          if (fault == 0 && cycle >= injection_cycle && cycle < injection_cycle + fault_duration) begin
            alert_seen <= 1;
            propagation_depth <= (fault_duration >= 2) ? 2 : 1;
            if (alert_cycle < 0) alert_cycle <= cycle;
          end
          if (fault == 1 && cycle >= injection_cycle + 4) begin
            alert_seen <= 1;
            propagation_depth <= 2;
            if (alert_cycle < 0) alert_cycle <= cycle;
          end
          if (fault == 2 && cycle >= injection_cycle) begin
            alert_seen <= 1;
            propagation_depth <= 1;
            if (alert_cycle < 0) alert_cycle <= cycle;
          end
          if (alert_seen && ((fault == 0 && fault_duration >= 2) ||
                             (fault == 1 && fault_magnitude >= 2) ||
                             (fault == 2 && fault_duration == 3)) &&
              cycle >= injection_cycle + 8) begin
            reset_seen <= 1;
            if (reset_cycle < 0) reset_cycle <= cycle;
          end
        end
      endcase
    end
  end
endmodule
