import time

from exceptions import CommandError


class BaseCommands:
    """Base class for command handlers with shared utilities."""

    def __init__(self, server):
        self.server = server

    @property
    def _lock(self):
        return self.server._lock

    @property
    def _kv(self):
        return self.server._kv

    @property
    def _expires(self):
        return self.server._expires

    @property
    def _lists(self):
        return self.server._lists

    @property
    def _sets(self):
        return self.server._sets

    @property
    def _hashes(self):
        return self.server._hashes

    @property
    def _sorted_sets(self):
        return self.server._sorted_sets

    def _log_command(self, *args):
        """Log command for persistence."""
        self.server._persistence.log_command(*args)

    def _is_expired(self, key):
        """Check if key is expired and delete if so."""
        if key in self._expires:
            if self._expires[key] <= time.time():
                self._delete_key(key)
                return True
        return False

    def _delete_key(self, key):
        """Delete a key from all data structures."""
        self._kv.pop(key, None)
        self._expires.pop(key, None)
        self._lists.pop(key, None)
        self._sets.pop(key, None)
        self._hashes.pop(key, None)
        self._sorted_sets.pop(key, None)

    def _key_exists(self, key):
        """Check if key exists in any data structure."""
        return (key in self._kv or key in self._lists or key in self._sets
                or key in self._hashes or key in self._sorted_sets)

    @staticmethod
    def _to_int(value):
        """Convert bytes/string to int."""
        return int(value) if isinstance(value, bytes) else value

    @staticmethod
    def _to_float(value):
        """Convert bytes/string to float."""
        return float(value) if isinstance(value, bytes) else value

    def get_commands(self):
        """Return dict of command names to handler methods. Override in subclass."""
        return {}
