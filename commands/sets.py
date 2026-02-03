from commands.base import BaseCommands


class SetCommands(BaseCommands):
    """Set command handlers."""

    def get_commands(self):
        return {
            'SADD': self.sadd,
            'SREM': self.srem,
            'SMEMBERS': self.smembers,
            'SISMEMBER': self.sismember,
            'SCARD': self.scard,
            'SUNION': self.sunion,
            'SINTER': self.sinter,
            'SDIFF': self.sdiff,
            'SPOP': self.spop,
        }

    def sadd(self, key, *members):
        with self._lock:
            if key not in self._sets:
                self._sets[key] = set()
            before = len(self._sets[key])
            self._sets[key].update(members)
            added = len(self._sets[key]) - before
            self._log_command('SADD', key, *members)
            return added

    def srem(self, key, *members):
        with self._lock:
            if key not in self._sets:
                return 0
            before = len(self._sets[key])
            self._sets[key] -= set(members)
            removed = before - len(self._sets[key])
            self._log_command('SREM', key, *members)
            return removed

    def smembers(self, key):
        with self._lock:
            return list(self._sets.get(key, set()))

    def sismember(self, key, member):
        with self._lock:
            return 1 if member in self._sets.get(key, set()) else 0

    def scard(self, key):
        with self._lock:
            return len(self._sets.get(key, set()))

    def sunion(self, *keys):
        with self._lock:
            result = set()
            for key in keys:
                result |= self._sets.get(key, set())
            return list(result)

    def sinter(self, *keys):
        with self._lock:
            if not keys:
                return []
            result = self._sets.get(keys[0], set()).copy()
            for key in keys[1:]:
                result &= self._sets.get(key, set())
            return list(result)

    def sdiff(self, *keys):
        with self._lock:
            if not keys:
                return []
            result = self._sets.get(keys[0], set()).copy()
            for key in keys[1:]:
                result -= self._sets.get(key, set())
            return list(result)

    def spop(self, key):
        with self._lock:
            if key not in self._sets or not self._sets[key]:
                return None
            member = self._sets[key].pop()
            self._log_command('SPOP', key)
            return member
