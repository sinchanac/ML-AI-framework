from __future__ import annotations
import shutil, subprocess
from pathlib import Path
from extract_rtl_features import extract

root=Path(__file__).resolve().parents[2]
for tool in ["verilator","verilator_coverage","yosys"]:
    print(f"{tool}: {shutil.which(tool) or 'NOT INSTALLED'}")
print("OpenTitan selected RTL:", "FOUND" if (root/'external/opentitan/hw/ip/aon_timer/rtl/aon_timer.sv').exists() else "MISSING")
records=extract(root,root/'rtl_cad/catalog.json',root/'rtl_cad/dataset/structural')
print(f"Static extraction completed: {len(records)} records")
