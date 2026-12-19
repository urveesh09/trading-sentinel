"""Always-on reader supervisor: restart pacing, command line, token-safe notices."""
import teacher_service as ts


def test_restart_delay_backs_off_and_resets():
    assert ts.next_delay(0, 5) == 60
    assert ts.next_delay(60, 5) == 120
    assert ts.next_delay(960, 5) == 1800 and ts.next_delay(1800, 5) == 1800
    assert ts.next_delay(1800, 3600) == 60                  # a long healthy run resets it


def test_reader_command_is_the_watch_only_run():
    cmd = ts.reader_command(-1002614416699, True)
    assert cmd[1:] == ["-u", str(ts.ENGINE_DIR / "teacher_userclient.py"), "run", "--chat-id",
                       "-1002614416699", "--store-text"]
    assert "--store-text" not in ts.reader_command(1, False)


def test_notice_never_returns_exception_text(monkeypatch):
    monkeypatch.setattr(ts.tt, "read_setting", lambda name: "123:SECRET" if "TOKEN" in name else "42")
    import httpx

    def boom(url, **kw):
        raise httpx.ConnectError(f"failed {url}")
    monkeypatch.setattr(httpx, "post", boom)
    assert ts.notify_owner("x") == "ConnectError"
    monkeypatch.setattr(ts.tt, "read_setting", lambda name: None)
    assert ts.notify_owner("x") == "not_configured"


def test_log_rotation(tmp_path):
    log = tmp_path / "r.log"
    log.write_bytes(b"x" * (ts.LOG_MAX_BYTES + 1))
    ts.rotate(log)
    assert not log.exists() and (tmp_path / "r.log.1").exists()


def test_task_strategy_only_overrides_child_strategy(monkeypatch, tmp_path):
    import os
    import pytest
    monkeypatch.setitem(ts.LOGS, "trader", tmp_path / "task.log")
    monkeypatch.setenv("TE_STRATEGY", "gsafe_smarter")
    monkeypatch.setenv("TE_MODE", "paper")
    class Done(Exception):
        pass
    def call(cmd, **kw):
        assert kw["env"]["TE_STRATEGY"] == "pinnacle_g"
        assert kw["env"]["TE_MODE"] == "paper"
        raise Done
    monkeypatch.setattr(ts.subprocess, "call", call)
    with pytest.raises(Done):
        ts.serve(None, False, "trader", "pinnacle_g")
    assert os.environ["TE_STRATEGY"] == "gsafe_smarter"
    with pytest.raises(SystemExit):
        ts.main(["--program", "trader", "--strategy", "unknown"])
