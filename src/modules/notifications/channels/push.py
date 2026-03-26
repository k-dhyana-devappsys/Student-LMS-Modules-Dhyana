"""Push notification channel — sends push notifications via FCM/APNS.

Handles push notification delivery to mobile and web clients through
Firebase Cloud Messaging or Apple Push Notification Service.
"""


class PushChannel:
    """Sends push notifications to mobile and web clients.

    TODO: Inject FCM/APNS client, device token repository.
    """

    def __init__(self) -> None:
        # TODO: Accept push notification service client
        ...

    async def send(self, user_id: str, title: str, body: str, data: dict | None = None) -> bool:
        """Send a push notification to all registered devices for a user.

        TODO: Look up device tokens, send to each, handle token invalidation.

        Args:
            user_id: The recipient user ID.
            title: The notification title.
            body: The notification body text.
            data: Optional payload data for the client app.

        Returns:
            bool: True if sent to at least one device.
        """
        # TODO: Implement push notification sending
        ...

    async def register_device(self, user_id: str, device_token: str, platform: str) -> None:
        """Register a device token for push notifications.

        TODO: Store token with platform info, dedup existing tokens.

        Args:
            user_id: The user to associate the device with.
            device_token: The FCM/APNS device token.
            platform: 'ios', 'android', or 'web'.
        """
        # TODO: Implement device registration
        ...
