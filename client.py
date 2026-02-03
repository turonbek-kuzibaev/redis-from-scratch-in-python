from gevent import socket

from protocol import ProtocolHandler
from exceptions import CommandError, Error


class Client:
    """Redis-compatible client implementation."""

    def __init__(self, host='127.0.0.1', port=31337):
        self._protocol = ProtocolHandler()
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._socket.connect((host, port))
        self._fh = self._socket.makefile('rwb')

    def execute(self, *args):
        """Execute a command and return the response."""
        self._protocol.write_response(self._fh, args)
        resp = self._protocol.handle_request(self._fh)
        if isinstance(resp, Error):
            raise CommandError(resp.message)
        return resp

    def close(self):
        """Close the connection."""
        self._socket.close()

    # ==================== String Commands ====================

    def get(self, key):
        return self.execute('GET', key)

    def set(self, key, value, ex=None, px=None):
        args = ['SET', key, value]
        if ex:
            args.extend(['EX', ex])
        if px:
            args.extend(['PX', px])
        return self.execute(*args)

    def setex(self, key, seconds, value):
        return self.execute('SETEX', key, seconds, value)

    def setnx(self, key, value):
        return self.execute('SETNX', key, value)

    def delete(self, *keys):
        return self.execute('DEL', *keys)

    def mget(self, *keys):
        return self.execute('MGET', *keys)

    def mset(self, *items):
        return self.execute('MSET', *items)

    def incr(self, key):
        return self.execute('INCR', key)

    def decr(self, key):
        return self.execute('DECR', key)

    def incrby(self, key, amount):
        return self.execute('INCRBY', key, amount)

    def append(self, key, value):
        return self.execute('APPEND', key, value)

    def strlen(self, key):
        return self.execute('STRLEN', key)

    # ==================== Key Commands ====================

    def keys(self, pattern='*'):
        return self.execute('KEYS', pattern)

    def exists(self, *keys):
        return self.execute('EXISTS', *keys)

    def type(self, key):
        return self.execute('TYPE', key)

    def rename(self, key, newkey):
        return self.execute('RENAME', key, newkey)

    def expire(self, key, seconds):
        return self.execute('EXPIRE', key, seconds)

    def expireat(self, key, timestamp):
        return self.execute('EXPIREAT', key, timestamp)

    def pexpire(self, key, milliseconds):
        return self.execute('PEXPIRE', key, milliseconds)

    def ttl(self, key):
        return self.execute('TTL', key)

    def pttl(self, key):
        return self.execute('PTTL', key)

    def persist(self, key):
        return self.execute('PERSIST', key)

    def flush(self):
        return self.execute('FLUSHDB')

    # ==================== List Commands ====================

    def lpush(self, key, *values):
        return self.execute('LPUSH', key, *values)

    def rpush(self, key, *values):
        return self.execute('RPUSH', key, *values)

    def lpop(self, key):
        return self.execute('LPOP', key)

    def rpop(self, key):
        return self.execute('RPOP', key)

    def lrange(self, key, start, stop):
        return self.execute('LRANGE', key, start, stop)

    def llen(self, key):
        return self.execute('LLEN', key)

    def lindex(self, key, index):
        return self.execute('LINDEX', key, index)

    def lset(self, key, index, value):
        return self.execute('LSET', key, index, value)

    def lrem(self, key, count, value):
        return self.execute('LREM', key, count, value)

    # ==================== Set Commands ====================

    def sadd(self, key, *members):
        return self.execute('SADD', key, *members)

    def srem(self, key, *members):
        return self.execute('SREM', key, *members)

    def smembers(self, key):
        return self.execute('SMEMBERS', key)

    def sismember(self, key, member):
        return self.execute('SISMEMBER', key, member)

    def scard(self, key):
        return self.execute('SCARD', key)

    def sunion(self, *keys):
        return self.execute('SUNION', *keys)

    def sinter(self, *keys):
        return self.execute('SINTER', *keys)

    def sdiff(self, *keys):
        return self.execute('SDIFF', *keys)

    def spop(self, key):
        return self.execute('SPOP', key)

    # ==================== Hash Commands ====================

    def hset(self, key, field, value):
        return self.execute('HSET', key, field, value)

    def hget(self, key, field):
        return self.execute('HGET', key, field)

    def hdel(self, key, *fields):
        return self.execute('HDEL', key, *fields)

    def hgetall(self, key):
        return self.execute('HGETALL', key)

    def hkeys(self, key):
        return self.execute('HKEYS', key)

    def hvals(self, key):
        return self.execute('HVALS', key)

    def hlen(self, key):
        return self.execute('HLEN', key)

    def hexists(self, key, field):
        return self.execute('HEXISTS', key, field)

    def hmset(self, key, *args):
        return self.execute('HMSET', key, *args)

    def hmget(self, key, *fields):
        return self.execute('HMGET', key, *fields)

    def hincrby(self, key, field, amount):
        return self.execute('HINCRBY', key, field, amount)

    # ==================== Sorted Set Commands ====================

    def zadd(self, key, *args):
        return self.execute('ZADD', key, *args)

    def zrem(self, key, *members):
        return self.execute('ZREM', key, *members)

    def zrange(self, key, start, stop, withscores=False):
        args = ['ZRANGE', key, start, stop]
        if withscores:
            args.append('WITHSCORES')
        return self.execute(*args)

    def zrevrange(self, key, start, stop, withscores=False):
        args = ['ZREVRANGE', key, start, stop]
        if withscores:
            args.append('WITHSCORES')
        return self.execute(*args)

    def zscore(self, key, member):
        return self.execute('ZSCORE', key, member)

    def zrank(self, key, member):
        return self.execute('ZRANK', key, member)

    def zcard(self, key):
        return self.execute('ZCARD', key)

    def zcount(self, key, min_score, max_score):
        return self.execute('ZCOUNT', key, min_score, max_score)

    def zincrby(self, key, amount, member):
        return self.execute('ZINCRBY', key, amount, member)

    # ==================== Pub/Sub Commands ====================

    def subscribe(self, *channels):
        return self.execute('SUBSCRIBE', *channels)

    def unsubscribe(self, *channels):
        return self.execute('UNSUBSCRIBE', *channels)

    def publish(self, channel, message):
        return self.execute('PUBLISH', channel, message)

    # ==================== Server Commands ====================

    def ping(self, message=None):
        if message:
            return self.execute('PING', message)
        return self.execute('PING')

    def echo(self, message):
        return self.execute('ECHO', message)

    def info(self):
        return self.execute('INFO')

    def dbsize(self):
        return self.execute('DBSIZE')

    def save(self):
        return self.execute('SAVE')

    def bgsave(self):
        return self.execute('BGSAVE')
