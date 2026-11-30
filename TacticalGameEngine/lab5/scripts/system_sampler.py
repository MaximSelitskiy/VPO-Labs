#!/usr/bin/env python3
"""Sample host CPU/memory/disk and session_server RSS while a load stage runs."""

from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

import psutil


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: system_sampler.py <output.csv>", file=sys.stderr)
        return 2

    output = Path(sys.argv[1])
    output.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    previous_disk = psutil.disk_io_counters()

    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "elapsed_s",
                "cpu_percent",
                "mem_used_mb",
                "load1",
                "disk_read_mb",
                "disk_write_mb",
                "session_processes",
                "session_rss_mb",
            ]
        )
        while True:
            time.sleep(1.0)
            now = time.time()
            cpu = psutil.cpu_percent(interval=None)
            memory = psutil.virtual_memory()
            disk = psutil.disk_io_counters()
            session_processes = 0
            session_rss = 0
            for process in psutil.process_iter(["name", "memory_info"]):
                try:
                    if process.info["name"] == "session_server":
                        session_processes += 1
                        session_rss += process.info["memory_info"].rss
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            read_mb = (disk.read_bytes - previous_disk.read_bytes) / (1024 * 1024) if disk and previous_disk else 0.0
            write_mb = (disk.write_bytes - previous_disk.write_bytes) / (1024 * 1024) if disk and previous_disk else 0.0
            previous_disk = disk

            writer.writerow(
                [
                    round(now - started, 2),
                    round(cpu, 2),
                    round(memory.used / (1024 * 1024), 2),
                    round(psutil.getloadavg()[0], 2),
                    round(read_mb, 3),
                    round(write_mb, 3),
                    session_processes,
                    round(session_rss / (1024 * 1024), 2),
                ]
            )
            handle.flush()


if __name__ == "__main__":
    raise SystemExit(main())
