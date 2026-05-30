# Desk Break Reminder

A small Python desktop app that reminds computer users to drink water, stand up,
and take short breaks.

The reminder interval is configurable. When the timer finishes, a compact
macOS-inspired notification window appears near the lower-right corner of the
desktop.

## Features

- Custom reminder interval
- Preset messages for water, standing, and eye breaks
- Optional custom reminder text
- Lightweight Tkinter interface
- Local JSON configuration
- No third-party dependencies

## Requirements

- Python 3.10 or newer

Tkinter is included with most Python installations.

## Run

```bash
python main.py
```

## How It Works

1. Choose a reminder type.
2. Set the interval in hours and minutes.
3. Click **Start Reminder**.
4. Keep the app open or minimized.
5. A small desktop popup appears when it is time to take a break.

## Project Structure

```text
desk-break-reminder/
  main.py
  config.example.json
  README.md
  LICENSE
  .gitignore
```

## License

MIT
