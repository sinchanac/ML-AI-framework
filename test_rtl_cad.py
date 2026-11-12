from pathlib import Path
from rtl_cad.scripts.extract_rtl_features import analyse_file

PROJECT=Path(__file__).resolve().parents[1]

def test_extracts_real_opentitan_timer_core_features():
    source=PROJECT/'external/opentitan/hw/ip/aon_timer/rtl/aon_timer_core.sv'
    records=analyse_file(source,'aon_timer')
    timer=next(row for row in records if row['module']=='aon_timer_core')
    assert timer['source_lines'] > 50
    assert timer['always_ff_blocks'] >= 1
    assert timer['assignments'] >= 1
