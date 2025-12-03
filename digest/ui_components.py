"""
UI Components Module

Streamlit UI components for digest configuration and monitoring.
Provides settings panel, preview, and delivery history views.
"""

import streamlit as st
from datetime import time as dt_time, datetime
from typing import Optional
import logging

from digest import settings_manager, scheduler, content_generator, email_sender
from digest.database import get_session, close_session
from digest.models import DigestDelivery
from config import email_config

logger = logging.getLogger(__name__)


def render_digest_settings(user_id: str, email: str):
    """
    Render the main digest settings panel.

    Args:
        user_id: User identifier
        email: User email address
    """
    st.subheader("Email Digest Settings")

    # Check if SendGrid is configured
    if not email_config.is_configured():
        st.error("⚠️ Email service not configured. Please set SENDGRID_API_KEY in your environment.")
        st.info("See .env.example file for setup instructions.")
        return

    # Get existing settings
    existing_settings = settings_manager.get_settings(user_id)

    # Enable/Disable toggle
    enabled = st.checkbox(
        "Enable Email Digests",
        value=existing_settings.enabled if existing_settings else False,
        help="Turn on/off automated digest emails"
    )

    if not enabled and existing_settings:
        # Update to disabled
        if settings_manager.update_settings(user_id, enabled=False):
            scheduler.remove_digest(user_id)
            st.success("✅ Digest disabled")
        return

    if enabled:
        with st.form("digest_settings_form"):
            st.markdown("**Schedule Configuration**")

            col1, col2 = st.columns(2)

            with col1:
                # Interval selection
                interval = st.selectbox(
                    "Frequency",
                    options=['daily', 'weekly', 'monthly', 'custom'],
                    index=0 if not existing_settings else ['daily', 'weekly', 'monthly', 'custom'].index(existing_settings.interval),
                    help="How often to send the digest"
                )

            with col2:
                # Custom interval days
                custom_days = None
                if interval == 'custom':
                    custom_days = st.number_input(
                        "Days between digests",
                        min_value=1,
                        max_value=365,
                        value=existing_settings.custom_interval_days if existing_settings and existing_settings.custom_interval_days else 7
                    )

            # Day selection for weekly/monthly
            day_of_week = None
            day_of_month = None

            if interval == 'weekly':
                day_of_week = st.selectbox(
                    "Day of week",
                    options=[0, 1, 2, 3, 4, 5, 6],
                    format_func=lambda x: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][x],
                    index=existing_settings.day_of_week if existing_settings and existing_settings.day_of_week is not None else 0
                )

            if interval == 'monthly':
                day_of_month = st.number_input(
                    "Day of month",
                    min_value=1,
                    max_value=31,
                    value=existing_settings.day_of_month if existing_settings and existing_settings.day_of_month else 1
                )

            col3, col4 = st.columns(2)

            with col3:
                # Send time
                default_time = dt_time(9, 0) if not existing_settings else existing_settings.send_time
                send_time = st.time_input(
                    "Send time",
                    value=default_time,
                    help="Time to send the digest"
                )

            with col4:
                # Timezone
                timezone = st.selectbox(
                    "Timezone",
                    options=[
                        'America/New_York',
                        'America/Chicago',
                        'America/Denver',
                        'America/Los_Angeles',
                        'Europe/London',
                        'Europe/Paris',
                        'Asia/Tokyo',
                        'UTC',
                    ],
                    index=0 if not existing_settings else (
                        ['America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles',
                         'Europe/London', 'Europe/Paris', 'Asia/Tokyo', 'UTC'].index(existing_settings.timezone)
                        if existing_settings.timezone in ['America/New_York', 'America/Chicago', 'America/Denver',
                                                           'America/Los_Angeles', 'Europe/London', 'Europe/Paris',
                                                           'Asia/Tokyo', 'UTC'] else 0
                    ),
                    help="Your local timezone"
                )

            # Email recipient
            recipient_email = st.text_input(
                "Email address",
                value=existing_settings.recipient_email if existing_settings else email,
                help="Where to send the digest"
            )

            # Submit button
            col_save, col_preview = st.columns(2)

            with col_save:
                submitted = st.form_submit_button("💾 Save Settings", use_container_width=True)

            with col_preview:
                preview = st.form_submit_button("👁️ Preview Digest", use_container_width=True)

            if submitted:
                # Create or update settings
                if existing_settings:
                    success = settings_manager.update_settings(
                        user_id,
                        enabled=enabled,
                        interval=interval,
                        custom_interval_days=custom_days,
                        send_time=send_time,
                        timezone=timezone,
                        day_of_week=day_of_week,
                        day_of_month=day_of_month,
                        recipient_email=recipient_email,
                    )
                else:
                    settings = settings_manager.create_settings(
                        user_id=user_id,
                        interval=interval,
                        send_time=send_time,
                        timezone=timezone,
                        recipient_email=recipient_email,
                        enabled=enabled,
                        custom_interval_days=custom_days,
                        day_of_week=day_of_week,
                        day_of_month=day_of_month,
                    )
                    success = settings is not None

                if success:
                    # Schedule the digest
                    updated_settings = settings_manager.get_settings(user_id)
                    if scheduler.schedule_digest(user_id, updated_settings):
                        st.success("✅ Digest settings saved and scheduled!")

                        # Show next run time
                        next_run = scheduler.get_next_run_time(user_id)
                        if next_run:
                            st.info(f"📅 Next digest: {next_run.strftime('%B %d, %Y at %I:%M %p %Z')}")
                    else:
                        st.error("❌ Error scheduling digest")
                else:
                    st.error("❌ Error saving settings")

            if preview:
                render_preview(user_id, interval, day_of_week, day_of_month)

        # Show delivery history
        st.markdown("---")
        render_delivery_history(user_id)


