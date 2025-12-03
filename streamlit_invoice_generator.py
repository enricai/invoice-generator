#!/usr/bin/env python3
"""
Streamlit Monthly/Bi-Monthly Invoice PDF Generator
A web application for generating professional invoices in PDF format.
Supports monthly invoices or bi-monthly invoices (two per month: 1-15 and 16-end).
Users can input their information through a web interface and download generated invoices.
"""

import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from datetime import datetime, date
import os
import calendar
import tempfile
import zipfile
from io import BytesIO

# Import digest functionality
try:
    from digest import ui_components, scheduler, invoice_tracker
    DIGEST_AVAILABLE = True
except ImportError as e:
    DIGEST_AVAILABLE = False
    import logging
    logging.warning(f"Digest functionality not available: {e}")

class InvoiceGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()

    def setup_custom_styles(self):
        """Set up custom paragraph styles for the invoice."""
        self.styles.add(ParagraphStyle(
            name='InvoiceTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER
        ))

        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=20
        ))

        self.styles.add(ParagraphStyle(
            name='InvoiceDetails',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=6
        ))

        self.styles.add(ParagraphStyle(
            name='TotalAmount',
            parent=self.styles['Normal'],
            fontSize=14,
            spaceBefore=20,
            spaceAfter=20,
            fontName='Helvetica-Bold'
        ))

    def generate_invoice_number(self, initials, year, month, period=None):
        """
        Generate invoice number in format: INITIALS-YEAR-MONTH[-PERIOD]

        Args:
            initials: User's initials
            year: Year as integer
            month: Month as integer (1-12)
            period: Optional period number (1 or 2) for bi-monthly invoices
        """
        base_number = f"{initials.upper()}-{year}-{month:02d}"
        if period is not None:
            return f"{base_number}-{period}"
        return base_number

    def create_invoice(self, invoice_data, output_filename=None):
        """
        Create a PDF invoice with the provided data.

        Args:
            invoice_data (dict): Dictionary containing all invoice information
            output_filename (str): Optional custom filename for the PDF
        """

        # Generate filename if not provided
        if not output_filename:
            invoice_num = self.generate_invoice_number(
                invoice_data['initials'],
                invoice_data['year'],
                invoice_data['month'],
                invoice_data.get('period')
            )
            output_filename = f"Invoice_{invoice_num}.pdf"

        # Create PDF document
        doc = SimpleDocTemplate(
            output_filename,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )

        # Build the invoice content
        story = []

        # Invoice title and number
        invoice_number = self.generate_invoice_number(
            invoice_data['initials'],
            invoice_data['year'],
            invoice_data['month'],
            invoice_data.get('period')
        )

        story.append(Paragraph("INVOICE", self.styles['InvoiceTitle']))
        story.append(Spacer(1, 12))

        # Invoice details
        story.append(Paragraph(f"<b>Invoice Number:</b> {invoice_number}", self.styles['InvoiceDetails']))
        story.append(Paragraph(f"<b>Date:</b> {invoice_data['date']}", self.styles['InvoiceDetails']))
        story.append(Spacer(1, 20))

        # Bill To section
        story.append(Paragraph("Bill To:", self.styles['SectionHeader']))
        story.append(Paragraph("Enric INC", self.styles['InvoiceDetails']))
        story.append(Paragraph("858 S BEDFORD ST UNIT 401, LOS ANGELES, CA 90035", self.styles['InvoiceDetails']))
        story.append(Paragraph("Employer Identification Number: 93-2675530", self.styles['InvoiceDetails']))
        story.append(Spacer(1, 20))

        # From section
        story.append(Paragraph("From:", self.styles['SectionHeader']))
        story.append(Paragraph(f"<b>{invoice_data['full_name']}</b>", self.styles['InvoiceDetails']))
        story.append(Paragraph(f"{invoice_data['id_number']}", self.styles['InvoiceDetails']))
        story.append(Paragraph(f"Email: {invoice_data['email']}", self.styles['InvoiceDetails']))
        story.append(Paragraph(f"Address: {invoice_data['address']}", self.styles['InvoiceDetails']))
        story.append(Spacer(1, 20))

        # Services table
        story.append(Paragraph("Description of Services:", self.styles['SectionHeader']))

        # Create services table
        service_data = [
            ['Service Description', 'Period', 'Amount (USD)'],
            [invoice_data['service_description'],
             invoice_data.get('period_display', f"{invoice_data['month_name']} {invoice_data['year']}"),
             f"${invoice_data['amount']:,.2f}"]
        ]

        service_table = Table(service_data, colWidths=[3*inch, 1.5*inch, 1.5*inch])
        service_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTSIZE', (0, 1), (-1, -1), 11),
        ]))

        story.append(service_table)
        story.append(Spacer(1, 20))

        # Total amount
        story.append(Paragraph(f"<b>Total Due: ${invoice_data['amount']:,.2f} USD</b>", self.styles['TotalAmount']))
        story.append(Spacer(1, 12))

        # Payment method
        story.append(Paragraph(f"<b>Payment Method:</b> {invoice_data['payment_method']}", self.styles['InvoiceDetails']))

        # Add signature section using the dedicated method
        self.add_signature_section(story, invoice_data)

        # Build PDF
        doc.build(story)
        return output_filename

    def add_signature_section(self, story, invoice_data):
        """Add signature section with optional signature image."""
        story.append(Spacer(1, 40))

        if invoice_data.get('signature_image') and os.path.exists(invoice_data['signature_image']):
            try:
                # Add signature image
                sig_img = Image(invoice_data['signature_image'])

                # Scale the image to reasonable size (max 2 inches wide, 1 inch tall)
                img_width, img_height = sig_img.imageWidth, sig_img.imageHeight
                max_width, max_height = 2*inch, 1*inch

                # Calculate scaling factor
                scale_factor = min(max_width/img_width, max_height/img_height, 1.0)
                sig_img.drawWidth = img_width * scale_factor
                sig_img.drawHeight = img_height * scale_factor

                # Align image to the left
                sig_img.hAlign = 'LEFT'

                story.append(sig_img)
                story.append(Spacer(1, 6))

                # Add name below signature
                story.append(Paragraph(f"{invoice_data['full_name']}", self.styles['InvoiceDetails']))

            except Exception as e:
                st.warning(f"Could not load signature image: {e}")
                # Fall back to text signature
                story.append(Paragraph("_" * 50, self.styles['InvoiceDetails']))
                story.append(Paragraph(f"{invoice_data['full_name']}", self.styles['InvoiceDetails']))
        else:
            # Text signature line
            story.append(Paragraph("_" * 50, self.styles['InvoiceDetails']))
            story.append(Paragraph(f"{invoice_data['full_name']}", self.styles['InvoiceDetails']))


