import os

class Config:
    # AWS S3 and SES Configuration
    S3_CLIENT = None  # This will be initialized in the S3 client module

    # S3 Bucket Names (must be set in the environment)
    CAMPAIGN_RECEIVER_BUCKET = os.getenv('CAMPAIGN_RECEIVER_BUCKET')
    EMAIL_CONTENT_BUCKET = os.getenv('EMAIL_CONTENT_BUCKET')

    # S3 folder structure (must be set in the environment)
    EMAILS_TO_SEND_FOLDER = os.getenv('EMAILS_TO_SEND_FOLDER')
    SENT_EMAILS_FOLDER = os.getenv('SENT_EMAILS_FOLDER')

    # Email Configuration (must be set in the environment)
    SMTP_SERVER = os.getenv('SMTP_SERVER')
    SMTP_PORT = int(os.getenv('SMTP_PORT')) if os.getenv('SMTP_PORT') else None
    SMTP_USERNAME = os.getenv('SMTP_USERNAME')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
    FROM_EMAIL = os.getenv('FROM_EMAIL')
    EMAIL_SUBJECT = os.getenv('EMAIL_SUBJECT')