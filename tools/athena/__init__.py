"""ATHENA persistent orchestration engine for the ICS repository.

The engine provides durable state, a leased execution lock, a bounded Unit of
Work, delegation contracts, evidence-bound review/verification and
default-deny authority guards. It is technology-neutral and contains no
Orynth-specific runtime assumptions.
"""

from .config import AthenaConfig
from .uow import UnitOfWork

__all__ = ["AthenaConfig", "UnitOfWork"]
__version__ = "0.1.0"
