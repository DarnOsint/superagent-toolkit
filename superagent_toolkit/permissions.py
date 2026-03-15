"""Permission management for controlling tool access."""

from __future__ import annotations

from enum import Enum
from typing import Any


class PermissionLevel(str, Enum):
    """Permission levels for tools."""

    ALLOW = "allow"
    DENY = "deny"
    RESTRICTED = "restricted"  # allowed but requires confirmation callback


class PermissionManager:
    """Fine-grained permission control for tool execution.

    By default all tools are allowed.  Use :meth:`deny` or :meth:`allow`
    with ``restricted=True`` to lock down dangerous operations.

    Example::

        pm = PermissionManager()
        pm.deny("bash")
        pm.allow("file_read")
        pm.allow("file_write", restricted=True)

        if pm.is_allowed("bash"):
            ...  # will be False
    """

    def __init__(self, *, default: PermissionLevel = PermissionLevel.ALLOW) -> None:
        self._permissions: dict[str, PermissionLevel] = {}
        self._default = default
        self._confirmation_callback: Any = None

    def allow(self, tool_name: str, *, restricted: bool = False) -> None:
        """Allow a tool. If *restricted*, it will require confirmation."""
        self._permissions[tool_name] = (
            PermissionLevel.RESTRICTED if restricted else PermissionLevel.ALLOW
        )

    def deny(self, tool_name: str) -> None:
        """Deny a tool entirely."""
        self._permissions[tool_name] = PermissionLevel.DENY

    def get_level(self, tool_name: str) -> PermissionLevel:
        """Return the permission level for a tool (falls back to default)."""
        return self._permissions.get(tool_name, self._default)

    def is_allowed(self, tool_name: str) -> bool:
        """Return True if the tool is allowed (including restricted)."""
        level = self.get_level(tool_name)
        return level in (PermissionLevel.ALLOW, PermissionLevel.RESTRICTED)

    def is_restricted(self, tool_name: str) -> bool:
        """Return True if the tool requires confirmation."""
        return self.get_level(tool_name) == PermissionLevel.RESTRICTED

    def set_confirmation_callback(self, callback: Any) -> None:
        """Set an async callback ``async def confirm(tool_name) -> bool``."""
        self._confirmation_callback = callback

    async def request_confirmation(self, tool_name: str) -> bool:
        """Ask for confirmation via the registered callback.

        Returns True if no callback is set (fail-open for restricted tools
        without a callback).
        """
        if self._confirmation_callback is None:
            return True
        return await self._confirmation_callback(tool_name)

    def list_permissions(self) -> dict[str, str]:
        """Return a mapping of tool name to permission level string."""
        return {name: level.value for name, level in self._permissions.items()}

    def __repr__(self) -> str:
        return f"<PermissionManager default={self._default.value!r} rules={len(self._permissions)}>"
