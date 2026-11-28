import json
import os
import tempfile


def build_export(snapshot, audio_file=None, audio_offset_ms=0, audio_metadata=None):
    return {
        "format_version": "1.0",
        "application": "Key2ADOFAI",
        "recording": {
            "duration_ms": snapshot["duration_ms"],
            "elapsed_ms": snapshot["elapsed_ms"],
            "origin_timestamp_ns": snapshot["origin_ns"],
            "pause_intervals_ns": [{"start": start, "end": end} for start, end in snapshot["pauses"]],
            "audio_file": audio_file,
            "audio_offset_ms": audio_offset_ms,
            "audio_metadata": audio_metadata or {},
        },
        "events": [event.to_dict() for event in snapshot["events"]],
    }


def export_json(path, data):
    directory = os.path.dirname(os.path.abspath(path))
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=directory, delete=False) as output:
            temporary = output.name
            json.dump(data, output, indent=2, ensure_ascii=False, allow_nan=False)
            output.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)