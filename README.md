# Redis from Scratch in Python

A lightweight Redis-compatible server implementation built from scratch in Python using gevent for async I/O.

## Features

- **RESP Protocol** - Full Redis Serialization Protocol support
- **Data Structures** - Strings, Lists, Sets, Hashes, Sorted Sets
- **TTL/Expiration** - Key expiration with background cleanup
- **Pub/Sub** - Publish/Subscribe messaging
- **Persistence** - RDB snapshots and AOF logging
- **Concurrent** - Handles multiple clients with gevent greenlets

## Installation

```bash
# Clone the repository
git clone https://github.com/turonbek-kuzibaev/redis-from-scratch-in-python.git
cd redis_from_scratch_in_python

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install gevent
```

## Usage

### Starting the Server

```bash
python main.py
```

**Options:**
| Flag | Default | Description |
|------|---------|-------------|
| `--host` | 127.0.0.1 | Host to bind to |
| `--port` | 31337 | Port to listen on |
| `--max-clients` | 64 | Maximum concurrent clients |
| `--debug` | False | Enable debug logging |

**Example:**
```bash
python main.py --host 0.0.0.0 --port 6379 --debug
```

### Using the Client

```python
from client import Client

# Connect to server
client = Client(host='127.0.0.1', port=31337)

# String operations
client.set('name', 'Alice')
client.get('name')  # b'Alice'

# With expiration
client.setex('session', 3600, 'token123')
client.ttl('session')  # 3600

# Lists
client.rpush('queue', 'task1', 'task2', 'task3')
client.lpop('queue')  # b'task1'
client.lrange('queue', 0, -1)  # [b'task2', b'task3']

# Sets
client.sadd('tags', 'python', 'redis', 'database')
client.smembers('tags')  # [b'python', b'redis', b'database']

# Hashes
client.hset('user:1', 'name', 'Bob')
client.hset('user:1', 'email', 'bob@example.com')
client.hgetall('user:1')  # [b'name', b'Bob', b'email', b'bob@example.com']

# Sorted Sets
client.zadd('leaderboard', 100, 'player1', 200, 'player2')
client.zrange('leaderboard', 0, -1, withscores=True)

# Pub/Sub
client.publish('news', 'Hello World!')

# Close connection
client.close()
```

## Supported Commands

### String Commands
| Command | Description |
|---------|-------------|
| `GET key` | Get value by key |
| `SET key value [EX seconds] [PX ms]` | Set value with optional expiration |
| `SETEX key seconds value` | Set with expiration in seconds |
| `SETNX key value` | Set if not exists |
| `MGET key [key ...]` | Get multiple values |
| `MSET key value [key value ...]` | Set multiple values |
| `INCR key` | Increment by 1 |
| `DECR key` | Decrement by 1 |
| `INCRBY key amount` | Increment by amount |
| `DECRBY key amount` | Decrement by amount |
| `APPEND key value` | Append to string |
| `STRLEN key` | Get string length |

### Key Commands
| Command | Description |
|---------|-------------|
| `DEL key [key ...]` | Delete keys |
| `EXISTS key [key ...]` | Check if keys exist |
| `KEYS pattern` | Find keys matching pattern |
| `TYPE key` | Get key type |
| `RENAME key newkey` | Rename key |
| `EXPIRE key seconds` | Set expiration in seconds |
| `EXPIREAT key timestamp` | Set expiration as Unix timestamp |
| `PEXPIRE key ms` | Set expiration in milliseconds |
| `TTL key` | Get TTL in seconds |
| `PTTL key` | Get TTL in milliseconds |
| `PERSIST key` | Remove expiration |
| `FLUSHDB` | Delete all keys |

### List Commands
| Command | Description |
|---------|-------------|
| `LPUSH key value [value ...]` | Push to head |
| `RPUSH key value [value ...]` | Push to tail |
| `LPOP key` | Pop from head |
| `RPOP key` | Pop from tail |
| `LRANGE key start stop` | Get range of elements |
| `LLEN key` | Get list length |
| `LINDEX key index` | Get element by index |
| `LSET key index value` | Set element by index |
| `LREM key count value` | Remove elements |

