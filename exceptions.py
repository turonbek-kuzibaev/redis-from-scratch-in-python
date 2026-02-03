from collections import namedtuple


class CommandError(Exception):
    """Raised when a command fails or is invalid."""
    pass


class Disconnect(Exception):
    """Raised when a client disconnects."""
    pass


# Error response type for RESP protocol
Error = namedtuple('Error', ('message',))
