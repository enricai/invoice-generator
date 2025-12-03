"""
Digest Module - Scheduled Email Digest System

This module provides scheduled email digest functionality for the invoice generator.
It includes database models, scheduling, email sending, and UI components.
"""

__version__ = "1.0.0"

# Version exports for easy access
__all__ = [
    "database",
    "models",
    "scheduler",
    "content_generator",
    "email_sender",
    "settings_manager",
    "invoice_tracker",
    "ui_components",
]
