# SDD: generované z specification 0.4.0 · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""Porušené pravidlo služieb 0.4.0 – API ho preloží na application/problem+json (contract-design-profile)."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class ProblemAPI(Exception):
    status: int
    titulok: str
    pravidlo: Optional[str] = None
    detail: Optional[str] = None
    chybajuce_udaje: list[str] = field(default_factory=list)


def cas_json(d: datetime) -> str:
    """RFC 3339 UTC s milisekundami (contract-design-profile)."""
    return d.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