### Set Commands
| Command | Description |
|---------|-------------|
| `SADD key member [member ...]` | Add members |
| `SREM key member [member ...]` | Remove members |
| `SMEMBERS key` | Get all members |
| `SISMEMBER key member` | Check membership |
| `SCARD key` | Get set size |
| `SUNION key [key ...]` | Union of sets |
| `SINTER key [key ...]` | Intersection of sets |
| `SDIFF key [key ...]` | Difference of sets |
| `SPOP key` | Remove random member |

### Hash Commands
| Command | Description |
|---------|-------------|
| `HSET key field value` | Set field |
| `HGET key field` | Get field value |
| `HDEL key field [field ...]` | Delete fields |
| `HGETALL key` | Get all fields and values |
| `HKEYS key` | Get all field names |
| `HVALS key` | Get all values |
| `HLEN key` | Get number of fields |
| `HEXISTS key field` | Check field exists |
| `HMSET key field value [field value ...]` | Set multiple fields |
| `HMGET key field [field ...]` | Get multiple fields |
| `HINCRBY key field amount` | Increment field |

### Sorted Set Commands
| Command | Description |
|---------|-------------|
| `ZADD key score member [score member ...]` | Add members with scores |
| `ZREM key member [member ...]` | Remove members |
| `ZRANGE key start stop [WITHSCORES]` | Get range by rank |
| `ZREVRANGE key start stop [WITHSCORES]` | Get range by rank (reversed) |
| `ZSCORE key member` | Get member score |
| `ZRANK key member` | Get member rank |
| `ZCARD key` | Get set size |
| `ZCOUNT key min max` | Count members in score range |
| `ZINCRBY key amount member` | Increment member score |

### Pub/Sub Commands
| Command | Description |
|---------|-------------|
| `SUBSCRIBE channel [channel ...]` | Subscribe to channels |
| `UNSUBSCRIBE [channel ...]` | Unsubscribe from channels |
| `PUBLISH channel message` | Publish message to channel |

### Server Commands
| Command | Description |
|---------|-------------|
| `PING [message]` | Test connection |
| `ECHO message` | Echo message |
| `INFO` | Get server information |
| `DBSIZE` | Get number of keys |
| `SAVE` | Synchronous RDB save |
| `BGSAVE` | Background RDB save |

## Project Structure

```
redis_from_scratch_in_python/
├── main.py              # Entry point with CLI
├── server.py            # Server (connections, routing)
├── client.py            # Client implementation
├── protocol.py          # RESP protocol handler
├── persistence.py       # AOF and RDB persistence
├── data_structures.py   # Custom data structures
├── exceptions.py        # Exception classes
└── commands/
    ├── __init__.py
    ├── base.py          # Base command class
    ├── strings.py       # String commands
    ├── keys.py          # Key management commands
    ├── lists.py         # List commands
    ├── sets.py          # Set commands
    ├── hashes.py        # Hash commands
    ├── sorted_sets.py   # Sorted set commands
    ├── pubsub.py        # Pub/Sub commands
    └── server.py        # Server commands
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                        Client                           │
└─────────────────────────┬───────────────────────────────┘
                          │ RESP Protocol
┌─────────────────────────▼───────────────────────────────┐
│                   ProtocolHandler                       │
│              (Encode/Decode RESP messages)              │
└─────────────────────────┬───────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────┐
│                       Server                            │
│         (Connection handling, Command routing)          │
└─────────────────────────┬───────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────┐
│                  Command Handlers                       │
│   ┌─────────┬─────────┬─────────┬─────────┬─────────┐  │
│   │ Strings │  Lists  │  Sets   │ Hashes  │ ZSets   │  │
│   └─────────┴─────────┴─────────┴─────────┴─────────┘  │
└─────────────────────────┬───────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────┐
│                    Data Stores                          │
│   ┌─────────────────────────────────────────────────┐  │
│   │  _kv  │  _lists  │  _sets  │  _hashes  │  _zsets │  │
│   └─────────────────────────────────────────────────┘  │
└─────────────────────────┬───────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────┐
│                 PersistenceManager                      │
│              (AOF logging, RDB snapshots)               │
└─────────────────────────────────────────────────────────┘
```

## Persistence

### RDB Snapshots
- Automatic snapshots every 5 minutes
- Manual save with `SAVE` or `BGSAVE`
- Stored in `redis.rdb`

### AOF (Append-Only File)
- Every write command logged to `redis.aof`
- Commands stored as JSON for readability
- Flushed after each write

## License

MIT License
