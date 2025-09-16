class EmailSender:
    def __init__(self, smtp_server, smtp_port, smtp_username, smtp_password, from_email, default_subject=None):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password
        self.from_email = from_email
        self.default_subject = default_subject

    def send_email(self, recipient_email, html_body, plain_body, from_email=None, subject=None):
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        import logging

        # use root logger or LoggerManager configured logger; do not change level here
        logger = logging.getLogger(__name__)

        subject = subject or self.default_subject or ''
        from_addr = from_email or self.from_email

        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = from_addr
            msg['To'] = recipient_email

            part1 = MIMEText(plain_body, 'plain')
            part2 = MIMEText(html_body, 'html')

            msg.attach(part1)
            msg.attach(part2)

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.ehlo()
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.sendmail(from_addr, recipient_email, msg.as_string())

            logger.info(f"Email sent successfully to {recipient_email} from {from_addr}")
        except Exception as e:
            logger.error(f"Error sending email to {recipient_email}: {str(e)}")
            raise