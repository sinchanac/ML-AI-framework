from pathlib import Path
from rtl_cad.scripts.run_verilator_campaign import FAULT_IDS, MEASUREMENT_RE, TARGET_IDS, lcov_line_coverage


def test_every_planned_module_has_fault_mapping():
    assert set(TARGET_IDS) == set(FAULT_IDS)
    assert all(len(faults) == 3 for faults in FAULT_IDS.values())


def test_lcov_line_coverage(tmp_path: Path):
    report = tmp_path / "sample.info"
    report.write_text("TN:\nSF:x.sv\nDA:1,1\nDA:2,0\nDA:3,7\nend_of_record\n")
    assert lcov_line_coverage(report) == 66.667


def test_measurement_contract_includes_seed_derived_profile():
    line = "MEASUREMENT alert_seen=1 reset_seen=0 propagation_depth=1 observed_toggle_events=32 injection_cycle=8 fault_duration=3 fault_magnitude=2 bit_index=3 alert_cycle=8 reset_cycle=-1"
    assert MEASUREMENT_RE.search(line).groups() == ("1", "0", "1", "32", "8", "3", "2", "3", "8", "-1")
