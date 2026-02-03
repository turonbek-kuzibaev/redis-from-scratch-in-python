import fnmatch
import time

from commands.base import BaseCommands
from exceptions import CommandError


class KeyCommands(BaseCommands):
    """Key management command handlers."""

    def get_commands(self):
        return {
            'DELETE': self.delete,
            'DEL': self.delete,
            'FLUSH': self.flush,
            'FLUSHDB': self.flush,
            'KEYS': self.keys,
            'EXISTS': self.exists,
            'TYPE': self.type_of,
            'RENAME': self.rename,
            'EXPIRE': self.expire,
            'EXPIREAT': self.expireat,
            'PEXPIRE': self.pexpire,
            'TTL': self.ttl,
            'PTTL': self.pttl,
            'PERSIST': self.persist,
        }

    def delete(self, *keys):
        with self._lock:
            count = 0
            for key in keys:
                if self._key_exists(key):
                    self._delete_key(key)
                    count += 1
            self._log_command('DEL', *keys)
            return count

    def flush(self):
        with self._lock:
            total = (len(self._kv) + len(self._lists) + len(self._sets) +
                     len(self._hashes) + len(self._sorted_sets))
            self._kv.clear()
            self._expires.clear()
            self._lists.clear()
            self._sets.clear()
            self._hashes.clear()
            self._sorted_sets.clear()
            self._log_command('FLUSHDB')
            return total

    def keys(self, pattern=b'*'):
        with self._lock:
            pattern = pattern.decode() if isinstance(pattern, bytes) else pattern
            all_keys = (set(self._kv.keys()) | set(self._lists.keys()) |
                        set(self._sets.keys()) | set(self._hashes.keys()) |
                        set(self._sorted_sets.keys()))
            result = []
            for key in all_keys:
                if not self._is_expired(key):
                    key_str = key.decode() if isinstance(key, bytes) else key
                    if fnmatch.fnmatch(key_str, pattern):
                        result.append(key)
            return result

    def exists(self, *keys):
        with self._lock:
            count = 0
            for key in keys:
                if not self._is_expired(key) and self._key_exists(key):
                    count += 1
            return count

    def type_of(self, key):
        with self._lock:
            if self._is_expired(key):
                return b'none'
            if key in self._kv:
                return b'string'
            if key in self._lists:
                return b'list'
            if key in self._sets:
                return b'set'
            if key in self._hashes:
                return b'hash'
            if key in self._sorted_sets:
                return b'zset'
            return b'none'

    def rename(self, key, newkey):
        with self._lock:
            if self._is_expired(key):
                raise CommandError('no such key')

            for store in [self._kv, self._lists, self._sets, self._hashes, self._sorted_sets]:
                if key in store:
                    store[newkey] = store.pop(key)
                    if key in self._expires:
                        self._expires[newkey] = self._expires.pop(key)
                    self._log_command('RENAME', key, newkey)
                    return b'OK'
            raise CommandError('no such key')

    def expire(self, key, seconds):
        with self._lock:
            seconds = self._to_int(seconds)
            if self._is_expired(key):
                return 0
            if self._key_exists(key):
                self._expires[key] = time.time() + seconds
                self._log_command('EXPIRE', key, seconds)
                return 1
            return 0

    def expireat(self, key, timestamp):
        with self._lock:
            timestamp = self._to_int(timestamp)
            if self._is_expired(key):
                return 0
            if self._key_exists(key):
                self._expires[key] = timestamp
                self._log_command('EXPIREAT', key, timestamp)
                return 1
            return 0

    def pexpire(self, key, milliseconds):
        with self._lock:
            milliseconds = self._to_int(milliseconds)
            if self._is_expired(key):
                return 0
            if self._key_exists(key):
                self._expires[key] = time.time() + milliseconds / 1000
                self._log_command('PEXPIRE', key, milliseconds)
                return 1
            return 0

    def ttl(self, key):
        with self._lock:
            if self._is_expired(key):
                return -2
            if key not in self._expires:
                if self._key_exists(key):
                    return -1
                return -2
            return int(self._expires[key] - time.time())

    def pttl(self, key):
        with self._lock:
            if self._is_expired(key):
                return -2
            if key not in self._expires:
                if self._key_exists(key):
                    return -1
                return -2
            return int((self._expires[key] - time.time()) * 1000)

    def persist(self, key):
        with self._lock:
            if key in self._expires:
                del self._expires[key]
                self._log_command('PERSIST', key)
                return 1
            return 0
