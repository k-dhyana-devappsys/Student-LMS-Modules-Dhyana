"""Storage abstraction — S3/MinIO storage client for content management.

Provides a unified interface for file storage operations that works with
both AWS S3 and MinIO (for local/on-premise deployments).
"""


class StorageService:
    """Abstraction layer over S3-compatible object storage.

    Supports both AWS S3 and MinIO backends with a unified interface
    for upload, download, presigned URL generation, and deletion.

    TODO: Inject boto3 client or MinIO client, configure from settings.
    """

    def __init__(self) -> None:
        # TODO: Accept S3/MinIO client configuration
        self.bucket_name = ""
        ...

    async def upload_file(self, file_data, key: str, content_type: str = "") -> str:
        """Upload a file to object storage.

        TODO: Upload to S3/MinIO, return the storage key/URL.

        Args:
            file_data: The file content (bytes or file-like object).
            key: The storage key (path) for the file.
            content_type: MIME type of the file.

        Returns:
            str: The storage URL or key of the uploaded file.
        """
        # TODO: Implement file upload
        ...

    async def generate_presigned_upload_url(self, key: str, content_type: str, expires_in: int = 3600) -> str:
        """Generate a presigned PUT URL for direct browser upload.

        TODO: Generate presigned URL with conditions (content type, max size).

        Args:
            key: The storage key for the upload.
            content_type: Expected MIME type.
            expires_in: URL expiration in seconds.

        Returns:
            str: Presigned upload URL.
        """
        # TODO: Implement presigned URL generation
        ...

    async def generate_presigned_download_url(self, key: str, expires_in: int = 3600) -> str:
        """Generate a presigned GET URL for content download.

        TODO: Generate presigned URL for time-limited access.

        Args:
            key: The storage key of the file.
            expires_in: URL expiration in seconds.

        Returns:
            str: Presigned download URL.
        """
        # TODO: Implement presigned download URL
        ...

    async def delete_file(self, key: str) -> None:
        """Delete a file from object storage.

        TODO: Delete object by key, handle not-found gracefully.

        Args:
            key: The storage key of the file to delete.
        """
        # TODO: Implement file deletion
        ...

    async def file_exists(self, key: str) -> bool:
        """Check if a file exists in storage.

        TODO: HEAD request to check existence.

        Args:
            key: The storage key to check.

        Returns:
            bool: True if file exists.
        """
        # TODO: Implement existence check
        ...
