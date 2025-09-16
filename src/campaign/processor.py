from config.logger_manager import LoggerManager
from email_service.templates import EmailTemplateManager
from config.settings import Config
import io
import time
import pandas as pd
from s3_service.file_manager import S3FileManager

logger = LoggerManager.setup_logger(__name__)

class CampaignProcessor:
    def __init__(self, s3_client, email_sender, bucket_name, emails_folder, sent_folder):
        self.s3_client = s3_client
        self.email_sender = email_sender
        self.bucket_name = bucket_name
        self.emails_folder = emails_folder
        self.sent_folder = sent_folder
        self.template_manager = EmailTemplateManager(s3_client=self.s3_client)
        self.file_manager = S3FileManager(s3_client=self.s3_client)

    def process_file(self, key):
        if key.startswith(self.emails_folder) and key.endswith('.csv'):
            result = self.send_emails_from_s3(key)
            # require all records to succeed before moving file
            if isinstance(result, dict):
                successful = int(result.get('successful', 0))
                failed = int(result.get('failed', 0))
                if successful > 0 and failed == 0:
                    self.move_file_to_sent_folder(key)
                else:
                    logger.error(f"File {key} processed: {successful} successful, {failed} failed. File not moved.")
            elif result:
                # backward-compat: boolean True -> at least one success (but not strict all-success)
                self.move_file_to_sent_folder(key)
            return result
        else:
            logger.info(f"Ignoring file {key} - not a CSV in {self.emails_folder} folder")
            return None

    def send_emails_from_s3(self, csv_key):
        csv_obj = self.s3_client.get_object(Bucket=self.bucket_name, Key=csv_key)
        raw_bytes = csv_obj['Body'].read()
        csv_content = self.decode_csv_content(raw_bytes)

        df = pd.read_csv(io.StringIO(csv_content), keep_default_na=False, dtype=str)
        df.columns = df.columns.str.strip().str.lower()
        df = df.apply(lambda s: s.map(lambda x: x.strip() if isinstance(x, str) else x))

        if 'email' not in df.columns:
            raise ValueError("CSV file must contain an 'email' column")

        successful_sends = 0
        failed_sends = 0
        successful_emails = []
        failed_emails = []

        for index, row in df.iterrows():
            try:
                recipient_email = row.get('email')
                recipient_name = row.get('name', 'Valued Customer')
                from_email = row.get('from_email', self.email_sender.from_email)
                subject = row.get('subject', self.email_sender.default_subject)

                plain_key = row.get('plain_template')
                if not plain_key:
                    raise Exception("Plain text template not provided")
                plain_content = self.template_manager.read_email_template_from_s3(plain_key, Config.EMAIL_CONTENT_BUCKET)

                html_key = row.get('html_template')
                if not isinstance(html_key, str) or not html_key.strip():
                    html_content = EmailTemplateManager.convert_plain_to_html(plain_content)
                else:
                    html_content = self.template_manager.read_email_template_from_s3(html_key, Config.EMAIL_CONTENT_BUCKET)

                personalized_html = html_content.replace('{{name}}', recipient_name)
                personalized_plain = plain_content.replace('{{name}}', recipient_name)

                # send
                self.email_sender.send_email(recipient_email, personalized_html, personalized_plain, from_email=from_email, subject=subject)
                successful_sends += 1
                successful_emails.append(recipient_email)

                # optional rate limiting
                if (index + 1) % 10 == 0:
                    time.sleep(1)
                    logger.info(f"Processed {index + 1} emails, pausing for rate limiting...")
            except Exception as e:
                logger.error(f"Failed to send email to {row.get('email', 'UNKNOWN')}: {str(e)}")
                failed_sends += 1
                failed_emails.append(row.get('email', 'UNKNOWN'))

        logger.info(f"Email campaign completed for {csv_key}. Successful: {successful_sends}, Failed: {failed_sends}")
        logger.info(f"Successful Emails: {successful_emails}")
        logger.info(f"Failed Emails: {failed_emails}")

        # also emit a root-logger summary line so CloudWatch shows a consistent summary entry
        import logging
        logging.getLogger().info(f"[SUMMARY] {csv_key} successful={successful_sends} failed={failed_sends}")

        return {"successful": successful_sends, "failed": failed_sends, "successful_list": successful_emails, "failed_list": failed_emails}

    def move_file_to_sent_folder(self, csv_key):
        try:
            self.file_manager.move_file_to_sent_folder(self.bucket_name, csv_key, self.sent_folder)
        except Exception as e:
            logger.error(f"Error moving file {csv_key} to sent folder: {str(e)}")
            raise

    def decode_csv_content(self, raw_bytes):
        try:
            try:
                return raw_bytes.decode('utf-8-sig')
            except UnicodeDecodeError:
                try:
                    return raw_bytes.decode('utf-8')
                except UnicodeDecodeError:
                    return raw_bytes.decode('latin1')
        except Exception as e:
            logger.error(f"Error decoding CSV content: {str(e)}")
            raise