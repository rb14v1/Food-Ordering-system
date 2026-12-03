from typing import Callable, Dict, Any

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_token
from app.database.mongodb import get_database
from app.models.enums import UserRole
from app.utils.common import parse_object_id, serialize_doc

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> Dict[str, Any]:
    """Validate Bearer JWT and return the active user document."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedException("Missing or invalid authorization header")

    try:
        payload = decode_token(credentials.credentials)
    except InvalidTokenError as exc:
        raise UnauthorizedException("Invalid or expired token") from exc

    if payload.get("type") != "access":
        raise UnauthorizedException("Invalid token type")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token missing subject")

    user = await db.users.find_one({"_id": parse_object_id(user_id, "user_id")})
    if not user:
        raise UnauthorizedException("User not found")
    if not user.get("is_active", True):
        raise ForbiddenException("User account is deactivated")

    return serialize_doc(user)


def require_roles(*allowed_roles: UserRole) -> Callable:
    """Dependency factory enforcing that the current user holds one of `allowed_roles`."""
    allowed_values = {role.value for role in allowed_roles}

    async def role_checker(
        current_user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        if current_user.get("role") not in allowed_values:
            raise ForbiddenException(
                f"Role '{current_user.get('role')}' is not authorized for this action"
            )
        return current_user

    return role_checker
