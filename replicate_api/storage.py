import os
import io
from urllib.parse import urlparse
from django.conf import settings
from b2sdk.v2 import InMemoryAccountInfo, B2Api
import requests


class BackblazeB2Storage:
    def __init__(self):
        self.endpoint = settings.B2_ENDPOINT
        self.region = settings.B2_REGION
        self.bucket_name = settings.B2_BUCKET
        self.bucket_id = settings.B2_BUCKET_ID
        self.key_id = settings.B2_KEY_ID
        self.app_key = settings.B2_APP_KEY
        self.public_url = settings.B2_PUBLIC_URL
        
        if not all([self.key_id, self.app_key, self.bucket_name, self.bucket_id]):
            raise ValueError("Backblaze B2 credentials not properly configured")
        
        self.info = InMemoryAccountInfo()
        self.b2_api = B2Api(self.info)
        self.b2_api.authorize_account("production", self.key_id, self.app_key)
        self.bucket = self.b2_api.get_bucket_by_name(self.bucket_name)
    
    def upload_file(self, file_content, file_name, content_type='application/octet-stream'):
        """
        Upload a file to Backblaze B2
        
        Args:
            file_content: File content as bytes or file-like object
            file_name: Name to give the file in B2
            content_type: MIME type of the file
        
        Returns:
            str: Public URL of the uploaded file
        """
        if isinstance(file_content, bytes):
            file_content = io.BytesIO(file_content)
        
        file_info = self.bucket.upload(
            file_content,
            file_name,
            content_type=content_type
        )
        
        return self.get_public_url(file_name)
    
    def upload_from_url(self, url, file_name):
        """
        Download a file from a URL and upload it to Backblaze B2
        
        Args:
            url: URL to download the file from
            file_name: Name to give the file in B2
        
        Returns:
            str: Public URL of the uploaded file
        """
        response = requests.get(url)
        response.raise_for_status()
        
        content_type = response.headers.get('content-type', 'application/octet-stream')
        
        return self.upload_file(response.content, file_name, content_type)
    
    def delete_file(self, file_name):
        """
        Delete a file from Backblaze B2
        
        Args:
            file_name: Name of the file to delete
        
        Returns:
            bool: True if successful
        """
        try:
            file_version = self.bucket.get_file_info_by_name(file_name)
            self.bucket.delete_file_version(file_version.id_, file_name)
            return True
        except Exception:
            return False
    
    def get_public_url(self, file_name):
        """
        Get the public URL for a file in B2 using the configured public URL
        
        Args:
            file_name: Name of the file
        
        Returns:
            str: Public URL of the file
        """
        return f"{self.public_url}/{file_name}"
    
    def get_file_url(self, file_name):
        """
        Get the public URL for a file in B2 (alias for get_public_url)
        
        Args:
            file_name: Name of the file
        
        Returns:
            str: Public URL of the file
        """
        return self.get_public_url(file_name)
    
    def file_exists(self, file_name):
        """
        Check if a file exists in B2
        
        Args:
            file_name: Name of the file to check
        
        Returns:
            bool: True if file exists
        """
        try:
            self.bucket.get_file_info_by_name(file_name)
            return True
        except Exception:
            return False
    
    def get_bucket_info(self):
        """
        Get bucket information for debugging
        
        Returns:
            dict: Bucket configuration info
        """
        return {
            'endpoint': self.endpoint,
            'region': self.region,
            'bucket_name': self.bucket_name,
            'bucket_id': self.bucket_id,
            'public_url': self.public_url
        }