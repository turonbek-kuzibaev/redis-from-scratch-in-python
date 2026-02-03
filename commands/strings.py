import time

from commands.base import BaseCommands
from exceptions import CommandError


class StringCommands(BaseCommands):
    """String command handlers."""

    def get_commands(self):
        return {
            'GET': self.get,
            'SET': self.set,
            'SETEX': self.setex,
            'SETNX': self.setnx,
            'MGET': self.mget,
            'MSET': self.mset,
            'INCR': self.incr,
            'DECR': self.decr,
            'INCRBY': self.incrby,
            'DECRBY': self.decrby,
            'APPEND': self.append,
            'STRLEN': self.strlen,
        }

    def get(self, key):
        with self._lock:
            self._is_expired(key)
            return self._kv.get(key)

    def set(self, key, value, *args):
        with self._lock:
            self._kv[key] = value
            self._log_command('SET', key, value)

            # Handle optional EX/PX arguments
            i = 0
            while i < len(args):
                arg = args[i].decode().upper() if isinstance(args[i], bytes) else args[i].upper()
                if arg == 'EX' and i + 1 < len(args):
                    seconds = int(args[i + 1])
                    self._expires[key] = time.time() + seconds
                    i += 2
                elif arg == 'PX' and i + 1 < len(args):
                    ms = int(args[i + 1])
                    self._expires[key] = time.time() + ms / 1000
                    i += 2
                else:
                    i += 1
            return b'OK'

    def setex(self, key, seconds, value):
        with self._lock:
            seconds = self._to_int(seconds)
            self._kv[key] = value
            self._expires[key] = time.time() + seconds
            self._log_command('SETEX', key, seconds, value)
            return b'OK'

    def setnx(self, key, value):
        with self._lock:
            if key in self._kv and not self._is_expired(key):
                return 0
            self._kv[key] = value
            self._log_command('SETNX', key, value)
            return 1

    def mget(self, *keys):
        with self._lock:
            return [self._kv.get(key) if not self._is_expired(key) else None for key in keys]

    def mset(self, *items):
        with self._lock:
            pairs = list(zip(items[::2], items[1::2]))
            for key, value in pairs:
                self._kv[key] = value
            self._log_command('MSET', *items)
            return b'OK'

    def incr(self, key):
        return self.incrby(key, 1)

    def decr(self, key):
        return self.incrby(key, -1)

    def incrby(self, key, amount):
        with self._lock:
            amount = self._to_int(amount)
            self._is_expired(key)
            value = self._kv.get(key, b'0')
            try:
                value = int(value) + amount
            except ValueError:
                raise CommandError('value is not an integer')
            self._kv[key] = str(value).encode()
            self._log_command('INCRBY', key, amount)
            return value

    def decrby(self, key, amount):
        amount = self._to_int(amount)
        return self.incrby(key, -amount)

    def append(self, key, value):
        with self._lock:
            self._is_expired(key)
            current = self._kv.get(key, b'')
            self._kv[key] = current + value
            self._log_command('APPEND', key, value)
            return len(self._kv[key])

    def strlen(self, key):
        with self._lock:
            self._is_expired(key)
            value = self._kv.get(key)
            return len(value) if value else 0
