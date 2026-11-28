import threading
import time

from app.event_models import KeyEvent


class RecordingController:
    def __init__(self, clock=time.perf_counter_ns):
        self.clock = clock
        self.lock = threading.RLock()
        self.reset()

    def reset(self):
        with self.lock:
            self.state = "idle"
            self.events = []
            self.pressed = set()
            self.origin_ns = None
            self.end_ns = None
            self.pause_start_ns = None
            self.pauses = []

    def start(self):
        with self.lock:
            if self.state != "idle":
                raise ValueError("Reset the recording before starting again.")
            self.origin_ns = self.clock()
            self.state = "recording"

    def pause(self):
        with self.lock:
            if self.state != "recording":
                raise ValueError("Recording is not active.")
            self.pause_start_ns = self.clock()
            self.pressed.clear()
            self.state = "paused"

    def resume(self):
        with self.lock:
            if self.state != "paused":
                raise ValueError("Recording is not paused.")
            self.pauses.append((self.pause_start_ns, self.clock()))
            self.pause_start_ns = None
            self.state = "recording"

    def stop(self):
        with self.lock:
            if self.state not in ("recording", "paused"):
                raise ValueError("There is no recording to stop.")
            self.end_ns = self.clock()
            if self.pause_start_ns is not None:
                self.pauses.append((self.pause_start_ns, self.end_ns))
                self.pause_start_ns = None
            self.pressed.clear()
            self.state = "stopped"

    def _active_ns(self, timestamp_ns):
        if self.origin_ns is None:
            return 0
        paused = sum(max(0, min(timestamp_ns, end) - start) for start, end in self.pauses if timestamp_ns > start)
        if self.pause_start_ns is not None and timestamp_ns > self.pause_start_ns:
            paused += timestamp_ns - self.pause_start_ns
        return max(0, timestamp_ns - self.origin_ns - paused)

    def record(self, key, is_down):
        with self.lock:
            if self.state != "recording":
                return None
            if is_down:
                if key in self.pressed:
                    return None
                self.pressed.add(key)
            else:
                if key not in self.pressed:
                    return None
                self.pressed.remove(key)
            timestamp_ns = self.clock()
            event = KeyEvent(len(self.events), timestamp_ns, (timestamp_ns - self.origin_ns) / 1_000_000, self._active_ns(timestamp_ns) / 1_000_000, "KEY_DOWN" if is_down else "KEY_UP", key)
            self.events.append(event)
            return event

    def snapshot(self):
        with self.lock:
            now = self.end_ns if self.end_ns is not None else self.clock()
            return {
                "state": self.state,
                "origin_ns": self.origin_ns,
                "duration_ms": self._active_ns(now) / 1_000_000,
                "elapsed_ms": (now - self.origin_ns) / 1_000_000 if self.origin_ns is not None else 0,
                "pauses": list(self.pauses) + ([(self.pause_start_ns, now)] if self.pause_start_ns is not None else []),
                "events": list(self.events),
            }