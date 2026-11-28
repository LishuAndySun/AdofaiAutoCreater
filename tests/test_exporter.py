import json
import tempfile
import unittest
from pathlib import Path

from app.exporter import build_export, export_json
from app.recording_controller import RecordingController
from app.statistics import calculate_statistics


class ExportTests(unittest.TestCase):
    def test_export_clock_and_statistics(self):
        now = [1_000_000_000]
        recorder = RecordingController(lambda: now[0])
        recorder.start()
        now[0] += 10_000_000
        recorder.record("space", True)
        now[0] += 20_000_000
        recorder.record("space", False)
        recorder.stop()
        snapshot = recorder.snapshot()
        data = build_export(snapshot, "song.wav", -50)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "recording.json"
            export_json(path, data)
            decoded = json.loads(path.read_text())
        event = decoded["events"][0]
        self.assertEqual(event["timestamp_ns"] - decoded["recording"]["origin_timestamp_ns"], event["relative_time_ms"] * 1_000_000)
        self.assertEqual(decoded["recording"]["audio_offset_ms"], -50)
        self.assertEqual(calculate_statistics(snapshot["events"], snapshot["duration_ms"])["up"], 1)

    def test_invalid_transitions(self):
        recorder = RecordingController()
        with self.assertRaises(ValueError):
            recorder.pause()
        with self.assertRaises(ValueError):
            recorder.stop()


if __name__ == "__main__":
    unittest.main()