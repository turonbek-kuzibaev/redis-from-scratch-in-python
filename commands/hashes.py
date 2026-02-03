from commands.base import BaseCommands
from exceptions import CommandError


class HashCommands(BaseCommands):
    """Hash command handlers."""

    def get_commands(self):
        return {
            'HSET': self.hset,
            'HGET': self.hget,
            'HDEL': self.hdel,
            'HGETALL': self.hgetall,
            'HKEYS': self.hkeys,
            'HVALS': self.hvals,
            'HLEN': self.hlen,
            'HEXISTS': self.hexists,
            'HMSET': self.hmset,
            'HMGET': self.hmget,
            'HINCRBY': self.hincrby,
        }

    def hset(self, key, field, value):
        with self._lock:
            if key not in self._hashes:
                self._hashes[key] = {}
            is_new = field not in self._hashes[key]
            self._hashes[key][field] = value
            self._log_command('HSET', key, field, value)
            return 1 if is_new else 0

    def hget(self, key, field):
        with self._lock:
            return self._hashes.get(key, {}).get(field)

    def hdel(self, key, *fields):
        with self._lock:
            if key not in self._hashes:
                return 0
            count = 0
            for field in fields:
                if field in self._hashes[key]:
                    del self._hashes[key][field]
                    count += 1
            self._log_command('HDEL', key, *fields)
            return count

    def hgetall(self, key):
        with self._lock:
            h = self._hashes.get(key, {})
            result = []
            for k, v in h.items():
                result.extend([k, v])
            return result

    def hkeys(self, key):
        with self._lock:
            return list(self._hashes.get(key, {}).keys())

    def hvals(self, key):
        with self._lock:
            return list(self._hashes.get(key, {}).values())

    def hlen(self, key):
        with self._lock:
            return len(self._hashes.get(key, {}))

    def hexists(self, key, field):
        with self._lock:
            return 1 if field in self._hashes.get(key, {}) else 0

    def hmset(self, key, *args):
        with self._lock:
            if key not in self._hashes:
                self._hashes[key] = {}
            pairs = list(zip(args[::2], args[1::2]))
            for field, value in pairs:
                self._hashes[key][field] = value
            self._log_command('HMSET', key, *args)
            return b'OK'

    def hmget(self, key, *fields):
        with self._lock:
            h = self._hashes.get(key, {})
            return [h.get(field) for field in fields]

    def hincrby(self, key, field, amount):
        with self._lock:
            amount = self._to_int(amount)
            if key not in self._hashes:
                self._hashes[key] = {}
            value = self._hashes[key].get(field, b'0')
            try:
                value = int(value) + amount
            except ValueError:
                raise CommandError('value is not an integer')
            self._hashes[key][field] = str(value).encode()
            self._log_command('HINCRBY', key, field, amount)
            return value
