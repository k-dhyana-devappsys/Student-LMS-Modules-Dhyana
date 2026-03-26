"""Stripe API wrapper — encapsulates all Stripe API interactions.

Provides a typed interface over the Stripe Python SDK for subscription management,
customer operations, webhook verification, and invoice handling.
"""


class StripeClient:
    """Wrapper around the Stripe Python SDK.

    Centralizes Stripe API interactions to keep billing service logic
    decoupled from SDK specifics. Handles API key management and error mapping.

    TODO: Inject Stripe API key from settings, configure SDK version.
    """

    def __init__(self) -> None:
        # TODO: Initialize stripe SDK with API key from settings
        # import stripe
        # stripe.api_key = settings.STRIPE_SECRET_KEY
        ...

    async def create_customer(self, email: str, name: str, metadata: dict | None = None) -> dict:
        """Create a Stripe customer.

        TODO: Call stripe.Customer.create(), return customer object.

        Args:
            email: Customer email address.
            name: Customer/organization name.
            metadata: Optional metadata to attach.

        Returns:
            dict: Stripe customer object.
        """
        # TODO: Implement customer creation
        ...

    async def create_subscription(self, customer_id: str, price_id: str, trial_days: int = 0) -> dict:
        """Create a Stripe subscription.

        TODO: Call stripe.Subscription.create(), handle trial period.

        Args:
            customer_id: Stripe customer ID.
            price_id: Stripe price ID for the plan.
            trial_days: Number of trial days (0 for no trial).

        Returns:
            dict: Stripe subscription object.
        """
        # TODO: Implement subscription creation
        ...

    async def cancel_subscription(self, subscription_id: str, at_period_end: bool = True) -> dict:
        """Cancel a Stripe subscription.

        TODO: Call stripe.Subscription.modify() or .delete() based on timing.

        Args:
            subscription_id: Stripe subscription ID.
            at_period_end: If True, cancel at end of billing period.

        Returns:
            dict: Updated Stripe subscription object.
        """
        # TODO: Implement subscription cancellation
        ...

    async def update_subscription(self, subscription_id: str, new_price_id: str) -> dict:
        """Update a subscription to a new plan/price.

        TODO: Call stripe.Subscription.modify(), handle proration.

        Args:
            subscription_id: Stripe subscription ID.
            new_price_id: New Stripe price ID.

        Returns:
            dict: Updated Stripe subscription object.
        """
        # TODO: Implement subscription update
        ...

    def verify_webhook_signature(self, payload: bytes, sig_header: str, webhook_secret: str) -> dict:
        """Verify a Stripe webhook signature and parse the event.

        TODO: Call stripe.Webhook.construct_event(), raise on invalid signature.

        Args:
            payload: Raw request body bytes.
            sig_header: The Stripe-Signature header value.
            webhook_secret: The webhook endpoint signing secret.

        Returns:
            dict: Verified Stripe event object.
        """
        # TODO: Implement webhook verification
        ...

    async def list_invoices(self, customer_id: str, limit: int = 10) -> list:
        """List invoices for a customer.

        TODO: Call stripe.Invoice.list(), paginate.

        Args:
            customer_id: Stripe customer ID.
            limit: Maximum invoices to return.

        Returns:
            list: Stripe invoice objects.
        """
        # TODO: Implement invoice listing
        ...
