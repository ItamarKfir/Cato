from unittest.mock import Mock

import httpx
import pytest

from backend.scripts import run_ui


def test_wait_for_api_retries_until_healthy(monkeypatch):
    api = Mock()
    api.poll.return_value = None
    request = httpx.Request("GET", "http://127.0.0.1:8000/health")
    get = Mock(
        side_effect=[
            httpx.ConnectError("connection refused", request=request),
            httpx.Response(503, request=request),
            httpx.Response(200, json={"status": "ok"}, request=request),
        ]
    )
    monkeypatch.setattr(run_ui.httpx, "get", get)
    monkeypatch.setattr(run_ui.time, "sleep", lambda _: None)

    run_ui.wait_for_api(api, "http://127.0.0.1:8000")

    assert get.call_count == 3


def test_wait_for_api_reports_process_exit():
    api = Mock()
    api.poll.return_value = 3
    with pytest.raises(RuntimeError, match="FastAPI exited with code 3.*PostgreSQL"):
        run_ui.wait_for_api(api, "http://127.0.0.1:8000")


def test_wait_for_api_times_out():
    api = Mock()
    api.poll.return_value = None
    with pytest.raises(RuntimeError, match="did not become ready"):
        run_ui.wait_for_api(api, "http://127.0.0.1:8000", timeout=0)


def test_launcher_does_not_start_ui_if_api_fails(monkeypatch):
    api = Mock()
    api.poll.return_value = 3
    popen = Mock(return_value=api)
    monkeypatch.setattr(run_ui.subprocess, "Popen", popen)
    monkeypatch.setattr(run_ui.signal, "signal", Mock())

    with pytest.raises(RuntimeError, match="FastAPI exited"):
        run_ui.main()

    assert popen.call_count == 1
    api.wait.assert_called_once_with(timeout=10)


def test_launcher_starts_ui_after_api_is_ready(monkeypatch):
    api = Mock()
    api.poll.return_value = None
    ui = Mock()
    ui.poll.return_value = 1
    ready = False

    def wait_for_api(process, url):
        nonlocal ready
        assert process is api
        ready = True

    def start_process(*args, **kwargs):
        if not ready:
            return api
        return ui

    monkeypatch.setattr(run_ui.subprocess, "Popen", start_process)
    monkeypatch.setattr(run_ui, "wait_for_api", wait_for_api)
    monkeypatch.setattr(run_ui.signal, "signal", Mock())

    with pytest.raises(RuntimeError, match="Streamlit exited with code 1"):
        run_ui.main()

    assert ready
    api.terminate.assert_called_once()
    api.wait.assert_called_once_with(timeout=10)
    ui.wait.assert_called_once_with(timeout=10)
