from contextvars import ContextVar
from typing import Optional

# Context variable to store the authenticated user's UID
user_uid_cv: ContextVar[Optional[str]] = ContextVar("user_uid", default=None)
