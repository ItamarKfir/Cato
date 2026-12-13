from __future__ import annotations

import os
import signal
import subprocess
import sys
import time

import httpx


def wait_for_api(api: subprocess.Popen, api_url: str, timeout: float = 120) -> None:
    deadline = time.monotonic() + timeout
    while True:
        code = api.poll()
        if code is not None:
            raise RuntimeError(
                f"FastAPI exited with code {code} during startup. "
                "Check the FastAPI logs above and ensure PostgreSQL is running."
            )
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise RuntimeError(f"FastAPI did not become ready within {timeout:g} seconds.")
        try:
            response = httpx.get(
                f"{api_url}/health", timeout=min(1.0, remaining), trust_env=False
            )
            if response.status_code == 200 and response.json() == {"status": "ok"}:
                if api.poll() is not None:
                    continue
                return
        except (httpx.RequestError, ValueError):
            pass
        time.sleep(min(0.5, max(0, deadline - time.monotonic())))


def main() -> None:
    api_host = os.getenv("CATO_API_HOST", "127.0.0.1")
    api_port = os.getenv("CATO_API_PORT", "8000")
    ui_host = os.getenv("CATO_UI_HOST", "127.0.0.1")
    ui_port = os.getenv("CATO_UI_PORT", "8501")
    connect_host = "127.0.0.1" if api_host == "0.0.0.0" else api_host
    api_url = f"http://{connect_host}:{api_port}"
    env = os.environ.copy()
    env["CATO_API_URL"] = api_url

    api = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "backend.app.api.app:app",
            "--host",
            api_host,
            "--port",
            api_port,
        ],
        env=env,
    )
    ui: subprocess.Popen | None = None
    stopping = False

    def stop(_signum=None, _frame=None) -> None:
        nonlocal stopping
        if stopping:
            return
        stopping = True
        for process in (ui, api):
            if process is not None and process.poll() is None:
                process.terminate()

    signal.signal(signal.SIGINT, stop)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, stop)
    try:
        print(f"Waiting for FastAPI: {api_url}", flush=True)
        try:
            wait_for_api(api, api_url)
        except RuntimeError:
            if stopping:
                return
            raise
        if stopping:
            return
        ui = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "frontend/app.py",
                "--server.address",
                ui_host,
                "--server.port",
                ui_port,
                "--server.headless",
                "true",
            ],
            env=env,
        )
        print(f"FastAPI: {api_url}", flush=True)
        print(f"Streamlit: http://{ui_host}:{ui_port}", flush=True)
        while not stopping:
            for name, process in (("FastAPI", api), ("Streamlit", ui)):
                code = process.poll()
                if code is not None:
                    raise RuntimeError(f"{name} exited with code {code}")
            time.sleep(0.5)
    finally:
        stop()
        for process in (ui, api):
            if process is None:
                continue
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    main()
