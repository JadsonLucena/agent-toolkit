"""Bound captured output while a local subprocess is running.

Not a sandbox. The caller owns process authority and trusted execution.
"""
from __future__ import annotations

import os
from pathlib import Path
from queue import Queue, Empty
import signal
import subprocess
import threading
import time


class OutputLimitError(ValueError):
    """A captured stream exceeded its declared resource budget."""


def capture(argv: list[str], *, cwd: Path, timeout: float, max_bytes: int,
            input_bytes: bytes | None = None) -> subprocess.CompletedProcess:
    """Capture stdout/stderr up to max_bytes each, or fail without partial output.

    Separate readers drain both streams concurrently; a bounded stdin writer
    prevents a child that writes before reading from deadlocking the caller.
    """
    if max_bytes < 1 or timeout <= 0:
        raise ValueError("positive capture budget and timeout required")
    deadline = time.monotonic() + timeout
    posix = os.name == "posix"
    process = subprocess.Popen(argv, cwd=cwd,
                               stdin=subprocess.PIPE if input_bytes is not None else subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               start_new_session=posix)
    done: Queue = Queue()
    buffers = {"stdout": bytearray(), "stderr": bytearray()}

    def read_stream(name, pipe):
        try:
            with pipe:
                buffer = buffers[name]
                while True:
                    chunk = os.read(pipe.fileno(), min(65536, max_bytes - len(buffer) + 1))
                    if not chunk:
                        break
                    if len(buffer) + len(chunk) > max_bytes:
                        raise OutputLimitError(f"{name} exceeded size limit")
                    buffer.extend(chunk)
        except (OSError, OutputLimitError) as exc:
            done.put(exc)
        else:
            done.put(None)

    def write_input():
        try:
            with process.stdin as pipe:
                pipe.write(input_bytes)
        except BrokenPipeError:
            done.put(None)  # child exited before consuming its complete input
        except OSError as exc:
            done.put(exc)
        else:
            done.put(None)

    threads = [threading.Thread(target=read_stream, args=(name, getattr(process, name)), daemon=True)
               for name in buffers]
    if input_bytes is not None:
        threads.append(threading.Thread(target=write_input, daemon=True))
    for worker in threads:
        worker.start()
    try:
        for _ in threads:
            try:
                item = done.get(timeout=max(0, deadline - time.monotonic()))
            except Empty as exc:
                raise subprocess.TimeoutExpired(argv, timeout) from exc
            if item is not None:
                raise item
        code = process.wait(timeout=max(0, deadline - time.monotonic()))
        return subprocess.CompletedProcess(argv, code, bytes(buffers["stdout"]), bytes(buffers["stderr"]))
    except BaseException:
        # POSIX descendants that inherit the pipe are terminated as a group.
        # On other platforms only the direct child is controlled here; the
        # protected host must supervise descendants. Daemon readers never
        # extend the caller's wait indefinitely.
        try:
            if posix:
                os.killpg(process.pid, signal.SIGKILL)
            elif process.poll() is None:
                process.kill()
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            pass
        for worker in threads:
            worker.join(timeout=0.1)
        raise
