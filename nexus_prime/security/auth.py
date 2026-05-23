"""
NEXUS PRIME - Authentication & Authorization
"""
import hashlib
import secrets
import time
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum

class Role(Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"
    SERVICE = "service"

class Permission:
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    ADMIN = "admin"
    TOOLS = "tools"
    FILES = "files"
    SYSTEM = "system"
    PLUGINS = "plugins"

ROLE_PERMISSIONS = {
    Role.ADMIN: [Permission.READ, Permission.WRITE, Permission.EXECUTE, Permission.ADMIN, Permission.TOOLS, Permission.FILES, Permission.SYSTEM, Permission.PLUGINS],
    Role.USER: [Permission.READ, Permission.WRITE, Permission.EXECUTE, Permission.TOOLS, Permission.FILES],
    Role.GUEST: [Permission.READ],
    Role.SERVICE: [Permission.READ, Permission.EXECUTE, Permission.TOOLS],
}

@dataclass
class User:
    id: str
    name: str
    role: Role
    api_key_hash: str = ""
    created: float = field(default_factory=time.time)
    last_active: float = 0
    enabled: bool = True

class AuthManager:
    def __init__(self):
        self._users: Dict[str, User] = {}
        self._api_keys: Dict[str, str] = {}
        self._setup_default()

    def _setup_default(self):
        admin_key = "nexus-admin-" + secrets.token_hex(16)
        self.create_user("admin", Role.ADMIN, admin_key)
        print(f"[SECURITY] Default admin key: {admin_key}")

    def create_user(self, name: str, role: Role, api_key: str = None):
        import uuid
        uid = str(uuid.uuid4())[:8]
        if not api_key:
            api_key = f"nexus-{name}-" + secrets.token_hex(16)
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        user = User(id=uid, name=name, role=role, api_key_hash=key_hash)
        self._users[uid] = user
        self._api_keys[key_hash] = uid
        return user, api_key

    def authenticate(self, api_key: str) -> Optional[User]:
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        uid = self._api_keys.get(key_hash)
        if uid and uid in self._users:
            user = self._users[uid]
            if user.enabled:
                user.last_active = time.time()
                return user
        return None

    def check_permission(self, user: User, permission: str) -> bool:
        return permission in ROLE_PERMISSIONS.get(user.role, [])

    def list_users(self) -> List[Dict]:
        return [{"id": u.id, "name": u.name, "role": u.role.value, "enabled": u.enabled} for u in self._users.values()]

auth = AuthManager()
