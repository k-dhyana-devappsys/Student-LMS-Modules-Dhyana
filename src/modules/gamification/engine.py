"""Gamification engine — event consumer that awards XP, achievements, and updates leaderboards.

Listens to domain events (lesson completed, badge earned, course completed, etc.)
and translates them into gamification rewards (XP transactions, achievement unlocks,
challenge progress, leaderboard updates).
"""


class GamificationEngine:
    """Event-driven gamification engine.

    Consumes domain events from the event bus and processes them into
    gamification rewards. Maintains XP ledger, evaluates achievement criteria,
    and triggers leaderboard refresh.

    TODO: Inject EventBus subscription, XP rules configuration, repository.
    """

    def __init__(self) -> None:
        # TODO: Accept event bus, rules config, and repository dependencies
        self.xp_rules = {}
        ...

    async def handle_event(self, event: dict) -> None:
        """Process a domain event and apply gamification rules.

        TODO: Look up XP rules for event type, award XP, check achievements.

        Args:
            event: The domain event to process.
        """
        # TODO: Implement event handling
        ...

    async def award_xp(self, user_id: str, amount: int, source_event: str, metadata: dict | None = None) -> None:
        """Award XP to a user and create a transaction record.

        TODO: Create XPTransaction, update user total, check level-up.

        Args:
            user_id: The user to award XP to.
            amount: XP amount to award.
            source_event: The event type that triggered the award.
            metadata: Optional metadata about the award source.
        """
        # TODO: Implement XP awarding
        ...

    async def check_achievements(self, user_id: str) -> list:
        """Evaluate achievement criteria for a user.

        TODO: Load unearned achievements, check criteria, unlock earned ones.

        Args:
            user_id: The user to evaluate.

        Returns:
            list: Newly unlocked achievements.
        """
        # TODO: Implement achievement checking
        ...

    async def update_challenge_progress(self, user_id: str, event: dict) -> None:
        """Update progress on active challenges for a user.

        TODO: Find user's active challenges, update progress counters.

        Args:
            user_id: The user whose challenges to update.
            event: The triggering domain event.
        """
        # TODO: Implement challenge progress update
        ...

    def compute_level(self, total_xp: int) -> int:
        """Compute user level from total XP using a leveling curve.

        TODO: Define leveling curve (linear, logarithmic, custom thresholds).

        Args:
            total_xp: The user's total XP.

        Returns:
            int: The computed level.
        """
        # TODO: Implement leveling curve
        ...
