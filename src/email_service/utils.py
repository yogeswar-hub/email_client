from config.logger_manager import LoggerManager

logger = LoggerManager.setup_logger(__name__)

def log_error(message):
    logger.error(message)

def log_info(message):
    logger.info(message)

def handle_exception(e):
    log_error(f"An error occurred: {str(e)}")
    return {'status': 'error', 'message': str(e)}

def validate_email(email):
    import re
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(email_regex, email) is not None

def prepare_email_data(recipient_email, recipient_name, subject, plain_content, html_content):
    return {
        'recipient_email': recipient_email,
        'recipient_name': recipient_name,
        'subject': subject,
        'plain_content': plain_content,
        'html_content': html_content
    }