"""
Scheduler Module

Manages APScheduler for scheduled digest execution.
Handles job scheduling, timezone-aware execution, and persistence.
"""

import logging
from datetime import datetime, time as dt_time
from zoneinfo import ZoneInfo
from typing import Optional
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from config.scheduler_config import SCHEDULER_CONFIG
from digest.database import init_db, get_session, close_session
from digest.models import DigestSettings, DigestDelivery
from digest import settings_manager, content_generator, email_sender

logger = logging.getLogger(__name__)

# Global scheduler instance
_scheduler: Optional[BackgroundScheduler] = None


def get_scheduler() -> BackgroundScheduler:
    """
    Get or create the global scheduler instance.

    Returns:
        BackgroundScheduler: The scheduler instance
    """
    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler(**SCHEDULER_CONFIG)
    return _scheduler


def initialize() -> bool:
    """
    Initialize the digest scheduler.

    This should be called once on application startup.
    Creates database tables, starts the scheduler, and loads all active jobs.

    Returns:
        bool: True if initialization successful
    """
    try:
        logger.info("Initializing digest scheduler...")

        # Initialize database
        init_db()
        logger.info("Database initialized")

        # Start scheduler
        scheduler = get_scheduler()
        if not scheduler.running:
            scheduler.start()
            logger.info("Scheduler started")

        # Load all active digest jobs
        load_all_jobs()

        logger.info("Digest scheduler initialization complete")
        return True

    except Exception as e:
        logger.error(f"Error initializing scheduler: {e}")
        return False


def shutdown():
    """
    Shutdown the scheduler gracefully.

    Should be called on application shutdown.
    """
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=True)
        logger.info("Scheduler shutdown complete")
        _scheduler = None


def execute_digest(user_id: str):
    """
    Execute digest generation and sending for a user.

    This is the main job function called by APScheduler.

    Args:
        user_id: User identifier
    """
    logger.info(f"Executing digest for user {user_id}")
    session = get_session()

    try:
        # Get user settings
        settings = settings_manager.get_settings(user_id)
        if not settings or not settings.enabled:
            logger.warning(f"Digest disabled or settings not found for user {user_id}")
            return

        # Calculate period dates
        period_start, period_end = content_generator.calculate_period_dates(
            settings.interval,
            settings.day_of_week,
            settings.day_of_month,
        )

        # Generate digest content
        digest_data = content_generator.generate_digest_content(
            user_id, period_start, period_end
        )

        # Create subject line
        subject = email_sender.create_digest_subject(period_start, period_end)

        # Send email with retry
        success, message_id, error = email_sender.send_digest_email_with_retry(
            settings.recipient_email,
            subject,
            digest_data,
        )

        # Record delivery
        delivery = DigestDelivery(
            user_id=user_id,
            sent_at=datetime.utcnow(),
            recipient_email=settings.recipient_email,
            period_start=period_start,
            period_end=period_end,
            status='sent' if success else 'failed',
            error_message=error,
            invoice_count=digest_data['summary']['total_count'],
            total_amount=digest_data['summary']['total_amount'],
            email_id=message_id,
        )
        session.add(delivery)
        session.commit()

        if success:
            logger.info(f"Successfully sent digest to {settings.recipient_email}")
        else:
            logger.error(f"Failed to send digest: {error}")

    except Exception as e:
        logger.error(f"Error executing digest for user {user_id}: {e}")
        session.rollback()

    finally:
        close_session()


def schedule_digest(user_id: str, settings: DigestSettings) -> bool:
    """
    Schedule or update a digest job for a user.

    Args:
        user_id: User identifier
        settings: DigestSettings object

    Returns:
        bool: True if scheduling successful
    """
    try:
        scheduler = get_scheduler()
        job_id = f"digest_{user_id}"

        # Remove existing job if any
        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)
            logger.info(f"Removed existing job for user {user_id}")

        # Don't schedule if disabled
        if not settings.enabled:
            logger.info(f"Digest disabled for user {user_id}, not scheduling")
            return True

        # Create cron trigger based on interval
        trigger = create_cron_trigger(settings)

        # Schedule the job
        scheduler.add_job(
            execute_digest,
            trigger=trigger,
            id=job_id,
            name=f"Digest for {user_id}",
            args=[user_id],
            replace_existing=True,
        )

        logger.info(f"Scheduled digest for user {user_id} with interval {settings.interval}")
        return True

    except Exception as e:
        logger.error(f"Error scheduling digest for user {user_id}: {e}")
        return False


def create_cron_trigger(settings: DigestSettings) -> CronTrigger:
    """
    Create a cron trigger based on digest settings.

    Args:
        settings: DigestSettings object

    Returns:
        CronTrigger: Configured trigger
    """
    tz = ZoneInfo(settings.timezone)
    hour = settings.send_time.hour
    minute = settings.send_time.minute

    if settings.interval == 'daily':
        # Every day at specified time
        trigger = CronTrigger(
            hour=hour,
            minute=minute,
            timezone=tz,
        )

    elif settings.interval == 'weekly':
        # Every week on specified day
        day_of_week = settings.day_of_week if settings.day_of_week is not None else 0
        trigger = CronTrigger(
            day_of_week=day_of_week,
            hour=hour,
            minute=minute,
            timezone=tz,
        )

    elif settings.interval == 'monthly':
        # Every month on specified day
        day = settings.day_of_month if settings.day_of_month is not None else 1
        trigger = CronTrigger(
            day=day,
            hour=hour,
            minute=minute,
            timezone=tz,
        )

    elif settings.interval == 'custom':
        # Custom interval in days
        days = settings.custom_interval_days if settings.custom_interval_days else 7
        trigger = CronTrigger(
            day=f'*/{days}',
            hour=hour,
            minute=minute,
            timezone=tz,
        )

    else:
        # Default to daily
        trigger = CronTrigger(
            hour=hour,
            minute=minute,
            timezone=tz,
        )

    return trigger


def remove_digest(user_id: str) -> bool:
    """
    Remove scheduled digest for a user.

    Args:
        user_id: User identifier

    Returns:
        bool: True if removal successful
    """
    try:
        scheduler = get_scheduler()
        job_id = f"digest_{user_id}"

        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)
            logger.info(f"Removed digest schedule for user {user_id}")
            return True
        else:
            logger.warning(f"No scheduled job found for user {user_id}")
            return False

    except Exception as e:
        logger.error(f"Error removing digest for user {user_id}: {e}")
        return False


def get_next_run_time(user_id: str) -> Optional[datetime]:
    """
    Get the next scheduled run time for a user's digest.

    Args:
        user_id: User identifier

    Returns:
        datetime: Next run time or None if not scheduled
    """
    try:
        scheduler = get_scheduler()
        job_id = f"digest_{user_id}"
        job = scheduler.get_job(job_id)

        if job:
            return job.next_run_time
        return None

    except Exception as e:
        logger.error(f"Error getting next run time for user {user_id}: {e}")
        return None


def load_all_jobs():
    """
    Load all active digest jobs from database.

    This is called on scheduler initialization to restore
    scheduled jobs after application restart.
    """
    session = get_session()
    try:
        # Get all enabled digest settings
        all_settings = session.query(DigestSettings).filter_by(enabled=True).all()

        for settings in all_settings:
            schedule_digest(settings.user_id, settings)
            logger.info(f"Loaded digest job for user {settings.user_id}")

        logger.info(f"Loaded {len(all_settings)} digest jobs")

    except Exception as e:
        logger.error(f"Error loading jobs: {e}")

    finally:
        close_session()