def render_preview(user_id: str, interval: str = 'daily', day_of_week: Optional[int] = None, day_of_month: Optional[int] = None):
    """
    Render a preview of the digest content.

    Args:
        user_id: User identifier
        interval: Digest interval
        day_of_week: Day of week for weekly digests
        day_of_month: Day of month for monthly digests
    """
    st.markdown("### 📋 Digest Preview")

    try:
        # Calculate period
        period_start, period_end = content_generator.calculate_period_dates(interval, day_of_week, day_of_month)

        # Generate content
        digest_data = content_generator.generate_digest_content(user_id, period_start, period_end)

        # Display summary
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Invoices", digest_data['summary']['total_count'])

        with col2:
            st.metric("Total Amount", f"${digest_data['summary']['total_amount']:.2f}")

        with col3:
            st.metric("Pending Amount", f"${digest_data['summary']['pending_amount']:.2f}")

        # Show period
        st.info(f"Period: {period_start.strftime('%b %d, %Y')} - {period_end.strftime('%b %d, %Y')}")

        # Show invoices
        if digest_data['invoices']:
            st.markdown("**Invoice Details:**")
            for invoice in digest_data['invoices']:
                with st.expander(f"{invoice.invoice_number} - ${float(invoice.amount):.2f}"):
                    st.write(f"**Date:** {invoice.invoice_date.strftime('%B %d, %Y')}")
                    st.write(f"**Amount:** ${float(invoice.amount):.2f}")
                    st.write(f"**Status:** {invoice.payment_status.upper()}")
                    if invoice.service_description:
                        st.write(f"**Service:** {invoice.service_description}")
        else:
            st.warning("No invoices in this period")

    except Exception as e:
        st.error(f"Error generating preview: {e}")
        logger.error(f"Preview error for user {user_id}: {e}")


def render_delivery_history(user_id: str, limit: int = 10):
    """
    Render delivery history for a user.

    Args:
        user_id: User identifier
        limit: Maximum number of deliveries to show
    """
    st.markdown("### 📨 Delivery History")

    session = get_session()
    try:
        deliveries = (
            session.query(DigestDelivery)
            .filter_by(user_id=user_id)
            .order_by(DigestDelivery.sent_at.desc())
            .limit(limit)
            .all()
        )

        if not deliveries:
            st.info("No delivery history yet")
            return

        for delivery in deliveries:
            status_icon = "✅" if delivery.status == 'sent' else "❌"
            with st.expander(f"{status_icon} {delivery.sent_at.strftime('%b %d, %Y %I:%M %p')} - {delivery.status.upper()}"):
                col1, col2 = st.columns(2)

                with col1:
                    st.write(f"**To:** {delivery.recipient_email}")
                    st.write(f"**Period:** {delivery.period_start.strftime('%b %d')} - {delivery.period_end.strftime('%b %d, %Y')}")

                with col2:
                    st.write(f"**Invoices:** {delivery.invoice_count}")
                    st.write(f"**Total:** ${float(delivery.total_amount):.2f}")

                if delivery.status == 'failed' and delivery.error_message:
                    st.error(f"**Error:** {delivery.error_message}")

                if delivery.email_id:
                    st.caption(f"Message ID: {delivery.email_id}")

    except Exception as e:
        st.error(f"Error loading delivery history: {e}")
        logger.error(f"Delivery history error for user {user_id}: {e}")

    finally:
        close_session()
