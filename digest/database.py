"""
Database Connection and Session Management

Handles SQLite database connections and provides session management
for the digest functionality.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.ext.declarative import declarative_base

# Database file location
DATABASE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "digest.db")

# Ensure database directory exists
os.makedirs(DATABASE_DIR, exist_ok=True)

# Create SQLAlchemy engine with WAL mode for better concurrency
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Allow multithreading
    echo=False,  # Set to True for SQL debugging
)

# Create session factory
SessionFactory = sessionmaker(bind=engine)
Session = scoped_session(SessionFactory)

# Base class for all ORM models
Base = declarative_base()


def get_session():
    """
    Get a new database session.

    Returns:
        Session: SQLAlchemy session object
    """
    return Session()


def init_db():
    """
    Initialize the database by creating all tables.
    This should be called on application startup.
    """
    from digest import models  # Import models to register them
    Base.metadata.create_all(bind=engine)


def close_session():
    """
    Close the current session.
    Should be called when done with database operations.
    """
    Session.remove()
