from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QSlider, QSpinBox, QVBoxLayout, QWidget)

from app.audio_manager import AudioManager
from app.exporter import build_export, export_json
from app.keyboard_listener import KeyboardListener
from app.recording_controller import RecordingController
from app.statistics import calculate_statistics
from app.timeline_widget import TimelineWidget


def time_text(milliseconds):
    seconds = max(0, int(milliseconds // 1000))
    return f"{seconds // 60:02d}:{seconds % 60:02d}.{int(milliseconds % 1000):03d}"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Key2ADOFAI")
        self.resize(1280, 850)
        self.controller = RecordingController()
        self.listener = KeyboardListener(self.controller)
        self.listener.event_received.connect(self.on_event)
        self.listener.failed.connect(self.listener_error)
        self.audio = AudioManager(self)
        self.keys = ""
        self.offset = 0
        self.dirty = True
        self._build()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(100)
        self.audio.player.positionChanged.connect(self.audio_position)
        self.audio.player.durationChanged.connect(self.audio_duration)
        self.audio.player.metaDataChanged.connect(self.update_audio_info)
        self.audio.player.errorOccurred.connect(self.audio_error)
        self.refresh()

    def button(self, text, callback, primary=False):
        button = QPushButton(text)
        button.clicked.connect(callback)
        if primary:
            button.setObjectName("primary")
        return button

    def panel(self, title):
        frame = QFrame()
        frame.setObjectName("panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)
        label = QLabel(title.upper())
        label.setObjectName("section")
        layout.addWidget(label)
        return frame, layout

    def _build(self):
        root = QWidget()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(28, 24, 28, 20)
        outer.setSpacing(16)
        header = QHBoxLayout()
        brand = QLabel("◈  KEY2ADOFAI")
        brand.setObjectName("brand")
        header.addWidget(brand)
        header.addSpacing(24)
        self.project = QLineEdit("Untitled session")
        self.project.setMaximumWidth(260)
        header.addWidget(self.project)
        header.addStretch()
        header.addWidget(self.button("Settings", self.settings))
        outer.addLayout(header)

        top = QHBoxLayout()
        recording, rec = self.panel("Recording")
        timer_row = QHBoxLayout()
        self.clock_label = QLabel("00:00.000")
        self.clock_label.setObjectName("timer")
        timer_row.addWidget(self.clock_label)
        timer_row.addStretch()
        self.status = QLabel("●  READY")
        self.status.setObjectName("status")
        timer_row.addWidget(self.status)
        rec.addLayout(timer_row)
        controls = QHBoxLayout()
        self.start_button = self.button("●  Record", self.start, True)
        self.pause_button = self.button("Pause", self.pause_resume)
        self.stop_button = self.button("Stop", self.stop)
        self.reset_button = self.button("Reset", self.reset)
        for widget in (self.start_button, self.pause_button, self.stop_button, self.reset_button):
            controls.addWidget(widget)
        rec.addLayout(controls)
        top.addWidget(recording, 3)

        audio_panel, audio_layout = self.panel("Audio reference")
        self.audio_name = QLabel("No audio imported")
        self.audio_name.setObjectName("audioTitle")
        self.audio_name.setWordWrap(True)
        audio_layout.addWidget(self.audio_name)
        self.audio_info = QLabel("MP3  /  WAV  /  FLAC  /  OGG")
        self.audio_info.setObjectName("muted")
        audio_layout.addWidget(self.audio_info)
        audio_controls = QHBoxLayout()
        audio_controls.addWidget(self.button("Import", self.import_audio))
        self.play_button = self.button("Play", self.play_audio)
        audio_controls.addWidget(self.play_button)
        self.audio_time = QLabel("00:00 / 00:00")
        audio_controls.addWidget(self.audio_time)
        audio_layout.addLayout(audio_controls)
        self.seek = QSlider(Qt.Orientation.Horizontal)
        self.seek.sliderMoved.connect(self.audio.player.setPosition)
        audio_layout.addWidget(self.seek)
        top.addWidget(audio_panel, 2)
        outer.addLayout(top)

        timeline_panel, timeline_layout = self.panel("Input timeline")
        timeline_header = QHBoxLayout()
        hint = QLabel("●  KEY DOWN     ▽  KEY UP")
        hint.setObjectName("muted")
        timeline_header.addWidget(hint)
        timeline_header.addStretch()
        timeline_header.addWidget(self.button("−", lambda: self.timeline.zoom(1.5)))
        timeline_header.addWidget(self.button("+", lambda: self.timeline.zoom(0.67)))
        timeline_layout.addLayout(timeline_header)
        self.timeline = TimelineWidget()
        self.timeline.setMinimumHeight(260)
        timeline_layout.addWidget(self.timeline)
        outer.addWidget(timeline_panel, 1)

        stats_panel, stats_layout = self.panel("Session statistics")
        row = QHBoxLayout()
        self.stat_labels = {}
        for key, title in [("down", "KEY DOWN"), ("up", "KEY UP"), ("keys", "UNIQUE KEYS"), ("average", "AVG INTERVAL"), ("minimum", "MIN INTERVAL"), ("maximum", "MAX INTERVAL"), ("duration_ms", "DURATION")]:
            column = QVBoxLayout()
            caption = QLabel(title)
            caption.setObjectName("muted")
            value = QLabel("—")
            value.setObjectName("statValue")
            self.stat_labels[key] = value
            column.addWidget(caption)
            column.addWidget(value)
            row.addLayout(column, 1)
        stats_layout.addLayout(row)
        outer.addWidget(stats_panel)
        footer = QHBoxLayout()
        self.footer = QLabel("Ready to capture")
        self.footer.setObjectName("muted")
        footer.addWidget(self.footer)
        footer.addStretch()
        footer.addWidget(self.button("Export JSON", self.export, True))
        outer.addLayout(footer)

    def settings(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Recording settings")
        form = QFormLayout(dialog)
        keys = QLineEdit(self.keys)
        keys.setPlaceholderText("All keys (or space, a, b)")
        offset = QSpinBox()
        offset.setRange(-3600000, 3600000)
        offset.setSuffix(" ms")
        offset.setValue(self.offset)
        form.addRow("Recording keys", keys)
        form.addRow("Music offset", offset)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        if dialog.exec():
            self.keys = keys.text()
            self.offset = offset.value()
            self.listener.set_keys(self.keys.split(","))

    def start(self):
        if not self.listener.start():
            return
        self.controller.start()
        self.refresh()

    def pause_resume(self):
        if self.controller.state == "recording":
            self.controller.pause()
        elif self.controller.state == "paused":
            self.controller.resume()
        self.refresh()

    def stop(self):
        self.controller.stop()
        self.listener.stop()
        self.dirty = True
        self.refresh()

    def reset(self):
        if self.controller.state != "idle" and QMessageBox.question(self, "Reset recording", "Discard the current recording?") != QMessageBox.StandardButton.Yes:
            return
        self.listener.stop()
        self.controller.reset()
        self.timeline.clear()
        self.dirty = True
        self.refresh()

    def on_event(self, event):
        self.dirty = True

    def refresh(self):
        snapshot = self.controller.snapshot()
        state = snapshot["state"]
        self.clock_label.setText(time_text(snapshot["duration_ms"]))
        self.status.setText("●  " + {"idle": "READY", "recording": "RECORDING", "paused": "PAUSED", "stopped": "STOPPED"}[state])
        self.start_button.setEnabled(state == "idle")
        self.pause_button.setEnabled(state in ("recording", "paused"))
        self.pause_button.setText("Resume" if state == "paused" else "Pause")
        self.stop_button.setEnabled(state in ("recording", "paused"))
        self.footer.setText(f"{len(snapshot['events'])} events  ·  {state.capitalize()}")
        if self.dirty:
            self.timeline.refresh(snapshot["events"], snapshot["duration_ms"])
            self.dirty = False
        else:
            self.timeline.position.setValue(snapshot["duration_ms"] / 1000)
        for key, value in calculate_statistics(snapshot["events"], snapshot["duration_ms"]).items():
            text = time_text(value) if key == "duration_ms" else ("—" if value is None else f"{value:.1f} ms" if key in ("average", "minimum", "maximum") else str(value))
            self.stat_labels[key].setText(text)

    def import_audio(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import audio", "", "Audio files (*.mp3 *.wav *.flac *.ogg)")
        if path:
            try:
                self.audio.load(path)
                self.audio_name.setText(Path(path).name)
                self.update_audio_info()
            except OSError as error:
                QMessageBox.warning(self, "Audio unavailable", str(error))

    def update_audio_info(self):
        metadata = self.audio.metadata()
        rate = metadata["sample_rate_hz"]
        self.audio_info.setText(f"{time_text(metadata['duration_ms'])}  ·  {str(rate) + ' Hz' if rate else 'Sample rate unavailable'}")

    def audio_duration(self, duration):
        self.seek.setRange(0, duration)
        self.update_audio_info()

    def audio_position(self, position):
        if not self.seek.isSliderDown():
            self.seek.setValue(position)
        self.audio_time.setText(f"{time_text(position)[:-4]} / {time_text(self.audio.player.duration())[:-4]}")

    def play_audio(self):
        if not self.audio.path:
            self.import_audio()
            return
        if self.audio.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.audio.player.pause()
            self.play_button.setText("Play")
        else:
            self.audio.player.play()
            self.play_button.setText("Pause")

    def audio_error(self, error, message):
        if message:
            QMessageBox.warning(self, "Audio playback", message)

    def listener_error(self, message):
        QMessageBox.warning(self, "Keyboard monitoring unavailable", message + "\n\nOn macOS, grant Input Monitoring and Accessibility permission to the app or terminal running Key2ADOFAI.")

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export recording", self.project.text().strip() + ".json", "JSON files (*.json)")
        if path:
            try:
                export_json(path, build_export(self.controller.snapshot(), self.audio.path, self.offset, self.audio.metadata()))
                self.footer.setText("Exported " + Path(path).name)
            except (OSError, ValueError, TypeError) as error:
                QMessageBox.warning(self, "Export failed", str(error))

    def closeEvent(self, event):
        self.listener.stop()
        self.audio.player.stop()
        super().closeEvent(event)