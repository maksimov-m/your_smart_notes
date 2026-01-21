import os

from sqlalchemy import create_engine


class PostgresDB:
    """Database connection manager."""

    def __init__(self):
        self.engine = self.connect()

    @staticmethod
    def connect():
        """Create database connection."""
        database_url = os.environ.get(
            "DATABASE_URL", "postgresql://postgres:postgres123@postgres:5433/postgres"
        )
        return create_engine(database_url)
