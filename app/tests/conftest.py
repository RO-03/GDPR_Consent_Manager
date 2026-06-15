import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import your app and database setup
from app.database import Base, get_db
from main import app
from security import create_access_token

# --- Database Setup ---

# Read the TEST database URL from the environment variable (set in the CI file)
# This will be: postgresql://test_user:test_password@localhost:5432/test_gdpr_consent_db
TEST_DATABASE_URL = os.getenv("DATABASE_URL")
if not TEST_DATABASE_URL:
    raise ValueError("DATABASE_URL for testing is not set.")

# This is the engine for our *test* database
TEST_ENGINE = create_engine(TEST_DATABASE_URL)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """
    This fixture creates all tables before tests run and
    drops them after. The database itself is created
    by the GitHub Actions service.
    """
    try:
        # Connect to the test db and create all tables
        Base.metadata.create_all(bind=TEST_ENGINE)

        yield  # This is where the tests will run

    finally:
        # After tests are done, drop all tables from the test database
        Base.metadata.drop_all(bind=TEST_ENGINE)


@pytest.fixture(scope="function")
def db(setup_database):
    """Provides a fresh database session for each test function."""
    connection = TEST_ENGINE.connect()
    transaction = connection.begin()
    session = TestSessionLocal(bind=connection)

    try:
        yield session  # Provide the session to the test
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture(scope="function")
def client(db):
    """Provides a TestClient that uses the test database."""

    # This is the magic: override the real 'get_db' with one that returns our test db session
    def override_get_db():
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # Clean up the override
    del app.dependency_overrides[get_db]


# --- Authentication Fixtures ---
# (These fixtures are perfect and require no changes)


@pytest.fixture(scope="session")
def admin_token() -> str:
    """Returns a valid token for the 'admin' user."""
    return create_access_token(data={"sub": "admin", "role": "Administrator"})


@pytest.fixture(scope="session")
def compliance_token() -> str:
    """Returns a valid token for the 'compliance' user."""
    return create_access_token(data={"sub": "compliance", "role": "Compliance Officer"})
