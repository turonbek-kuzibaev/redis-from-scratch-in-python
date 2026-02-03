from gevent import spawn

from commands.base import BaseCommands


class ServerCommands(BaseCommands):
    """Server command handlers."""

    def get_commands(self):
        return {
            'PING': self.ping,
            'ECHO': self.echo,
            'INFO': self.info,
            'DBSIZE': self.dbsize,
            'SAVE': self.save,
            'BGSAVE': self.bgsave,
        }

    def ping(self, message=None):
        if message:
            return message
        return b'PONG'

    def echo(self, message):
        return message

    def info(self):
        with self._lock:
            total_keys = (len(self._kv) + len(self._lists) + len(self._sets) +
                          len(self._hashes) + len(self._sorted_sets))
            info = [
                b'# Server',
                b'redis_version:0.1.0',
                b'python_redis:true',
                b'',
                b'# Keyspace',
                ('db0:keys=%d' % total_keys).encode(),
            ]
            return b'\r\n'.join(info)

    def dbsize(self):
        with self._lock:
            return (len(self._kv) + len(self._lists) + len(self._sets) +
                    len(self._hashes) + len(self._sorted_sets))

    def save(self):
        with self._lock:
            self.server._save_rdb()
            return b'OK'

    def bgsave(self):
        spawn(self.server._save_rdb)
        return b'Background saving started'
