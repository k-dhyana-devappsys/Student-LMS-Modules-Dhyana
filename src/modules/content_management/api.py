"""Content Management API endpoints — upload, presigned URLs, and SCORM import.

Provides endpoints for uploading learning content (video, PDF, SCORM packages),
generating presigned URLs for direct browser uploads to S3/MinIO, and importing
SCORM packages into the course catalog.
"""

from fastapi import APIRouter, Depends, UploadFile, File

router = APIRouter(prefix="/content", tags=["content_management"])

#send json to backend 
@router.post("/")
async def send_json_to_backend(data: dict):
    """Send JSON data from the frontend."""
    # TODO: Implement JSON data handling
    ...

#recive json data to frontend
@router.get("/")
async def receive_json_from_backend():
    """Receive JSON data from the backend."""
    # TODO: Implement JSON data handling







