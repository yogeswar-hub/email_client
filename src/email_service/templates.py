import boto3
from config.logger_manager import LoggerManager

logger = LoggerManager.setup_logger(__name__)

class EmailTemplateManager:
    def __init__(self, logger=logger, s3_client=None):
        self.logger = logger
        self.s3_client = s3_client or boto3.client('s3')

    def read_email_template_from_s3(self, file_key, bucket_name):
        try:
            self.logger.info(f"Reading email template: {file_key} from bucket: {bucket_name}")
            obj = self.s3_client.get_object(Bucket=bucket_name, Key=file_key)
            content = obj['Body'].read().decode('utf-8')
            self.logger.debug(f"Successfully read template {file_key} (length: {len(content)})")
            return content
        except Exception as e:
            self.logger.error(f"Error reading template {file_key} from S3: {str(e)}")
            raise

    @staticmethod
    def convert_plain_to_html(plain_text):
        logger.debug("Converting plain text to HTML template")
        if isinstance(plain_text, bytes):
            plain_text = plain_text.decode('utf-8')
        lines = plain_text.strip().split('\n')
        html_lines = [f"<p>{line.strip()}</p>" for line in lines if line.strip()]
        html_content = "<html><body>" + ''.join(html_lines) + "</body></html>"
        logger.debug(f"HTML conversion complete (length: {len(html_content)})")
        return html_content