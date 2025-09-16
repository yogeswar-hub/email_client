from config.logger_manager import LoggerManager
import boto3
from botocore.exceptions import ClientError

logger = LoggerManager.setup_logger(__name__)

class S3FileManager:
    def __init__(self, s3_client=None):
        self.s3_client = s3_client or boto3.client('s3')

    def move_file_to_sent_folder(self, bucket, csv_key, sent_folder):
        try:
            filename = csv_key.split('/')[-1]
            destination_key = f"{sent_folder}{filename}"
            copy_source = {'Bucket': bucket, 'Key': csv_key}
            self.s3_client.copy_object(CopySource=copy_source, Bucket=bucket, Key=destination_key)
            self.s3_client.delete_object(Bucket=bucket, Key=csv_key)
            logger.info(f"Successfully moved {csv_key} to {destination_key}")
        except ClientError as e:
            logger.error(f"Error moving file {csv_key}: {str(e)}")
            raise

    def read_file_from_s3(self, bucket, file_key):
        try:
            logger.info(f"Reading file: {file_key} from bucket: {bucket}")
            obj = self.s3_client.get_object(Bucket=bucket, Key=file_key)
            content = obj['Body'].read()
            logger.info(f"Loaded content type: {type(content)}")
            return content.decode('utf-8')
        except ClientError as e:
            logger.error(f"ERROR: Could not read {file_key} from S3: {str(e)}")
            raise

    def list_files_in_s3(self, bucket, prefix):
        try:
            logger.info(f"Listing files in bucket: {bucket} with prefix: {prefix}")
            response = self.s3_client.list_objects_v2(Bucket=bucket, Prefix=prefix)
            files = [obj['Key'] for obj in response.get('Contents', [])]
            logger.info(f"Found files: {files}")
            return files
        except ClientError as e:
            logger.error(f"ERROR: Could not list files in bucket {bucket}: {str(e)}")
            raise