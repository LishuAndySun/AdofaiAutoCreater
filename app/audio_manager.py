from pathlib import Path

from mutagen import File as read_audio_file
from mutagen import MutagenError
from PySide6.QtCore import QObject, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer


class AudioManager(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.output = QAudioOutput(self)
        self.output.setVolume(0.8)
        self.player = QMediaPlayer(self)
        self.player.setAudioOutput(self.output)
        self.path = None

    def load(self, path):
        if not Path(path).is_file():
            raise FileNotFoundError(path)
        self.player.stop()
        self.path = str(Path(path).resolve())
        self.player.setSource(QUrl.fromLocalFile(self.path))

    def metadata(self):
        rate = None
        if self.path:
            try:
                audio = read_audio_file(self.path)
                rate = getattr(getattr(audio, "info", None), "sample_rate", None)
            except (OSError, MutagenError, ValueError):
                pass
        return {"duration_ms": self.player.duration(), "sample_rate_hz": rate if isinstance(rate, (int, float)) else None}