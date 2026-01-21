from abc import ABC, abstractmethod

from app.core.entities.user import User, Limits


class UserRepository(ABC):
    """Repository interface for user operations."""

    @abstractmethod
    def save_user(self, telegram_id: int, username: str = None) -> bool:
        """Save a user. Returns True if new user, False if existing."""
        pass

    @abstractmethod
    def get_user_by_telegram_id(self, telegram_id: int) -> User:
        """Get user by telegram ID."""
        pass

    @abstractmethod
    def get_user_id_by_telegram_id(self, telegram_id: int) -> int:
        """Get internal user ID by telegram ID."""
        pass

    @abstractmethod
    def get_user_by_id(self, user_id: int) -> User:
        """Get user by internal user ID."""
        pass

    @abstractmethod
    def get_user_limits(self, user: User, limit_type: Limits) -> int:
        """Get user limit for specific type."""
        pass
