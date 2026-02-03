from commands.base import BaseCommands


class PubSubCommands(BaseCommands):
    """Pub/Sub command handlers."""

    def get_commands(self):
        return {
            'SUBSCRIBE': self.subscribe,
            'UNSUBSCRIBE': self.unsubscribe,
            'PUBLISH': self.publish,
        }

    def subscribe(self, socket_file, subscribed_channels, *channels):
        with self.server._sub_lock:
            for channel in channels:
                if channel not in self.server._subscribers:
                    self.server._subscribers[channel] = set()
                self.server._subscribers[channel].add(socket_file)
                subscribed_channels.add(channel)
                self.server._protocol.write_response(
                    socket_file,
                    [b'subscribe', channel, len(subscribed_channels)]
                )
        return None

    def unsubscribe(self, socket_file, subscribed_channels, *channels):
        with self.server._sub_lock:
            if not channels:
                channels = list(subscribed_channels)
            for channel in channels:
                if channel in self.server._subscribers:
                    self.server._subscribers[channel].discard(socket_file)
                subscribed_channels.discard(channel)
                self.server._protocol.write_response(
                    socket_file,
                    [b'unsubscribe', channel, len(subscribed_channels)]
                )
        return None

    def publish(self, channel, message):
        with self.server._sub_lock:
            if channel not in self.server._subscribers:
                return 0
            count = 0
            for socket_file in list(self.server._subscribers[channel]):
                try:
                    self.server._protocol.write_response(
                        socket_file,
                        [b'message', channel, message]
                    )
                    count += 1
                except:
                    self.server._subscribers[channel].discard(socket_file)
            return count
