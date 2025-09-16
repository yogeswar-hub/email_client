import boto3
from config.logger_manager import LoggerManager
from config.settings import Config

logger = LoggerManager.setup_logger(__name__)

class S3Client:
    def __init__(self):
        self.client = boto3.client('s3')
        self.bucket_name = Config.CAMPAIGN_RECEIVER_BUCKET

    def upload_file(self, file_name, object_name=None):
        if object_name is None:
            object_name = file_name
        try:
            self.client.upload_file(file_name, self.bucket_name, object_name)
            logger.info(f"Uploaded {file_name} to {object_name} in bucket {self.bucket_name}")
        except Exception as e:
            logger.error(f"Failed to upload {file_name} to {object_name}: {str(e)}")
            raise

    def download_file(self, object_name, file_name):
        try:
            self.client.download_file(self.bucket_name, object_name, file_name)
            logger.info(f"Downloaded {object_name} to {file_name} from bucket {self.bucket_name}")
        except Exception as e:
            logger.error(f"Failed to download {object_name} to {file_name}: {str(e)}")
            raise

    def list_files(self, prefix=''):
        try:
            response = self.client.list_objects_v2(Bucket=self.bucket_name, Prefix=prefix)
            files = [obj['Key'] for obj in response.get('Contents', [])]
            logger.info(f"Listed files with prefix '{prefix}': {files}")
            return files
        except Exception as e:
            logger.error(f"Failed to list files with prefix '{prefix}': {str(e)}")
            raise

    def delete_file(self, object_name):
        try:
            self.client.delete_object(Bucket=self.bucket_name, Key=object_name)
            logger.info(f"Deleted {object_name} from bucket {self.bucket_name}")
        except Exception as e:
            logger.error(f"Failed to delete {object_name}: {str(e)}")
            raise