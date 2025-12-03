"""
Invoice Tracker Module

Handles registration of generated invoices into the database registry.
Provides integration point between invoice generation and digest system.
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Optional
import logging

from digest.database import get_session, close_session
from digest.models import InvoiceRegistry

logger = logging.getLogger(__name__)


def register_invoice(
    invoice_number: str,
    user_id: str,
    invoice_date: date,
    amount: float,
    service_description: Optional[str] = None,
    payment_method: Optional[str] = None,
    payment_status: str = "pending",
    period_type: Optional[str] = None,
    period: Optional[str] = None,
) -> bool:
    """
    Register a generated invoice in the database.

    Args:
        invoice_number: Unique invoice identifier
        user_id: User/customer identifier
        invoice_date: Date of the invoice
        amount: Invoice amount
        service_description: Description of services
        payment_method: Payment method used
        payment_status: Payment status (default: 'pending')
        period_type: Type of period ('monthly' or 'bimonthly')
        period: Period display string

    Returns:
        bool: True if registration successful, False otherwise
    """
    session = get_session()
    try:
        # Check if invoice already exists
        existing = session.query(InvoiceRegistry).filter_by(invoice_number=invoice_number).first()
        if existing:
            logger.warning(f"Invoice {invoice_number} already registered. Skipping.")
            return False

        # Create new invoice record
        invoice = InvoiceRegistry(
            invoice_number=invoice_number,
            user_id=user_id,
            generated_at=datetime.utcnow(),
            invoice_date=invoice_date,
            amount=Decimal(str(amount)),
            service_description=service_description,
            payment_method=payment_method,
            payment_status=payment_status,
            period_type=period_type,
            period=period,
        )

        session.add(invoice)
        session.commit()
        logger.info(f"Successfully registered invoice {invoice_number} for user {user_id}")
        return True

    except Exception as e:
        session.rollback()
        logger.error(f"Error registering invoice {invoice_number}: {e}")
        return False

    finally:
        close_session()


def get_user_invoices(
    user_id: str,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> list:
    """
    Retrieve invoices for a user within a date range.

    Args:
        user_id: User identifier
        start_date: Start of date range (inclusive)
        end_date: End of date range (inclusive)

    Returns:
        list: List of InvoiceRegistry objects
    """
    session = get_session()
    try:
        query = session.query(InvoiceRegistry).filter_by(user_id=user_id)

        if start_date:
            query = query.filter(InvoiceRegistry.invoice_date >= start_date.date())

        if end_date:
            query = query.filter(InvoiceRegistry.invoice_date <= end_date.date())

        invoices = query.order_by(InvoiceRegistry.invoice_date.desc()).all()
        return invoices

    except Exception as e:
        logger.error(f"Error retrieving invoices for user {user_id}: {e}")
        return []

    finally:
        close_session()


def update_payment_status(invoice_number: str, payment_status: str) -> bool:
    """
    Update the payment status of an invoice.

    Args:
        invoice_number: Invoice identifier
        payment_status: New payment status

    Returns:
        bool: True if update successful, False otherwise
    """
    session = get_session()
    try:
        invoice = session.query(InvoiceRegistry).filter_by(invoice_number=invoice_number).first()

        if not invoice:
            logger.warning(f"Invoice {invoice_number} not found")
            return False

        invoice.payment_status = payment_status
        session.commit()
        logger.info(f"Updated payment status for invoice {invoice_number} to {payment_status}")
        return True

    except Exception as e:
        session.rollback()
        logger.error(f"Error updating payment status for invoice {invoice_number}: {e}")
        return False

    finally:
        close_session()
