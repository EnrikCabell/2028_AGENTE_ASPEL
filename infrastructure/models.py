from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.database import Base


class CompanyModel(Base):
    __tablename__ = "companies"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    tax_identifier: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    imports: Mapped[list["ImportBatchModel"]] = relationship(back_populates="company")


class ImportBatchModel(Base):
    __tablename__ = "import_batches"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), index=True)
    filename: Mapped[str] = mapped_column(String(255))
    source_system: Mapped[str] = mapped_column(String(100))
    file_path: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(24), default="received")
    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    company: Mapped[CompanyModel] = relationship(back_populates="imports")
    records: Mapped[list["ImportedRecordModel"]] = relationship(back_populates="batch")


class ImportedRecordModel(Base):
    __tablename__ = "imported_records"
    __table_args__ = (UniqueConstraint("batch_id", "row_number"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("import_batches.id"), index=True)
    row_number: Mapped[int] = mapped_column(Integer)
    normalized_data: Mapped[str] = mapped_column(Text)
    batch: Mapped[ImportBatchModel] = relationship(back_populates="records")
