from pynput import keyboard
from threading import Lock

class InputManager:
    def __init__(self):
        self.held_keys = set()
        self.pressed_keys = set()
        self.released_keys = set()
        self._pending_pressed_keys = set()
        self._pending_released_keys = set()
        self._lock = Lock()

        self.listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )

    def start(self):
        self.listener.start()

    def stop(self):
        if self.listener.is_alive():
            self.listener.stop()
            self.listener.join(timeout=1)

    def _on_press(self, key):
        with self._lock:
            if key not in self.held_keys:
                self._pending_pressed_keys.add(key)
            self.held_keys.add(key)

    def _on_release(self, key):
        with self._lock:
            if key in self.held_keys:
                self._pending_released_keys.add(key)
            self.held_keys.discard(key)

    #--- API ---

    def is_held(self, key):
        with self._lock:
            return key in self.held_keys

    def was_pressed(self, key):
        with self._lock:
            return key in self.pressed_keys

    def was_released(self, key):
        with self._lock:
            return key in self.released_keys

    def begin_frame(self):
        with self._lock:
            self.pressed_keys = self._pending_pressed_keys
            self.released_keys = self._pending_released_keys
            self._pending_pressed_keys = set()
            self._pending_released_keys = set()

    def end_frame(self):
        with self._lock:
            self.pressed_keys.clear()
            self.released_keys.clear()
