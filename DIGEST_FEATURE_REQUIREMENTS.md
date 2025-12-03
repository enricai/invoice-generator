# Scheduled Digest Sending Feature Requirements

**Feature Name:** Scheduled Digest Sending
**Target Application:** Invoice Generator (Streamlit)
**Status:** Not Implemented - Specification Document
**Version:** 1.0
**Date:** December 3, 2025

---

## Table of Contents

1. [Feature Overview](#feature-overview)
2. [User Stories](#user-stories)
3. [Required Components](#required-components)
4. [Technical Architecture](#technical-architecture)
5. [Implementation Roadmap](#implementation-roadmap)
6. [Testing Strategy](#testing-strategy)
7. [Decision Matrix](#decision-matrix)
8. [Integration with Existing System](#integration-with-existing-system)

---

## Feature Overview

### Purpose

Enable users to receive automated email digests containing invoice summaries, activity reports, and payment reminders at scheduled intervals configured by the user.

### Core Requirements

**From User Request:** "Make sure the scheduled digest sending is working perfectly at the times and intervals set by the user."

This implies:
- User-configurable send times (e.g., 9:00 AM daily)
- User-configurable intervals (daily, weekly, monthly)
- Reliable scheduling that executes at exact configured times
- Accurate digest content generation
- Successful email delivery

### Scope

**In Scope:**
- Digest content generation (invoice summaries)
- Email template system
- Background task scheduler
- User settings interface for configuration
- Email delivery mechanism
- Delivery logging and monitoring
- Error handling and retry logic

**Out of Scope (MVP):**
- Advanced personalization beyond basic user data
- Multi-language support
- Rich analytics dashboards
- Mobile app notifications
- SMS delivery
- Third-party integrations (Slack, Teams, etc.)

---

## User Stories

### Epic: Scheduled Digest Configuration

**US-001: Configure Digest Interval**
```
As a user,
I want to set how often I receive digest emails (daily, weekly, monthly),
So that I receive summaries at my preferred frequency.

Acceptance Criteria:
- User can select from preset intervals (daily, weekly, monthly)
- User can specify custom interval (e.g., every 3 days)
- Selected interval is saved and persists across sessions
- Changes take effect for the next scheduled digest
```

**US-002: Configure Digest Send Time**
```
As a user,
I want to set the specific time when digest emails are sent,
So that I receive them at a convenient time of day.

Acceptance Criteria:
- User can set hour and minute for digest delivery (e.g., 09:00)
- User can select timezone for send time
- System respects Daylight Saving Time changes
- Preview shows next scheduled send time
```

**US-003: Configure Digest Content**
```
As a user,
I want to choose what information is included in my digest,
So that I only receive relevant information.

Acceptance Criteria:
- User can toggle invoice summaries on/off
- User can toggle payment reminders on/off
- User can set date range for included invoices (e.g., last 7 days)
- Preview shows sample digest content
```

### Epic: Digest Content

**US-004: Invoice Summary in Digest**
```
As a user,
I want to see a summary of all invoices generated in the digest period,
So that I can track my billing activity.

Acceptance Criteria:
- Digest lists all invoices generated in the period
- Each invoice shows: number, date, amount, client
- Total amount across all invoices is displayed
- Invoices are sorted by date (most recent first)
```

**US-005: Payment Status in Digest**
```
As a user,
I want to see payment status of invoices in the digest,
So that I know which payments are pending.

Acceptance Criteria:
- Each invoice shows payment status (paid/pending)
- Overdue invoices are highlighted
- Total pending amount is calculated
- Link to invoice PDF is included
```

### Epic: Email Delivery

**US-006: Receive Digest Email**
```
As a user,
I want to receive digest emails at my configured time and interval,
So that I stay informed about my invoicing activity.

Acceptance Criteria:
- Email is sent at exact configured time (±2 minutes tolerance)
- Email is sent at configured interval
- Email contains all selected content components
- Email is formatted professionally (HTML + plain text fallback)
- Email subject includes date range (e.g., "Invoice Digest: Dec 1-7, 2025")
```

**US-007: Delivery Confirmation**
```
As a user,
I want to see confirmation that digest emails were sent,
So that I can verify the system is working correctly.

Acceptance Criteria:
- User can view digest delivery history
- History shows: date/time sent, recipient, status (sent/failed)
- Failed deliveries show error reason
- User can resend failed digests manually
```

---

## Required Components

### 1. Digest Content Generator

**Purpose:** Aggregate invoice data and format into digest content

**Responsibilities:**
- Query invoice data for specified date range
- Calculate summary statistics (total amount, invoice count, etc.)
- Format data into structured digest object
- Generate preview for user settings interface

**Key Functions:**
```python
def generate_digest_content(user_id, start_date, end_date):
    """Generate digest content for date range."""
    pass

def calculate_digest_summary(invoices):
    """Calculate summary statistics from invoice list."""
    pass

def get_invoice_summary(invoice):
    """Extract summary information from invoice."""
    pass
```

**Data Structure:**
```python
{
    "period_start": "2025-12-01",
    "period_end": "2025-12-07",
    "total_invoices": 5,
    "total_amount": 5000.00,
    "invoices": [
        {
            "invoice_number": "JD-2025-12-1",
            "date": "2025-12-15",
            "amount": 1000.00,
            "status": "pending",
            "pdf_url": "/invoices/JD-2025-12-1.pdf"
        }
    ],
    "summary": {
        "paid_count": 2,
        "pending_count": 3,
        "paid_amount": 2000.00,
        "pending_amount": 3000.00
    }
}
```

### 2. Email Service Integration

**Purpose:** Send digest emails via email service provider

**Responsibilities:**
- Connect to email service (SMTP, SendGrid, AWS SES)
- Render HTML and plain text email templates
- Send emails with retry logic
- Track delivery status

**Technology Options:**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **SMTP (Gmail, Outlook)** | Free, simple setup | Rate limits, deliverability issues, requires app passwords | ❌ Not recommended for production |
| **SendGrid** | Good free tier (100 emails/day), reliable, good docs | Requires signup, API key management | ✅ **Recommended for MVP** |
| **AWS SES** | Low cost ($0.10/1000 emails), high reliability, AWS integration | Requires AWS account, more complex setup | ✅ Recommended for production |
| **Mailgun** | Developer-friendly API, good free tier | Requires signup | ✅ Alternative option |

**Recommended:** Start with SendGrid for MVP, migrate to AWS SES for production scale.

**Key Functions:**
```python
def send_digest_email(recipient_email, digest_content):
    """Send digest email to recipient."""
    pass

def render_email_template(template_name, context):
    """Render email template with context data."""
    pass

def track_email_delivery(email_id, status):
    """Track email delivery status."""
    pass
```

**Configuration Required:**
```python
# Environment variables
EMAIL_PROVIDER = "sendgrid"  # or "ses", "smtp"
EMAIL_API_KEY = "your-api-key"
EMAIL_FROM_ADDRESS = "noreply@yourdomain.com"
EMAIL_FROM_NAME = "Invoice Generator"
```

### 3. Task Scheduler

**Purpose:** Execute digest sending at configured times and intervals

**Responsibilities:**
- Schedule periodic tasks based on user settings
- Trigger digest generation and sending
- Handle timezone conversions
- Persist schedule across application restarts

**Technology Options:**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **APScheduler** | Python-native, simple, in-process, good for Streamlit | Single-process limitation, no distributed tasks | ✅ **Recommended for MVP** |
| **Celery + Redis** | Distributed, scalable, robust | Complex setup, requires Redis/RabbitMQ, overkill for MVP | ❌ Not needed for MVP |
| **Cron Jobs** | Simple, OS-level, reliable | Less flexible, harder to configure dynamically | ❌ Not recommended (requires dynamic user config) |

**Recommended:** APScheduler with file-based persistence for MVP.

**Key Functions:**
```python
from apscheduler.schedulers.background import BackgroundScheduler

def schedule_digest(user_id, interval, send_time):
    """Schedule digest for user at specified interval and time."""
    pass

def unschedule_digest(user_id):
    """Remove scheduled digest for user."""
    pass

def reschedule_digest(user_id, interval, send_time):
    """Update scheduled digest for user."""
    pass

def get_next_run_time(user_id):
    """Get next scheduled run time for user's digest."""
    pass
```

**Scheduler Configuration:**
```python
scheduler = BackgroundScheduler(
    jobstores={
        'default': SQLAlchemyJobStore(url='sqlite:///jobs.sqlite')
    },
    timezone='UTC'
)

# Add job for daily digest at 9:00 AM user's timezone
scheduler.add_job(
    send_user_digest,
    trigger='cron',
    hour=9,
    minute=0,
    args=[user_id],
    id=f'digest_{user_id}',
    replace_existing=True
)
```

### 4. User Settings Interface (Streamlit)

**Purpose:** Allow users to configure digest preferences

**Responsibilities:**
- Display current digest settings
- Provide UI for changing interval, time, content options
- Show preview of digest content
- Display next scheduled send time
- Show delivery history

**UI Components:**

**Settings Section (Sidebar):**
```python
# Digest Configuration Section
st.sidebar.header("📧 Digest Settings")

# Enable/Disable Digest
digest_enabled = st.sidebar.checkbox("Enable Email Digests", value=True)

if digest_enabled:
    # Interval Selection
    interval = st.sidebar.selectbox(
        "Digest Frequency",
        options=["Daily", "Weekly", "Monthly", "Custom"],
        index=0
    )

    # Time Selection
    send_time = st.sidebar.time_input(
        "Send Time",
        value=datetime.time(9, 0)
    )

    # Timezone Selection
    timezone = st.sidebar.selectbox(
        "Timezone",
        options=["UTC", "America/New_York", "America/Los_Angeles", ...],
        index=0
    )

    # Content Options
    st.sidebar.subheader("Digest Content")
    include_invoices = st.sidebar.checkbox("Invoice Summaries", value=True)
    include_totals = st.sidebar.checkbox("Total Amounts", value=True)

    # Preview
    if st.sidebar.button("Preview Digest"):
        show_digest_preview()

    # Next Run Time
    next_run = get_next_run_time(user_id)
    st.sidebar.info(f"Next digest: {next_run}")
```

**Delivery History Section (Main Area):**
```python
# Delivery History Tab
with st.expander("📨 Delivery History"):
    history = get_delivery_history(user_id, limit=10)

    for record in history:
        col1, col2, col3 = st.columns([2, 2, 1])
        col1.write(record['sent_at'])
        col2.write(record['recipient'])
        col3.write(record['status'])
```

### 5. Database Schema

**Purpose:** Store digest preferences and delivery history

**Technology:** SQLite for MVP, PostgreSQL for production

**Schema:**

```sql
-- User digest preferences
CREATE TABLE digest_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id VARCHAR(255) UNIQUE NOT NULL,
    enabled BOOLEAN DEFAULT TRUE,
    interval VARCHAR(50) NOT NULL,  -- 'daily', 'weekly', 'monthly'
    send_time TIME NOT NULL,  -- e.g., '09:00:00'
    timezone VARCHAR(50) NOT NULL,  -- e.g., 'America/New_York'
    include_invoices BOOLEAN DEFAULT TRUE,
    include_totals BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Digest delivery history
CREATE TABLE digest_deliveries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id VARCHAR(255) NOT NULL,
    sent_at TIMESTAMP NOT NULL,
    recipient_email VARCHAR(255) NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    status VARCHAR(50) NOT NULL,  -- 'sent', 'failed', 'pending'
    error_message TEXT,
    invoice_count INTEGER,
    total_amount DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES digest_settings(user_id)
);

-- Index for faster queries
CREATE INDEX idx_user_deliveries ON digest_deliveries(user_id, sent_at DESC);
```

**ORM Models (using SQLAlchemy):**
```python
from sqlalchemy import Column, Integer, String, Boolean, Time, DateTime, Numeric, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class DigestSettings(Base):
    __tablename__ = 'digest_settings'

    id = Column(Integer, primary_key=True)
    user_id = Column(String(255), unique=True, nullable=False)
    enabled = Column(Boolean, default=True)
    interval = Column(String(50), nullable=False)
    send_time = Column(Time, nullable=False)
    timezone = Column(String(50), nullable=False)
    include_invoices = Column(Boolean, default=True)
    include_totals = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class DigestDelivery(Base):
    __tablename__ = 'digest_deliveries'

    id = Column(Integer, primary_key=True)
    user_id = Column(String(255), nullable=False)
    sent_at = Column(DateTime, nullable=False)
    recipient_email = Column(String(255), nullable=False)
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    status = Column(String(50), nullable=False)
    error_message = Column(Text)
    invoice_count = Column(Integer)
    total_amount = Column(Numeric(10, 2))
    created_at = Column(DateTime, default=datetime.utcnow)
```

### 6. Email Templates

**Purpose:** Professional HTML and plain text email templates

**Template Structure:**

**HTML Template** (`templates/digest_email.html`):
```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Invoice Digest</title>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .container { max-width: 600px; margin: 0 auto; padding: 20px; }
        .header { background: #4CAF50; color: white; padding: 20px; text-align: center; }
        .summary { background: #f5f5f5; padding: 15px; margin: 20px 0; }
        .invoice-list { border-collapse: collapse; width: 100%; }
        .invoice-list th, .invoice-list td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        .invoice-list th { background: #4CAF50; color: white; }
        .total { font-size: 18px; font-weight: bold; margin: 20px 0; }
        .footer { margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Invoice Digest</h1>
            <p>{{ period_start }} - {{ period_end }}</p>
        </div>

        <div class="summary">
            <h2>Summary</h2>
            <p><strong>Total Invoices:</strong> {{ total_invoices }}</p>
            <p><strong>Total Amount:</strong> ${{ total_amount }}</p>
            <p><strong>Paid:</strong> {{ paid_count }} (${{ paid_amount }})</p>
            <p><strong>Pending:</strong> {{ pending_count }} (${{ pending_amount }})</p>
        </div>

        <h2>Invoice Details</h2>
        <table class="invoice-list">
            <thead>
                <tr>
                    <th>Invoice #</th>
                    <th>Date</th>
                    <th>Amount</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {% for invoice in invoices %}
                <tr>
                    <td>{{ invoice.invoice_number }}</td>
                    <td>{{ invoice.date }}</td>
                    <td>${{ invoice.amount }}</td>
                    <td>{{ invoice.status }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <div class="footer">
            <p>This is an automated digest from Invoice Generator.</p>
            <p>To manage your digest settings, log in to your account.</p>
        </div>
    </div>
</body>
</html>
```

**Plain Text Template** (`templates/digest_email.txt`):
```
INVOICE DIGEST
{{ period_start }} - {{ period_end }}

SUMMARY
-------
Total Invoices: {{ total_invoices }}
Total Amount: ${{ total_amount }}
Paid: {{ paid_count }} (${{ paid_amount }})
Pending: {{ pending_count }} (${{ pending_amount }})

INVOICE DETAILS
---------------
{% for invoice in invoices %}
{{ invoice.invoice_number }} | {{ invoice.date }} | ${{ invoice.amount }} | {{ invoice.status }}
{% endfor %}

---
This is an automated digest from Invoice Generator.
To manage your digest settings, log in to your account.
```

### 7. Monitoring & Logging

**Purpose:** Track digest execution and troubleshoot issues

**Logging Strategy:**

```python
import logging

# Configure logger
logger = logging.getLogger('digest_sender')
logger.setLevel(logging.INFO)

# File handler
file_handler = logging.FileHandler('digest_sender.log')
file_handler.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# Log examples
logger.info(f"Starting digest generation for user {user_id}")
logger.info(f"Generated digest with {invoice_count} invoices, total ${total_amount}")
logger.info(f"Successfully sent digest to {recipient_email}")
logger.error(f"Failed to send digest to {recipient_email}: {error_message}")
```

**Metrics to Track:**
- Digest generation time (performance)
- Email delivery success rate
- Failed delivery reasons
- Average invoices per digest
- Average digest file size

---

## Technical Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit Web App                        │
│  ┌─────────────────┐          ┌─────────────────────────┐   │
│  │  User Interface │          │  Digest Settings UI     │   │
│  │  (Invoice Gen)  │          │  - Configure interval   │   │
│  │                 │          │  - Set send time        │   │
│  │                 │          │  - View history         │   │
│  └─────────────────┘          └─────────────────────────┘   │
└──────────────────────┬──────────────────────┬────────────────┘
                       │                      │
                       ▼                      ▼
          ┌────────────────────────┐  ┌──────────────────────┐
          │   Invoice Generator    │  │  Digest Settings     │
          │   (Existing)           │  │  Manager (New)       │
          └────────────┬───────────┘  └──────────┬───────────┘
                       │                         │
                       │                         ▼
                       │              ┌──────────────────────┐
                       │              │   SQLite Database    │
                       │              │  - digest_settings   │
                       │              │  - digest_deliveries │
                       │              └──────────┬───────────┘
                       │                         │
                       ▼                         ▼
          ┌────────────────────────────────────────────────┐
          │        Background Scheduler (APScheduler)      │
          │  - Executes at configured intervals/times      │
          │  - Triggers digest generation                   │
          └────────────────────┬───────────────────────────┘
                               │
                               ▼
                  ┌────────────────────────┐
                  │  Digest Content        │
                  │  Generator (New)       │
                  │  - Query invoices      │
                  │  - Calculate summaries │
                  │  - Format content      │
                  └────────────┬───────────┘
                               │
                               ▼
                  ┌────────────────────────┐
                  │  Email Service         │
                  │  (SendGrid/AWS SES)    │
                  │  - Render templates    │
                  │  - Send emails         │
                  │  - Track delivery      │
                  └────────────────────────┘
```

### Data Flow

**1. User Configures Digest:**
```
User → Streamlit UI → Digest Settings Manager → Database (save settings)
                                               → Scheduler (schedule/reschedule job)
```

**2. Scheduled Digest Execution:**
```
Scheduler (trigger at scheduled time) → Digest Content Generator (query invoices)
                                      → Email Service (render template, send email)
                                      → Database (log delivery status)
```

**3. User Views History:**
```
User → Streamlit UI → Database (query delivery history) → Display results
```

### File Structure

```
workspace/
├── streamlit_invoice_generator.py  # Existing invoice generator
├── digest/                          # New digest module
│   ├── __init__.py
│   ├── content_generator.py        # Digest content generation
│   ├── email_sender.py              # Email service integration
│   ├── scheduler.py                 # APScheduler configuration
│   ├── settings_manager.py          # Digest settings CRUD
│   └── models.py                    # SQLAlchemy ORM models
├── templates/                       # Email templates
│   ├── digest_email.html
│   └── digest_email.txt
├── database/                        # Database files
│   ├── digest.db                    # SQLite database
│   └── jobs.sqlite                  # APScheduler job store
├── config/                          # Configuration
│   ├── email_config.py              # Email service configuration
│   └── scheduler_config.py          # Scheduler configuration
├── tests/                           # Test suite
│   ├── test_content_generator.py
│   ├── test_email_sender.py
│   ├── test_scheduler.py
│   └── test_integration.py
├── requirements.txt                 # Updated dependencies
└── README.md                        # Updated documentation
```

---

## Implementation Roadmap

### Phase 1: Foundation (Week 1)

**Objectives:**
- Set up database schema
- Implement settings manager
- Create basic UI for configuration

**Tasks:**
1. Design and create database schema (2 hours)
2. Implement SQLAlchemy ORM models (2 hours)
3. Create settings manager module (4 hours)
4. Add digest settings UI to Streamlit sidebar (4 hours)
5. Write unit tests for settings manager (4 hours)

**Deliverables:**
- Database schema created
- User can save/update digest settings
- Settings persist across sessions
- Unit tests passing

**Success Criteria:**
- User can configure interval and send time
- Settings are saved to database
- Settings UI displays current values correctly

### Phase 2: Email Infrastructure (Week 1-2)

**Objectives:**
- Integrate email service (SendGrid)
- Create email templates
- Implement email sending logic

**Tasks:**
1. Set up SendGrid account and API key (1 hour)
2. Design HTML and plain text email templates (4 hours)
3. Implement email template renderer (3 hours)
4. Implement email sender module (4 hours)
5. Add email configuration management (2 hours)
6. Write unit tests for email sender (4 hours)
7. Test email delivery to real email addresses (2 hours)

**Deliverables:**
- SendGrid integration working
- Professional email templates created
- Email sending function tested
- Unit tests passing

**Success Criteria:**
- Emails can be sent successfully via SendGrid
- Emails render correctly in major email clients (Gmail, Outlook, Apple Mail)
- Error handling for failed sends is robust

### Phase 3: Digest Content Generation (Week 2)

**Objectives:**
- Implement invoice data aggregation
- Create digest content formatter
- Calculate summary statistics

**Tasks:**
1. Design digest content data structure (2 hours)
2. Implement invoice query logic (4 hours)
3. Implement summary calculator (3 hours)
4. Create digest content formatter (3 hours)
5. Add digest preview functionality (3 hours)
6. Write unit tests for content generator (4 hours)

**Deliverables:**
- Digest content generator module
- Preview functionality in UI
- Unit tests passing

**Success Criteria:**
- Digest accurately reflects invoice data for date range
- Summary statistics are correct
- Preview matches actual digest content

### Phase 4: Task Scheduling (Week 2-3)

**Objectives:**
- Integrate APScheduler
- Implement dynamic job scheduling
- Handle timezone conversions

**Tasks:**
1. Set up APScheduler with persistence (3 hours)
2. Implement job scheduling logic (4 hours)
3. Implement timezone handling (3 hours)
4. Create main digest execution function (4 hours)
5. Add next-run-time display to UI (2 hours)
6. Write integration tests for scheduling (4 hours)
7. Test across timezones and DST transitions (3 hours)

**Deliverables:**
- Scheduler running in background
- Jobs execute at correct times
- Timezone handling works correctly
- Integration tests passing

**Success Criteria:**
- Digests are sent within ±2 minutes of scheduled time
- Schedule survives application restarts
- Timezone conversions are accurate

### Phase 5: Integration & Testing (Week 3)

**Objectives:**
- Integrate all components
- End-to-end testing
- Performance optimization

**Tasks:**
1. Integrate all modules into main Streamlit app (4 hours)
2. Implement delivery history tracking (3 hours)
3. Add delivery history UI (3 hours)
4. Write end-to-end integration tests (6 hours)
5. Performance testing and optimization (4 hours)
6. Bug fixes and refinements (6 hours)

**Deliverables:**
- Fully integrated feature
- Comprehensive test suite
- Performance optimizations applied
- All tests passing

**Success Criteria:**
- Complete end-to-end digest flow works
- All tests pass (unit + integration + e2e)
- Performance is acceptable (digest generation < 5 seconds)
- No critical bugs

### Phase 6: Documentation & Deployment (Week 3)

**Objectives:**
- Create comprehensive documentation
- Deployment preparation
- User acceptance testing

**Tasks:**
1. Update README with digest feature documentation (3 hours)
2. Create user guide for digest configuration (2 hours)
3. Create technical documentation for maintenance (3 hours)
4. Deployment checklist and procedures (2 hours)
5. User acceptance testing (4 hours)
6. Address UAT feedback (4 hours)

**Deliverables:**
- Complete documentation
- Deployment guide
- Feature ready for production

**Success Criteria:**
- Documentation is clear and comprehensive
- Users can configure digests without assistance
- Feature passes user acceptance testing

---

## Testing Strategy

### Unit Tests

**Scope:** Individual functions and methods

**Test Cases:**

**Content Generator:**
- Test invoice query for date range
- Test summary calculation accuracy
- Test edge cases (no invoices, single invoice, many invoices)
- Test date boundary conditions

**Email Sender:**
- Test template rendering with various data
- Test email sending with mock SMTP
- Test error handling for failed sends
- Test retry logic

**Settings Manager:**
- Test CRUD operations on settings
- Test validation of interval values
- Test timezone handling

**Scheduler:**
- Test job scheduling logic
- Test job rescheduling
- Test job cancellation
- Test next-run-time calculation

### Integration Tests

**Scope:** Component interactions

**Test Cases:**
- Test settings update triggers scheduler reschedule
- Test digest generation queries correct invoice data
- Test email template receives correct digest content
- Test delivery status is logged to database

### End-to-End Tests

**Scope:** Complete digest flow

**Test Cases:**

**E2E-001: Daily Digest Flow**
```
Given: User has daily digest enabled at 9:00 AM
When: Clock reaches 9:00 AM
Then:
  - Digest content is generated for past 24 hours
  - Email is sent to user's email address
  - Delivery is logged with "sent" status
  - Email contains correct invoice data
```

**E2E-002: Weekly Digest Flow**
```
Given: User has weekly digest enabled on Mondays at 10:00 AM
When: Clock reaches Monday 10:00 AM
Then:
  - Digest content is generated for past 7 days
  - Email is sent to user's email address
  - Email subject includes correct date range
```

**E2E-003: Settings Update Flow**
```
Given: User has digest scheduled for 9:00 AM
When: User changes send time to 2:00 PM
Then:
  - Old scheduled job is cancelled
  - New job is scheduled for 2:00 PM
  - UI shows correct next run time
```

### Performance Tests

**Metrics:**
- Digest generation time < 5 seconds for 100 invoices
- Email sending time < 3 seconds
- Scheduler overhead < 100 MB memory
- Database queries < 500 ms

### Manual Test Checklist

- [ ] Configure daily digest at specific time
- [ ] Verify digest arrives at correct time (±2 min)
- [ ] Verify digest contains correct invoice data
- [ ] Verify email formatting in Gmail
- [ ] Verify email formatting in Outlook
- [ ] Verify email formatting in Apple Mail
- [ ] Change digest interval and verify reschedule
- [ ] Change send time and verify reschedule
- [ ] Disable digest and verify no emails sent
- [ ] Re-enable digest and verify resumes
- [ ] Test timezone changes (e.g., EST to PST)
- [ ] Test across DST transition
- [ ] View delivery history
- [ ] Resend failed digest
- [ ] Preview digest content

---

## Decision Matrix

### Critical Technical Decisions

| Decision Point | Options | Recommendation | Rationale |
|----------------|---------|----------------|-----------|
| **Email Service** | SMTP, SendGrid, AWS SES, Mailgun | **SendGrid** (MVP) → AWS SES (Production) | SendGrid has good free tier and docs for MVP. AWS SES for scalability. |
| **Scheduler** | APScheduler, Celery, Cron | **APScheduler** | Best fit for Streamlit, simple setup, sufficient for user-configurable schedules. |
| **Database** | SQLite, PostgreSQL, MySQL | **SQLite** (MVP) → PostgreSQL (Production) | SQLite for simplicity, PostgreSQL for production reliability. |
| **Template Engine** | Jinja2, Django Templates, Mako | **Jinja2** | Industry standard, well-documented, good Streamlit integration. |
| **Email Format** | HTML only, Text only, Both | **Both (HTML + Text)** | Best practice for email compatibility. |
| **Timezone Handling** | pytz, zoneinfo, dateutil | **zoneinfo** (Python 3.9+) | Standard library, built-in, no external dependency. |

### Open Questions Requiring Stakeholder Input

| Question | Impact | Options | Recommended Default |
|----------|--------|---------|---------------------|
| **What should digest contain?** | High | Invoice summaries, payment reminders, analytics, custom content | Invoice summaries + payment status |
| **Should attachments be included?** | Medium | No, Yes (PDF invoices), Yes (CSV export) | No (link to PDFs instead) |
| **How far back should digest look?** | Medium | Since last digest, Fixed period, User-configurable | Since last digest |
| **Max invoices per digest?** | Medium | Unlimited, Top N, Paginated | Top 50 (link to view all) |
| **Retry failed sends?** | Medium | No retry, Retry 3x, Manual retry only | Retry 3x with exponential backoff |
| **Multi-user support?** | High | Single user (current), Multi-user with auth | Start with single user |

---

## Integration with Existing System

### Minimal Changes to Existing Code

**Strategy:** Implement digest feature as separate module with minimal impact on existing invoice generator.

**Required Changes to `streamlit_invoice_generator.py`:**

1. **Import Digest Module (Line ~22):**
```python
# Add after existing imports
try:
    from digest import settings_manager, scheduler
    DIGEST_AVAILABLE = True
except ImportError:
    DIGEST_AVAILABLE = False
```

2. **Add Digest Settings to Sidebar (Line ~418):**
```python
# Add after signature upload section
if DIGEST_AVAILABLE:
    st.sidebar.markdown("---")
    st.sidebar.header("📧 Email Digests")

    # Call digest settings UI component
    settings_manager.render_settings_ui()
```

3. **Initialize Scheduler on App Start (Line ~628):**
```python
if __name__ == "__main__":
    # Initialize digest scheduler if available
    if DIGEST_AVAILABLE:
        scheduler.initialize()

    main()
```

**No other changes required** - digest feature is completely self-contained.

### Invoice Data Access

**Approach:** Digest module accesses invoice data through shared utility functions.

**Option 1: File-Based Access (Simple)**
- Digest module scans temp directory for invoice PDFs
- Parses filenames to extract metadata
- Limitation: No payment status, limited metadata

**Option 2: Shared Data Store (Better)**
- Create `invoice_registry.py` module
- Log all generated invoices to SQLite database
- Both invoice generator and digest module use this registry
- Provides: invoice number, date, amount, client, file path, payment status

**Recommended:** Option 2 for better data access and future extensibility.

### Backward Compatibility

**Guarantee:** Existing invoice generation functionality remains unchanged.

**Approach:**
- Digest module is optional (graceful degradation if not available)
- No breaking changes to existing functions
- Invoice generator works exactly as before if digest disabled
- All digest code isolated in separate module

---

## Dependencies

### New Dependencies to Add

Update `requirements.txt`:

```
# Existing
streamlit>=1.46.1
reportlab>=4.4.2

# New - Digest Feature
apscheduler>=3.10.4          # Task scheduling
sqlalchemy>=2.0.23           # ORM for database
sendgrid>=6.11.0             # Email service (or boto3 for AWS SES)
jinja2>=3.1.2                # Email template rendering
python-dateutil>=2.8.2       # Date/time utilities
tzlocal>=5.2                 # Local timezone detection

# Optional - Development
pytest>=7.4.3                # Testing framework
pytest-cov>=4.1.0            # Test coverage
black>=23.12.1               # Code formatting
flake8>=6.1.0                # Linting
```

**Total Added Dependencies:** 6 core + 4 optional = 10 packages

---

## Success Metrics

### MVP Acceptance Criteria

**Functional:**
- [ ] User can enable/disable digest
- [ ] User can set digest interval (daily, weekly, monthly)
- [ ] User can set digest send time
- [ ] User can select timezone
- [ ] Digest is sent within ±2 minutes of scheduled time
- [ ] Digest contains accurate invoice summaries for period
- [ ] Email is professionally formatted (HTML + text)
- [ ] Delivery history is viewable
- [ ] Failed deliveries are logged with error reason

**Technical:**
- [ ] All unit tests pass (>90% coverage)
- [ ] Integration tests pass
- [ ] End-to-end test passes
- [ ] Performance < 5 seconds for digest generation
- [ ] Email delivery success rate > 95%
- [ ] Scheduler survives app restarts
- [ ] No memory leaks in background scheduler

**User Experience:**
- [ ] Settings UI is intuitive (no documentation needed)
- [ ] Preview accurately shows digest content
- [ ] Next run time is clearly displayed
- [ ] Error messages are helpful and actionable

---

## Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| **Email deliverability issues** | Medium | High | Use reputable service (SendGrid/SES), implement SPF/DKIM, monitor bounce rates |
| **Scheduler fails to persist** | Low | High | Use APScheduler job store, test restart scenarios, add health checks |
| **Timezone handling errors** | Medium | Medium | Use zoneinfo, test across timezones, test DST transitions |
| **Streamlit restart clears schedule** | Medium | High | Use persistent job store (SQLite), reload schedules on startup |
| **Large digest generation slow** | Low | Medium | Optimize queries, implement pagination, add loading indicators |
| **Email template rendering fails** | Low | Medium | Validate templates, fallback to plain text, test with various data |
| **User configures invalid time** | Low | Low | Input validation, reasonable defaults, clear error messages |

---

## Appendix: Sample Workflows

### Workflow 1: First-Time Digest Setup

```
1. User opens Streamlit app
2. User navigates to sidebar "Email Digests" section
3. User checks "Enable Email Digests"
4. User selects "Daily" from interval dropdown
5. User sets send time to "09:00"
6. User selects timezone "America/New_York"
7. User clicks "Preview Digest" to see sample
8. User clicks "Save Settings"
9. System:
   - Saves settings to database
   - Schedules daily job for 9:00 AM EST
   - Displays "Next digest: Dec 4, 2025 at 9:00 AM EST"
10. User receives first digest next day at 9:00 AM EST
```

### Workflow 2: Receiving Daily Digest

```
1. Scheduler triggers at 9:00 AM user's timezone
2. System generates digest:
   - Queries invoices from past 24 hours
   - Calculates summaries (total amount, count, etc.)
   - Formats into digest content structure
3. System renders email template with digest data
4. System sends email via SendGrid:
   - To: user's email address
   - Subject: "Invoice Digest: Dec 3-4, 2025"
   - Body: HTML + plain text versions
5. System logs delivery:
   - Status: "sent"
   - Timestamp: 2025-12-04 09:00:15
6. User receives email in inbox
7. User opens email and reviews invoice summaries
```

### Workflow 3: Changing Digest Settings

```
1. User opens Streamlit app
2. User changes interval from "Daily" to "Weekly"
3. User changes day to "Monday"
4. User clicks "Save Settings"
5. System:
   - Cancels existing daily job
   - Creates new weekly job for Mondays 9:00 AM
   - Updates database settings
   - Displays "Next digest: Dec 8, 2025 (Monday) at 9:00 AM EST"
6. User receives weekly digest on Mondays going forward
```

---

## Conclusion

This requirements document provides a comprehensive specification for implementing scheduled digest sending functionality in the Invoice Generator application. The feature is designed to be:

- **User-centric:** Easy to configure with intuitive UI
- **Reliable:** Accurate scheduling with robust error handling
- **Maintainable:** Clean architecture with isolated modules
- **Scalable:** Foundation for future enhancements
- **Testable:** Comprehensive test strategy

**Next Steps:**
1. Review and approve requirements
2. Make architectural decisions (email provider, etc.)
3. Begin Phase 1 implementation (Foundation)
4. Iterate based on feedback

**Estimated Total Effort:** 8-12 developer days (64-96 hours)
**Estimated Timeline:** 2-3 weeks for full implementation

---

**Document Version:** 1.0
**Last Updated:** December 3, 2025
**Author:** Claude Code Requirements Analyst
**Status:** Draft - Awaiting Approval
