# alarm-clock

Mac-only foreground CLI alarm clock. Single file, stdlib only.

## Requirements

- macOS (uses `afplay`)
- Python 3.10+

## Usage

```bash
python3 alarm.py HH:MM
```

24-hour format. Examples:

```bash
python3 alarm.py 07:30   # 7:30 AM
python3 alarm.py 14:00   # 2:00 PM
python3 alarm.py 00:00   # midnight
```

If the target time has already passed today, alarm fires tomorrow.

## Controls

| Action | Result |
|--------|--------|
| Ctrl+C while waiting | Alarm canceled |
| Ctrl+C while alarm playing | Alarm dismissed |
| No input | Plays full 60 seconds then exits |

## Validation

Rejects malformed input:

```
$ python3 alarm.py 9:5
error: invalid time format: '9:5' (expected HH:MM)

$ python3 alarm.py 25:00
error: time out of range: '25:00' (HH 0-23, MM 0-59)

$ python3 alarm.py foo
error: invalid time format: 'foo' (expected HH:MM)
```

## How it works

1. Parses and validates `HH:MM` input
2. Computes next occurrence (today or tomorrow)
3. Polls system time every second until minute matches
4. Generates a 60-second WAV tone in `/tmp` using stdlib (`wave`, `struct`, `math`)
   - Pattern: 0.5s beep (880 Hz) → 0.3s silence, repeated
5. Plays via `afplay` (`subprocess.Popen`)
6. Exits after 60s or on Ctrl+C

## Notes

- Foreground only — no daemon, no cron, no persistence
- No external dependencies
