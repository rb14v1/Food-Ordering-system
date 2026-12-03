from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, UploadFile, status

from app.core.deps import require_roles
from app.core.exceptions import BadRequestException
from app.models.enums import UserRole

router = APIRouter(prefix="/uploads", tags=["File Uploads"])

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
ALLOWED_CONTENT_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def _has_valid_magic_bytes(content: bytes, content_type: str) -> bool:
    if content_type == "image/jpeg":
        return content.startswith(b"\xff\xd8\xff")
    if content_type == "image/png":
        return content.startswith(b"\x89PNG\r\n\x1a\n")
    if content_type == "image/gif":
        return content.startswith((b"GIF87a", b"GIF89a"))
    if content_type == "image/webp":
        return len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP"
    return False


@router.post(
    "/image",
    status_code=status.HTTP_201_CREATED,
    summary="Upload a restaurant or food item image",
)
async def upload_image(
    file: UploadFile = File(...),
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
) -> dict[str, str]:
    ext = ALLOWED_CONTENT_TYPES.get(file.content_type or "")
    if not ext:
        raise BadRequestException(
            "Unsupported image type. Allowed: JPEG, PNG, WEBP, GIF."
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise BadRequestException("Image exceeds maximum allowed size of 5 MB")
    if not _has_valid_magic_bytes(content, file.content_type or ""):
        raise BadRequestException("File content does not match declared image type")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{ext}"
    file_path = UPLOAD_DIR / filename
    file_path.write_bytes(content)

    return {"url": f"/uploads/{filename}", "filename": filename}
