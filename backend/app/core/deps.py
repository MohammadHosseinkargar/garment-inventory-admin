from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from .config import settings
from typing import Optional

reusable_oauth2 = HTTPBearer(auto_error=False)

class CurrentUser:
    def __init__(self, sub: str, role: str):
        self.sub = sub
        self.role = role

ROLE_ORDER = {"viewer": 0, "staff": 1, "admin": 2}

# Extract and validate JWT, returning a minimal CurrentUser object
def get_current_user(creds: Optional[HTTPAuthorizationCredentials] = Depends(reusable_oauth2)) -> CurrentUser:
    if creds is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        payload = jwt.decode(creds.credentials, settings.JWT_SECRET, algorithms=["HS256"])
        return CurrentUser(payload["sub"], payload.get("role", "viewer"))
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

# Guard to require a minimum role for a route
def require_role(min_role: str):
    def dependency(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if ROLE_ORDER[user.role] < ROLE_ORDER[min_role]:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return dependency
