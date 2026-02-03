from gevent import spawn, sleep
from gevent.pool import Pool
from gevent.server import StreamServer
from gevent.lock import RLock

import time
import logging

from protocol import ProtocolHandler
from persistence import PersistenceManager
from exceptions import CommandError, Disconnect, Error
from commands.strings import StringCommands
from commands.keys import KeyCommands
from commands.lists import ListCommands
from commands.sets import SetCommands
from commands.hashes import HashCommands
from commands.sorted_sets import SortedSetCommands
from commands.pubsub import PubSubCommands
from commands.server import ServerCommands

logger = logging.getLogger(__name__)


class Server:
    """Redis-compatible server implementation."""

    def __init__(self, host='127.0.0.1', port=31337, max_clients=64,
                 aof_file='redis.aof', rdb_file='redis.rdb'):
        self._pool = Pool(max_clients)
        self._server = StreamServer(
            (host, port),
            self.connection_handler,
            spawn=self._pool)

        self._protocol = ProtocolHandler()
        self._lock = RLock()

        # Data stores
        self._kv = {}  # key -> value (strings)
        self._expires = {}  # key -> expiration timestamp
        self._lists = {}  # key -> list
        self._sets = {}  # key -> set
        self._hashes = {}  # key -> dict
        self._sorted_sets = {}  # key -> SortedSet

        # Pub/Sub
        self._subscribers = {}  # channel -> set of socket_files
        self._sub_lock = RLock()

        # Persistence
        self._persistence = PersistenceManager(aof_file, rdb_file)

        # Initialize command handlers
        self._command_handlers = [
            StringCommands(self),
            KeyCommands(self),
            ListCommands(self),
            SetCommands(self),
            HashCommands(self),
            SortedSetCommands(self),
            PubSubCommands(self),
            ServerCommands(self),
        ]

        # Build command registry
        self._commands = {}
        for handler in self._command_handlers:
            self._commands.update(handler.get_commands())

        # Load data from RDB if exists
        self._load_rdb()

        # Open AOF for appending
        self._persistence.open_aof()

        # Start background tasks
        spawn(self._expiry_loop)
        spawn(self._rdb_save_loop)

    def _load_rdb(self):
        """Load data from RDB snapshot."""
        data = self._persistence.load_rdb()
        if data:
            self._kv = data.get('kv', {})
            self._expires = data.get('expires', {})
            self._lists = data.get('lists', {})
            self._sets = data.get('sets', {})
            self._hashes = data.get('hashes', {})
            self._sorted_sets = data.get('sorted_sets', {})

    def _save_rdb(self):
        """Save data to RDB snapshot."""
        data = {
            'kv': self._kv,
            'expires': self._expires,
            'lists': self._lists,
            'sets': self._sets,
            'hashes': self._hashes,
            'sorted_sets': self._sorted_sets,
        }
        self._persistence.save_rdb(data)

    def _expiry_loop(self):
        """Background loop to expire keys."""
        while True:
            sleep(0.1)
            now = time.time()
            with self._lock:
                expired = [k for k, exp in self._expires.items() if exp <= now]
                for key in expired:
                    self._delete_key(key)

    def _rdb_save_loop(self):
        """Background loop to periodically save RDB snapshots."""
        while True:
            sleep(300)  # Save every 5 minutes
            with self._lock:
                self._save_rdb()

    def _delete_key(self, key):
        """Delete a key from all data structures."""
        self._kv.pop(key, None)
        self._expires.pop(key, None)
        self._lists.pop(key, None)
        self._sets.pop(key, None)
        self._hashes.pop(key, None)
        self._sorted_sets.pop(key, None)

    def connection_handler(self, conn, address):
        """Handle a client connection."""
        logger.info('Connection received: %s:%s' % address)
        socket_file = conn.makefile('rwb')
        subscribed_channels = set()

        while True:
            try:
                data = self._protocol.handle_request(socket_file)
            except Disconnect:
                logger.info('Client went away: %s:%s' % address)
                break

            try:
                resp = self.get_response(data, socket_file, subscribed_channels)
            except CommandError as exc:
                logger.exception('Command error')
                resp = Error(exc.args[0])

            if resp is not None:
                self._protocol.write_response(socket_file, resp)

        # Cleanup subscriptions
        with self._sub_lock:
            for channel in subscribed_channels:
                if channel in self._subscribers:
                    self._subscribers[channel].discard(socket_file)

    def run(self):
        """Start the server."""
        self._server.serve_forever()

    def get_response(self, data, socket_file=None, subscribed_channels=None):
        """Process a command and return the response."""
        if not isinstance(data, list):
            try:
                data = data.split()
            except:
                raise CommandError('Request must be list or simple string.')

        if not data:
            raise CommandError('Missing command')

        command = data[0]
        if isinstance(command, bytes):
            command = command.decode()
        command = command.upper()

        if command not in self._commands:
            raise CommandError('Unrecognized command: %s' % command)

        logger.debug('Received %s', command)

        # Handle pub/sub commands specially
        if command == 'SUBSCRIBE':
            return self._commands[command](socket_file, subscribed_channels, *data[1:])
        elif command == 'UNSUBSCRIBE':
            return self._commands[command](socket_file, subscribed_channels, *data[1:])

        return self._commands[command](*data[1:])
