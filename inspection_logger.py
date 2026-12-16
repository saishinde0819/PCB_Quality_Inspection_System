#!/usr/bin/env python3
"""Read ESP32 CSV measurements, save a report, and summarize pass/fail results."""

import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

EXPECTED_HEADER = [
    "timestamp_ms", "voltage_V", "current_mA",
    "power_mW", "temperature_C", "result"
]


def parse_args():
    parser = argparse.ArgumentParser(description="PCB inspection serial logger")
    parser.add_argument("--port", required=True, help="Serial port, e.g. COM5 or /dev/ttyUSB0")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--duration", type=float, default=60,
                         help="Capture duration in seconds; use 0 to run until Ctrl+C")
    parser.add_argument("--output", default="reports", help="Output directory")
    return parser.parse_args()


def main():
    args = parse_args()
    try:
        import serial
    except ImportError:
        print("Missing dependency. Install with: python -m pip install -r requirements.txt")
        return 2

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = out_dir / f"inspection_{stamp}.csv"
    summary_path = out_dir / f"summary_{stamp}.txt"

    rows = []
    start = time.monotonic()
    print(f"Opening {args.port} at {args.baud} baud. Press Ctrl+C to stop.")

    try:
        with serial.Serial(args.port, args.baud, timeout=2) as ser, \
             csv_path.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["host_timestamp"] + EXPECTED_HEADER)
            while args.duration <= 0 or time.monotonic() - start < args.duration:
                raw = ser.readline().decode("utf-8", errors="replace").strip()
                if not raw:
                    continue
                if raw.startswith("ERROR"):
                    print(raw)
                    continue
                parts = [p.strip() for p in raw.split(",")]
                if parts == EXPECTED_HEADER:
                    continue
                if len(parts) != len(EXPECTED_HEADER):
                    print(f"Skipped malformed line: {raw}")
                    continue
                try:
                    float(parts[0])
                    float(parts[1])
                    float(parts[2])
                    float(parts[3])
                    float(parts[4])
                except ValueError:
                    print(f"Skipped non-numeric measurement: {raw}")
                    continue

                host_time = datetime.now().isoformat(timespec="seconds")
                writer.writerow([host_time] + parts)
                csv_file.flush()
                rows.append(parts)
                print(f"{host_time} | V={parts[1]} V | I={parts[2]} mA | "
                      f"T={parts[4]} C | {parts[5]}")

    except KeyboardInterrupt:
        print("\nCapture stopped by user.")
    except serial.SerialException as exc:
        print(f"Serial error: {exc}")
        return 1

    if not rows:
        print("No valid measurements captured; no summary generated.")
        return 1

    passed = sum(1 for row in rows if row[5].upper() == "PASS")
    failed = len(rows) - passed
    overall = "PASS" if failed == 0 else "FAIL"

    with summary_path.open("w", encoding="utf-8") as report:
        report.write("PCB QUALITY INSPECTION SUMMARY\n")
        report.write("=" * 34 + "\n")
        report.write(f"Generated: {datetime.now().isoformat(timespec='seconds')}\n")
        report.write(f"Samples recorded: {len(rows)}\n")
        report.write(f"Passing samples: {passed}\n")
        report.write(f"Failing samples: {failed}\n")
        report.write(f"Overall result: {overall}\n")
        report.write(f"Measurement CSV: {csv_path.name}\n")
        report.write("\nOverall result is PASS only when every captured sample is PASS.\n")

    print(f"\nOverall result: {overall}")
    print(f"CSV report: {csv_path}")
    print(f"Summary: {summary_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
