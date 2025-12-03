"""
Email Sender Module

Handles email sending via SendGrid with Jinja2 template rendering.
Includes retry logic and error handling.
"""

import logging
import time
from typing import Dict, Any, Optional
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Content
from python_http_client.exceptions import HTTPError

from config import email_config

logger = logging.getLogger(__name__)

# Initialize Jinja2 environment
template_env = Environment(loader=FileSystemLoader(email_config.TEMPLATE_DIR))


def render_template(template_name: str, data: Dict[str, Any]) -> str:
    """
    Render a Jinja2 template with provided data.

    Args:
        template_name: Name of the template file
        data: Dictionary of template variables

    Returns:
        str: Rendered template content

    Raises:
        TemplateNotFound: If template file doesn't exist
    """
    try:
        template = template_env.get_template(template_name)
        return template.render(**data)
    except TemplateNotFound as e:
        logger.error(f"Template not found: {template_name}")
        raise e
    except Exception as e:
        logger.error(f"Error rendering template {template_name}: {e}")
        raise e


def send_digest_email(
    recipient: str,
    subject: str,
    content_data: Dict[str, Any],
) -> tuple[bool, Optional[str], Optional[str]]:
    """
    Send a digest email using SendGrid.

    Args:
        recipient: Email address to send to
        subject: Email subject line
        content_data: Data for template rendering

    Returns:
        tuple: (success: bool, message_id: str or None, error: str or None)
    """
    # Check if SendGrid is configured
    if not email_config.is_configured():
        error_msg = "SendGrid API key not configured. Please set SENDGRID_API_KEY environment variable."
        logger.error(error_msg)
        return False, None, error_msg

    try:
        # Add generation time to template data
        content_data['generation_time'] = datetime.now()

        # Render HTML and plain text templates
        html_content = render_template("digest_email.html", content_data)
        text_content = render_template("digest_email.txt", content_data)

        # Create email message
        message = Mail(
            from_email=(email_config.SENDER_EMAIL, email_config.SENDER_NAME),
            to_emails=recipient,
            subject=subject,
            plain_text_content=Content("text/plain", text_content),
            html_content=Content("text/html", html_content),
        )

        # Send email via SendGrid
        sg_client = SendGridAPIClient(email_config.get_api_key())
        response = sg_client.send(message)

        if response.status_code in [200, 201, 202]:
            message_id = response.headers.get('X-Message-Id', None)
            logger.info(f"Successfully sent digest email to {recipient}. Message ID: {message_id}")
            return True, message_id, None
        else:
            error_msg = f"SendGrid returned status code {response.status_code}"
            logger.error(error_msg)
            return False, None, error_msg

    except HTTPError as e:
        error_msg = f"SendGrid API error: {e.to_dict if hasattr(e, 'to_dict') else str(e)}"
        logger.error(f"Failed to send email to {recipient}: {error_msg}")
        return False, None, error_msg

    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(f"Failed to send email to {recipient}: {error_msg}")
        return False, None, error_msg


def send_digest_email_with_retry(
    recipient: str,
    subject: str,
    content_data: Dict[str, Any],
    max_retries: int = None,
) -> tuple[bool, Optional[str], Optional[str]]:
    """
    Send digest email with automatic retry on failure.

    Args:
        recipient: Email address to send to
        subject: Email subject line
        content_data: Data for template rendering
        max_retries: Maximum number of retry attempts (default from config)

    Returns:
        tuple: (success: bool, message_id: str or None, error: str or None)
    """
    if max_retries is None:
        max_retries = email_config.MAX_RETRIES

    last_error = None

    for attempt in range(max_retries + 1):
        if attempt > 0:
            logger.info(f"Retry attempt {attempt}/{max_retries} for email to {recipient}")
            time.sleep(email_config.RETRY_DELAY * attempt)  # Exponential backoff

        success, message_id, error = send_digest_email(recipient, subject, content_data)

        if success:
            return True, message_id, None

        last_error = error

    # All retries exhausted
    logger.error(f"Failed to send email to {recipient} after {max_retries + 1} attempts")
    return False, None, last_error


def create_digest_subject(period_start: datetime, period_end: datetime) -> str:
    """
    Create a subject line for the digest email.

    Args:
        period_start: Start of digest period
        period_end: End of digest period

    Returns:
        str: Formatted subject line
    """
    start_str = period_start.strftime('%b %d')
    end_str = period_end.strftime('%b %d, %Y')
    return f"Invoice Digest: {start_str} - {end_str}"
