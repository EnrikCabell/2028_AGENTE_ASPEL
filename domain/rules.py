ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
IMPORT_STATUSES = {"received", "mapped", "processed", "failed"}


def normalize_column_name(value: str) -> str:
    return " ".join(str(value).strip().replace("_", " ").split())


def validate_company_name(value: str) -> str:
    name = " ".join(value.strip().split())
    if len(name) < 2:
        raise ValueError("El nombre debe contener al menos dos caracteres.")
    return name
