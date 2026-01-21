from app.core.entities.user import Limits, User
from app.core.repositories.user_repository import UserRepository


class UserUseCases:
    """Use cases for user-related operations."""

    def __init__(self, repo: UserRepository):
        self.repo = repo

    def get_user_by_telegram_id(self, telegram_id: int) -> User:
        """Get user by telegram ID with all data loaded from DB."""
        return self.repo.get_user_by_telegram_id(telegram_id)

    def get_user_by_id(self, user_id: int) -> User:
        """Get user by internal user ID."""
        return self.repo.get_user_by_id(user_id)

    def get_user_limits(self, user: User, limit_type: Limits) -> int:
        """Get user limit for specific type."""
        return self.repo.get_user_limits(user, limit_type)
