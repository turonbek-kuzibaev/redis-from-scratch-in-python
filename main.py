"""
Redis from Scratch - A Python implementation of Redis.

Usage:
    python main.py [--host HOST] [--port PORT]
"""
import argparse
import logging

from gevent import monkey

# Patch standard library for async I/O
monkey.patch_all()

from server import Server
from client import Client

logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description='Redis from Scratch Server')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', type=int, default=31337, help='Port to listen on')
    parser.add_argument('--max-clients', type=int, default=64, help='Max concurrent clients')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')
    args = parser.parse_args()

    # Setup logging
    log_level = logging.DEBUG if args.debug else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    logger.info('Starting Redis server on %s:%d', args.host, args.port)

    server = Server(
        host=args.host,
        port=args.port,
        max_clients=args.max_clients
    )
    server.run()


if __name__ == '__main__':
    main()
