import json
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import pandas as pd

from infrastructure.database import session_scope
from infrastructure.models import ImportBatchModel, ImportedRecordModel
from infrastructure.file_reader import read_tabular_file
from infrastructure.aspel_purchase_report import parse_purchase_report, looks_like_purchase_report


class ImportService:
    def preview(self, uploaded_file):
        return read_tabular_file(uploaded_file.getvalue(), uploaded_file.name)

    def preview_aspel_purchase_report(self, uploaded_file):
        frame = pd.read_excel(BytesIO(uploaded_file.getvalue()), header=None, dtype=object)
        if not looks_like_purchase_report(frame):
            return None
        return parse_purchase_report(frame)

    def _store_batch(self, company_id, uploaded_file, source_system, records, status):
        storage = Path("data/imports")
        storage.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid4().hex}_{Path(uploaded_file.name).name}"
        stored_path = storage / safe_name
        stored_path.write_bytes(uploaded_file.getvalue())
        with session_scope() as session:
            batch = ImportBatchModel(
                company_id=company_id, filename=uploaded_file.name,
                source_system=source_system, file_path=str(stored_path), status=status,
            )
            session.add(batch)
            session.flush()
            session.add_all([
                ImportedRecordModel(
                    batch_id=batch.id, row_number=index,
                    normalized_data=json.dumps(record, ensure_ascii=False, default=str),
                )
                for index, record in enumerate(records, start=1)
            ])
            return batch.id, len(records)

    def store_aspel_purchase_report(self, company_id, uploaded_file, parsed_report):
        documents = parsed_report.get("documents", [])
        if not documents:
            raise ValueError("No se identificaron documentos para guardar.")
        records = [{"record_type": "purchase_document", **document} for document in documents]
        return self._store_batch(
            company_id, uploaded_file, "Sistema Administrativo Empresarial", records,
            "processed_with_warnings" if parsed_report.get("warnings") else "processed",
        )

    def store(self, company_id: int, uploaded_file, source_system: str, column_mapping: dict):
        frame = self.preview(uploaded_file)
        if not any(column_mapping.values()):
            raise ValueError("Asigna al menos una columna a un campo de destino.")
        records = []
        for row in frame.to_dict(orient="records"):
            normalized = {}
            for source_column, target_field in column_mapping.items():
                if target_field:
                    value = row.get(source_column)
                    normalized[target_field] = None if pd.isna(value) else str(value)
            records.append(normalized)
        return self._store_batch(company_id, uploaded_file, source_system, records, "processed")
