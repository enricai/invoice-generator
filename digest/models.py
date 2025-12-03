"""
Database Models for Digest System

Defines SQLAlchemy ORM models for:
- DigestSettings: User digest configuration
- DigestDelivery: Delivery history tracking
- InvoiceRegistry: Invoice records for digest aggregation
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Date,
    Time,
    Numeric,
    Text,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from datetime import datetime
from digest.database import Base


class DigestSettings(Base):
    """
    User digest configuration settings.

    Stores user preferences for digest scheduling, frequency, and delivery.
    """

    __tablename__ = "digest_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), unique=True, nullable=False, index=True)
    enabled = Column(Boolean, default=True, nullable=False)

    # Schedule configuration
    interval = Column(String(50), nullable=False)  # 'daily', 'weekly', 'monthly', 'custom'
    custom_interval_days = Column(Integer, nullable=True)
    send_time = Column(Time, nullable=False)  # Time to send digest
    timezone = Column(String(50), nullable=False)  # e.g., 'America/New_York'

    # Day-specific settings
    day_of_week = Column(Integer, nullable=True)  # 0-6 for weekly
    day_of_month = Column(Integer, nullable=True)  # 1-31 for monthly

    # Email configuration
    recipient_email = Column(String(255), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    deliveries = relationship("DigestDelivery", back_populates="settings", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<DigestSettings(user_id='{self.user_id}', interval='{self.interval}', enabled={self.enabled})>"


class DigestDelivery(Base):
    """
    Digest delivery history and status tracking.

    Records each digest delivery attempt with status, metadata, and error information.
    """

    __tablename__ = "digest_deliveries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), ForeignKey("digest_settings.user_id"), nullable=False, index=True)

    # Delivery details
    sent_at = Column(DateTime, nullable=False)
    recipient_email = Column(String(255), nullable=False)

    # Period information
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)

    # Status tracking
    status = Column(String(50), nullable=False)  # 'sent', 'failed', 'pending'
    error_message = Column(Text, nullable=True)

    # Digest metadata
    invoice_count = Column(Integer, default=0)
    total_amount = Column(Numeric(10, 2), default=0.00)
    email_id = Column(String(255), nullable=True)  # SendGrid message ID

    # Relationships
    settings = relationship("DigestSettings", back_populates="deliveries")

    def __repr__(self):
        return f"<DigestDelivery(user_id='{self.user_id}', status='{self.status}', sent_at='{self.sent_at}')>"


class InvoiceRegistry(Base):
    """
    Invoice registry for tracking generated invoices.

    Stores invoice metadata for digest aggregation and reporting.
    """

    __tablename__ = "invoice_registry"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_number = Column(String(100), unique=True, nullable=False, index=True)
    user_id = Column(String(255), nullable=False, index=True)

    # Invoice details
    generated_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    invoice_date = Column(Date, nullable=False, index=True)
    amount = Column(Numeric(10, 2), nullable=False)

    # Metadata
    service_description = Column(Text, nullable=True)
    payment_method = Column(String(100), nullable=True)
    payment_status = Column(String(50), default="pending")

    # Period information
    period_type = Column(String(20), nullable=True)  # 'monthly' or 'bimonthly'
    period = Column(String(50), nullable=True)

    def __repr__(self):
        return f"<InvoiceRegistry(invoice_number='{self.invoice_number}', user_id='{self.user_id}', amount={self.amount})>"
