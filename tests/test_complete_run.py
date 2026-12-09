from __future__ import annotations

from hadesflow.scripts.flow.complete_run import check_log_files


def run_check(tmp_path, logs):
    log_path = tmp_path / "log"
    log_path.mkdir()
    for name, text in logs.items():
        (log_path / name).write_text(text)
    summary, warning = tmp_path / "out/summary.log", tmp_path / "out/warning.log"
    check_log_files(log_path, summary, "all-raw.gen", warning_file=warning)
    return summary.read_text(), warning.read_text(), log_path


def test_no_errors(tmp_path):
    summary, warning, log_path = run_check(tmp_path, {"a.log": "INFO: all good\n"})

    assert "with no errors" in summary
    assert "with no warnings" in warning
    assert not log_path.exists()


def test_errors_and_warnings(tmp_path):
    summary, warning, _ = run_check(
        tmp_path, {"a.log": "ERROR: broken\nWARNING: odd\nINFO: fine\n"}
    )

    assert "with errors" in summary
    assert "a.log : ERROR: broken" in summary
    assert "a.log : WARNING: odd" in warning


def test_traceback_without_error_line(tmp_path):
    text = (
        "INFO: start\n"
        "Traceback (most recent call last):\n"
        '  File "x.py", line 1, in <module>\n'
        "    1 / 0\n"
        "ZeroDivisionError: division by zero\n"
    )
    summary, _, _ = run_check(tmp_path, {"b.log": text})

    assert "with errors" in summary
    assert "b.log : ZeroDivisionError: division by zero" in summary


def test_without_warning_file(tmp_path):
    log_path = tmp_path / "log"
    log_path.mkdir()
    (log_path / "a.log").write_text("WARNING: odd\n")
    check_log_files(log_path, tmp_path / "summary.log", "all-raw.gen")

    assert "with no errors" in (tmp_path / "summary.log").read_text()
