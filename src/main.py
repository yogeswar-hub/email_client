import logging
import json

from config.settings import Config
from email_service.sender import EmailSender
from campaign.processor import CampaignProcessor
from s3_service.client import S3Client

def main(event=None):
    # rely on LoggerManager for logger configuration
    logger = __import__("config.logger_manager", fromlist=["LoggerManager"]).LoggerManager.setup_logger(__name__)

    logger.info("Initializing S3 Client...")
    s3_client = S3Client()

    logger.info("Setting up Email Sender...")
    email_sender = EmailSender(
        Config.SMTP_SERVER,
        Config.SMTP_PORT,
        Config.SMTP_USERNAME,
        Config.SMTP_PASSWORD,
        Config.FROM_EMAIL,
        Config.EMAIL_SUBJECT
    )

    logger.info("Starting Campaign Processor...")
    campaign_processor = CampaignProcessor(
        s3_client.client,
        email_sender,
        Config.CAMPAIGN_RECEIVER_BUCKET,
        Config.EMAILS_TO_SEND_FOLDER,
        Config.SENT_EMAILS_FOLDER
    )

    # determine files to process from event (prefer event records) or list folder
    files_to_process = []
    if event:
        records = event.get('Records') or []
        for rec in records:
            try:
                files_to_process.append(rec['s3']['object']['key'])
            except Exception:
                continue

    if not files_to_process:
        files_to_process = s3_client.list_files(Config.EMAILS_TO_SEND_FOLDER) or []

    aggregate = {
        "files_processed": 0,
        "total_successful": 0,
        "total_failed": 0,
        "successful_emails": [],
        "failed_emails": [],
        "file_results": {}
    }

    for file_key in files_to_process:
        aggregate["files_processed"] += 1
        try:
            result = campaign_processor.process_file(file_key)
            if isinstance(result, dict):
                s = int(result.get("successful", 0))
                f = int(result.get("failed", 0))
                aggregate["total_successful"] += s
                aggregate["total_failed"] += f
                aggregate["successful_emails"].extend(result.get("successful_list", []))
                aggregate["failed_emails"].extend(result.get("failed_list", []))
                aggregate["file_results"][file_key] = {"successful": s, "failed": f}
            else:
                aggregate["file_results"][file_key] = {"result": result}
        except Exception as e:
            logger.error(f"Error processing {file_key}: {str(e)}")
            aggregate["file_results"][file_key] = {"error": str(e)}

    logger.info(f"Aggregate stats: files={aggregate['files_processed']} successful={aggregate['total_successful']} failed={aggregate['total_failed']}")
    return aggregate

def handler(event, context):
    logger = __import__("config.logger_manager", fromlist=["LoggerManager"]).LoggerManager.setup_logger(__name__)
    logger.info(f"Lambda invoked, requestId={getattr(context,'aws_request_id','local')}")
    stats = main(event)
    # return stats in Lambda response body
    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Campaign processing complete",
            "stats": stats
        })
    }

if __name__ == "__main__":
    main()
