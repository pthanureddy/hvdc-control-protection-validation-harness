from pathlib import Path

from hvdc_validation.cli import main


def test_cli_writes_reports(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("sys.argv", ["hvdc-validate", "--out-dir", str(tmp_path)])
    main()
    assert (tmp_path / "validation_results.json").exists()
    assert (tmp_path / "validation_summary.md").exists()

