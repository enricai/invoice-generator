"""
Scheduler Configuration

Configuration for APScheduler background task scheduling.
"""

import os
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.pool import ThreadPoolExecutor

# Job store configuration
JOBSTORE_DATABASE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "database", "jobs.sqlite"
)
JOBSTORE_URL = f"sqlite:///{JOBSTORE_DATABASE_PATH}"

# Scheduler configuration
SCHEDULER_CONFIG = {
    "jobstores": {
        "default": SQLAlchemyJobStore(url=JOBSTORE_URL),
    },
    "executors": {
        "default": ThreadPoolExecutor(max_workers=3),
    },
    "job_defaults": {
        "coalesce": True,  # Combine multiple missed executions into one
        "max_instances": 1,  # Only one instance of a job runs at a time
        "misfire_grace_time": 300,  # 5 minutes grace period for missed jobs
    },
    "timezone": "UTC",  # Base timezone, individual jobs use user timezones
}

# Scheduler logging
SCHEDULER_LOG_LEVEL = "INFO"
