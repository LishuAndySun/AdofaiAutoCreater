import unittest

from app.recording_controller import RecordingController


class RecordingTests(unittest.TestCase):
    def test_pause_repeat_and_simultaneous_keys(self):
        now = [1_000_000_000]
        recorder = RecordingController(lambda: now[0])
        recorder.start()
        now[0] += 100_000_000
        first = recorder.record("a", True)
        self.assertIsNone(recorder.record("a", True))
        recorder.record("b", True)
        recorder.pause()
        now[0] += 1_000_000_000
        recorder.resume()
        now[0] += 50_000_000
        last = recorder.record("a", True)
        self.assertEqual(first.relative_time_ms, 100)
        self.assertEqual(last.relative_time_ms, 1150)
        self.assertEqual(last.active_time_ms, 150)
        self.assertEqual(last.sequence_id, 2)
        recorder.stop()
        self.assertEqual(recorder.snapshot()["duration_ms"], 150)


if __name__ == "__main__":
    unittest.main()