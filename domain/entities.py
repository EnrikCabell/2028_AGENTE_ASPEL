from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Company:
    id: int
    name: str
    tax_identifier: Optional[str]
    created_at: datetime


@dataclass(frozen=True)
class ImportBatch:
    id: int
    company_id: int
    filename: str
    source_system: str
    status: str
    imported_at: datetime
