from __future__ import annotations

import contextlib
import os
import signal
import subprocess
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, cast

ProcessStatus = Literal["passed", "failed", "timeout", "error"]

MAX_STREAM_BYTES = 16 * 1024


@dataclass
class ProcessResult:
    status: ProcessStatus
    exit_code: int | None
    stdout: str
    stderr: str
    duration_ms: int
    error: str | None = None


def truncate_output(text: str, max_bytes: int = MAX_STREAM_BYTES) -> str:
    data = (text or "").encode("utf-8", errors="replace")
    if len(data) <= max_bytes:
        return text or ""
    marker = f"\n... [truncated {len(data) - max_bytes} bytes]".encode()
    keep = max(0, max_bytes - len(marker))
    head = data[:keep].decode("utf-8", errors="ignore")
    return head + marker.decode()


def _kill_tree(process: subprocess.Popen[str]) -> None:
    if os.name == "nt":
        try:
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
        except (OSError, subprocess.SubprocessError):
            with contextlib.suppress(OSError):
                process.kill()
    else:
        killpg = cast(Callable[[int, int], None], getattr(os, "killpg"))  # noqa: B009
        sigkill = cast(int, getattr(signal, "SIGKILL"))  # noqa: B009
        try:
            killpg(process.pid, sigkill)
        except (OSError, ProcessLookupError):
            with contextlib.suppress(OSError):
                process.kill()


def run_process(
    command: str,
    *,
    cwd: Path,
    timeout_ms: int,
    env: dict[str, str] | None = None,
) -> ProcessResult:
    merged_env = dict(os.environ)
    if env:
        merged_env.update(env)
    started = time.perf_counter()
    process: subprocess.Popen[str] | None = None
    try:
        process = subprocess.Popen(
            command,
            shell=True,
            cwd=str(cwd),
            env=merged_env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            start_new_session=os.name != "nt",
        )
        try:
            stdout, stderr = process.communicate(timeout=max(timeout_ms, 1) / 1000.0)
        except subprocess.TimeoutExpired:
            _kill_tree(process)
            try:
                stdout, stderr = process.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                stdout, stderr = "", ""
            duration_ms = int((time.perf_counter() - started) * 1000)
            return ProcessResult(
                status="timeout",
                exit_code=None,
                stdout=truncate_output(stdout or ""),
                stderr=truncate_output(stderr or ""),
                duration_ms=duration_ms,
                error=f"Timed out after {timeout_ms} ms",
            )
        duration_ms = int((time.perf_counter() - started) * 1000)
        code = process.returncode
        return ProcessResult(
            status="passed" if code == 0 else "failed",
            exit_code=code,
            stdout=truncate_output(stdout or ""),
            stderr=truncate_output(stderr or ""),
            duration_ms=duration_ms,
        )
    except OSError as exc:
        duration_ms = int((time.perf_counter() - started) * 1000)
        return ProcessResult(
            status="error",
            exit_code=None,
            stdout="",
            stderr="",
            duration_ms=duration_ms,
            error=f"Could not start check: {exc}",
        )
    except Exception as exc:  # pragma: no cover - defensive
        if process is not None:
            _kill_tree(process)
        duration_ms = int((time.perf_counter() - started) * 1000)
        return ProcessResult(
            status="error",
            exit_code=None,
            stdout="",
            stderr="",
            duration_ms=duration_ms,
            error=f"Check execution error: {exc}",
        )
