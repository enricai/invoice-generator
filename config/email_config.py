"""
Email Configuration

Configuration for SendGrid email service integration.
"""

import os
from typing import Optional

# SendGrid API Key (load from environment variable)
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY", "")

# Email sender configuration
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "noreply@invoice-generator.com")
SENDER_NAME = os.getenv("SENDER_NAME", "Invoice Generator")

# Email retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds

# Template paths
TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")


def is_configured() -> bool:
    """
    Check if SendGrid email service is properly configured.

    Returns:
        bool: True if API key is set, False otherwise
    """
    return bool(SENDGRID_API_KEY and SENDGRID_API_KEY != "")


def get_api_key() -> Optional[str]:
    """
    Get SendGrid API key.

    Returns:
        str: API key if configured, None otherwise
    """
    return SENDGRID_API_KEY if is_configured() else None
