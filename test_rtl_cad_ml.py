import subprocess
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]


def test_training_explains_missing_measured_dataset(tmp_path: Path):
    result = subprocess.run(
        [sys.executable, "rtl_cad/scripts/train_models.py", "--project", str(tmp_path)],
        cwd=PROJECT,
        text=True,
        capture_output=True,
    )
    assert result.returncode != 0
    assert "Measured dataset not found" in result.stderr
