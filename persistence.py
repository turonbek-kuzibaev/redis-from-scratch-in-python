import json
import os
import pickle
import logging

logger = logging.getLogger(__name__)


class PersistenceManager:
    """Handles AOF and RDB persistence."""

    def __init__(self, aof_file='redis.aof', rdb_file='redis.rdb'):
        self.aof_file = aof_file
        self.rdb_file = rdb_file
        self._aof = None

    def open_aof(self):
        """Open AOF file for appending."""
        self._aof = open(self.aof_file, 'ab')

    def close_aof(self):
        """Close AOF file."""
        if self._aof:
            self._aof.close()
            self._aof = None

    def log_command(self, *args):
        """Log a command to AOF file."""
        if self._aof:
            line = json.dumps([a.decode() if isinstance(a, bytes) else a for a in args])
            self._aof.write((line + '\n').encode())
            self._aof.flush()

    def load_rdb(self):
        """Load data from RDB snapshot file."""
        if not os.path.exists(self.rdb_file):
            return None

        try:
            with open(self.rdb_file, 'rb') as f:
                data = pickle.load(f)
            logger.info('Loaded RDB snapshot from %s', self.rdb_file)
            return data
        except Exception as e:
            logger.error('Failed to load RDB: %s', e)
            return None

    def save_rdb(self, data):
        """Save data to RDB snapshot file."""
        try:
            tmp_file = self.rdb_file + '.tmp'
            with open(tmp_file, 'wb') as f:
                pickle.dump(data, f)
            os.rename(tmp_file, self.rdb_file)
            logger.info('Saved RDB snapshot to %s', self.rdb_file)
            return True
        except Exception as e:
            logger.error('Failed to save RDB: %s', e)
            return False
