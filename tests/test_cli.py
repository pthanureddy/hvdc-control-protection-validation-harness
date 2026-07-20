from pathlib import Path

import pytest

from hvdc_validation.cli import main
from hvdc_validation.governance import default_register_path


def test_cli_writes_reports(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("sys.argv", ["hvdc-validate", "--out-dir", str(tmp_path)])
    main()
    assert (tmp_path / "validation_results.json").exists()
    assert (tmp_path / "validation_summary.md").exists()
    assert (tmp_path / "verification_matrix.csv").exists()
    assert (tmp_path / "requirements_kpis.csv").exists()


def test_cli_fails_when_approved_requirement_has_no_result(tmp_path: Path, monkeypatch) -> None:
    register = tmp_path / "requirements.csv"
    register.write_text(
        default_register_path().read_text(encoding="utf-8")
        + "REQ-NEW-001,Unimplemented approved requirement,Systems,Low,Approved,Scenario analysis,nominal_current_step,Portfolio system specification\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        "sys.argv",
        ["hvdc-validate", "--out-dir", str(tmp_path / "reports"), "--requirements", str(register)],
    )
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 1
