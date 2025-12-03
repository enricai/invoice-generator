# Streamlit Invoice Generator with Email Digests

Professional PDF invoice generator with automated email digest functionality.

## Features

### Invoice Generation
- 📄 **Professional PDF Invoices** - Generate beautiful, professional invoices using ReportLab
- 📅 **Monthly & Bi-Monthly Support** - Create invoices for monthly or bi-monthly periods
- ✍️ **Digital Signatures** - Upload and embed signature images
- 📦 **Batch Processing** - Generate multiple invoices at once with progress tracking
- 💾 **ZIP Downloads** - Download multiple invoices as a ZIP file

### Automated Email Digests (NEW!)
- 📧 **Scheduled Delivery** - Automatically send invoice summaries via email
- ⏰ **Flexible Scheduling** - Daily, weekly, monthly, or custom intervals
- 🌍 **Timezone-Aware** - Configure send times in your local timezone
- 📊 **Invoice Summaries** - Professional HTML emails with invoice statistics
- 📈 **Delivery Tracking** - View history of all sent digests
- 👁️ **Preview** - Preview digest content before saving settings

## Installation

1. **Clone the repository:**
```bash
git clone <repository-url>
cd streamlit-invoice-generator
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up SendGrid (for email digests):**

Create a free SendGrid account at https://sendgrid.com

Get your API key from: https://app.sendgrid.com/settings/api_keys

Copy `.env.example` to `.env` and add your API key:
```bash
cp .env.example .env
# Edit .env and add: SENDGRID_API_KEY=your_api_key_here
```

4. **Run the application:**
```bash
streamlit run streamlit_invoice_generator.py
```

The application will be available at http://localhost:8501

## Usage

### Generating Invoices

1. Fill in your personal information in the sidebar
2. Enter service details and amount
3. (Optional) Upload a signature image
4. Select date range and payment period
5. Click "Generate Invoices"
6. Download individual PDFs or ZIP file

### Setting Up Email Digests

1. Scroll to the "Email Digests" section in the sidebar
2. Enable email digests
3. Configure:
   - **Frequency**: Daily, weekly, monthly, or custom interval
   - **Send Time**: When to send the digest
   - **Timezone**: Your local timezone
   - **Email**: Where to send the digest
4. Click "Preview Digest" to see what the email will look like
5. Click "Save Settings" to activate the schedule

The digest will automatically send at your configured time with:
- Total invoices count
- Total amount and pending amount
- Detailed invoice list with dates and amounts
- Professional HTML formatting

### Viewing Delivery History

After setting up digests, scroll to "Delivery History" to see:
- When each digest was sent
- Delivery status (sent/failed)
- Number of invoices included
- Total amount in the digest

## Architecture

### Tech Stack
- **Frontend**: Streamlit
- **PDF Generation**: ReportLab
- **Scheduler**: APScheduler (persistent background jobs)
- **Email**: SendGrid API
- **Database**: SQLite (ORM: SQLAlchemy)
- **Templates**: Jinja2

### Project Structure
```
/workspace/
├── streamlit_invoice_generator.py  # Main application
├── digest/                          # Digest functionality
│   ├── models.py                    # Database models
│   ├── scheduler.py                 # Job scheduling
│   ├── email_sender.py              # Email integration
│   ├── content_generator.py         # Digest generation
│   ├── settings_manager.py          # Settings CRUD
│   ├── invoice_tracker.py           # Invoice registry
│   └── ui_components.py             # Streamlit UI
├── templates/                       # Email templates
│   ├── digest_email.html
│   └── digest_email.txt
├── config/                          # Configuration
│   ├── email_config.py
│   └── scheduler_config.py
├── tests/                           # Test suite
└── database/                        # SQLite databases
```

## Configuration

### Environment Variables

Create a `.env` file with:

```env
# Required for email digests
SENDGRID_API_KEY=your_sendgrid_api_key

# Optional customization
SENDER_EMAIL=noreply@your-domain.com
SENDER_NAME=Invoice Generator
```

### Timezone Support

The digest system supports all major timezones:
- America/New_York
- America/Chicago
- America/Los_Angeles
- Europe/London
- Asia/Tokyo
- UTC
- And many more...

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=digest --cov-report=html

# Run specific test file
pytest tests/test_settings_manager.py
```

## Troubleshooting

### Digest emails not sending?

1. **Check SendGrid configuration**:
   - Verify `SENDGRID_API_KEY` is set correctly
   - Check API key has sending permissions
   - Verify sender email is verified in SendGrid

2. **Check delivery history**:
   - Look for error messages in the delivery history
   - Check SendGrid dashboard for delivery status

3. **Check scheduler**:
   - Ensure scheduler initialized on startup
   - Check logs for scheduling errors
   - Verify job is scheduled: look at "Next digest" time

### Invoices not appearing in digest?

- Invoices must be generated AFTER digest settings are created
- Check that user_id (full name) matches between invoice and settings
- Verify invoice dates fall within the digest period

## License

MIT License

## Contributing

Contributions welcome! Please submit pull requests with:
- Clear description of changes
- Tests for new functionality
- Updated documentation
