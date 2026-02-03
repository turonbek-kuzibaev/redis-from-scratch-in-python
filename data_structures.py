import bisect


class SortedSet:
    """Sorted Set implementation using score-based ordering."""

    def __init__(self):
        self._scores = {}  # member -> score
        self._members = []  # sorted list of (score, member)

    def add(self, score, member):
        """Add a member with score. Returns 1 if new, 0 if updated."""
        if member in self._scores:
            self.remove(member)
        self._scores[member] = score
        bisect.insort(self._members, (score, member))
        return 1

    def remove(self, member):
        """Remove a member. Returns 1 if removed, 0 if not found."""
        if member not in self._scores:
            return 0
        score = self._scores.pop(member)
        self._members.remove((score, member))
        return 1

    def score(self, member):
        """Get the score of a member."""
        return self._scores.get(member)

    def rank(self, member):
        """Get the rank (0-based index) of a member."""
        if member not in self._scores:
            return None
        score = self._scores[member]
        idx = bisect.bisect_left(self._members, (score, member))
        return idx

    def range(self, start, stop, with_scores=False):
        """Get members in range [start, stop]."""
        results = self._members[start:stop + 1] if stop >= 0 else self._members[start:]
        if with_scores:
            return [(m, s) for s, m in results]
        return [m for s, m in results]

    def __len__(self):
        return len(self._scores)
