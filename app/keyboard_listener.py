import sys

from PySide6.QtCore import QObject, Signal


def key_name(key):
    char = getattr(key, "char", None)
    if char:
        return char.lower()
    name = getattr(key, "name", None)
    return name.lower() if name else str(key).lower()


class KeyboardListener(QObject):
    event_received = Signal(object)
    failed = Signal(str)

    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.keys = set()
        self.listener = None

    def set_keys(self, keys):
        self.keys = {key.strip().lower() for key in keys if key.strip()}

    def start(self):
        try:
            from pynput import keyboard
            listener_class = keyboard.Listener
            if sys.platform == "darwin":
                from pynput._util.darwin import keycode_context

                with keycode_context() as context:
                    layout_context = context

                class MacKeyboardListener(keyboard.Listener):
                    def _run(self):
                        self._context = layout_context
                        try:
                            super(keyboard.Listener, self)._run()
                        finally:
                            self._context = None

                listener_class = MacKeyboardListener
            self.listener = listener_class(on_press=lambda key: self._handle(key, True), on_release=lambda key: self._handle(key, False))
            self.listener.start()
        except Exception as error:
            self.failed.emit(str(error))
            return False
        return True

    def _handle(self, key, down):
        name = key_name(key)
        if self.keys and name not in self.keys:
            return
        event = self.controller.record(name, down)
        if event is not None:
            self.event_received.emit(event)

    def stop(self):
        if self.listener is not None:
            self.listener.stop()
            self.listener = None