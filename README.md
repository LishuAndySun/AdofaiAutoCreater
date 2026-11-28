# Key2ADOFAI

Key2ADOFAI records global keyboard input for later rhythm analysis and AI-assisted ADOFAI chart creation. Version 0.1 captures and exports data; it does not generate charts.

## Install and launch

Python 3.12 or newer is required. From this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

On Windows activate with `.venv\Scripts\activate` instead. On macOS, grant Input Monitoring and Accessibility access in System Settings to the terminal or Python application that launches the program; restart it after changing permissions. Linux global monitoring depends on the display server and permissions: pynput generally needs X11 or a supported XWayland setup, and Wayland may restrict global input. Audio format availability depends on the operating system's Qt multimedia codecs.

## Recording

Use Settings to choose a comma-separated list of key names (for example `space, a, b`); an empty list records all keys. Key names follow pynput, including `shift`, `ctrl`, and `enter`. Start recording, then pause, resume, or stop. Reset discards the current session after confirmation. Audio playback is independent of recording: import and play a reference track when desired. The music offset is stored as metadata in milliseconds; it represents the audio start position on the active recording timeline. It does not automatically start or seek the audio.

The timeline uses active recording time, with circles for key-down and triangles for key-up. Drag horizontally to scroll and use the zoom buttons or mouse wheel to zoom. For responsiveness the timeline displays the most recent 20,000 events; the full session remains available in statistics and export.

## Timing and data

Each event has a monotonic `timestamp_ns` from `time.perf_counter_ns()`, a `relative_time_ms` measured from the recording origin including pauses, and `active_time_ms` excluding pauses. The clock is monotonic, not a wall-clock date, and its absolute value cannot be compared across process or machine restarts. The export includes the origin, elapsed and active duration, and absolute pause interval boundaries, so both timelines can be reconstructed. Sequence IDs preserve capture order. The offset is explicit; no alignment is inferred from the first key.

The recorder suppresses repeated key-downs and releases without a matching recorded press. Pausing clears held-key state, so releases for keys held across a pause are ignored; press them again after resuming to begin a new recorded pair. Statistics use active-time intervals between consecutive key-downs. Audio metadata may be unavailable until Qt loads the file. JSON export writes to a temporary file and replaces the destination after serialization succeeds.

## Tests

```sh
python -m unittest discover -s tests -v
```

Recording logic is independent of Qt and protected by a lock. pynput callbacks capture timestamps on the listener thread and emit Qt signals for UI refreshes. Qt Multimedia handles audio playback, and PyQtGraph renders the timeline. Export retains extensible recording metadata and individual event fields for future processing.

