"""SMS notification channel — sends notifications via SMS (Twilio/AWS SNS).

Handles SMS delivery for critical notifications such as MFA codes,
enrollment confirmations, and deadline reminders.
"""


class SMSChannel:
    """Sends SMS notifications via a configured SMS provider.

    TODO: Inject SMS client (Twilio, AWS SNS), phone number repository.
    """

    def __init__(self) -> None:
        # TODO: Accept SMS provider client
        ...

    async def send(self, phone_number: str, message: str) -> bool:
        """Send an SMS message.

        TODO: Validate phone number format, send via provider, handle delivery status.

        Args:
            phone_number: The recipient's phone number (E.164 format).
            message: The SMS message text (max 160 chars for single segment).

        Returns:
            bool: True if sent successfully.
        """
        # TODO: Implement SMS sending
        ...

    async def send_to_user(self, user_id: str, message: str) -> bool:
        """Send an SMS to a user by looking up their phone number.

        TODO: Load user phone number, validate, send.

        Args:
            user_id: The recipient user ID.
            message: The SMS message text.

        Returns:
            bool: True if sent successfully.
        """
        # TODO: Implement user SMS sending
        ...