def parse_date_string(date_str):
    """Parse date string in YYYY-MM format and return year, month."""
    try:
        year, month = date_str.split('-')
        year = int(year)
        month = int(month)
        if not (1 <= month <= 12):
            raise ValueError(f"Month must be between 1 and 12, got {month}")
        return year, month
    except ValueError as e:
        raise ValueError(f"Invalid date format '{date_str}'. Expected YYYY-MM format. {e}")


def generate_date_range(start_date, end_date):
    """Generate list of (year, month) tuples for the date range."""
    start_year, start_month = parse_date_string(start_date)
    end_year, end_month = parse_date_string(end_date)

    dates = []
    current_year, current_month = start_year, start_month

    while (current_year, current_month) <= (end_year, end_month):
        dates.append((current_year, current_month))

        # Move to next month
        current_month += 1
        if current_month > 12:
            current_month = 1
            current_year += 1

    return dates


def generate_bimonthly_date_range(start_date, end_date):
    """
    Generate list of (year, month, period) tuples for bi-monthly invoices.

    Args:
        start_date: Start date in YYYY-MM format
        end_date: End date in YYYY-MM format

    Returns:
        List of tuples: (year, month, period) where period is 1 or 2
    """
    start_year, start_month = parse_date_string(start_date)
    end_year, end_month = parse_date_string(end_date)

    dates = []
    current_year, current_month = start_year, start_month

    while (current_year, current_month) <= (end_year, end_month):
        dates.append((current_year, current_month, 1))  # First period
        dates.append((current_year, current_month, 2))  # Second period

        # Move to next month
        current_month += 1
        if current_month > 12:
            current_month = 1
            current_year += 1

    return dates


