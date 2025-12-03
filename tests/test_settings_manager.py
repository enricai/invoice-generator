"""
Tests for Settings Manager Module

Tests CRUD operations for digest settings.
"""

import pytest
from datetime import time
from digest import settings_manager
from digest.database import init_db, Base, engine


@pytest.fixture(scope="function")
def clean_db():
    """Create a clean database for each test."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_settings(clean_db):
    """Test creating new digest settings."""
    settings = settings_manager.create_settings(
        user_id="test_user",
        interval="daily",
        send_time=time(9, 0),
        timezone="America/New_York",
        recipient_email="test@example.com",
    )

    assert settings is not None
    assert settings.user_id == "test_user"
    assert settings.interval == "daily"
    assert settings.enabled is True


def test_get_settings(clean_db):
    """Test retrieving digest settings."""
    # Create settings first
    settings_manager.create_settings(
        user_id="test_user",
        interval="weekly",
        send_time=time(10, 30),
        timezone="UTC",
        recipient_email="test@example.com",
    )

    # Retrieve settings
    settings = settings_manager.get_settings("test_user")
    assert settings is not None
    assert settings.interval == "weekly"


def test_update_settings(clean_db):
    """Test updating digest settings."""
    # Create initial settings
    settings_manager.create_settings(
        user_id="test_user",
        interval="daily",
        send_time=time(9, 0),
        timezone="UTC",
        recipient_email="test@example.com",
    )

    # Update settings
    success = settings_manager.update_settings(
        user_id="test_user",
        interval="monthly",
        enabled=False,
    )

    assert success is True

    # Verify update
    settings = settings_manager.get_settings("test_user")
    assert settings.interval == "monthly"
    assert settings.enabled is False


def test_delete_settings(clean_db):
    """Test deleting digest settings."""
    # Create settings
    settings_manager.create_settings(
        user_id="test_user",
        interval="daily",
        send_time=time(9, 0),
        timezone="UTC",
        recipient_email="test@example.com",
    )

    # Delete settings
    success = settings_manager.delete_settings("test_user")
    assert success is True

    # Verify deletion
    settings = settings_manager.get_settings("test_user")
    assert settings is None
