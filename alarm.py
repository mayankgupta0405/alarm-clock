#!/usr/bin/env python3
import sys
import re
import time
import math
import struct
import wave
import tempfile
import os
import subprocess
from datetime import datetime, timedelta

SAMPLE_RATE = 44100
FREQ_HZ = 880
BEEP_SEC = 0.5
PAUSE_SEC = 0.3
TOTAL_SEC = 60
AMPLITUDE = 16000


def parse_time(s: str) -> tuple[int, int]:
    if not re.fullmatch(r"\d{1,2}:\d{2}", s):
        raise ValueError(f"invalid time format: {s!r} (expected HH:MM)")
    hh, mm = (int(x) for x in s.split(":"))
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        raise ValueError(f"time out of range: {s!r} (HH 0-23, MM 0-59)")
    return hh, mm


def next_occurrence(hh: int, mm: int) -> datetime:
    now = datetime.now()
    target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return target


def generate_wav(path: str) -> None:
    cycle_samples = int(SAMPLE_RATE * (BEEP_SEC + PAUSE_SEC))
    beep_samples = int(SAMPLE_RATE * BEEP_SEC)
    total_samples = int(SAMPLE_RATE * TOTAL_SEC)

    frames = bytearray()
    for i in range(total_samples):
        pos_in_cycle = i % cycle_samples
        if pos_in_cycle < beep_samples:
            sample = int(AMPLITUDE * math.sin(2 * math.pi * FREQ_HZ * (i / SAMPLE_RATE)))
        else:
            sample = 0
        frames += struct.pack("<h", sample)

    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(frames))


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python3 alarm.py HH:MM", file=sys.stderr)
        return 2
    try:
        hh, mm = parse_time(sys.argv[1])
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    target = next_occurrence(hh, mm)
    print(f"alarm set for {target.strftime('%Y-%m-%d %H:%M')}. waiting... Ctrl+C to cancel.")

    try:
        while True:
            now = datetime.now()
            if (now.year, now.month, now.day, now.hour, now.minute) == (
                target.year, target.month, target.day, target.hour, target.minute
            ):
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nAlarm canceled")
        return 0

    wav_path = os.path.join(tempfile.gettempdir(), "alarm_tone.wav")
    generate_wav(wav_path)

    print("WAKE UP. Ctrl+C to dismiss.")
    proc = subprocess.Popen(["afplay", wav_path])
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        proc.wait()
        print("\nAlarm dismissed")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nAlarm canceled")
        sys.exit(0)