def get_month_name(month_number):
    """Convert month number to name."""
    return calendar.month_name[month_number] if 1 <= month_number <= 12 else "Unknown"


def get_initials_from_name(full_name):
    """Extract initials from full name."""
    words = full_name.strip().split()
    initials = ''.join([word[0].upper() for word in words if word])
    return initials


def get_period_info(year, month, period):
    """
    Get period-specific date information for bi-monthly invoices.

    Args:
        year: Year as integer
        month: Month as integer (1-12)
        period: Period number (1 or 2)

    Returns:
        Dictionary with keys:
        - start_day: First day of period
        - end_day: Last day of period
        - invoice_day: Day for invoice date
        - period_display: Display string (e.g., "January 1-15, 2025")
    """
    last_day = calendar.monthrange(year, month)[1]
    month_name = calendar.month_name[month]

    if period == 1:
        return {
            'start_day': 1,
            'end_day': 15,
            'invoice_day': 15,
            'period_display': f"{month_name} 1-15, {year}"
        }
    else:  # period == 2
        return {
            'start_day': 16,
            'end_day': last_day,
            'invoice_day': last_day,
            'period_display': f"{month_name} 16-{last_day}, {year}"
        }


def create_zip_file(file_paths):
    """Create a ZIP file containing all generated invoices."""
    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for file_path in file_paths:
            if os.path.exists(file_path):
                zip_file.write(file_path, os.path.basename(file_path))
    zip_buffer.seek(0)
    return zip_buffer


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Invoice Generator",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("📄 Professional Invoice Generator")
    st.markdown("Generate professional PDF invoices for single months or date ranges.")

    # Sidebar for input
    with st.sidebar:
        st.header("Invoice Information")

        # Date range selection
        st.subheader("📅 Date Range")
        col1, col2 = st.columns(2)

        with col1:
            start_year = st.selectbox(
                "Start Year",
                options=list(range(2020, 2030)),
                index=5  # Default to 2025
            )
            start_month = st.selectbox(
                "Start Month",
                options=list(range(1, 13)),
                format_func=lambda x: f"{x:02d} - {calendar.month_name[x]}",
                index=datetime.now().month - 1
            )

        with col2:
            end_year = st.selectbox(
                "End Year",
                options=list(range(2020, 2030)),
                index=5  # Default to 2025
            )
            end_month = st.selectbox(
                "End Month",
                options=list(range(1, 13)),
                format_func=lambda x: f"{x:02d} - {calendar.month_name[x]}",
                index=datetime.now().month - 1
            )

        single_invoice = st.checkbox("Generate single invoice (use start date only)", value=True)

        # Payment period selection (Monthly or Bi-Monthly)
        payment_period = st.selectbox(
            "Payment Period",
            options=["Monthly", "Bi-Monthly"],
            index=0,  # Default to Monthly for backward compatibility
            help="Monthly: One invoice per month. Bi-Monthly: Two invoices per month (1-15 and 16-end)"
        )

        st.subheader("👤 Personal Information")
        full_name = st.text_input("Full Name *", placeholder="John Doe")
        id_number = st.text_input("ID Number *", placeholder="123456789")
        email = st.text_input("Email Address *", placeholder="john.doe@email.com")
        address = st.text_area("Address *", placeholder="123 Main St, City, State, ZIP")

        st.subheader("💼 Service Information")
        service_description = st.text_input("Service Description *", placeholder="Consulting Services")
        amount = st.number_input("Amount (USD) *", min_value=0.0, value=1000.0, step=0.01)
        payment_method = st.selectbox(
            "Payment Method",
            options=["Direct Deposit", "Check", "Wire Transfer", "PayPal", "Other"],
            index=0
        )

        st.subheader("✍️ Signature")
        signature_file = st.file_uploader(
            "Upload Signature Image (Optional)",
            type=['png', 'jpg', 'jpeg', 'gif'],
            help="Upload your signature image to include in the invoice"
        )

        # Digest Settings Section
        if DIGEST_AVAILABLE:
            st.markdown("---")
            ui_components.render_digest_settings(
                user_id=full_name if full_name else "guest",
                email=email if email else ""
            )

    # Main content area
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Invoice Preview")

        # Validate required fields
        required_fields = [full_name, id_number, email, address, service_description]
        missing_fields = []

        if not full_name:
            missing_fields.append("Full Name")
        if not id_number:
            missing_fields.append("ID Number")
        if not email:
            missing_fields.append("Email Address")
        if not address:
            missing_fields.append("Address")
        if not service_description:
            missing_fields.append("Service Description")

        if missing_fields:
            st.warning(f"Please fill in the following required fields: {', '.join(missing_fields)}")
        else:
            # Calculate date range
            start_date_str = f"{start_year}-{start_month:02d}"
            if single_invoice:
                end_date_str = start_date_str
                date_info = f"**Date:** {calendar.month_name[start_month]} {start_year}"
            else:
                end_date_str = f"{end_year}-{end_month:02d}"
                date_info = f"**Date Range:** {calendar.month_name[start_month]} {start_year} to {calendar.month_name[end_month]} {end_year}"

            try:
                # Generate date range based on payment period
                if payment_period == "Bi-Monthly":
                    date_range = generate_bimonthly_date_range(start_date_str, end_date_str)
                else:
                    date_range = generate_date_range(start_date_str, end_date_str)

                initials = get_initials_from_name(full_name)

                # Calculate amount per invoice
                amount_per_invoice = amount / 2 if payment_period == "Bi-Monthly" else amount

                # Display preview information
                st.info(f"""
                **Invoice Summary:**
                - {date_info}
                - **Payment Period:** {payment_period}
                - **Invoices to generate:** {len(date_range)}
                - **Amount per invoice:** ${amount_per_invoice:,.2f}
                - **Total amount:** ${amount_per_invoice * len(date_range):,.2f}
                - **Initials:** {initials}
                """)

                # Show invoice numbers that will be generated
                with st.expander("📋 Invoice Numbers to be Generated"):
                    if payment_period == "Bi-Monthly":
                        for year, month, period in date_range:
                            period_info = get_period_info(year, month, period)
                            invoice_num = f"{initials.upper()}-{year}-{month:02d}-{period}"
                            st.text(f"Invoice_{invoice_num}.pdf - {period_info['period_display']}")
                    else:
                        for year, month in date_range:
                            invoice_num = f"{initials.upper()}-{year}-{month:02d}"
                            st.text(f"Invoice_{invoice_num}.pdf - {calendar.month_name[month]} {year}")

            except ValueError as e:
                st.error(f"Date range error: {e}")

    with col2:
        st.subheader("Generate Invoices")

        if st.button("🚀 Generate Invoices", type="primary", disabled=bool(missing_fields)):
            if not missing_fields:
                try:
                    # Calculate date range
                    start_date_str = f"{start_year}-{start_month:02d}"
                    end_date_str = start_date_str if single_invoice else f"{end_year}-{end_month:02d}"

                    # Generate date range based on payment period
                    if payment_period == "Bi-Monthly":
                        date_range = generate_bimonthly_date_range(start_date_str, end_date_str)
                    else:
                        date_range = generate_date_range(start_date_str, end_date_str)

                    initials = get_initials_from_name(full_name)

                    # Create temporary directory for files
                    temp_dir = tempfile.mkdtemp()

                    # Save signature file if uploaded
                    signature_path = None
                    if signature_file is not None:
                        signature_path = os.path.join(temp_dir, f"signature.{signature_file.name.split('.')[-1]}")
                        with open(signature_path, "wb") as f:
                            f.write(signature_file.getbuffer())

                    # Generate invoices
                    generator = InvoiceGenerator()
                    generated_files = []

                    # Calculate amount per invoice
                    amount_per_invoice = amount / 2 if payment_period == "Bi-Monthly" else amount

                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    for i, date_tuple in enumerate(date_range):
                        # Unpack date tuple based on payment period
                        if payment_period == "Bi-Monthly":
                            year, month, period = date_tuple
                            period_info = get_period_info(year, month, period)
                            invoice_day = period_info['invoice_day']
                            period_display = period_info['period_display']
                        else:
                            year, month = date_tuple
                            period = None
                            invoice_day = calendar.monthrange(year, month)[1]
                            period_display = None

                        # Update progress
                        progress = (i + 1) / len(date_range)
                        progress_bar.progress(progress)
                        status_text.text(f"Generating invoice {i + 1} of {len(date_range)}...")

                        # Calculate invoice date
                        invoice_date = datetime(year, month, invoice_day).strftime("%B %d, %Y")

                        # Prepare invoice data
                        invoice_data = {
                            'initials': initials,
                            'year': year,
                            'month': month,
                            'period': period,
                            'month_name': get_month_name(month),
                            'date': invoice_date,
                            'full_name': full_name,
                            'id_number': id_number,
                            'email': email,
                            'address': address,
                            'service_description': service_description,
                            'amount': amount_per_invoice,
                            'payment_method': payment_method,
                            'signature_image': signature_path
                        }

                        # Add period display for bi-monthly
                        if period_display:
                            invoice_data['period_display'] = period_display

                        # Generate filename with period suffix
                        invoice_num = generator.generate_invoice_number(initials, year, month, period)
                        output_filename = os.path.join(temp_dir, f"Invoice_{invoice_num}.pdf")

                        # Generate the invoice
                        generated_file = generator.create_invoice(invoice_data, output_filename)
                        generated_files.append(generated_file)

                        # Register invoice in digest system if available
                        if DIGEST_AVAILABLE:
                            try:
                                invoice_tracker.register_invoice(
                                    invoice_number=invoice_num,
                                    user_id=full_name,
                                    invoice_date=datetime(year, month, invoice_day).date(),
                                    amount=amount_per_invoice,
                                    service_description=service_description,
                                    payment_method=payment_method,
                                    period_type='bimonthly' if payment_period == "Bi-Monthly" else 'monthly',
                                    period=period_display if period_display else f"{get_month_name(month)} {year}"
                                )
                            except Exception as e:
                                logging.warning(f"Failed to register invoice in digest system: {e}")

                    progress_bar.progress(1.0)
                    status_text.text("All invoices generated successfully! ✅")

                    st.success(f"Successfully generated {len(generated_files)} invoices!")

                    # Provide download options
                    if len(generated_files) == 1:
                        # Single file download
                        with open(generated_files[0], "rb") as file:
                            st.download_button(
                                label="📥 Download Invoice",
                                data=file.read(),
                                file_name=os.path.basename(generated_files[0]),
                                mime="application/pdf"
                            )
                    else:
                        # Multiple files - create ZIP
                        zip_buffer = create_zip_file(generated_files)
                        st.download_button(
                            label="📥 Download All Invoices (ZIP)",
                            data=zip_buffer.getvalue(),
                            file_name=f"Invoices_{initials}_{start_date_str}_to_{end_date_str}.zip",
                            mime="application/zip"
                        )

                    # Show individual download options for multiple files
                    if len(generated_files) > 1:
                        with st.expander("📁 Download Individual Files"):
                            for file_path in generated_files:
                                with open(file_path, "rb") as file:
                                    st.download_button(
                                        label=f"📄 {os.path.basename(file_path)}",
                                        data=file.read(),
                                        file_name=os.path.basename(file_path),
                                        mime="application/pdf",
                                        key=f"download_{os.path.basename(file_path)}"
                                    )

                except Exception as e:
                    st.error(f"An error occurred while generating invoices: {e}")
            else:
                st.error("Please fill in all required fields before generating invoices.")

    # Footer
    st.markdown("---")
    st.markdown("**Invoice Generator** - Generate professional PDF invoices with ease")


if __name__ == "__main__":
    # Initialize digest scheduler on startup
    if DIGEST_AVAILABLE:
        try:
            scheduler.initialize()
        except Exception as e:
            import logging
            logging.error(f"Failed to initialize digest scheduler: {e}")

    main()
