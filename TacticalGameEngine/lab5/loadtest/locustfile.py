"""Locust driver for Tactical Game Engine.

The application is a local TUI, so there is no HTTP endpoint to hit.  Every
Locust user owns one long-lived `session_server` process (a real application
session: Project + JsonProjectRepository) and sends JSON commands over a pipe.
The response time measured by Locust therefore includes the real model,
serialization, file I/O and logging work performed by the application code.

Run examples:
    locust -f locustfile.py --headless -u 1 -r 1 -t 30s --csv ../results/base
    locust -f locustfile.py --headless -u 10 -r 10 -t 60s --csv ../results/load
"""

from __future__ import annotations

import json
import os
import select
import subprocess
import time
import uuid
from pathlib import Path

from locust import User, between, events, task

LAB5_DIR = Path(__file__).resolve().parents[1]
DEFAULT_SERVER = LAB5_DIR / "build" / "session_server"


def _env_int(name: str, default: int) -> int:
    return int(os.environ.get(name, str(default)))


def _env_float(name: str, default: float) -> float:
    return float(os.environ.get(name, str(default)))


class SessionServerError(RuntimeError):
    pass


class TacticalSessionUser(User):
    """One virtual user = one local application session."""

    host = "local"
    wait_time = between(
        _env_float("TGE_PAUSE_MIN", 0.2),
        _env_float("TGE_PAUSE_MAX", 0.8),
    )

    def on_start(self) -> None:
        self.server = Path(os.environ.get("TGE_SESSION_SERVER", DEFAULT_SERVER)).resolve()
        self.timeout = _env_float("TGE_TIMEOUT", 5.0)
        self.map_w = _env_int("TGE_MAP_W", 100)
        self.map_h = _env_int("TGE_MAP_H", 100)
        self.units = _env_int("TGE_UNITS", 200)
        self.items = _env_int("TGE_ITEMS", 100)
        self.world_units = _env_int("TGE_WORLD_UNITS", (self.units * 3) // 4)
        self.run_dir = Path(os.environ.get("TGE_RUN_DIR", LAB5_DIR / "results" / "adhoc"))
        self.user_dir = self.run_dir / f"user_{uuid.uuid4().hex[:10]}"
        (self.user_dir / "saves").mkdir(parents=True, exist_ok=True)
        (self.user_dir / "logs").mkdir(parents=True, exist_ok=True)
        self.proc: subprocess.Popen[str] | None = None
        self._start_process(record_startup=True)

    def _start_process(self, record_startup: bool) -> None:
        started = time.perf_counter()
        self.proc = subprocess.Popen(
            [
                str(self.server),
                str(self.map_w),
                str(self.map_h),
                str(self.units),
                str(self.items),
                str(self.world_units),
            ],
            cwd=str(self.user_dir),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        try:
            line = self._readline(timeout=max(self.timeout, 10.0))
            response = json.loads(line)
            if not response.get("ok") or response.get("op") != "ready":
                raise SessionServerError(f"server did not become ready: {line!r}")
        except Exception as error:
            self._terminate()
            if record_startup:
                events.request.fire(
                    request_type="session",
                    name="startup",
                    response_time=(time.perf_counter() - started) * 1000.0,
                    response_length=0,
                    exception=error,
                )
            raise

        if record_startup:
            events.request.fire(
                request_type="session",
                name="startup",
                response_time=(time.perf_counter() - started) * 1000.0,
                response_length=len(line),
                exception=None,
            )

    def _readline(self, timeout: float) -> str:
        if self.proc is None or self.proc.stdout is None:
            raise SessionServerError("session process is not running")
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("session server response timeout")
            ready, _, _ = select.select([self.proc.stdout], [], [], remaining)
            if not ready:
                raise TimeoutError("session server response timeout")
            line = self.proc.stdout.readline()
            if line == "":
                raise SessionServerError("session server closed stdout")
            return line

    def _request(
        self,
        payload: dict,
        *,
        expect_error: bool = False,
        metric_name: str | None = None,
    ) -> None:
        name = metric_name or payload["cmd"]
        started = time.perf_counter()
        try:
            if self.proc is None or self.proc.stdin is None:
                raise SessionServerError("session process is not running")
            self.proc.stdin.write(json.dumps(payload, separators=(",", ":")) + "\n")
            self.proc.stdin.flush()
            line = self._readline(self.timeout)
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            response = json.loads(line)
            if expect_error:
                if response.get("ok"):
                    raise SessionServerError(f"expected rejection, got: {line!r}")
            elif not response.get("ok"):
                raise SessionServerError(response.get("error", line))

            events.request.fire(
                request_type="session",
                name=name,
                response_time=elapsed_ms,
                response_length=len(line),
                exception=None,
            )
        except Exception as error:
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            events.request.fire(
                request_type="session",
                name=name,
                response_time=elapsed_ms,
                response_length=0,
                exception=error,
            )
            self._restart_after_failure()

    def _restart_after_failure(self) -> None:
        try:
            self._terminate()
            self._start_process(record_startup=False)
        except Exception:
            # The next task will report another failure; do not hide the first one.
            self.proc = None

    def _terminate(self) -> None:
        if self.proc is None:
            return
        try:
            if self.proc.poll() is None and self.proc.stdin is not None:
                self.proc.stdin.write('{"cmd":"quit"}\n')
                self.proc.stdin.flush()
                self.proc.wait(timeout=2)
        except Exception:
            pass
        finally:
            if self.proc.poll() is None:
                self.proc.kill()
            try:
                self.proc.wait(timeout=2)
            except Exception:
                pass
            self.proc = None

    def on_stop(self) -> None:
        self._terminate()

    @task(2)
    def create_unit(self) -> None:
        self._request({"cmd": "create_unit"})

    @task(2)
    def create_item(self) -> None:
        self._request({"cmd": "create_item"})

    @task(3)
    def place_unit(self) -> None:
        self._request({"cmd": "place"})

    @task(1)
    def assign_item(self) -> None:
        self._request({"cmd": "assign"})

    @task(3)
    def save_project(self) -> None:
        self._request({"cmd": "save", "name": "project"})

    @task(3)
    def load_project(self) -> None:
        self._request({"cmd": "load", "name": "project"})

    @task(3)
    def render_runtime(self) -> None:
        self._request({"cmd": "render"})

    @task(1)
    def resize_map(self) -> None:
        self._request(
            {"cmd": "resize", "width": self.map_w, "height": self.map_h},
        )

    @task(1)
    def negative_place(self) -> None:
        # Out-of-bounds placement must be rejected; it is an expected negative
        # check, not a load-test failure.
        self._request({"cmd": "negative_place"}, expect_error=True, metric_name="negative_place")
