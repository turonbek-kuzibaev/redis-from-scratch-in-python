from commands.base import BaseCommands
from exceptions import CommandError


class ListCommands(BaseCommands):
    """List command handlers."""

    def get_commands(self):
        return {
            'LPUSH': self.lpush,
            'RPUSH': self.rpush,
            'LPOP': self.lpop,
            'RPOP': self.rpop,
            'LRANGE': self.lrange,
            'LLEN': self.llen,
            'LINDEX': self.lindex,
            'LSET': self.lset,
            'LREM': self.lrem,
        }

    def lpush(self, key, *values):
        with self._lock:
            if key not in self._lists:
                self._lists[key] = []
            for value in values:
                self._lists[key].insert(0, value)
            self._log_command('LPUSH', key, *values)
            return len(self._lists[key])

    def rpush(self, key, *values):
        with self._lock:
            if key not in self._lists:
                self._lists[key] = []
            self._lists[key].extend(values)
            self._log_command('RPUSH', key, *values)
            return len(self._lists[key])

    def lpop(self, key):
        with self._lock:
            if key not in self._lists or not self._lists[key]:
                return None
            value = self._lists[key].pop(0)
            self._log_command('LPOP', key)
            return value

    def rpop(self, key):
        with self._lock:
            if key not in self._lists or not self._lists[key]:
                return None
            value = self._lists[key].pop()
            self._log_command('RPOP', key)
            return value

    def lrange(self, key, start, stop):
        with self._lock:
            start = self._to_int(start)
            stop = self._to_int(stop)
            if key not in self._lists:
                return []
            return self._lists[key][start:stop + 1] if stop >= 0 else self._lists[key][start:]

    def llen(self, key):
        with self._lock:
            return len(self._lists.get(key, []))

    def lindex(self, key, index):
        with self._lock:
            index = self._to_int(index)
            if key not in self._lists:
                return None
            try:
                return self._lists[key][index]
            except IndexError:
                return None

    def lset(self, key, index, value):
        with self._lock:
            index = self._to_int(index)
            if key not in self._lists:
                raise CommandError('no such key')
            try:
                self._lists[key][index] = value
                self._log_command('LSET', key, index, value)
                return b'OK'
            except IndexError:
                raise CommandError('index out of range')

    def lrem(self, key, count, value):
        with self._lock:
            count = self._to_int(count)
            if key not in self._lists:
                return 0
            removed = 0
            if count == 0:
                while value in self._lists[key]:
                    self._lists[key].remove(value)
                    removed += 1
            elif count > 0:
                for _ in range(count):
                    if value in self._lists[key]:
                        self._lists[key].remove(value)
                        removed += 1
            else:
                for _ in range(-count):
                    try:
                        idx = len(self._lists[key]) - 1 - self._lists[key][::-1].index(value)
                        self._lists[key].pop(idx)
                        removed += 1
                    except ValueError:
                        break
            self._log_command('LREM', key, count, value)
            return removed
