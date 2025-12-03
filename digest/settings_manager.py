"""
Settings Manager Module

Handles CRUD operations for digest settings.
Manages user preferences for digest scheduling and delivery.
"""

import logging
from datetime import time, datetime
from typing import Optional, Dict, Any

from digest.database import get_session, close_session
from digest.models import DigestSettings

logger = logging.getLogger(__name__)


def get_settings(user_id: str) -> Optional[DigestSettings]:
    """
    Get digest settings for a user.

    Args:
        user_id: User identifier

    Returns:
        DigestSettings object or None if not found
    """
    session = get_session()
    try:
        settings = session.query(DigestSettings).filter_by(user_id=user_id).first()
        return settings
    except Exception as e:
        logger.error(f"Error retrieving settings for user {user_id}: {e}")
        return None
    finally:
        close_session()


def create_settings(
    user_id: str,
    interval: str,
    send_time: time,
    timezone: str,
    recipient_email: str,
    enabled: bool = True,
    custom_interval_days: Optional[int] = None,
    day_of_week: Optional[int] = None,
    day_of_month: Optional[int] = None,
) -> Optional[DigestSettings]:
    """
    Create new digest settings for a user.

    Args:
        user_id: User identifier
        interval: Digest interval ('daily', 'weekly', 'monthly', 'custom')
        send_time: Time to send digest
        timezone: User timezone (e.g., 'America/New_York')
        recipient_email: Email address to send digests to
        enabled: Whether digest is enabled
        custom_interval_days: Days for custom interval
        day_of_week: Day of week for weekly digests (0-6)
        day_of_month: Day of month for monthly digests (1-31)

    Returns:
        DigestSettings object or None on error
    """
    session = get_session()
    try:
        # Check if settings already exist
        existing = session.query(DigestSettings).filter_by(user_id=user_id).first()
        if existing:
            logger.warning(f"Settings already exist for user {user_id}")
            return None

        # Create new settings
        settings = DigestSettings(
            user_id=user_id,
            enabled=enabled,
            interval=interval,
            custom_interval_days=custom_interval_days,
            send_time=send_time,
            timezone=timezone,
            day_of_week=day_of_week,
            day_of_month=day_of_month,
            recipient_email=recipient_email,
        )

        session.add(settings)
        session.commit()
        logger.info(f"Created digest settings for user {user_id}")
        return settings

    except Exception as e:
        session.rollback()
        logger.error(f"Error creating settings for user {user_id}: {e}")
        return None
    finally:
        close_session()


def update_settings(
    user_id: str,
    **kwargs
) -> bool:
    """
    Update digest settings for a user.

    Args:
        user_id: User identifier
        **kwargs: Settings to update (interval, send_time, etc.)

    Returns:
        bool: True if update successful, False otherwise
    """
    session = get_session()
    try:
        settings = session.query(DigestSettings).filter_by(user_id=user_id).first()

        if not settings:
            logger.warning(f"Settings not found for user {user_id}")
            return False

        # Update provided fields
        for key, value in kwargs.items():
            if hasattr(settings, key):
                setattr(settings, key, value)

        settings.updated_at = datetime.utcnow()
        session.commit()
        logger.info(f"Updated digest settings for user {user_id}")
        return True

    except Exception as e:
        session.rollback()
        logger.error(f"Error updating settings for user {user_id}: {e}")
        return False
    finally:
        close_session()


def delete_settings(user_id: str) -> bool:
    """
    Delete digest settings for a user.

    Args:
        user_id: User identifier

    Returns:
        bool: True if deletion successful, False otherwise
    """
    session = get_session()
    try:
        settings = session.query(DigestSettings).filter_by(user_id=user_id).first()

        if not settings:
            logger.warning(f"Settings not found for user {user_id}")
            return False

        session.delete(settings)
        session.commit()
        logger.info(f"Deleted digest settings for user {user_id}")
        return True

    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting settings for user {user_id}: {e}")
        return False
    finally:
        close_session()


def is_digest_enabled(user_id: str) -> bool:
    """
    Check if digest is enabled for a user.

    Args:
        user_id: User identifier

    Returns:
        bool: True if enabled, False otherwise
    """
    settings = get_settings(user_id)
    return settings.enabled if settings else False
