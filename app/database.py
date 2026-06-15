"""
Database configuration and session management module.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Read the connection string from environment variables (set in docker-compose)
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://gdpr_user:supersecret_gdpr_pass@db:5432/gdpr_consent_db",  # fallback default
)

engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Pylint wants constants to be UPPER_CASE, but SessionLocal is a class factory.
# We disable the warning to keep standard SQLAlchemy naming conventions.
SessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)  # pylint: disable=invalid-name

Base = declarative_base()


def get_db():
    """
    Dependency that provides a database session and closes it after the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
