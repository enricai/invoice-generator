"""
Digest Content Generator

Generates digest content by querying invoices and calculating summaries.
Prepares data for email template rendering.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from decimal import Decimal

from digest.database import get_session, close_session
from digest.models import InvoiceRegistry

logger = logging.getLogger(__name__)


def query_invoices(
    user_id: str,
    start_date: datetime,
    end_date: datetime,
) -> List[InvoiceRegistry]:
    """
    Query invoices for a user within a date range.

    Args:
        user_id: User identifier
        start_date: Start of date range (inclusive)
        end_date: End of date range (inclusive)

    Returns:
        list: List of InvoiceRegistry objects
    """
    session = get_session()
    try:
        invoices = (
            session.query(InvoiceRegistry)
            .filter(InvoiceRegistry.user_id == user_id)
            .filter(InvoiceRegistry.invoice_date >= start_date.date())
            .filter(InvoiceRegistry.invoice_date <= end_date.date())
            .order_by(InvoiceRegistry.invoice_date.desc())
            .all()
        )
        return invoices
    except Exception as e:
        logger.error(f"Error querying invoices for user {user_id}: {e}")
        return []
    finally:
        close_session()


def calculate_summary(invoices: List[InvoiceRegistry]) -> Dict[str, Any]:
    """
    Calculate summary statistics from invoices.

    Args:
        invoices: List of InvoiceRegistry objects

    Returns:
        dict: Summary statistics
    """
    total_count = len(invoices)
    total_amount = Decimal('0.00')
    pending_amount = Decimal('0.00')
    paid_count = 0
    pending_count = 0

    for invoice in invoices:
        total_amount += invoice.amount

        if invoice.payment_status == 'paid':
            paid_count += 1
        else:
            pending_count += 1
            pending_amount += invoice.amount

    return {
        'total_count': total_count,
        'total_amount': float(total_amount),
        'pending_amount': float(pending_amount),
        'paid_amount': float(total_amount - pending_amount),
        'paid_count': paid_count,
        'pending_count': pending_count,
    }


def format_digest_data(
    invoices: List[InvoiceRegistry],
    summary: Dict[str, Any],
    period_start: datetime,
    period_end: datetime,
) -> Dict[str, Any]:
    """
    Format invoice data for email template rendering.

    Args:
        invoices: List of InvoiceRegistry objects
        summary: Summary statistics
        period_start: Start of digest period
        period_end: End of digest period

    Returns:
        dict: Template data
    """
    return {
        'invoices': invoices,
        'summary': summary,
        'period_start': period_start,
        'period_end': period_end,
    }


def generate_digest_content(
    user_id: str,
    period_start: datetime,
    period_end: datetime,
) -> Dict[str, Any]:
    """
    Generate complete digest content for a user.

    This is the main entry point for digest generation.

    Args:
        user_id: User identifier
        period_start: Start of digest period
        period_end: End of digest period

    Returns:
        dict: Complete digest data ready for template rendering
    """
    logger.info(f"Generating digest for user {user_id} from {period_start} to {period_end}")

    try:
        # Query invoices
        invoices = query_invoices(user_id, period_start, period_end)
        logger.info(f"Found {len(invoices)} invoices for user {user_id}")

        # Calculate summary
        summary = calculate_summary(invoices)

        # Format for template
        digest_data = format_digest_data(invoices, summary, period_start, period_end)

        return digest_data

    except Exception as e:
        logger.error(f"Error generating digest content for user {user_id}: {e}")
        # Return empty digest on error
        return format_digest_data([], {
            'total_count': 0,
            'total_amount': 0.00,
            'pending_amount': 0.00,
            'paid_amount': 0.00,
            'paid_count': 0,
            'pending_count': 0,
        }, period_start, period_end)


def calculate_period_dates(interval: str, day_of_week: Optional[int] = None, day_of_month: Optional[int] = None) -> tuple[datetime, datetime]:
    """
    Calculate the period start and end dates based on interval type.

    Args:
        interval: Digest interval ('daily', 'weekly', 'monthly', 'custom')
        day_of_week: Day of week for weekly digests (0=Monday, 6=Sunday)
        day_of_month: Day of month for monthly digests (1-31)

    Returns:
        tuple: (period_start, period_end) as datetime objects
    """
    now = datetime.now()
    end_date = now

    if interval == 'daily':
        # Yesterday
        start_date = now - timedelta(days=1)
        start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)

    elif interval == 'weekly':
        # Last 7 days
        start_date = now - timedelta(days=7)
        start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)

    elif interval == 'monthly':
        # Last 30 days
        start_date = now - timedelta(days=30)
        start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)

    else:
        # Default to last 7 days
        start_date = now - timedelta(days=7)
        start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)

    return start_date, end_date
