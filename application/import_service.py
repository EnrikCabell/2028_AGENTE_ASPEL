import json
from pathlib import Path
from uuid import uuid4

from infrastructure.database import session_scope
from infrastructure.models import ImportBatchModel, ImportedRecordModel
from infrastructure.file_reader import read_tabular_file


class ImportService:
    def preview(self, uploaded_file):
        return read_tabular_file(uploaded_file.getvalue(), uploaded_file.name)

    def store(self, company_id: int, uploaded_file, source_system: str, column_mapping: dict):
        frame = self.preview(uploaded_file)
        mapped = {}
        for source_column, target_field in column_mapping.items():
            if target_field:
                mapped[target_field] = frame[source_column]
        if not mapped:
            raise ValueError("Asigna al menos una columna a un campo de destino.")

        storage = Path("data/imports")
        storage.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid4().hex}_{Path(uploaded_file.name).name}"
        stored_path = storage / safe_name
        stored_path.write_bytes(uploaded_file.getvalue())

        with session_scope() as session:
            batch = ImportBatchModel(
                company_id=company_id,
                filename=uploaded_file.name,
                source_system=source_system,
                file_path=str(stored_path),
                status="processed",
            )
            session.add(batch)
            session.flush()
            records = []
            for row_number, row in enumerate(frame.to_dict(orient="records"), start=1):
                normalized = {}
                for source_column, target_field in column_mapping.items():
                    if target_field:
                        value = row.get(source_column)
                        normalized[target_field] = None if value is None else str(value)
                records.append(ImportedRecordModel(
                    batch_id=batch.id,
                    row_number=row_number,
                    normalized_data=json.dumps(normalized, ensure_ascii=False),
                ))
            session.add_all(records)
            return batch.id, len(records)
