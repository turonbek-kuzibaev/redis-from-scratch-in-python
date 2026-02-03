from commands.base import BaseCommands
from data_structures import SortedSet


class SortedSetCommands(BaseCommands):
    """Sorted Set command handlers."""

    def get_commands(self):
        return {
            'ZADD': self.zadd,
            'ZREM': self.zrem,
            'ZRANGE': self.zrange,
            'ZREVRANGE': self.zrevrange,
            'ZSCORE': self.zscore,
            'ZRANK': self.zrank,
            'ZCARD': self.zcard,
            'ZCOUNT': self.zcount,
            'ZINCRBY': self.zincrby,
        }

    def zadd(self, key, *args):
        with self._lock:
            if key not in self._sorted_sets:
                self._sorted_sets[key] = SortedSet()
            pairs = list(zip(args[::2], args[1::2]))
            added = 0
            for score, member in pairs:
                score = self._to_float(score)
                added += self._sorted_sets[key].add(score, member)
            self._log_command('ZADD', key, *args)
            return added

    def zrem(self, key, *members):
        with self._lock:
            if key not in self._sorted_sets:
                return 0
            removed = 0
            for member in members:
                removed += self._sorted_sets[key].remove(member)
            self._log_command('ZREM', key, *members)
            return removed

    def zrange(self, key, start, stop, *args):
        with self._lock:
            start = self._to_int(start)
            stop = self._to_int(stop)
            if key not in self._sorted_sets:
                return []
            with_scores = any(
                (a.decode().upper() if isinstance(a, bytes) else a.upper()) == 'WITHSCORES'
                for a in args
            )
            return self._sorted_sets[key].range(start, stop, with_scores)

    def zrevrange(self, key, start, stop, *args):
        with self._lock:
            start = self._to_int(start)
            stop = self._to_int(stop)
            if key not in self._sorted_sets:
                return []
            with_scores = any(
                (a.decode().upper() if isinstance(a, bytes) else a.upper()) == 'WITHSCORES'
                for a in args
            )
            result = self._sorted_sets[key].range(0, -1, with_scores)
            result.reverse()
            return result[start:stop + 1] if stop >= 0 else result[start:]

    def zscore(self, key, member):
        with self._lock:
            if key not in self._sorted_sets:
                return None
            score = self._sorted_sets[key].score(member)
            return str(score).encode() if score is not None else None

    def zrank(self, key, member):
        with self._lock:
            if key not in self._sorted_sets:
                return None
            return self._sorted_sets[key].rank(member)

    def zcard(self, key):
        with self._lock:
            if key not in self._sorted_sets:
                return 0
            return len(self._sorted_sets[key])

    def zcount(self, key, min_score, max_score):
        with self._lock:
            min_score = self._to_float(min_score)
            max_score = self._to_float(max_score)
            if key not in self._sorted_sets:
                return 0
            count = 0
            for score, member in self._sorted_sets[key]._members:
                if min_score <= score <= max_score:
                    count += 1
            return count

    def zincrby(self, key, amount, member):
        with self._lock:
            amount = self._to_float(amount)
            if key not in self._sorted_sets:
                self._sorted_sets[key] = SortedSet()
            current = self._sorted_sets[key].score(member) or 0
            new_score = current + amount
            self._sorted_sets[key].add(new_score, member)
            self._log_command('ZINCRBY', key, amount, member)
            return str(new_score).encode()
