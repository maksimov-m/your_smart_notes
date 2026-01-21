from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.adapters.postgres.postgres_db import PostgresDB
from app.core.entities.user import Limits, User
from app.core.repositories.user_repository import UserRepository


class PostgresUserAdapter(UserRepository):
    """PostgreSQL implementation of UserRepository."""

    def __init__(self, db: PostgresDB):
        self.db = db

    def save_user(self, telegram_id: int, username: str = None) -> bool:
        """
        Save a user to the database.
        Returns True if user is new, False if already exists.
        """
        with self.db.engine.connect() as conn:
            try:
                # Try to insert new user
                query = text(
                    """
                    INSERT INTO users (telegram_id, username)
                    VALUES (:telegram_id, :username)
                """
                )
                conn.execute(query, {"telegram_id": telegram_id, "username": username})
                conn.commit()

                # Insert user limits
                query = text(
                    """
                    INSERT INTO user_limits (telegram_id, date_limit, tts_limit, stt_limit, create_summarization_limit, create_survey_limit, create_recomendation_limit)
                    VALUES (:telegram_id, CURRENT_DATE, 5, 5, 5, 5, 5)
                """
                )
                conn.execute(query, {"telegram_id": telegram_id})
                conn.commit()

                return True  # New user created
            except IntegrityError:
                conn.rollback()
                # User already exists, check if they have limits
                check_limits_query = text(
                    """
                    SELECT telegram_id FROM user_limits WHERE telegram_id = :telegram_id
                """
                )
                limits_result = conn.execute(
                    check_limits_query, {"telegram_id": telegram_id}
                )
                if not limits_result.fetchone():
                    # Create limits for existing user
                    create_limits_query = text(
                        """
                        INSERT INTO user_limits (telegram_id, date_limit, tts_limit, stt_limit, create_summarization_limit, create_survey_limit, create_recomendation_limit)
                        VALUES (:telegram_id, CURRENT_DATE, 5, 5, 5, 5, 5)
                    """
                    )
                    conn.execute(create_limits_query, {"telegram_id": telegram_id})
                    conn.commit()
                return False  # User already exists

    def get_user_by_telegram_id(self, telegram_id: int) -> User:
        """Get user by telegram ID."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                SELECT id, telegram_id, username
                FROM users
                WHERE telegram_id = :telegram_id
            """
            )
            result = conn.execute(query, {"telegram_id": telegram_id})
            row = result.fetchone()

            if row:
                # Get user limits
                limits_query = text(
                    """
                    SELECT tts_limit, stt_limit, create_summarization_limit, create_survey_limit, create_recomendation_limit
                    FROM user_limits
                    WHERE telegram_id = :telegram_id
                """
                )
                limits_result = conn.execute(limits_query, {"telegram_id": telegram_id})
                limits_row = limits_result.fetchone()

                if limits_row:
                    return User(
                        user_id=row[0],
                        notes=[],  # Will be loaded separately if needed
                        tts_limit=limits_row[0],
                        stt_limit=limits_row[1],
                        create_summarization_limit=limits_row[2],
                        create_survey_limit=limits_row[3],
                        create_recomendation_limit=limits_row[4],
                    )

            return None

    def get_user_id_by_telegram_id(self, telegram_id: int) -> int:
        """Get internal user ID by telegram ID."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                SELECT id FROM users WHERE telegram_id = :telegram_id
            """
            )
            result = conn.execute(query, {"telegram_id": telegram_id})
            row = result.fetchone()
            return row[0] if row else None

    def get_user_by_id(self, user_id: int) -> User:
        """Get user by internal user ID."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                SELECT id, telegram_id, username
                FROM users
                WHERE id = :user_id
            """
            )
            result = conn.execute(query, {"user_id": user_id})
            row = result.fetchone()

            if row:
                # Get user limits
                limits_query = text(
                    """
                    SELECT tts_limit, stt_limit, create_summarization_limit, create_survey_limit, create_recomendation_limit
                    FROM user_limits
                    WHERE telegram_id = :telegram_id
                """
                )
                limits_result = conn.execute(limits_query, {"telegram_id": row[1]})
                limits_row = limits_result.fetchone()

                if limits_row:
                    return User(
                        user_id=row[0],
                        notes=[],  # Will be loaded separately if needed
                        tts_limit=limits_row[0],
                        stt_limit=limits_row[1],
                        create_summarization_limit=limits_row[2],
                        create_survey_limit=limits_row[3],
                        create_recomendation_limit=limits_row[4],
                    )

            return None

    def get_user_limits(self, user: User, limit_type: Limits) -> int:
        """Get user limit for specific type."""
        # Use string values for comparison to avoid enum identity issues
        limit_value = (
            limit_type.value if hasattr(limit_type, "value") else str(limit_type)
        )

        if limit_value == Limits.TTS_LIMIT.value:
            column_name = "tts_limit"
        elif limit_value == Limits.STT_LIMIT.value:
            column_name = "stt_limit"
        elif limit_value == Limits.SUMMARIZATION_LIMIT.value:
            column_name = "create_summarization_limit"
        elif limit_value == Limits.CREATE_SURVEY_LIMIT.value:
            column_name = "create_survey_limit"
        elif limit_value == Limits.CREATE_RECOMENDATION_LIMIT.value:
            column_name = "create_recomendation_limit"
        else:
            return 0

        with self.db.engine.connect() as conn:
            query = text(
                f"""
                SELECT {column_name}
                FROM user_limits
                WHERE telegram_id = (
                    SELECT telegram_id FROM users WHERE id = :user_id
                )
            """
            )
            result = conn.execute(query, {"user_id": user.user_id})
            row = result.fetchone()
            return row[0] if row else 0

    def update_limit(self, telegram_id: int, limit_type: Limits) -> tuple:
        """
        Update user limit (decrement by 1).
        Returns (result: bool, info: str)
        """
        # Use string values for comparison to avoid enum identity issues
        limit_value = (
            limit_type.value if hasattr(limit_type, "value") else str(limit_type)
        )

        if limit_value == Limits.TTS_LIMIT.value:
            column_name = "tts_limit"
        elif limit_value == Limits.STT_LIMIT.value:
            column_name = "stt_limit"
        elif limit_value == Limits.SUMMARIZATION_LIMIT.value:
            column_name = "create_summarization_limit"
        elif limit_value == Limits.CREATE_SURVEY_LIMIT.value:
            column_name = "create_survey_limit"
        elif limit_value == Limits.CREATE_RECOMENDATION_LIMIT.value:
            column_name = "create_recomendation_limit"
        else:
            return False, f"invalid limit type: {limit_type}"

        try:
            with self.db.engine.connect() as conn:
                # Check if user has limits record
                check_query = text(
                    """
                    SELECT telegram_id FROM user_limits WHERE telegram_id = :telegram_id
                """
                )
                result = conn.execute(check_query, {"telegram_id": telegram_id})
                row = result.fetchone()

                # If user doesn't have limits record, create one
                if not row:
                    create_limits_query = text(
                        """
                        INSERT INTO user_limits (telegram_id, date_limit, tts_limit, stt_limit, create_summarization_limit, create_survey_limit, create_recomendation_limit)
                        VALUES (:telegram_id, CURRENT_DATE, 5, 5, 5, 5, 5)
                    """
                    )
                    conn.execute(create_limits_query, {"telegram_id": telegram_id})
                    conn.commit()

                # Check current limit
                check_limit_query = text(
                    f"""
                    SELECT {column_name}
                    FROM user_limits
                    WHERE telegram_id = :telegram_id
                """
                )
                result = conn.execute(check_limit_query, {"telegram_id": telegram_id})
                row = result.fetchone()

                if not row:
                    return False, f"failed to get limits record for user {telegram_id}"

                current_limit = row[0]
                if current_limit <= 0:
                    return False, "end limit"

                # Decrement limit
                update_query = text(
                    f"""
                    UPDATE user_limits
                    SET {column_name} = {column_name} - 1
                    WHERE telegram_id = :telegram_id
                """
                )
                conn.execute(update_query, {"telegram_id": telegram_id})
                conn.commit()

                return True, "success"
        except Exception as e:
            return False, f"connection error: {str(e)}"

    def reset_all_limits(self) -> bool:
        """
        Reset all user limits to 5 for all users.
        Returns True if successful, False if error occurred.
        """
        try:
            with self.db.engine.connect() as conn:
                query = text(
                    """
                    UPDATE user_limits
                    SET tts_limit = 5,
                        stt_limit = 5,
                        create_summarization_limit = 5,
                        create_survey_limit = 5,
                        create_recomendation_limit = 5
                """
                )
                conn.execute(query)
                conn.commit()
                return True
        except Exception as e:
            print(f"Error resetting limits: {e}")
            return False
