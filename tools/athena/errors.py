"""Exceptions for the ATHENA orchestration engine."""


class AthenaError(Exception):
    """Base class for all ATHENA engine errors."""


class ConfigError(AthenaError):
    """Configuration is missing, malformed or violates an invariant."""


class LockError(AthenaError):
    """The execution lock could not be acquired or released safely."""


class StateError(AthenaError):
    """Durable state is corrupt or a transition is not permitted."""


class DelegationError(AthenaError):
    """A delegation contract or result violates the delegation protocol."""


class AuthorityViolation(AthenaError):
    """An action would exceed the authority delegated to autonomous execution."""


class DeadlineExceeded(AthenaError):
    """The current unit of work has no time left for the requested action."""


class ResourceBlocked(AthenaError):
    """A configured resource threshold prevents safe continuation."""

    def __init__(self, reason: str, details: dict | None = None):
        super().__init__(reason)
        self.reason = reason
        self.details = details or {}
