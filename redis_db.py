"""
Lightweight file-based key-value store.

This is a drop-in replacement for the previous Redis-backed store, exposing
the same get / set / delete / keys interface used throughout this project
(auth.py, product.py, cart.py), so no other file needs to change.

Data is persisted to a local JSON file next to this module - no external
database server required.
"""

import json
import os
import fnmatch
import threading

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_store.json")

_lock = threading.Lock()


class SimpleStore:

    def __init__(self, path):
        self.path = path

        if not os.path.exists(self.path):
            self._write({})

    def _read(self):
        try:
            with open(self.path, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _write(self, data):
        with open(self.path, "w") as f:
            json.dump(data, f)

    def get(self, key):
        with _lock:
            return self._read().get(key)

    def set(self, key, value):
        with _lock:
            data = self._read()
            data[key] = value
            self._write(data)

    def delete(self, key):
        with _lock:
            data = self._read()
            if key in data:
                del data[key]
                self._write(data)

    def keys(self, pattern="*"):
        with _lock:
            return [k for k in self._read().keys() if fnmatch.fnmatch(k, pattern)]


r = SimpleStore(DB_FILE)
