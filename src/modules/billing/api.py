"""Billing API endpoints — Stripe webhook handling and subscription management.

Provides endpoints for Stripe webhook event processing, subscription lifecycle
management, plan browsing, invoice retrieval, and license management.
"""

from fastapi import APIRouter, Depends, Request

router = APIRouter(prefix="/billing", tags=["billing"])


@router.post("/stripe/webhook")
async def stripe_webhook(request: Request):
    """Handle incoming Stripe webhook events.

    TODO: Verify webhook signature, parse event, dispatch to appropriate handler
          (payment_intent.succeeded, invoice.paid, subscription.updated, etc.).
    """
    # TODO: Implement Stripe webhook handling
    ...


@router.get("/plans")
async def list_plans():
    """List available subscription plans.

    TODO: Return active plans with pricing, features, and limits.
    """
    # TODO: Implement plan listing
    ...


@router.post("/subscriptions")
async def create_subscription():
    """Create a new subscription for an organization or individual.

    TODO: Validate plan, create Stripe subscription, store local record.
    """
    # TODO: Implement subscription creation
    ...


@router.get("/subscriptions/{subscription_id}")
async def get_subscription(subscription_id: str):
    """Get details of a subscription.

    TODO: Return plan, status, billing period, usage, next invoice date.
    """
    # TODO: Implement subscription retrieval
    ...


@router.post("/subscriptions/{subscription_id}/cancel")
async def cancel_subscription(subscription_id: str):
    """Cancel a subscription (at period end or immediately).

    TODO: Cancel on Stripe, update local record, handle proration.
    """
    # TODO: Implement subscription cancellation
    ...


@router.put("/subscriptions/{subscription_id}/change-plan")
async def change_plan(subscription_id: str):
    """Change the plan for an existing subscription (upgrade/downgrade).

    TODO: Compute proration, update Stripe subscription, update local record.
    """
    # TODO: Implement plan change
    ...


@router.get("/invoices")
async def list_invoices():
    """List invoices for the current organization.

    TODO: Fetch from Stripe and/or local records, paginate.
    """
    # TODO: Implement invoice listing
    ...


@router.get("/usage")
async def get_usage():
    """Get current usage metrics against subscription limits.

    TODO: Return active users, storage used, API calls, etc.
    """
    # TODO: Implement usage retrieval
    ...
